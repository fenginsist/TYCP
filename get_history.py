import os
import csv
import requests
from bs4 import BeautifulSoup
import pandas as pd


def fetch_history(start="07003", end="99999"):
    url = f"https://datachart.500.com/dlt/history/newinc/history.php?start={start}&end={end}"
    resp = requests.get(url, timeout=30)
    resp.encoding = "utf-8"
    soup = BeautifulSoup(resp.text, "html.parser")
    tbody = soup.find("tbody", id="tdata")
    rows = []
    if tbody:
        for tr in tbody.find_all("tr"):
            tds = tr.find_all("td")
            if tds:
                rows.append([td.text for td in tds])
    os.makedirs("data", exist_ok=True)
    out_path = os.path.join("data", "dlt_lottery_data.csv")
    cols = ["期号", "号码1", "号码2", "号码3", "号码4", "号码5", "号码6", "号码7", "奖池奖金", "一等奖基本注数", "一等奖基本奖金", "二等奖基本注数", "二等奖基本奖金", "销售额", "开奖日期"]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(cols)
        writer.writerows(rows)
    return out_path


def build_compact_files(src_csv):
    df = pd.read_csv(src_csv)
    mydata = df.iloc[:, :8]
    mydata = mydata.iloc[::-1]
    mydata_path = os.path.join("data", "myData.csv")
    mydata.to_csv(mydata_path, index=False, encoding="utf-8-sig")
    df_cols = ["期号", "号码1", "号码2", "号码3", "号码4", "号码5", "号码6", "号码7", "开奖日期"]
    df2 = df[df_cols]
    df2 = df2.iloc[::-1]
    mydata_time_path = os.path.join("data", "myDataWithTime.csv")
    df2.to_csv(mydata_time_path, index=False, encoding="utf-8-sig")
    return mydata_path, mydata_time_path


def main():
    src = fetch_history()
    build_compact_files(src)
    print("done")


if __name__ == "__main__":
    main()
