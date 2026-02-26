# 体彩大乐透数据分析与预测项目

本项目聚焦“中国体彩·大乐透”的历史数据抓取、整理、统计分析与建模实验，提供从数据获取到结果输出的完整流程。项目以 Python 数据科学生态为核心，支持脚本化运行。

## 目录结构

- `data/`：数据输入输出目录
  - `dlt_lottery_data.csv`：抓取的原始历史数据（含销售额、奖池等）
  - `draws_compact.csv`：仅包含期号与开奖号码（时间正序）
  - `draws_with_date.csv`：包含期号、开奖号码与开奖日期（时间正序）
  - `all_history_data.csv`：全量抓取（用于去重/核查）
  - `combinations_front_sample.csv` / `combinations_back_sample.csv`：组合样本
  - `combinations_front_all.csv` / `combinations_back_all.csv`：全量组合（按需生成）
- `pre_result/`：模型或推荐输出
  - `predictions.csv` / `predictions.txt`：预测结果
  - `recommendations.txt`：推荐组合
- `order/`：投注组合输出
  - `order.txt`
- `src/lottery/`：核心业务代码
  - `paths.py`：统一路径与文件命名
  - `fetch.py`：抓取历史数据
  - `preprocess.py`：生成 `draws_compact.csv` 与 `draws_with_date.csv`
  - `combos.py`：前后区组合生成与保存
  - `modeling.py`：建模与预测输出
  - `recommend.py`：基于统计的推荐输出
- 运行依赖：
  - `requirements.txt`

## 主要目标

1. 抓取官网公开历史数据，落地到标准化 CSV。
2. 对历史开奖号码进行统计分析（冷热、频次）。
3. 按需生成候选组合（样本或全量）。
4. 基于历史数据进行简化建模并输出预测与推荐。

## 环境准备

1. 安装 Python 3.8+（推荐 3.10+）。
2. 安装依赖：

```bash
python -m venv .venv
source .venv/bin/activate  # Windows 使用 .venv\\Scripts\\activate
pip install -r requirements.txt
```

## 启动与参数

通过根目录脚本启动：

```bash
python start.py --help
```

常用示例：

- 常规流程（抓取→预处理→建模→推荐）：
  ```bash
  python start.py
  ```
- 仅基于现有数据运行（跳过抓取）：
  ```bash
  python start.py --skip-fetch
  ```
- 跳过去重核查抓取：
  ```bash
  python start.py --skip-dup
  ```
- 生成组合（可选：sample / full）：
  ```bash
  python start.py --combos sample
  python start.py --combos full
  ```

参数说明：
- `--combos`: 组合生成策略，`none`(默认) / `sample` / `full`
- `--skip-dup`: 跳过全量抓取（用于去重/核查）
- `--skip-fetch`: 跳过历史抓取（仅基于现有数据运行）

## 注意事项

- 抓取依赖官网页面更新，若短时未见最新期号，可能是官网延迟或网络限制，可稍后重试。
- 项目中的建模与推荐仅用于技术练习与数据分析，彩票具有强随机性，不构成任何投资建议。

## 常见问题

- 路径相关报错：脚本均使用相对路径，请在项目根目录下运行。
- 依赖安装失败：确保已激活虚拟环境并使用 `pip install -r requirements.txt`。
