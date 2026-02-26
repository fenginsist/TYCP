import os
import itertools
import math
import pandas as pd
import argparse


def generate_forward_combinations():
    front_range = range(1, 36)
    total = math.comb(35, 5)
    combinations = list(itertools.combinations(front_range, 5))
    formatted = []
    for combo in combinations:
        formatted.append([f"{n:02d}" for n in sorted(combo)])
    return formatted, total


def generate_after_combinations():
    back_range = range(1, 13)
    total = math.comb(12, 2)
    combinations = list(itertools.combinations(back_range, 2))
    formatted = []
    for combo in combinations:
        formatted.append([f"{n:02d}" for n in sorted(combo)])
    return formatted, total


def save_forward(combos, filename):
    os.makedirs(os.path.dirname(filename) or ".", exist_ok=True)
    df = pd.DataFrame(combos, columns=["号码1", "号码2", "号码3", "号码4", "号码5"])
    df.to_csv(filename, index=False, encoding="utf-8-sig")
    return df


def save_after(combos, filename):
    os.makedirs(os.path.dirname(filename) or ".", exist_ok=True)
    df = pd.DataFrame(combos, columns=["号码6", "号码7"])
    df.to_csv(filename, index=False, encoding="utf-8-sig")
    return df


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["full", "sample"], default="sample")
    args = parser.parse_args()
    if args.mode == "full":
        fwd, _ = generate_forward_combinations()
        aft, _ = generate_after_combinations()
        df1 = save_forward(fwd, "all_choice_forward.csv")
        df2 = save_after(aft, "all_choice_after.csv")
        print(len(df1), len(df2))
    else:
        front_range = range(1, 36)
        fwd = list(itertools.combinations(front_range, 5))[:100]
        fwd_fmt = [[f"{n:02d}" for n in sorted(c)] for c in fwd]
        back_range = range(1, 13)
        aft = list(itertools.combinations(back_range, 2))
        aft_fmt = [[f"{n:02d}" for n in sorted(c)] for c in aft]
        df1 = save_forward(fwd_fmt, "data/all_choice_forward_sample.csv")
        df2 = save_after(aft_fmt, "data/all_choice_after_sample.csv")
        print(len(df1), len(df2))


if __name__ == "__main__":
    main()
