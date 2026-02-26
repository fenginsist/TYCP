import os
import pandas as pd
import logging
from .paths import ensure_dirs, DRAWS_WITH_DATE_CSV, RECOMMENDATIONS_TXT

log = logging.getLogger(__name__)


def recommend(df, k=3):
    """
    基于出现频次的简单推荐：
    - 前区与后区分别统计出现频次，按频次降序、号码升序排序
    - 以轮转方式取前区 5、后区 2 组成若干组推荐
    """
    fc = {}
    bc = {}
    for i in range(1, 6):
        vc = df[f"号码{i}"].value_counts()
        for n, c in vc.items():
            fc[n] = fc.get(n, 0) + int(c)
    for i in range(6, 8):
        vc = df[f"号码{i}"].value_counts()
        for n, c in vc.items():
            bc[n] = bc.get(n, 0) + int(c)
    f_sorted = sorted(fc.items(), key=lambda x: (-x[1], x[0]))
    b_sorted = sorted(bc.items(), key=lambda x: (-x[1], x[0]))
    res = []
    for i in range(k):
        f = sorted([f_sorted[(i * 5 + j) % len(f_sorted)][0] for j in range(5)])
        b = sorted([b_sorted[(i * 2 + j) % len(b_sorted)][0] for j in range(2)])
        res.append((f, b))
    return res


def run():
    """
    读取带日期的数据进行统计推荐，并写入文本文件。
    """
    ensure_dirs()
    log.info("读取推荐用数据：%s", DRAWS_WITH_DATE_CSV)
    df = pd.read_csv(DRAWS_WITH_DATE_CSV)
    recs = recommend(df)
    os.makedirs(os.path.dirname(RECOMMENDATIONS_TXT) or ".", exist_ok=True)
    with open(RECOMMENDATIONS_TXT, "w", encoding="utf-8") as f:
        for fwd, aft in recs:
            f.write(f"{' '.join([f'{n:02d}' for n in fwd])} + {' '.join([f'{n:02d}' for n in aft])}\n")
    log.info("推荐结果已写入：%s（共 %d 组）", RECOMMENDATIONS_TXT, len(recs))
    return recs
