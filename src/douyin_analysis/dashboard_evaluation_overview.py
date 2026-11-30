"""汇总评估任务、样本分布、配置与结论，复用已发布的离线证据。"""

import pandas as pd
import streamlit as st

from douyin_analysis.dashboard_data import read_report


def sample_overview() -> pd.DataFrame:
    """读取三个时间窗口的实际数量，计算行数占比并核验标签分布。"""
    table = read_report("features/sample_summary.csv").copy()
    if set(table.split) != {"train", "validation", "test"} or len(table) != 3:
        raise ValueError("样本窗口不完整")
    if ((table.positives <= 0) | (table.positives >= table.candidates)).any():
        raise ValueError("标签计数无效")
    table["negative"] = table.candidates - table.positives
    table["share"] = table.candidates / table.candidates.sum()
    table["rate"] = table.positives / table.candidates
    return table


def show_overview() -> None:
    """以可直接评审的顺序展示模板概况及结论适用边界。"""
    st.subheader("评估概况与结论")
    st.write(
        "**项目：抖音商城用户行为分析。任务：未来七日目标行为二分类。** "
        + "候选为历史七日有交互的用户商品对，每对一行；"
        + "标签 1 表示未来七日观测到行为码 4，标签 0 表示未观测到，"
        + "不等于已确认没有购买。行为释义、时区及采样完整性仍待确认。"
    )
    st.caption(
        "数据日期为 2025 年原始时间；评估汇总截至 2026-11-27。"
        + "同一用户或商品可跨窗口重复；正常重复事件保留，不直接去重。"
    )
    st.markdown("#### 样本划分与标签分布")
    source = sample_overview()
    display = pd.DataFrame(
        {
            "数据集": source.split.map(
                {"train": "训练", "validation": "验证", "test": "既有测试"}
            ),
            "历史窗开始": source.history_start.str[:10],
            "截点（标签窗开始）": source.cutoff,
            "标签窗结束": source.label_end_exclusive.str[:10],
            "候选对": source.candidates,
            "负例对": source.negative,
            "正例对": source.positives,
            "样本占比": source.share,
            "正例率": source.rate,
        }
    )
    st.dataframe(
        display.style.format({"样本占比": "{:.2%}", "正例率": "{:.4%}"}),
        hide_index=True,
    )
    st.caption(
        "历史窗与标签窗均左闭右开、各七日；样本占比按三个窗口候选行数计算，"
        + "不是随机分层切分，也不是去重用户比例。测试窗口仅复用已有统计，"
        + "不表示本次重新运行测试评价。"
    )
    st.markdown("#### 输入特征与固定模型配置")
    st.write(
        "24 项基础数值特征（含二元标记）：用户商品对交互次数与时间间隔、"
        + "用户活跃度与历史目标、商品热度与目标比例；用户和商品 ID 不入模。"
        + "扩展实验增加近期交互、行为类型、跨度及占比等 6 项，共 30 项。"
    )
    st.table(
        pd.DataFrame(
            [
                {
                    "方案": "LR24 加权 / 未加权",
                    "特征数": 24,
                    "配置": "log1p（比例、二元标记除外）+ 训练集 StandardScaler；"
                    + "LR C=1、max_iter=500、种子42；class_weight 为 balanced / None。",
                },
                {
                    "方案": "HGB31 基线",
                    "特征数": 24,
                    "配置": "HistGradientBoosting；150次迭代、学习率0.05、最大31叶节点、"
                    + "叶最少50样本、L2=1、balanced、种子42、关闭内部早停。",
                },
                {
                    "方案": "HGB31 六特征扩展（开发实验）",
                    "特征数": 30,
                    "配置": "沿用 HGB31 固定配置，仅增加六项历史特征；未替换基线。",
                },
            ]
        )
    )
    st.caption(
        "HGB31 的 31 指最大叶节点数，不是特征数。保留自然类别比例；"
        + "已比较类别权重，未运行 SMOTE 或欠采样。"
    )
    st.markdown("#### 指标选择与核心结论")
    st.write(
        "主看 AP，辅看 ROC AUC、等预算命中、Precision / Recall / F1 与混淆计数。"
        + "全部预测为负也能得到约 99.7621% 验证准确率，但正例召回为零，"
        + "因此不以 Accuracy 单独判断模型好坏。已有 ROC / PR 与混淆矩阵见上方专题。"
    )
    st.success(
        "固定验证窗口：Top-5,060 下，LR24 加权、未加权、HGB31 分别命中 "
        + "241、312、367 对。HGB 24→30 特征的 AP 从 0.039328 升至 0.043185，"
        + "但较早且低频目标仍为 0/896，未据此替换基线。"
    )
    st.warning(
        "验证候选只覆盖未来目标对的 11.87%；候选外 18,743 对无法靠当前分类阈值找回。"
        + "各模型沿用各自验证 F1 阈值，预测量不同；分数未经校准，阈值尚非业务决策阈值。"
    )
    st.markdown("#### 高偏差、高方差与拟合风险")
    st.write(
        "HGB31 在 10% 训练规模下训练 / 验证 AP 为 0.4917 / 0.0260，"
        + "全量为 0.0776 / 0.0393。随样本增加，差距收窄，提示小样本过拟合风险。"
        + "两种 LR 的验证曲线相对平稳，但不能据此确认高偏差或已充分拟合。"
        + "曲线采用单种子、单时间窗口，没有误差带；时间与正例率差异也影响训练验证差距。"
    )
    st.markdown("#### 当前能支持什么结论")
    st.info(
        "支持固定窗口的离线对照、错误诊断与本机推理成本初测；"
        + "不支持最终线上收益、稳定服务 SLA 或已验证的业务阈值。"
        + "验证集已用于多轮探索，11/17 已有 LR 测试评价；"
        + "不能把既有测试窗口当作从未查看的新留出集。最终方案需冻结后另做独立评价。"
    )
    st.caption(
        "来源：窗口样本汇总、11/17 LR 实验、11/18 六特征对照及 11/27 评估报告。"
        + "后续顺序：确认业务边界与预算 → 冻结方案 → 独立验证 → 目标环境压测。"
        + "学习曲线、匿名案例、资源数据和完整 PDF 可在相邻专题查看。"
    )
