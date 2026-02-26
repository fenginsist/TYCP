import os
import itertools
import math
import pandas as pd
import logging
from .paths import (
    ensure_dirs,
    DATA_DIR,
    COMBINATIONS_FRONT_SAMPLE,
    COMBINATIONS_BACK_SAMPLE,
)

log = logging.getLogger(__name__)

def generate_forward():
    """
    生成前区全部 5 选组合（1~35 选 5）。
    返回格式化后的组合列表与组合总数。
    """
    r = range(1, 36)
    total = math.comb(35, 5)
    c = list(itertools.combinations(r, 5))
    formatted = [[f"{n:02d}" for n in sorted(x)] for x in c]
    log.info("前区组合生成完成：共 %d 组", total)
    return formatted, total


def generate_after():
    """
    生成后区全部 2 选组合（1~12 选 2）。
    返回格式化后的组合列表与组合总数。
    """
    r = range(1, 13)
    total = math.comb(12, 2)
    c = list(itertools.combinations(r, 2))
    formatted = [[f"{n:02d}" for n in sorted(x)] for x in c]
    log.info("后区组合生成完成：共 %d 组", total)
    return formatted, total


def save_forward(combos, path):
    """
    保存前区组合到 CSV，列名为 号码1~号码5。
    """
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    df = pd.DataFrame(combos, columns=["号码1", "号码2", "号码3", "号码4", "号码5"])
    df.to_csv(path, index=False, encoding="utf-8-sig")
    log.info("前区组合已写入：%s（%d 行）", path, len(df))
    return df


def save_after(combos, path):
    """
    保存后区组合到 CSV，列名为 号码6~号码7。
    """
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    df = pd.DataFrame(combos, columns=["号码6", "号码7"])
    df.to_csv(path, index=False, encoding="utf-8-sig")
    log.info("后区组合已写入：%s（%d 行）", path, len(df))
    return df


def sample():
    """
    生成一个较小的组合样本集（便于演示与快速验证），并保存到 data/。
    """
    import itertools as it
    fwd_base = list(it.combinations(range(1, 36), 5))[:100]
    fwd = [[f"{n:02d}" for n in sorted(c)] for c in fwd_base]
    aft_base = list(it.combinations(range(1, 13), 2))
    aft = [[f"{n:02d}" for n in sorted(c)] for c in aft_base]
    ensure_dirs()
    df1 = save_forward(fwd, COMBINATIONS_FRONT_SAMPLE)
    df2 = save_after(aft, COMBINATIONS_BACK_SAMPLE)
    log.info("组合样本生成完成：前区 %d 行，后区 %d 行", len(df1), len(df2))
    return df1, df2
