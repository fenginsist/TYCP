import requests
from bs4 import BeautifulSoup
import csv
from .paths import ensure_dirs, RAW_HISTORY, FULL_HISTORY
import logging

log = logging.getLogger(__name__)


def fetch_range(start, end):
    """
    抓取指定期号范围内的大乐透历史数据，返回二维列表（每行一个开奖期）。
    """
    url = f"https://datachart.500.com/dlt/history/newinc/history.php?start={start}&end={end}"
    log.info("请求历史数据：%s", url)
    r = requests.get(url, timeout=30)
    r.encoding = "utf-8"
    s = BeautifulSoup(r.text, "html.parser")
    tb = s.find("tbody", id="tdata")
    rows = []
    if tb:
        for tr in tb.find_all("tr"):
            tds = tr.find_all("td")
            if tds:
                rows.append([td.text for td in tds])
    log.info("抓取到 %d 行记录（期号范围 %s-%s）", len(rows), start, end)
    return rows


def save_csv(path, rows):
    """
    将抓取结果保存为 CSV，包含开奖日期等扩展字段。
    """
    cols = ["期号", "号码1", "号码2", "号码3", "号码4", "号码5", "号码6", "号码7", "奖池奖金", "一等奖基本注数", "一等奖基本奖金", "二等奖基本注数", "二等奖基本奖金", "销售额", "开奖日期"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)
    log.info("CSV 写入完成：%s（共 %d 行）", path, len(rows))


def fetch_history():
    """
    抓取常规历史数据（用于日常更新），写入 RAW_HISTORY。
    """
    ensure_dirs()
    rows = fetch_range("07003", "99999")
    save_csv(RAW_HISTORY, rows)
    log.info("常规历史数据保存到：%s", RAW_HISTORY)
    return RAW_HISTORY


def fetch_full_history():
    """
    抓取全量历史数据（可用于核查/去重），写入 FULL_HISTORY。
    """
    ensure_dirs()
    rows = fetch_range("07001", "99999")
    save_csv(FULL_HISTORY, rows)
    log.info("全量历史数据保存到：%s", FULL_HISTORY)
    return FULL_HISTORY
