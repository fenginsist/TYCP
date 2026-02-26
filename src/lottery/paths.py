import os


DATA_DIR = "data"
PRE_RESULT_DIR = "pre_result"
ORDER_DIR = "order"

RAW_HISTORY = os.path.join(DATA_DIR, "dlt_lottery_data.csv")
FULL_HISTORY = os.path.join(DATA_DIR, "all_history_data.csv")
DRAWS_COMPACT_CSV = os.path.join(DATA_DIR, "draws_compact.csv")
DRAWS_WITH_DATE_CSV = os.path.join(DATA_DIR, "draws_with_date.csv")
UNIQUE_CHECK = os.path.join(DATA_DIR, "unique_check.csv")

PREDICTIONS_CSV = os.path.join(PRE_RESULT_DIR, "predictions.csv")
PREDICTIONS_TXT = os.path.join(PRE_RESULT_DIR, "predictions.txt")

RECOMMENDATIONS_TXT = os.path.join(PRE_RESULT_DIR, "recommendations.txt")
ORDER_TXT = os.path.join(ORDER_DIR, "order.txt")

COMBINATIONS_FRONT_ALL = os.path.join(DATA_DIR, "combinations_front_all.csv")
COMBINATIONS_BACK_ALL = os.path.join(DATA_DIR, "combinations_back_all.csv")
COMBINATIONS_FRONT_SAMPLE = os.path.join(DATA_DIR, "combinations_front_sample.csv")
COMBINATIONS_BACK_SAMPLE = os.path.join(DATA_DIR, "combinations_back_sample.csv")

def ensure_dirs():
    """
    确保项目运行所需的基础目录存在：data/、pre_result/、order/。
    """
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(PRE_RESULT_DIR, exist_ok=True)
    os.makedirs(ORDER_DIR, exist_ok=True)
