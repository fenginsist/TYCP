import argparse
import logging
from .paths import (
    ensure_dirs,
    COMBINATIONS_FRONT_ALL,
    COMBINATIONS_BACK_ALL,
)
from . import fetch, preprocess, combos, modeling, recommend


def main():
    """
    命令行入口：按需执行抓取、预处理、组合生成、建模预测与推荐。
    """
    # 日志配置：仅在根 logger 无处理器时初始化，避免重复配置
    root = logging.getLogger()
    if not root.handlers:
        logging.basicConfig(
            level=logging.INFO,
            format="[%(asctime)s] %(levelname)s %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    log = logging.getLogger(__name__)

    p = argparse.ArgumentParser(prog="python -m src.lottery", description="大乐透数据流程执行入口")
    p.add_argument("--combos", choices=["none", "sample", "full"], default="none", help="是否生成组合：none(默认)/sample/full")
    p.add_argument("--skip-dup", action="store_true", help="跳过全量抓取（用于去重/核查）")
    p.add_argument("--skip-fetch", action="store_true", help="跳过历史抓取（仅基于现有数据运行）")
    p.add_argument("--hot-cold-feats", action="store_true", help="开启冷热号特征试验（默认关闭）")
    args = p.parse_args()

    ensure_dirs()
    log.info(
        "启动流程：combos=%s, skip_dup=%s, skip_fetch=%s, hot_cold_feats=%s",
        args.combos,
        args.skip_dup,
        args.skip_fetch,
        args.hot_cold_feats,
    )

    # 抓取与预处理
    if not args.skip_fetch:
        log.info("开始抓取历史数据")
        fetch.fetch_history()
    else:
        log.info("跳过抓取阶段，基于现有数据运行")
    preprocess.build_compact_files()
    if not args.skip_dup and not args.skip_fetch:
        log.info("执行全量抓取以便去重/核查")
        fetch.fetch_full_history()

    # 组合生成（按需）
    if args.combos == "full":
        log.info("生成全量组合")
        fwd, _ = combos.generate_forward()
        aft, _ = combos.generate_after()
        combos.save_forward(fwd, COMBINATIONS_FRONT_ALL)
        combos.save_after(aft, COMBINATIONS_BACK_ALL)
    elif args.combos == "sample":
        log.info("生成组合样本")
        combos.sample()
    else:
        log.info("跳过组合生成")

    # 建模与推荐
    log.info("开始建模与预测")
    modeling.run(use_hot_cold=args.hot_cold_feats)
    log.info("生成基于统计的推荐")
    recommend.run()
    log.info("流程完成")


 
