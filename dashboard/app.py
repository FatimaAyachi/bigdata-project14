from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Business Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "hive" / "results"

BG = "#0b1033"
CARD = "#121842"
BORDER = "#222b63"
GREEN = "#7bc043"
RED = "#d9453d"
BLUE = "#1e90ff"
ORANGE = "#f59e0b"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# =====================================================
# CSS
# =====================================================

st.markdown(f"""
<style>
header[data-testid="stHeader"] {{ display:none; }}
#MainMenu, footer {{ visibility:hidden; }}
.block-container {{ padding: 0.8rem 1.2rem 0.8rem 1.2rem; max-width: 100%; }}

.stApp {{ background: {BG}; color:#e8ecff; }}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {{
    background: #070b26;
    border-right: 1px solid {BORDER};
}}
[data-testid="stSidebar"] * {{ color:#dfe6ff; }}
.logo-box {{ text-align:center; padding: 8px 0 4px 0; }}
.logo-box .logo {{ font-size:38px; }}
.logo-box .brand {{ font-size:11px; font-weight:800; letter-spacing:2px; }}
.menu-title {{
    text-align:center; font-weight:800; font-size:15px;
    margin: 18px 0 10px 0;
    border-bottom:1px solid {BORDER}; padding-bottom:10px;
}}
.menu-item {{
    padding: 9px 14px; margin: 3px 0; border-radius: 8px;
    font-size: 12.5px; color:#cfd8ff;
}}
.menu-item.active {{ background:#1b2358; font-weight:700; }}

/* ---------- Header ---------- */
.dash-title {{
    font-size: 38px; font-weight: 900; font-style: italic;
    color:#fff; letter-spacing:1px; line-height:1.1;
}}
.biz-name {{ text-align:right; font-weight:800; font-size:15px; }}
.biz-cat  {{ text-align:right; font-size:11px; color:#8f9cd0; }}

/* ---------- Cards ---------- */
.card {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 12px;
    padding: 14px 16px;
    height: 100%;
}}
.card-title {{ font-size:12px; font-weight:700; color:#e8ecff; margin-bottom:6px; }}

.kpi {{
    border-radius: 12px; padding: 14px 16px;
    min-height: 110px; border:1px solid rgba(255,255,255,.08);
}}
.kpi {{ overflow:hidden; display:flex; flex-direction:column; justify-content:space-between; }}
.kpi .lbl {{ font-size:clamp(10px,0.8vw,12px); font-weight:800; white-space:nowrap;
            overflow:hidden; text-overflow:ellipsis; }}
.kpi .val {{ font-size:clamp(20px,2.1vw,34px); font-weight:900; margin-top:14px;
            white-space:nowrap; line-height:1.1; }}
.kpi.small .val {{ font-size:clamp(17px,1.65vw,28px); }}
.kpi.orange {{ background: linear-gradient(135deg,#f6a30e,#e8550f); }}
.kpi.dark   {{ background: {CARD}; }}
.kpi.green  {{ background: linear-gradient(135deg,#1f9d3a,#0f6b27); }}
.kpi.blue   {{ background: linear-gradient(135deg,#2a6fe0,#1740a0); }}
.kpi.red    {{ background: linear-gradient(135deg,#e8660f,#b8430a); }}

.mm-row {{ font-size:10.5px; display:flex; justify-content:space-between; color:#aeb9e6; }}
.bar-bg {{ background:#232c66; height:7px; border-radius:6px; margin:4px 0 2px 0; }}
.bar-fg {{ height:7px; border-radius:6px; }}
.pct {{ font-size:12px; font-weight:800; }}

/* ---------- Plotly containers ---------- */
div[data-testid="stPlotlyChart"] {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 12px;
    padding: 4px;
}}

/* ---------- Select boxes ---------- */
div[data-baseweb="select"] > div {{
    background:{CARD}; border:1px solid {BORDER}; color:#fff;
}}
label p {{ color:#cfd8ff !important; font-size:12px !important; font-weight:700; }}
hr {{ border-color:{BORDER}; }}
</style>
""", unsafe_allow_html=True)


# =====================================================
# LOAD DATA
# =====================================================

@st.cache_data
def load_data():
    files = {
        "category": "sales_by_category.csv",
        "state": "sales_by_state.csv",
        "monthly": "monthly_sales.csv",
        "status": "order_status.csv",
        "payment": "payment_types.csv",
    }
    data = {}
    for key, filename in files.items():
        path = DATA_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing file: {filename}")
        data[key] = pd.read_csv(path)

    numeric_columns = {
        "category": ["nb_ventes", "chiffre_affaires"],
        "state": ["chiffre_affaires"],
        "monthly": ["year", "month", "nb_ventes", "chiffre_affaires"],
        "status": ["nombre"],
        "payment": ["nombre", "moyenne_installments"],
    }
    for key, columns in numeric_columns.items():
        for col in columns:
            data[key][col] = pd.to_numeric(data[key][col], errors="coerce")

    m = data["monthly"]
    m["date"] = pd.to_datetime(
        m["year"].astype("Int64").astype(str) + "-"
        + m["month"].astype("Int64").astype(str) + "-01",
        errors="coerce",
    )
    return data


