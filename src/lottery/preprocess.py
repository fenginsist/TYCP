import pandas as pd
from .paths import ensure_dirs, RAW_HISTORY, DRAWS_COMPACT_CSV, DRAWS_WITH_DATE_CSV
import logging

log = logging.getLogger(__name__)


def build_compact_files():
    """
    从原始历史抓取文件构建两份更紧凑的数据集：
    1) draws_compact.csv：仅包含期号与开奖号码，时间升序
    2) draws_with_date.csv：包含期号、开奖号码与开奖日期，时间升序
    返回两个目标文件的路径。
    """
    ensure_dirs()
    log.info("读取原始历史数据：%s", RAW_HISTORY)
    df = pd.read_csv(RAW_HISTORY)
    # 仅保留前 8 列（期号 + 开奖 7 个号码），并将时间改为正序（历史→最新）
    compact = df.iloc[:, :8].iloc[::-1]
    compact.to_csv(DRAWS_COMPACT_CSV, index=False, encoding="utf-8-sig")
    log.info("写入紧凑数据：%s（%d 行）", DRAWS_COMPACT_CSV, len(compact))
    # 保留开奖日期列，便于基于时间的统计或展示
    cols = ["期号", "号码1", "号码2", "号码3", "号码4", "号码5", "号码6", "号码7", "开奖日期"]
    with_date = df[cols].iloc[::-1]
    with_date.to_csv(DRAWS_WITH_DATE_CSV, index=False, encoding="utf-8-sig")
    log.info("写入带日期数据：%s（%d 行）", DRAWS_WITH_DATE_CSV, len(with_date))
    return DRAWS_COMPACT_CSV, DRAWS_WITH_DATE_CSV
