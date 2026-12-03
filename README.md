# 抖音商城用户行为数据分析

基于提供的历史行为样本，构建可复现的数据清洗、质量核查与探索分析流程。实习周期自 2026-11-06 开始；第一周提交日期为 2026-11-13。

[![quality](https://github.com/sshwdh/douyin-user-behavior-analysis/actions/workflows/quality.yml/badge.svg)](https://github.com/sshwdh/douyin-user-behavior-analysis/actions/workflows/quality.yml)

**[打开在线双看板](https://rundashboardpy-p5s7wh8jdprnz7a9bx6f4h.streamlit.app/)** · 无需登录，支持日期与行为筛选、模型对照和汇总下载。2026-11-24 已通过独立未登录浏览器验收，详见[部署验收记录](docs/17_在线部署与交付清单.md)。

## 2026-11-17 口径确认

带教通过用户确认采用 **用户＋商品＋行为＋自然小时** 分组。本批最大频次为 22，没有超过 100 次的组：**全部 12,256,906 条有效记录保留，不去重、不隔离**。此前跨商品暂行隔离的 1,316,083 条已恢复。详见[本次确认与核验记录](docs/daily/2026-11-17_清洗口径确认与全量重跑.md)。

行为码语义、时区、采样与采集完整性仍待确认；有记录覆盖全部 744 小时不等于证明完整采集。11/13 去重结果与 11/15 跨商品暂行结果仅供历史追溯，不作为当前分析依据。

## 第二周进展：窗口特征与 LR 对照

已在确认的全量保留数据上完成 **24 项窗口特征**、三个时间窗口样本、候选覆盖与防泄漏测试。详见[样本核验报告](docs/10_窗口特征与样本核验.md)及[特征字典](docs/03_特征字典.md)。测试窗口候选覆盖未来行为码 4 用户商品对的 16.39%，不能将后续候选内模型指标解释为全站推荐效果。

```bash
.venv/bin/python -m douyin_analysis.feature_audit --snapshot reports/audits/2026-11-17/data_snapshot.json
```

样本明细留本地；公开汇总及两张图见 `reports/features/`。已完成固定样本上的 LR 10/24 项特征对照，详见[实验报告与结果图](reports/lr_baseline_report.md)。24 项特征的测试 AP 仅略升，Recall 与 F1 下降，不能宣称明显改善；行为语义仍待确认。

## 第一周交付

- [第一周口径确认 PDF：含八张重跑结果图](output/pdf/2026-11-17_第一周项目汇报_口径确认版.pdf)
- [本次修订记录](docs/daily/2026-11-17_清洗口径确认与全量重跑.md)
- [数据处理与分析报告](reports/analysis_report.md)
- [文献调研笔记](docs/04_文献阅读起点.md)
- [清洗口径核查与确认事项](docs/07_第一阶段清洗口径确认单.md)

已完成：全量数据校验、保留重复交互与小时频次筛查、Parquet 导出、SQLite 结构化存储、八类探索图表、质量检查及三篇文献调研。

旧去重口径的逻辑回归指标已失效；[当前 LR 对照](reports/lr_baseline_report.md)已在全量保留版本上完成。已实现 24 项基础窗口特征；完整特征体系及深度模型未实现，双看板演示已完成；固定树模型验证对照已完成，按[项目计划](docs/01_项目执行计划.md)推进。

## 数据与指标边界

原始记录 12,256,906 条，按确认分组保留 12,256,906 条，隔离 0 条，涉及 10,000 名用户。数据范围为 2025-11-18 至 2025-12-18。详细字段与统计定义见[口径说明](docs/02_口径与技术说明.md)。

正常重复交互全部保留。频次阈值仅作筛查，不证明恶意行为；当前未触发超阈值处置。未来新数据若触发，整组隔离策略仍须单独确认。数据缺少订单号、金额与曝光字段，事件次数不能替代订单数、GMV 或曝光 CTR。

仓库为 Public，仅发布代码、说明和汇总结果。原始资料、用户明细、Parquet、数据库及环境文件不纳入 Git；复现需另行取得授权数据。

## 环境与复现

建议使用 Python 3.12。以下命令在仓库根目录运行；本地需放置原始文件 `../user_behavior.csv`，或修改 `--input` 指向实际位置。

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python -m pip install -e '.[dev,reports,dashboard]'
.venv/bin/python -m douyin_analysis.pipeline --input ../user_behavior.csv --threshold 100 --scope user_item_behavior_hour
.venv/bin/python scripts/analyze_hourly_frequency.py
.venv/bin/python -m douyin_analysis.sqlite_store
.venv/bin/python -m douyin_analysis.plots
.venv/bin/python -m douyin_analysis.reporting
.venv/bin/python -m douyin_analysis.data_audit --input ../user_behavior.csv --date 2026-11-17 --scope-confirmed
```

`requirements-lock.txt` 记录首批结果生成环境；`pyproject.toml` 声明直接依赖。清洗命令会重建指定项目目录中的工作表和派生文件，SQLite 命令会重建本地分析数据库。原始 CSV 只读。

先生成窗口特征，再运行固定窗口 LR 对照与报告（以下命令会写入实验目录，正式存档请保留，建议在独立副本中复现）：

```bash
.venv/bin/python -m douyin_analysis.feature_audit --snapshot reports/audits/2026-11-17/data_snapshot.json
.venv/bin/python -m douyin_analysis.lr_experiment
.venv/bin/python -m douyin_analysis.experiment_report
```

该基线采用七日历史与七日标签窗，验证集选阈值后固定在测试集评估。运行结果及候选覆盖限制见基线报告；并非线上验证结果。

## 质量验证

```bash
.venv/bin/python scripts/run_checks.py
.venv/bin/python scripts/validate_outputs.py
```

第一条执行 Black、isort、flake8、mypy、pylint、自定义规范检查和 pytest；第二条需要已有 Parquet、SQLite 与原始画像汇总，执行跨格式一致性核验。结果分别保存在 `reports/quality_checks.txt` 和 `reports/output_validation.json`。CI 状态见页首徽章。

口径确认 PDF 可用 `.venv/bin/python scripts/build_weekly_pdf.py` 重建。该脚本是固定修订日期的首周报告排版入口，不用于自动生成后续周报；分析报告生成器不会覆盖已发布周报。

## 目录

| 路径 | 内容 |
|---|---|
| `src/douyin_analysis/` | 清洗、数据库、绘图、分析报告与基线模块 |
| `tests/` | 核心规则单元测试与流程集成测试 |
| `scripts/` | 质量检查、产物校验与首周 PDF 生成 |
| `sql/` | 参数化查询示例与分析 SQL |
| `docs/` | 项目计划、指标口径、特征字典、调研及周报 |
| `reports/` | 汇总结果、图表、指标与检查记录 |
| `output/pdf/` | 正式提交的 PDF |

## 开发约定

遵循项目提供的 Python 编码规范：4 空格、88 字符行宽、双引号、绝对导入、Google docstring、公共接口类型注解、参数化 SQL 和核心逻辑测试。详细核对见[规范审查记录](docs/08_编码规范审查记录.md)。

从 `dev` 创建 `feature/*` 或 `chore/*` 分支，提交遵循 Conventional Commits。合入前执行质量检查及代码审查；带教业务评审状态独立记录，不以自动检查代替。

### 树模型准备与候选诊断（2026-11-17）

已完成两组树模型配置及合成测试，并在训练、验证窗口分析候选覆盖。该准备阶段发现简单热门扩展增益有限；真实树模型已在下节完成，扩展候选模型未运行。详见 [准备与覆盖报告](docs/11_树模型准备与候选覆盖.md)。

### 固定树模型验证对照（2026-11-17）

两组树已在现有候选上完成真实训练和验证集对照，按预定 AP 规则选出 hgb_31。验证 AP 提高，但召回率下降；本轮未访问测试样本。详见 [结果、图表与限制](docs/12_固定树模型验证集对照.md)。

### 验证集误报漏报诊断（2026-11-17）

固定 HGB-31 模型和阈值，完成八类历史特征分组核验；未重训或使用测试集。详见 [误报漏报分析与改进方向](docs/13_验证集误报漏报分析.md)。

### LR 与树模型重点分组对照（2026-11-18）

完成固定阈值、等预测预算、目标分数和命中交集分析。树模型总体等预算命中更高，但较早交互目标的召回仍弱于 LR。详见 [对照结果与改进判断](docs/14_LR与树模型重点分组对照.md)。

### 六项历史特征对照（2026-11-18）

固定模型参数完成 24→30 项特征对照。总体 AP 上升，但较早且低频、单次交互目标未改善，保留原基线。详见 [完整实验结果与限制](docs/15_六项历史特征小规模对照.md)。

### 第二周提交材料（2026-11-20）

[第二周项目周报 PDF（19 页、11 张图）](output/pdf/2026-11-20_第二周项目汇报.pdf)：汇总 11/14 至 11/20 阶段工作，包含清洗口径修正、验证实验、局限、待确认问题与下周计划。分析结果截至 11/18，11/20 整理提交。

## 第三周提前启动：Streamlit 双看板

2026-11-23 已升级至第五版：专题标签页、统一视觉层级、回访队列热力图、类目结构散点、真实 PR/ROC、阈值敏感性、混淆矩阵、覆盖分解及 LR 类别权重对照。详见[新增研究结果](docs/18_类别权重对照与回访分析.md)与[实际浏览器截图](reports/dashboard/screenshots/2026-11-23/)。2026-11-24 已完成云端部署及未登录访问验收。

- [特征汇总 Excel（实现核对版）](outputs/2026-11-22/特征拆分整理_实现核对版.xlsx)
- [特征汇总 CSV（GitHub 可直接预览）](reports/features/feature_catalog.csv)
- [看板指标口径与使用说明](docs/16_Streamlit双看板说明.md)
- [11/23 模型看板交互与验证记录](docs/daily/2026-11-23_模型看板分组交互.md)
- [11/22 实际工作记录](docs/daily/2026-11-22_Streamlit双看板启动.md)

在仓库根目录、已激活的 Python 3.12 环境中运行：

```bash
python -m pip install -e '.[dashboard]'
python -m streamlit run scripts/run_dashboard.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

中文路径若遇到安装编码错误，使用 `LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8` 运行安装和启动命令。上述命令启动的服务仅供本机查看；GitHub 链接是代码和产物入口，不是在线托管看板。

在线交付采用 Streamlit Community Cloud，配置见[部署与交付清单](docs/17_在线部署与交付清单.md)。根目录 requirements.txt 已完成云端安装；[在线双看板](https://rundashboardpy-p5s7wh8jdprnz7a9bx6f4h.streamlit.app/)已通过未登录访问、筛选、曲线及下载核验。

## 第三周交付材料（成果截至 2026-11-26）

- [双看板使用与演示说明](docs/19_双看板使用与演示说明.md)
- [第三周正式 PDF 周报](output/pdf/2026-11-27_第三周项目汇报.pdf)：20 页，八张看板截图、七张关键结果图及 11/26 线上验收；供 11/27 提交，成果统计截至 11/26。
- [第三周阶段初稿（历史版本）](output/pdf/2026-11-25_第三周项目汇报_阶段初稿.pdf)：保留用于版本追溯，以正式周报为准。

- [项目要求与成果对照](docs/20_项目要求与成果对照.md)：逐项列明完成、部分实现与待确认范围。

- [特征关联与用户／商品分层](docs/21_特征关联与用户商品分层.md)：训练集固定边界、六项特征正例率、三模型分层表现及下载。

## 模型评估补充与结项准备（2026-11-27）

- [模型评估补充报告 PDF](output/pdf/2026-11-27_模型评估补充报告.pdf)：复用 ROC／PR 与存档对照；补充训练规模学习曲线、匿名错误案例和本机推理成本。
- [项目总结简报 PDF](output/pdf/2026-11-27_项目总结简报_结项准备版.pdf)：核心结论、方案亮点、可复用方法、局限及下周结项安排。
- [评估方法与结果](docs/22_模型评估补充报告.md)、[总结简报文字版](docs/23_项目总结简报.md)、[原始汇总与基准记录](reports/evaluation/2026-11-27/)。

本轮不调整存档模型、阈值或候选范围，不新增测试集评价；正式结项仍需按带教确认的范围完成核对。第三周已发布周报保留原版，本次材料作为新增补充。

11/28 看板新增“补充评估”专题，提供学习曲线、匿名错误案例、推理资源及两份 PDF 下载；入口位于“模型验证与误差”页面，详见[演示说明](docs/19_双看板使用与演示说明.md)。

## 结项阅读与复现导航（2026-11-30）

优先阅读总结简报，再查看看板的“评估概况与结论”和“结果追溯”。
本轮仅完善交付，不生成新的模型结果，不代表最终业务验收。

### 仅运行公开看板（不需要原始 CSV）

在全新仓库副本根目录执行：

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dashboard-lock.txt
.venv/bin/python -m pip install -e '.[dashboard]'
.venv/bin/python -m streamlit run scripts/run_dashboard.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

看板读取仓库的 reports、outputs 和 output/pdf，不需要训练模型或原始用户记录。
不能只复制入口脚本；缺少汇总或文件校验失败时应恢复对应版本，不能填充模拟结果。

### 从原始数据重新分析

需另行取得授权 CSV，按上文“环境与复现”先清洗、生成数据库与图表、完成数据审计，
再运行 feature_audit 生成窗口特征，最后进行模型实验。仅安装看板依赖不足以运行完整流程。
原始CSV只读；派生数据、模型和用户商品样本保留本地。为避免覆盖已发布实验，
在独立仓库副本中重跑，并记录输入指纹、环境、参数和运行日期。
树模型及扩展实验的入口与参数分别见 docs/12、docs/15；补充评估见 docs/22。

阅读现有结果不等于重跑；现有实验亦不等于新的独立留出评价。
云端应用休眠时点击唤醒按钮，等待启动后使用；无须登录。

## 12/04 拟提交材料（成果截至 12/01）

- [第四周周报 PDF：截至12/01编制版](output/pdf/2026-12-04_第四周项目汇报_截至12-01编制版.pdf)
- [项目结项简报 PDF：截至12/01送审稿](output/pdf/2026-12-04_项目结项简报_截至12-01送审稿.pdf)

12/02至12/04仅列计划，未预记完成；正式提交前按实际新增证据另存版本。
结项送审不代表带教验收通过；未确认口径、未实现原大纲范围及独立评价限制均保留。

## 明日提交版本（12/03交付复核，拟12/04提交）

请使用以下新版附件，12/01编制版本保留为历史记录：

- [第四周周报：截至12/03提交版](output/pdf/2026-12-04_第四周项目汇报_截至12-03提交版.pdf)
- [结项简报：截至12/03送审稿](output/pdf/2026-12-04_项目结项简报_截至12-03送审稿.pdf)

12/03已复核公开双看板可访问。分析指标沿用已存档实验，12/04提交是计划，带教最终验收尚未完成。