try:
    data = load_data()
except Exception as error:
    st.error(f"Data loading error: {error}")
    st.stop()


# =====================================================
# HELPERS
# =====================================================

def fmt(x, dec=0):
    return f"{x:,.{dec}f}"


def fmt_compact(x):
    x = float(x)
    for limit, suffix in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(x) >= limit:
            return f"{x / limit:,.2f}{suffix}"
    return f"{x:,.2f}"


def kpi(label, value, icon, style, small=False):
    cls = f"kpi {style} {'small' if small else ''}"
    st.markdown(
        f'<div class="{cls}"><div class="lbl">{icon} &nbsp;{label}</div>'
        f'<div class="val">{value}</div></div>',
        unsafe_allow_html=True,
    )


def progress(label_l, label_r, pct, color):
    pct = max(0, min(100, pct))
    return f"""
    <div class="mm-row"><span>{label_l}</span><span>{label_r}</span></div>
    <div class="bar-bg"><div class="bar-fg"
         style="width:{pct:.0f}%;background:{color}"></div></div>
    <div class="pct" style="color:{color}">{pct:.0f}%</div>
    """


def style_fig(fig, height=300, legend=False):
    fig.update_layout(
        height=height,
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        font=dict(color="#cfd8ff", size=11),
        margin=dict(l=15, r=15, t=38, b=25),
        showlegend=legend,
        legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h",
                    y=1.12, x=0.5, xanchor="center"),
    )
    fig.update_xaxes(showgrid=False, color="#9aa7d6")
    fig.update_yaxes(gridcolor="#1f2860", color="#9aa7d6")
    return fig


def title(fig, text):
    fig.update_layout(
        title=dict(text=f"<b>{text}</b>", x=0.5, xanchor="center",
                   font=dict(size=13, color="#ffffff"))
    )
    return fig


def donut(values, names, colors, center_text=None, height=200, hole=0.65):
    fig = go.Figure(go.Pie(
        values=values, labels=names, hole=hole,
        marker=dict(colors=colors, line=dict(color=CARD, width=2)),
        textinfo="none", sort=False,
    ))
    fig.update_layout(
        height=height, paper_bgcolor=CARD, plot_bgcolor=CARD,
        margin=dict(l=5, r=5, t=5, b=5), showlegend=False,
        font=dict(color="#cfd8ff"),
    )
    if center_text:
        fig.add_annotation(text=f"<b>{center_text}</b>", showarrow=False,
                           font=dict(size=20, color="#ffffff"))
    return fig


# =====================================================
# SIDEBAR (left menu like the reference)
# =====================================================

with st.sidebar:
    st.markdown(
        '<div class="logo-box"><div class="logo">📊</div>'
        '<div class="brand">ANALYTICS</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="menu-title">Menu</div>', unsafe_allow_html=True)

    items = [
        ("⚙️", "Settings", False),
        ("📈", "Dashboard", True),
        ("📦", "Product-Service Listing", False),
        ("🗃️", "Stock In Log (Add)", False),
        ("🧾", "Sales Listing", False),
        ("🖨️", "Invoice Generator", False),
        ("💸", "Expense Listing", False),
        ("🏭", "Supplies Inventory", False),
        ("📑", "Sales Report", False),
        ("📉", "Expense Report", False),
        ("🎯", "Target Goals", False),
        ("🏦", "Financial Statement", False),
    ]
    for icon, name, active in items:
        st.markdown(
            f'<div class="menu-item {"active" if active else ""}">'
            f'{icon} &nbsp;{name}</div>',
            unsafe_allow_html=True,
        )

    st.divider()
    revenue_target = st.number_input(
        "Annual revenue target", min_value=1.0,
        value=float(max(data["monthly"]["chiffre_affaires"].sum() * 1.2, 1)),
        step=100000.0,
    )
    st.caption("Apache NiFi • HDFS • Spark • Hive • Airflow")
    st.caption("Master SID | Big Data Project")


# =====================================================
# HEADER + FILTERS
# =====================================================

monthly = data["monthly"].copy()
years = sorted(monthly["year"].dropna().astype(int).unique())

h1, h2, h3, h4 = st.columns([3.2, 1, 1, 1.4])

with h1:
    st.markdown('<div class="dash-title">BUSINESS DASHBOARD</div>',
                unsafe_allow_html=True)

