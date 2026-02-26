# 体彩大乐透数据分析与预测项目

本项目聚焦“中国体彩·大乐透”的历史数据抓取、整理、统计分析与建模实验，提供从数据获取到结果输出的完整流程。项目以 Python 数据科学生态为核心，支持脚本化运行。

## 目录结构

- `data/`：数据输入输出目录
  - `dlt_lottery_data.csv`：抓取的原始历史数据（含销售额、奖池等）
  - `draws_compact.csv`：仅包含期号与开奖号码（时间正序）
  - `draws_with_date.csv`：包含期号、开奖号码与开奖日期（时间正序）
  - `all_history_data.csv`：全量抓取（用于去重/核查）
- `pre_result/`：模型或推荐输出
  - `predictions.txt`：模型预测结果（单组，前区5+后区2）
  - `recommendations.txt`：推荐组合（多组，默认3组）
- `order/`：投注组合输出
  - `order.txt`：投注格式输出（单行）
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

## 产出文件说明

以下文件为运行后的核心产物，分别用于不同的使用场景：

- predictions.txt（模型预测）
  - 生成来源：建模流程 [modeling.py](file:///Users/alsc/Desktop/code/TiyuCaipiao/src/lottery/modeling.py) 中的 save_outputs。
  - 内容格式：两行文本（表头+数据）；数据行示例“10 12 16 19 30     04 11”（前区5个、后区2个）。
  - 用途：由随机森林模型基于历史滞后特征预测的“下一期”建议号码。
  - 更新时机：每次执行建模阶段都会覆盖生成。
  - 结构化副本：同时生成 `pre_result/predictions.csv` 便于表格查看或后续自动处理。

- recommendations.txt（统计推荐）
  - 生成来源：统计流程 [recommend.py](file:///Users/alsc/Desktop/code/TiyuCaipiao/src/lottery/recommend.py) 中的 run。
  - 内容格式：多行文本，每行一组“前区5个 + 后区2个”，默认生成3组。
  - 用途：基于历史出现频次的轮转式推荐，偏稳定的统计参考。
  - 更新时机：每次执行推荐阶段都会覆盖生成。

- order/order.txt（投注格式）
  - 生成来源：建模流程 [modeling.py](file:///Users/alsc/Desktop/code/TiyuCaipiao/src/lottery/modeling.py) 中的 save_outputs。
  - 内容格式：单行“10 12 16 19 30 + 04 11”，适合直接用于线下投注参考。
  - 用途：对 predictions.txt 的简化与规范化格式，强调直观可抄写。
  - 更新时机：与 predictions.txt 同步。

区别总结：
- predictions.txt：模型输出，单组。
- recommendations.txt：统计输出，多组。
- order.txt：模型输出的投注格式版本，单行。

## data 下 CSV 说明

数据目录包含四个核心 CSV 文件，来源、生成链路与用途如下：

- dlt_lottery_data.csv（常规历史）
  - 生成来源：抓取流程 [fetch_history](file:///Users/alsc/Desktop/code/TiyuCaipiao/src/lottery/fetch.py#L36-L43)，区间 07003–99999。
  - 字段：期号、号码1–号码7、奖池奖金、一等奖/二等奖信息、销售额、开奖日期。
  - 主要用途：预处理的输入数据源，后续生成紧凑数据与带日期数据。

- all_history_data.csv（全量历史，用于核查）
  - 生成来源：抓取流程 [fetch_full_history](file:///Users/alsc/Desktop/code/TiyuCaipiao/src/lottery/fetch.py#L46-L53)，区间 07001–99999。
  - 主要用途：用于历史核查/去重对比；不直接参与建模或推荐。
  - 说明：在部分时段两个区间可能返回相同有效数据，因此看起来会与 dlt_lottery_data.csv 一致。

- draws_compact.csv（紧凑数据）
  - 生成来源：预处理流程 [build_compact_files](file:///Users/alsc/Desktop/code/TiyuCaipiao/src/lottery/preprocess.py#L5)。
  - 生成方式：从 dlt_lottery_data.csv 取前8列（期号+开奖号码），按时间升序输出。
  - 主要用途：建模阶段的直接输入（结构更简洁、便于特征构建）。

- draws_with_date.csv（带日期数据）
  - 生成来源：预处理流程 [build_compact_files](file:///Users/alsc/Desktop/code/TiyuCaipiao/src/lottery/preprocess.py#L5)。
  - 生成方式：从 dlt_lottery_data.csv 保留期号、开奖号码与开奖日期，按时间升序输出。
  - 主要用途：推荐阶段的统计分析与展示（依赖日期信息）。

提示：组合相关 CSV（如 `combinations_front_sample.csv` 等）为“按需生成”的文件，只有在执行 `python start.py --combos sample|full` 时才会在 data/ 出现，因此默认看不到以避免混淆。
