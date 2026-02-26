import pandas as pd


def main():
    df = pd.read_csv("data/myDataWithTime.csv")
    print(df.head())
    print(df.tail())
    print(df.shape)


if __name__ == "__main__":
    main()