with h2:
    selected_year = st.selectbox("Year", ["All years"] + years)

year_df = monthly if selected_year == "All years" \
    else monthly[monthly["year"] == selected_year]

months = sorted(year_df["month"].dropna().astype(int).unique())

with h3:
    selected_month = st.selectbox(
        "Month", ["All months"] + months,
        format_func=lambda m: m if m == "All months" else MONTHS[m - 1],
    )

with h4:
    st.markdown(
        '<div class="biz-name">(Business Name)</div>'
        '<div class="biz-cat">(Business Category)</div>',
        unsafe_allow_html=True,
    )

filtered = year_df if selected_month == "All months" \
    else year_df[year_df["month"] == selected_month]

# =====================================================
# KPI CALCULATIONS
# =====================================================

total_revenue = filtered["chiffre_affaires"].sum()
total_items = filtered["nb_ventes"].sum()
all_revenue = monthly["chiffre_affaires"].sum()
all_items = monthly["nb_ventes"].sum()

avg_item_value = total_revenue / total_items if total_items else 0

best_row = filtered.sort_values("chiffre_affaires", ascending=False).head(1)
best_month_rev = best_row["chiffre_affaires"].iloc[0] if len(best_row) else 0

last_row = filtered.sort_values("date").tail(1)
last_rev = last_row["chiffre_affaires"].iloc[0] if len(last_row) else 0
last_items = last_row["nb_ventes"].iloc[0] if len(last_row) else 0

status_df = data["status"].copy()
total_events = status_df["nombre"].sum()
delivered = status_df[
    status_df["order_status"].astype(str).str.lower() == "delivered"
]["nombre"].sum()
delivery_rate = (delivered / total_events * 100) if total_events else 0

top_category = data["category"].sort_values(
    "chiffre_affaires", ascending=False
).iloc[0]["category"]

# =====================================================
# ROW 1 : KPI CARDS  |  MONTHLY METRICS
# =====================================================

left, right = st.columns([3.1, 1.05])

with left:
    a, b, c, d, e = st.columns([1.5, 1.25, 1.1, 1, 1])
    with a:
        kpi("Total Revenue", fmt(total_revenue, 2), "💰", "orange")
    with b:
        kpi("All-time Sales", fmt_compact(all_revenue), "🧾", "dark", small=True)
    with c:
        kpi("Last Month", fmt_compact(last_rev), "📅", "green", small=True)
    with d:
        kpi("Items Sold", fmt(total_items), "📦", "blue", small=True)
    with e:
        kpi("Avg Item", fmt(avg_item_value, 2), "🏷️", "red", small=True)

    st.write("")

    # ---------- Row 2 left : margin / avg installments + daily trend ----------
    k1, k2 = st.columns([1, 2.35])

    with k1:
        st.markdown('<div class="card"><div class="card-title">'
                    'Delivery Rate</div></div>', unsafe_allow_html=True)
        fig = donut(
            [delivery_rate, 100 - delivery_rate], ["Delivered", "Other"],
            [ORANGE, "#2a3270"], f"{delivery_rate:.0f}%", height=150,
        )
        st.plotly_chart(fig, use_container_width=True)

        avg_inst = data["payment"]["moyenne_installments"].mean()
        kpi("Avg Installments", f"{avg_inst:,.1f}", "💳", "dark", small=True)

    with k2:
        trend = year_df.sort_values("date")
        fig = go.Figure(go.Scatter(
            x=trend["date"], y=trend["chiffre_affaires"],
            mode="lines", fill="tozeroy",
            line=dict(color="#a6e04d", width=2),
            fillcolor="rgba(123,192,67,0.35)",
        ))
        title(fig, "Monthly Revenue Trend")
        st.plotly_chart(style_fig(fig, 360), use_container_width=True)

