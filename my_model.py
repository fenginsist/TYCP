import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor


def load_data():
    df = pd.read_csv("data/myData.csv")
    return df


def build_features(df):
    feats = df.copy()
    for i in range(1, 8):
        feats[f"lag1_{i}"] = feats[f"号码{i}"].shift(1)
        feats[f"lag2_{i}"] = feats[f"号码{i}"].shift(2)
    feats = feats.dropna().reset_index(drop=True)
    return feats


def fit_models(X, ys):
    models = []
    for y in ys:
        m = RandomForestRegressor(n_estimators=200, random_state=42)
        m.fit(X, y)
        models.append(m)
    return models


def predict_next(df, models):
    last = df.iloc[[-1]]
    front_limits = [35, 35, 35, 35, 35]
    back_limits = [12, 12]
    preds = []
    for i, m in enumerate(models, start=1):
        x = last[[f"lag1_{j}" for j in range(1, 8)] + [f"lag2_{j}" for j in range(1, 8)]].values
        p = int(round(float(m.predict(x)[0])))
        if i <= 5:
            p = max(1, min(front_limits[i-1], p))
            preds.append(p)
        else:
            p = max(1, min(back_limits[i-6], p))
            preds.append(p)
    front = sorted(preds[:5])
    back = sorted(preds[5:])
    return front, back


def save_outputs(front, back):
    os.makedirs("pre_result", exist_ok=True)
    os.makedirs("order", exist_ok=True)
    cols = ["预测方法", "前区1", "前区2", "前区3", "前区4", "前区5", "分隔符", "后区1", "后区2"]
    row = ["RandomForest"] + [f"{n:02d}" for n in front] + ["|"] + [f"{n:02d}" for n in back]
    df = pd.DataFrame([row], columns=cols)
    df.to_csv("pre_result/lottery_predictions_final.csv", index=False, encoding="utf-8-sig")
    with open("pre_result/lottery_predictions.txt", "w", encoding="utf-8") as f:
        f.write("   前区号码         后区号码\n")
        f.write("-" * 27 + "\n")
        f.write(f"{' '.join([f'{n:02d}' for n in front])}     {' '.join([f'{n:02d}' for n in back])}\n")
    with open("order/order.txt", "w", encoding="utf-8") as f:
        f.write(f"{' '.join([f'{n:02d}' for n in front])} + {' '.join([f'{n:02d}' for n in back])}\n")


def main():
    df = load_data()
    feats = build_features(df)
    X = feats[[f"lag1_{j}" for j in range(1, 8)] + [f"lag2_{j}" for j in range(1, 8)]].values
    ys = [feats[f"号码{i}"].values for i in range(1, 8)]
    models = fit_models(X, ys)
    front, back = predict_next(feats, models)
    save_outputs(front, back)
    print("done")


if __name__ == "__main__":
    main()
