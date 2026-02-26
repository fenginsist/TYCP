import os
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import logging
from .paths import (
    ensure_dirs,
    DRAWS_COMPACT_CSV,
    PRE_RESULT_DIR,
    PREDICTIONS_CSV,
    PREDICTIONS_TXT,
    ORDER_DIR,
    ORDER_TXT,
)

log = logging.getLogger(__name__)

def build_features(df):
    """
    基于历史开奖号码构造简单的滞后特征：
    - 每个号码分别引入 1 期与 2 期的滞后值
    """
    x = df.copy()
    for i in range(1, 8):
        x[f"lag1_{i}"] = x[f"号码{i}"].shift(1)
        x[f"lag2_{i}"] = x[f"号码{i}"].shift(2)
    # 移除因滞后产生的缺失行，保持索引连续
    x = x.dropna().reset_index(drop=True)
    log.info("特征构建完成：输入 %d 行 → 特征集 %d 行，特征数 %d", len(df), len(x), len([c for c in x.columns if c.startswith('lag')]))
    return x


def fit(X, ys):
    """
    为每个目标号码拟合一棵随机森林回归模型。
    返回长度为 7 的模型列表。
    """
    ms = []
    for y in ys:
        m = RandomForestRegressor(n_estimators=200, random_state=42)
        m.fit(X, y)
        ms.append(m)
    log.info("模型训练完成：共训练 %d 个子模型，样本数 %d", len(ms), X.shape[0])
    return ms


def predict_last(x, ms):
    """
    使用已训练的模型对最新一期进行预测，并将结果裁剪至合法取值范围：
    - 前区：1 ~ 35，取 5 个并升序
    - 后区：1 ~ 12，取 2 个并升序
    """
    last = x.iloc[[-1]]
    feats = [f"lag1_{j}" for j in range(1, 8)] + [f"lag2_{j}" for j in range(1, 8)]
    preds = []
    for i, m in enumerate(ms, start=1):
        p = int(round(float(m.predict(last[feats].values)[0])))
        if i <= 5:
            p = max(1, min(35, p))
        else:
            p = max(1, min(12, p))
        preds.append(p)
    front = sorted(preds[:5])
    back = sorted(preds[5:])
    log.info("预测结果：前区=%s 后区=%s", " ".join([f"{n:02d}" for n in front]), " ".join([f"{n:02d}" for n in back]))
    return front, back


def save_outputs(front, back):
    """
    将预测结果保存为结构化 CSV、可读性 TXT 以及投注顺序文件。
    """
    ensure_dirs()
    os.makedirs(PRE_RESULT_DIR, exist_ok=True)
    os.makedirs(ORDER_DIR, exist_ok=True)
    cols = ["预测方法", "前区1", "前区2", "前区3", "前区4", "前区5", "分隔符", "后区1", "后区2"]
    row = ["RandomForest"] + [f"{n:02d}" for n in front] + ["|"] + [f"{n:02d}" for n in back]
    df = pd.DataFrame([row], columns=cols)
    df.to_csv(PREDICTIONS_CSV, index=False, encoding="utf-8-sig")
    with open(PREDICTIONS_TXT, "w", encoding="utf-8") as f:
        f.write("   前区号码         后区号码\n")
        f.write("-" * 27 + "\n")
        f.write(f"{' '.join([f'{n:02d}' for n in front])}     {' '.join([f'{n:02d}' for n in back])}\n")
    with open(ORDER_TXT, "w", encoding="utf-8") as f:
        f.write(f"{' '.join([f'{n:02d}' for n in front])} + {' '.join([f'{n:02d}' for n in back])}\n")
    log.info("输出已保存：%s, %s, %s", PREDICTIONS_CSV, PREDICTIONS_TXT, ORDER_TXT)


def run():
    """
    读取紧凑数据 → 构建特征 → 训练模型 → 预测 → 保存输出
    """
    log.info("读取建模数据：%s", DRAWS_COMPACT_CSV)
    df = pd.read_csv(DRAWS_COMPACT_CSV)
    x = build_features(df)
    feats = [f"lag1_{j}" for j in range(1, 8)] + [f"lag2_{j}" for j in range(1, 8)]
    X = x[feats].values
    ys = [x[f"号码{i}"].values for i in range(1, 8)]
    ms = fit(X, ys)
    front, back = predict_last(x, ms)
    save_outputs(front, back)
    return front, back