with right:
    pct_items = total_items / all_items * 100 if all_items else 0
    pct_rev = total_revenue / all_revenue * 100 if all_revenue else 0
    pct_target = all_revenue / revenue_target * 100 if revenue_target else 0

    st.markdown(f"""
    <div class="card" style="min-height:325px">
      <div class="card-title" style="text-align:center">Monthly Metrics</div>
      <br>
      {progress("Items Sold", f"Total {fmt(all_items)}", pct_items, BLUE)}
      <br>
      {progress("Revenue", f"Total {fmt(all_revenue)}", pct_rev, GREEN)}
      <br>
      <div class="mm-row"><span>Top Category</span><span>Delivery</span></div>
      <div style="display:flex;justify-content:space-between;
                  font-size:13px;font-weight:800;margin-top:4px">
        <span style="color:{RED}">{top_category.replace('_',' ').title()[:16]}</span>
        <span style="color:{GREEN}">{delivery_rate:.0f}%</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st_df = data["state"].sort_values("chiffre_affaires", ascending=False).head(3)
    fig = go.Figure(go.Bar(
        x=st_df["customer_state"], y=st_df["chiffre_affaires"],
        marker_color=[GREEN, ORANGE, RED],
        text=[fmt(v / 1000) + "k" for v in st_df["chiffre_affaires"]],
        textposition="outside",
    ))
    title(fig, "Top 3 States")
    fig.update_yaxes(visible=False)
    st.plotly_chart(style_fig(fig, 290), use_container_width=True)

# =====================================================
# ROW 3 : BESTSELLING | CHANNEL | MONTHLY TREND | TARGET
# =====================================================

st.write("")
c1, c2, c3, c4 = st.columns([1.35, 1.35, 2.2, 1.05])

with c1:
    top5 = data["category"].sort_values(
        "chiffre_affaires", ascending=False).head(5).iloc[::-1]
    fig = go.Figure(go.Bar(
        x=top5["chiffre_affaires"],
        y=top5["category"].str.replace("_", " ").str.title(),
        orientation="h",
        marker=dict(color=BLUE),
        text=[fmt(v) for v in top5["chiffre_affaires"]],
        textposition="outside",
    ))
    title(fig, "Bestselling Categories")
    fig.update_xaxes(visible=False)
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(style_fig(fig, 340), use_container_width=True)

with c2:
    pay = data["payment"].sort_values("nombre")
    fig = go.Figure(go.Bar(
        x=pay["nombre"], y=pay["payment_type"], orientation="h",
        marker=dict(color=[GREEN, ORANGE, RED, BLUE, "#9b59b6"][:len(pay)]),
        text=[fmt(v) for v in pay["nombre"]], textposition="outside",
    ))
    title(fig, "Top Payment Channels")
    fig.update_xaxes(visible=False)
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(style_fig(fig, 340), use_container_width=True)

with c3:
    mt = year_df.groupby("month", as_index=False).agg(
        revenue=("chiffre_affaires", "sum"),
        items=("nb_ventes", "sum"),
    ).sort_values("month")
    mt["label"] = mt["month"].astype(int).apply(lambda m: MONTHS[m - 1])

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=mt["label"], y=mt["revenue"], name="Revenue",
                         marker_color=GREEN), secondary_y=False)
    fig.add_trace(go.Bar(x=mt["label"], y=mt["items"], name="Items",
                         marker_color=RED), secondary_y=True)
    fig.update_layout(barmode="group")
    title(fig, "Monthly Sales Trend")
    style_fig(fig, 340, legend=True)
    fig.update_yaxes(gridcolor="#1f2860", secondary_y=False)
    fig.update_yaxes(showgrid=False, secondary_y=True)
    st.plotly_chart(fig, use_container_width=True)

with c4:
    done = min(all_revenue, revenue_target)
    fig = donut(
        [done, max(revenue_target - done, 0)], ["Current", "Remaining"],
        ["#a855f7", "#2a3270"], f"{pct_target:.0f}%", height=210, hole=0.7,
    )
    st.markdown(f"""
    <div class="card">
      <div class="card-title" style="text-align:center">
        Annual Sales Revenue Target</div>
    </div>""", unsafe_allow_html=True)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown(f"""
    <div class="mm-row"><span>Current</span><span>Goal</span></div>
    <div style="display:flex;justify-content:space-between;
                font-size:12px;font-weight:800">
      <span>{fmt(all_revenue)}</span><span>{fmt(revenue_target)}</span>
    </div>""", unsafe_allow_html=True)

# =====================================================
# ORDER STATUS + DATA TABLE
# =====================================================

st.write("")
d1, d2 = st.columns([1, 2])

with d1:
    fig = px.pie(
        status_df, names="order_status", values="nombre", hole=0.6,
        color_discrete_sequence=[GREEN, BLUE, ORANGE, RED, "#9b59b6",
                                 "#14b8a6", "#ec4899", "#64748b"],
    )
    fig.update_traces(textinfo="percent", textposition="inside",
                      marker=dict(line=dict(color=CARD, width=2)))
    title(fig, "Order Status Distribution")
    style_fig(fig, 320, legend=True)
    fig.update_layout(legend=dict(orientation="v", x=1, y=0.5))
    st.plotly_chart(fig, use_container_width=True)

with d2:
    with st.expander("📋 View Monthly Sales Data", expanded=True):
        st.dataframe(
            filtered[["year", "month", "nb_ventes", "chiffre_affaires"]]
            .sort_values(["year", "month"]),
            use_container_width=True, hide_index=True, height=250,
        )

st.caption(
    "Time filters apply to revenue KPIs and monthly sales only. "
    "Category, state, order status and payment charts show the complete "
    "exported period. Counts represent rows, not necessarily distinct orders."
)