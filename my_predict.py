import pandas as pd
import numpy as np
import os


def recommend(df, k=3):
    front_counts = {}
    back_counts = {}
    for i in range(1, 6):
        vc = df[f"号码{i}"].value_counts()
        for n, c in vc.items():
            front_counts[n] = front_counts.get(n, 0) + int(c)
    for i in range(6, 8):
        vc = df[f"号码{i}"].value_counts()
        for n, c in vc.items():
            back_counts[n] = back_counts.get(n, 0) + int(c)
    front_sorted = sorted(front_counts.items(), key=lambda x: (-x[1], x[0]))
    back_sorted = sorted(back_counts.items(), key=lambda x: (-x[1], x[0]))
    recs = []
    for i in range(k):
        f = sorted([front_sorted[(i*5+j) % len(front_sorted)][0] for j in range(5)])
        b = sorted([back_sorted[(i*2+j) % len(back_sorted)][0] for j in range(2)])
        recs.append((f, b))
    return recs


def main():
    df = pd.read_csv("data/myDataWithTime.csv")
    recs = recommend(df)
    os.makedirs("pre_result", exist_ok=True)
    with open("pre_result/today_recommendations.txt", "w", encoding="utf-8") as f:
        for fwd, aft in recs:
            f.write(f"{' '.join([f'{n:02d}' for n in fwd])} + {' '.join([f'{n:02d}' for n in aft])}\n")
    print("done")


if __name__ == "__main__":
    main()
