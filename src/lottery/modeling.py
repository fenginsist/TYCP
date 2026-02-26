import os
import pandas as pd
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.model_selection import TimeSeriesSplit, RandomizedSearchCV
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

def build_features(df, use_hot_cold=False):
    """
    基于历史开奖号码构造简单的滞后特征：
    - 每个号码分别引入 1 期与 2 期的滞后值
    - 加入滚动统计（仅利用过去信息）：5/10期的均值与标准差
    """
    x = df.copy()
    for i in range(1, 8):
        x[f"lag1_{i}"] = x[f"号码{i}"].shift(1)
        x[f"lag2_{i}"] = x[f"号码{i}"].shift(2)
        x[f"roll5_mean_{i}"] = x[f"号码{i}"].shift(1).rolling(5, min_periods=3).mean()
        x[f"roll10_mean_{i}"] = x[f"号码{i}"].shift(1).rolling(10, min_periods=5).mean()
        x[f"roll5_std_{i}"] = x[f"号码{i}"].shift(1).rolling(5, min_periods=3).std()
        x[f"roll10_std_{i}"] = x[f"号码{i}"].shift(1).rolling(10, min_periods=5).std()
    if use_hot_cold:
        front_cols = [f"号码{i}" for i in range(1, 6)]
        back_cols = [f"号码{i}" for i in range(6, 8)]
        windows = [20, 100]
        n = len(x)
        for i in range(1, 8):
            for W in windows:
                col = f"hotz{W}_lag1_{i}"
                vals = []
                for t in range(n):
                    end = t
                    start = max(0, end - W)
                    if end <= start:
                        vals.append(np.nan)
                        continue
                    if i <= 5:
                        arr = x.loc[start:end - 1, front_cols].values
                        domain = 35
                    else:
                        arr = x.loc[start:end - 1, back_cols].values
                        domain = 12
                    window_vals = arr.reshape(-1)
                    if window_vals.size == 0:
                        vals.append(np.nan)
                        continue
                    counts = np.bincount(window_vals.astype(int), minlength=domain + 1)[1:]
                    mu = counts.mean()
                    sd = counts.std()
                    lv = x.loc[t, f"lag1_{i}"]
                    if pd.isna(lv):
                        vals.append(np.nan)
                        continue
                    idx = int(lv) - 1
                    z = 0.0 if sd == 0 else (counts[idx] - mu) / sd
                    vals.append(float(z))
                x[col] = vals
    # 移除因滞后产生的缺失行，保持索引连续
    x = x.dropna().reset_index(drop=True)
    feat_cols = [c for c in x.columns if c.startswith("lag") or c.startswith("roll") or c.startswith("hotz")]
    log.info("特征构建完成：输入 %d 行 → 特征集 %d 行，特征数 %d", len(df), len(x), len(feat_cols))
    return x


def fit(X, ys):
    """
    为每个目标号码拟合一棵随机森林回归模型。
    返回长度为 7 的模型列表。
    """
    ms = []
    # 使用时间序列分割进行超参数搜索，基础模型采用 ExtraTrees（更鲁棒、方差更小）
    cv = TimeSeriesSplit(n_splits=5)
    param_space = {
        "n_estimators": [300, 400, 600],
        "max_depth": [None, 8, 12, 16],
        "min_samples_split": [2, 4, 6],
        "min_samples_leaf": [1, 2, 3],
        "max_features": ["auto", "sqrt", 0.5, 0.7],
        "bootstrap": [False],
    }
    for idx, y in enumerate(ys, start=1):
        base = ExtraTreesRegressor(random_state=42, n_jobs=-1)
        try:
            search = RandomizedSearchCV(
                estimator=base,
                param_distributions=param_space,
                n_iter=12,
                cv=cv,
                scoring="neg_mean_absolute_error",
                n_jobs=-1,
                random_state=42,
                verbose=0,
            )
            search.fit(X, y)
            m = search.best_estimator_
            log.info("子模型 #%d 最优参数：%s", idx, search.best_params_)
        except Exception as e:
            log.warning("超参搜索失败，回退到默认 ExtraTrees：%s", e)
            m = ExtraTreesRegressor(n_estimators=400, random_state=42, n_jobs=-1)
            m.fit(X, y)
        ms.append(m)
    log.info("模型训练完成：共训练 %d 个子模型，样本数 %d，特征数 %d", len(ms), X.shape[0], X.shape[1])
    return ms


def predict_last(x, ms, feats):
    """
    使用已训练的模型对最新一期进行预测，并将结果裁剪至合法取值范围：
    - 前区：1 ~ 35，取 5 个并升序
    - 后区：1 ~ 12，取 2 个并升序
    """
    last = x.iloc[[-1]]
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
    row = ["ExtraTreesTS"] + [f"{n:02d}" for n in front] + ["|"] + [f"{n:02d}" for n in back]
    df = pd.DataFrame([row], columns=cols)
    df.to_csv(PREDICTIONS_CSV, index=False, encoding="utf-8-sig")
    with open(PREDICTIONS_TXT, "w", encoding="utf-8") as f:
        f.write("   前区号码         后区号码\n")
        f.write("-" * 27 + "\n")
        f.write(f"{' '.join([f'{n:02d}' for n in front])}     {' '.join([f'{n:02d}' for n in back])}\n")
    with open(ORDER_TXT, "w", encoding="utf-8") as f:
        f.write(f"{' '.join([f'{n:02d}' for n in front])} + {' '.join([f'{n:02d}' for n in back])}\n")
    log.info("输出已保存：%s, %s, %s", PREDICTIONS_CSV, PREDICTIONS_TXT, ORDER_TXT)


def run(use_hot_cold=False):
    """
    读取紧凑数据 → 构建特征 → 训练模型 → 预测 → 保存输出
    """
    log.info("读取建模数据：%s", DRAWS_COMPACT_CSV)
    df = pd.read_csv(DRAWS_COMPACT_CSV)
    x = build_features(df, use_hot_cold=use_hot_cold)
    feats = [c for c in x.columns if c.startswith("lag") or c.startswith("roll") or c.startswith("hotz")]
    X = x[feats].values
    ys = [x[f"号码{i}"].values for i in range(1, 8)]
    ms = fit(X, ys)
    front, back = predict_last(x, ms, feats)
    save_outputs(front, back)
    return front, back
