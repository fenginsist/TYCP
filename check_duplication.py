import os
import csv
import requests
from bs4 import BeautifulSoup
import pandas as pd


def fetch_full_history(start="07001", end="99999"):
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
    out_path = os.path.join("data", "all_history_data.csv")
    cols = ["期号", "号码1", "号码2", "号码3", "号码4", "号码5", "号码6", "号码7", "奖池奖金", "一等奖基本注数", "一等奖基本奖金", "二等奖基本注数", "二等奖基本奖金", "销售额", "开奖日期"]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(cols)
        writer.writerows(rows)
    return out_path


def create_number_string(row):
    front = sorted(row.iloc[:5])
    back = sorted(row.iloc[5:7])
    return f"{front[0]:02d}{front[1]:02d}{front[2]:02d}{front[3]:02d}{front[4]:02d}{back[0]:02d}{back[1]:02d}"


def main():
    path = fetch_full_history()
    df = pd.read_csv(path)
    prize_cols = ["号码1", "号码2", "号码3", "号码4", "号码5", "号码6", "号码7"]
    combos = df[prize_cols].copy()
    combos["组合串"] = combos.apply(create_number_string, axis=1)
    dup = combos["组合串"].duplicated(keep=False)
    res = combos.assign(重复=dup.values)
    out = os.path.join("data", "unique_check.csv")
    res.to_csv(out, index=False, encoding="utf-8-sig")
    print("done")


if __name__ == "__main__":
    main()
