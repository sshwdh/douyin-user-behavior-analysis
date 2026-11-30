"""提供结项阅读导航和实际结果文件的可追溯索引。"""

import hashlib

import pandas as pd
import streamlit as st

from douyin_analysis.dashboard_data import ROOT

REPOSITORY = "https://github.com/sshwdh/douyin-user-behavior-analysis/blob/main/"
SOURCES = {
    "全量事件与清洗口径": "reports/quality.json",
    "窗口与正负样本": "reports/features/sample_summary.csv",
    "24项基础及6项扩展特征": "reports/features/feature_catalog.csv",
    "LR10/24固定实验": "reports/experiments/lr_2026-11-17/metrics.json",
    "HGB31固定实验": "reports/experiments/tree_validation_2026-11-17/metrics.json",
    "HGB30项特征实验": "reports/experiments/temporal_features_2026-11-18/metrics.json",
    "LR类别权重对照": "reports/dashboard/research/metrics.csv",
    "类别权重实验协议": "reports/dashboard/research/protocol.json",
    "看板聚合版本": "reports/dashboard/aggregates/manifest.json",
    "补充评估协议": "reports/evaluation/2026-11-27/protocol.json",
    "补充评估文件指纹": "reports/evaluation/2026-11-27/manifest.json",
}


def source_index() -> pd.DataFrame:
    """读取当前发布文件，生成可核对内容版本的 SHA256 索引。

    Returns:
        每份来源的用途、仓库路径和文件指纹。
    """
    return pd.DataFrame(
        [
            {
                "内容": label,
                "来源": path,
                "SHA256": hashlib.sha256((ROOT / path).read_bytes()).hexdigest(),
            }
            for label, path in SOURCES.items()
        ]
    )


def show_sources() -> None:
    """展示已发布实验来源，提供不含样本明细的索引下载。"""
    with st.expander("结果追溯 · 数据窗口、模型版本与来源"):
        st.caption(
            "行为统计：2025/11/18—12/18；模型验证：历史11/25—12/02，"
            + "标签12/02—12/09，均左闭右开。24项为基础版本，30项为开发实验。"
        )
        for label, path in SOURCES.items():
            st.markdown(f"- [{label}]({REPOSITORY}{path})")
        st.download_button(
            "下载结果来源与文件指纹",
            source_index().to_csv(index=False).encode("utf-8-sig"),
            "evaluation_sources.csv",
            "text/csv",
        )
        st.caption(
            "链接指向当前主分支；下载索引保留内容指纹，历史版本可由 Git 提交记录追溯。"
        )


def show_delivery() -> None:
    """在首页提供精简结项摘要和面向带教的阅读顺序。"""
    with st.expander("结项导览 · 核心发现与交付入口", expanded=True):
        st.markdown(
            "**核心发现**：正常重复交互全部保留，共12,256,906条有效事件。"
            + "固定验证候选仅覆盖未来目标对的11.87%，候选范围是主要限制之一。\n\n"
            + "**方案亮点**：按时间构造窗口特征，比较类别权重和固定树模型，"
            + "结合等预算命中、误差分组和学习曲线解释结果。\n\n"
            + "**可复用方法**：口径确认 → 数据核验 → 时间窗口防泄漏 → "
            + "固定实验对照 → 误差诊断 → 带来源的看板交付。\n\n"
            + "**结论边界**：当前为离线研究，业务阈值未确认；验证集已多轮使用，"
            + "既有测试窗也有LR评价记录，最终方案仍需新的独立评价。"
        )
        st.markdown(
            f"[阅读项目总结简报]({REPOSITORY}output/pdf/"
            + "2026-11-27_项目总结简报_结项准备版.pdf) · "
            + f"[复现与交付说明]({REPOSITORY}README.md)"
        )
        st.caption(
            "建议顺序：本页行为与特征 → 左侧模型验证与误差 → 补充评估中的"
            + "评估概况与结论 → 报告下载。总结简报仍为结项准备版。"
        )
    st.caption(
        "云端休眠时点击 Yes, get this app back up! 并等待启动；无需登录。"
        + "表格可横向滚动并下载CSV，图表菜单可导出PNG。"
    )
