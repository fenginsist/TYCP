# 体彩大乐透数据分析与预测项目

本项目聚焦“中国体彩·大乐透”的历史数据抓取、整理、统计分析与建模实验，提供从数据获取到结果输出的完整流程。项目以 Python 数据科学生态为核心，支持脚本化运行。

## 目录结构

- `data/`：数据输入输出目录
  - `dlt_lottery_data.csv`：抓取的原始历史数据（含销售额、奖池等）
  - `myData.csv`：仅包含期号与开奖号码（时间正序）
  - `myDataWithTime.csv`：包含期号、开奖号码与开奖日期（时间正序）
  - `all_history_data.csv`：全量抓取（用于去重/核查）
  - `all_choice_forward_sample.csv` / `all_choice_after_sample.csv`：组合样本
- `pre_result/`：模型或推荐输出
  - `lottery_predictions_final.csv` / `lottery_predictions.txt`：预测结果
  - `today_recommendations.txt`：推荐组合
- `order/`：投注组合输出
  - `order.txt`
- `notebooks/`：原始 Notebook 文件（保留参考）
- 根目录脚本：
  - `get_history.py`：抓取官网历史数据并生成 `data/*.csv`
  - `check_duplication.py`：抓取全量并导出去重核查文件 `data/unique_check.csv`
  - `generate_all_choice.py`：生成前区/后区组合（支持 sample/full）
  - `my_model.py`：简化版建模与预测输出至 `pre_result/` 和 `order/`
  - `my_predict.py`：基于历史统计生成推荐组合至 `pre_result/`
  - `my_tets.py`：数据读取的基本验证
  - `number_times.py`：近 N 期号码出现频次统计
  - `requirements.txt`：运行依赖列表

## 主要目标

1. 抓取官网公开历史数据，落地到标准化 CSV。
2. 对历史开奖号码进行统计分析（冷热、频次）。
3. 生成候选组合（样本或全量）。
4. 基于历史数据进行简化建模并输出预测与推荐。

## 环境准备

1. 安装 Python 3.8+（推荐 3.10+）。
2. 安装依赖：

```bash
python -m venv .venv
source .venv/bin/activate  # Windows 使用 .venv\\Scripts\\activate
pip install -r requirements.txt
```

## 启动顺序与说明

1. 抓取与整理历史数据
   - 命令：
     ```bash
     python get_history.py
     ```
   - 产物：`data/dlt_lottery_data.csv`、`data/myData.csv`、`data/myDataWithTime.csv`
   - 说明：抓取地址的 `end` 已设置为较大值（99999），确保包含最新期号。

2. 可选：全量抓取并检查重复组合
   - 命令：
     ```bash
     python check_duplication.py
     ```
   - 产物：`data/all_history_data.csv`、`data/unique_check.csv`

3. 可选：生成前后区组合
   - 样本模式（推荐测试）：
     ```bash
     python generate_all_choice.py --mode sample
     ```
     输出：`data/all_choice_forward_sample.csv`、`data/all_choice_after_sample.csv`
   - 全量模式：
     ```bash
     python generate_all_choice.py --mode full
     ```
     输出：`all_choice_forward.csv`、`all_choice_after.csv`

4. 建模与输出结果（简化版）
   - 命令：
     ```bash
     python my_model.py
     ```
   - 产物：
     - `pre_result/lottery_predictions_final.csv`
     - `pre_result/lottery_predictions.txt`
     - `order/order.txt`

5. 生成推荐组合（基于统计）
   - 命令：
     ```bash
     python my_predict.py
     ```
   - 产物：`pre_result/today_recommendations.txt`

6. 基础验证与统计
   - 查看数据基本情况：
     ```bash
     python my_tets.py
     ```
   - 号码频次统计（近 50 期，可在脚本内调参）：
     ```bash
     python number_times.py
     ```

## 注意事项

- 抓取依赖官网页面更新，若短时未见最新期号，可能是官网延迟或网络限制，可稍后重试。
- 项目中的建模与推荐仅用于技术练习与数据分析，彩票具有强随机性，不构成任何投资建议。

## 常见问题

- 路径相关报错：脚本均使用相对路径，请在项目根目录下运行。
- 依赖安装失败：确保已激活虚拟环境并使用 `pip install -r requirements.txt`。
