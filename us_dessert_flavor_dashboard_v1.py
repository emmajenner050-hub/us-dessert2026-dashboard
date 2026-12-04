"""
美国热销甜品 & 电子烟口味数据看板
适用于研发口味推荐决策
数据来源：美国热销甜品_清理后数据看板_v2.xlsx
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ==================== 页面配置 ====================
st.set_page_config(
    page_title="美国热销甜品口味数据看板",
    page_icon="🧁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== 自定义样式 ====================
st.markdown("""
<style>
    .main-header {
        font-size: 2.6rem;
        font-weight: 800;
        color: #1F4E79;
        margin-bottom: 0.35rem;
        letter-spacing: -0.5px;
        line-height: 1.2;
    }
    .sub-header {
        font-size: 1.15rem;
        color: #555;
        margin-bottom: 1.8rem;
        line-height: 1.5;
    }
    .metric-card {
        background: #f8f9fa;
        border-radius: 8px;
        padding: 1rem;
        border-left: 4px solid #2F5496;
    }
    .tier1 { color: #c0392b; font-weight: 700; }
    .tier2 { color: #e67e22; font-weight: 600; }
    .tier3 { color: #7f8c8d; }
    div[data-testid="stMetricValue"] {
        font-size: 1.8rem;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.95rem;
    }
</style>
""", unsafe_allow_html=True)

# ==================== 数据加载 ====================
@st.cache_data
def load_data(file_path: str):
    xls = pd.ExcelFile(file_path)
    df_source = pd.read_excel(xls, sheet_name="来源收集表_清理后")
    df_food = pd.read_excel(xls, sheet_name="频率汇总_食品")
    df_vape = pd.read_excel(xls, sheet_name="频率汇总_电子烟")
    df_rec = pd.read_excel(xls, sheet_name="最终推荐汇总")
    return df_source, df_food, df_vape, df_rec

# 固定数据文件路径
DEFAULT_FILE = Path(__file__).parent / "美国热销甜品_清理后数据看板_v2.xlsx"
data_file = str(DEFAULT_FILE)

try:
    df_source, df_food, df_vape, df_rec = load_data(data_file)
except Exception as e:
    st.error(f"数据加载失败：{e}")
    st.stop()

# ==================== 侧边栏筛选 ====================
st.sidebar.title("🔍 筛选条件")

# 类别筛选
categories = ["全部"] + sorted(df_source["类别"].dropna().unique().tolist())
sel_category = st.sidebar.selectbox("类别", categories)

# Tier 筛选（推荐表）
tiers = ["全部"] + sorted(df_rec["Tier"].dropna().unique().tolist())
sel_tier = st.sidebar.selectbox("推荐 Tier", tiers)

# 最低出现次数
min_count = st.sidebar.slider("最低出现次数（频率表）", 1, 10, 2)

# 来源筛选
all_sources = sorted(df_source["来源名称"].dropna().unique().tolist())
sel_sources = st.sidebar.multiselect("来源（可多选）", all_sources, default=[])

st.sidebar.markdown("---")
st.sidebar.caption("数据说明见 Excel「标准化说明」Sheet")

# ==================== 数据过滤 ====================
def filter_source(df):
    d = df.copy()
    if sel_category != "全部":
        d = d[d["类别"] == sel_category]
    if sel_sources:
        d = d[d["来源名称"].isin(sel_sources)]
    return d

df_source_f = filter_source(df_source)

df_food_f = df_food[df_food["出现次数"] >= min_count].copy()
df_vape_f = df_vape[df_vape["出现次数"] >= min_count].copy()

df_rec_f = df_rec.copy()
if sel_tier != "全部":
    df_rec_f = df_rec_f[df_rec_f["Tier"] == sel_tier]

# ==================== 标题区 ====================
st.markdown('<p class="main-header">🧁 美国热销甜品 & 电子烟口味数据看板</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="sub-header">基于 2026 年美国零售烘焙榜单 + 电子烟甜点口味数据 · 频率统计 · Tier 分级推荐</p>',
    unsafe_allow_html=True
)

# ==================== 顶部指标 ====================
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("总记录数", len(df_source))
with col2:
    st.metric("食品记录", len(df_source[df_source["类别"] == "食品 (Food)"]))
with col3:
    st.metric("电子烟记录", len(df_source[df_source["类别"] == "电子烟 (Vape)"]))
with col4:
    st.metric("食品独立口味", len(df_food))
with col5:
    st.metric("电子烟独立口味", len(df_vape))

st.markdown("---")

# ==================== 主内容 Tabs ====================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 最终推荐",
    "🍞 食品频率",
    "💨 电子烟频率",
    "📋 来源明细",
    "ℹ️ 说明"
])

# ---------- Tab 1: 最终推荐 ----------
with tab1:
    st.subheader("最终口味推荐（食品 + 电子烟交叉）")
    st.caption("按总出现次数排序 · Tier 1 优先开发 · 双端出现更具参考价值")

    # Tier 分布
    c1, c2 = st.columns([1, 2])
    with c1:
        tier_counts = df_rec["Tier"].value_counts().reindex(["Tier 1", "Tier 2", "Tier 3"]).fillna(0)
        fig_tier = px.pie(
            names=tier_counts.index,
            values=tier_counts.values,
            color=tier_counts.index,
            color_discrete_map={"Tier 1": "#c0392b", "Tier 2": "#e67e22", "Tier 3": "#95a5a6"},
            hole=0.45
        )
        fig_tier.update_layout(margin=dict(t=20, b=20, l=20, r=20), height=260, showlegend=True)
        st.plotly_chart(fig_tier, use_container_width=True)

    with c2:
        # 推荐表高亮
        def highlight_tier(row):
            if row["Tier"] == "Tier 1":
                return ["background-color: #fadbd8"] * len(row)
            if row["Tier"] == "Tier 2":
                return ["background-color: #fdebd0"] * len(row)
            return [""] * len(row)

        display_rec = df_rec_f.copy()
        st.dataframe(
            display_rec.style.apply(highlight_tier, axis=1),
            use_container_width=True,
            height=320,
            hide_index=True
        )

    # 横向对比图
    st.markdown("#### 食品端 vs 电子烟端出现次数对比（Top 推荐）")
    top_n = st.slider("显示 Top N", 5, 30, 15, key="rec_topn")
    plot_df = df_rec_f.head(top_n).melt(
        id_vars=["推荐口味", "Tier"],
        value_vars=["食品端出现次数", "电子烟端出现次数"],
        var_name="端",
        value_name="出现次数"
    )
    fig_bar = px.bar(
        plot_df,
        x="推荐口味",
        y="出现次数",
        color="端",
        barmode="group",
        color_discrete_map={"食品端出现次数": "#2F5496", "电子烟端出现次数": "#e67e22"},
        hover_data=["Tier"]
    )
    fig_bar.update_layout(
        xaxis_tickangle=-40,
        margin=dict(t=30, b=120),
        height=420,
        legend_title_text=""
    )
    st.plotly_chart(fig_bar, use_container_width=True)

    # 快速结论
    with st.expander("📌 研发快速结论", expanded=True):
        tier1_list = df_rec[df_rec["Tier"] == "Tier 1"]["推荐口味"].tolist()
        dual = df_rec[(df_rec["食品端出现次数"] > 0) & (df_rec["电子烟端出现次数"] > 0)]["推荐口味"].tolist()
        st.markdown(f"""
**Tier 1 核心推荐（优先开发）：**  
{' · '.join(tier1_list) if tier1_list else '暂无'}

**食品 + 电子烟双端出现（交叉验证更强）：**  
{' · '.join(dual[:12]) if dual else '暂无'}
        """)

# ---------- Tab 2: 食品频率 ----------
with tab2:
    st.subheader("食品端 · 标准化口味出现频率")
    st.caption(f"当前筛选：出现次数 ≥ {min_count}")

    c1, c2 = st.columns([2, 1])
    with c1:
        top_food = df_food_f.head(20)
        fig_f = px.bar(
            top_food,
            x="出现次数",
            y="标准化口味名称",
            orientation="h",
            color="出现次数",
            color_continuous_scale="Blues",
            text="出现次数"
        )
        fig_f.update_layout(
            yaxis={"categoryorder": "total ascending"},
            height=520,
            margin=dict(l=20, r=20, t=30, b=20),
            coloraxis_showscale=False
        )
        fig_f.update_traces(textposition="outside")
        st.plotly_chart(fig_f, use_container_width=True)

    with c2:
        st.markdown("#### 频率明细")
        st.dataframe(
            df_food_f[["标准化口味名称", "出现次数", "优先级建议"]],
            use_container_width=True,
            height=500,
            hide_index=True
        )

# ---------- Tab 3: 电子烟频率 ----------
with tab3:
    st.subheader("电子烟端 · 甜点口味出现频率")
    st.caption(f"当前筛选：出现次数 ≥ {min_count}")

    c1, c2 = st.columns([2, 1])
    with c1:
        top_vape = df_vape_f.head(20)
        fig_v = px.bar(
            top_vape,
            x="出现次数",
            y="标准化口味名称",
            orientation="h",
            color="出现次数",
            color_continuous_scale="Oranges",
            text="出现次数"
        )
        fig_v.update_layout(
            yaxis={"categoryorder": "total ascending"},
            height=520,
            margin=dict(l=20, r=20, t=30, b=20),
            coloraxis_showscale=False
        )
        fig_v.update_traces(textposition="outside")
        st.plotly_chart(fig_v, use_container_width=True)

    with c2:
        st.markdown("#### 频率明细")
        st.dataframe(
            df_vape_f[["标准化口味名称", "出现次数", "优先级建议"]],
            use_container_width=True,
            height=500,
            hide_index=True
        )

# ---------- Tab 4: 来源明细 ----------
with tab4:
    st.subheader("来源收集表明细")
    st.caption("保留原始产品名与链接，可回溯每一条数据")

    # 搜索
    search = st.text_input("搜索口味 / 产品名 / 来源", "")
    df_show = df_source_f.copy()
    if search:
        mask = (
            df_show["标准化口味名称"].astype(str).str.contains(search, case=False, na=False) |
            df_show["原始产品名（来源原文）"].astype(str).str.contains(search, case=False, na=False) |
            df_show["来源名称"].astype(str).str.contains(search, case=False, na=False)
        )
        df_show = df_show[mask]

    st.dataframe(
        df_show[[
            "序号", "标准化口味名称", "原始产品名（来源原文）",
            "来源名称", "榜单日期/发布时间", "排名位置", "备注（季节/类型）", "类别"
        ]],
        use_container_width=True,
        height=480,
        hide_index=True
    )
    st.caption(f"当前显示 {len(df_show)} / {len(df_source)} 条")

    # 来源分布
    st.markdown("#### 来源分布")
    source_counts = df_source_f["来源名称"].value_counts().reset_index()
    source_counts.columns = ["来源名称", "记录数"]
    fig_src = px.bar(
        source_counts.head(15),
        x="记录数",
        y="来源名称",
        orientation="h",
        color="记录数",
        color_continuous_scale="Purples"
    )
    fig_src.update_layout(
        yaxis={"categoryorder": "total ascending"},
        height=400,
        coloraxis_showscale=False,
        margin=dict(l=10, r=10, t=20, b=20)
    )
    st.plotly_chart(fig_src, use_container_width=True)

# ---------- Tab 5: 说明 ----------
with tab5:
    st.subheader("看板使用说明 & 标准化规则摘要")

    st.markdown("""
### Tier 分级含义
| Tier | 含义 | 划分标准 | 建议动作 |
|------|------|----------|----------|
| **Tier 1** | 高优先级 / 核心推荐 | 总出现次数 ≥ 5，或食品端 ≥ 4，或电子烟端 ≥ 3 | 优先开发、重点验证 |
| **Tier 2** | 中优先级 / 强烈建议 | 总出现次数 ≥ 3，或单端达到 2 次以上 | 第二批跟进，可作为补充或季节款 |
| **Tier 3** | 低优先级 / 观察 | 有一定出现但仍较少 | 先观察，有余力再考虑 |

### 标准化原则（摘要）
1. **只合并**核心风味高度一致、仅形态/尺寸/品牌写法不同的条目  
2. **保留**所有独特风味元素（Cherry、Almond、Poppy Seed、Maple 等）  
3. 电子烟与食品采用相同逻辑，同时尊重行业约定俗成的等价关系（如 Killer Kustard ≈ Vanilla Custard）  
4. 所有合并可追溯至原始产品名与来源链接，**未编造数据**

### 主要合并示例
- **Lemon Sheet / Bundt Cake**：Iced Lemon Cake、Lemon Mini Sheet Cake、Lemon Mini Bundt Cake 等（纯柠檬蛋糕形态差异）
- **Cookie Butter / Biscoff**：风味本质相同（焦糖香料饼干/酱），行业内高度等价
- **Chocolate Chip Cookie**：标准巧克力豆曲奇的多种写法与形态
- **Cinnamon Roll**：纯肉桂卷（Gooey / Baked / Buns），与 Twice Baked Cinnamon Croissant 分开
- **Vanilla Custard**：Killer Kustard 与 Vanilla Custard 在电子烟语境下等价

完整合并清单与理由见 Excel 文件中的 **「标准化说明」** Sheet。
    """)

    st.markdown("---")
    st.markdown("**数据文件：** `美国热销甜品_清理后数据看板_v2.xlsx`")
    st.caption("如需调整合并规则或 Tier 门槛，请重新生成数据文件后刷新本看板。")

# ==================== 页脚 ====================
st.markdown("---")
st.caption("美国热销甜品口味数据看板 · 仅供研发内部决策参考 · 数据基于 2026 年公开榜单与零售来源")
