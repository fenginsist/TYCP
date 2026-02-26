import pandas as pd
import numpy as np


def stats(df, recent=50):
    recent_df = df.tail(recent)
    front_counts = {}
    back_counts = {}
    for i in range(1, 6):
        vc = recent_df[f"号码{i}"].value_counts()
        for n, c in vc.items():
            front_counts[n] = front_counts.get(n, 0) + int(c)
    for i in range(6, 8):
        vc = recent_df[f"号码{i}"].value_counts()
        for n, c in vc.items():
            back_counts[n] = back_counts.get(n, 0) + int(c)
    return front_counts, back_counts


def main():
    df = pd.read_csv("data/myDataWithTime.csv")
    front_counts, back_counts = stats(df)
    front_sorted = sorted(front_counts.items(), key=lambda x: (-x[1], x[0]))
    back_sorted = sorted(back_counts.items(), key=lambda x: (-x[1], x[0]))
    print(front_sorted[:10])
    print(back_sorted[:10])


if __name__ == "__main__":
    main()
