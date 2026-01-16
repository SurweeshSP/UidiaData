import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Page config
st.set_page_config(page_title="Aadhaar Anomaly Intelligence", layout="wide")

# Load data
@st.cache_data
def load_data():
    region_risk = pd.read_csv("../results/region_risk_20260110_201717.csv")
    anomalies = pd.read_csv("../results/anomaly_report_20260110_201717.csv")
    anomalies["date"] = pd.to_datetime(anomalies["date"])
    
    # Clean NaN values
    region_risk["priority_score"] = region_risk["priority_score"].fillna(0)
    region_risk["composite_risk_score"] = region_risk["composite_risk_score"].fillna(0.5)
    region_risk["persistent_anomaly"] = region_risk["persistent_anomaly"].fillna(0)
    region_risk["any_anomaly"] = region_risk["any_anomaly"].fillna(0)
    
    return region_risk, anomalies

region_risk, anomalies = load_data()

# Header
st.title("🔍 Aadhaar Anomaly Intelligence – Decision Dashboard")
st.markdown("**Indicators → Visualizations → Actionable Decisions**")

# KPIs
col1, col2, col3, col4 = st.columns(4)
total_events = 392245
total_anomalies = 40797
high_risk = 999
critical_regions = len(region_risk[region_risk["priority_score"] > 5])

col1.metric("Total Events", f"{total_events:,}")
col2.metric("Total Anomalies", f"{total_anomalies:,}", f"{(total_anomalies/total_events*100):.1f}%")
col3.metric("High-Risk Anomalies", f"{high_risk:,}")
col4.metric("Critical Regions", critical_regions)

st.divider()

# Section 1: Top Priority Regions
st.header("📊 Top Priority Regions")
N = st.slider("Number of regions to display", 5, 50, 15, key="top_n")
top_regions = region_risk.sort_values("priority_score", ascending=False).head(N)

fig_bar = px.bar(
    top_regions,
    x="region",
    y="priority_score",
    color="persistent_anomaly",
    title=f"Top {N} Priority Regions",
    color_continuous_scale="Reds"
)
fig_bar.update_layout(xaxis_tickangle=-45, height=500)
st.plotly_chart(fig_bar, use_container_width=True)

with st.expander("📋 View Data Table"):
    st.dataframe(
        top_regions[["region", "priority_score", "persistent_anomaly", 
                     "any_anomaly", "composite_risk_score"]],
        hide_index=True
    )

st.markdown("**💡 Decision**: Regions at the top require immediate resource allocation and field audits.")

st.divider()

# Section 2: Risk vs Persistence Matrix
st.header("🎯 Risk vs Persistence Matrix")
st.markdown("**Purpose**: Identify regions needing long-term vs short-term interventions.")

# Clean data: remove rows with NaN in critical columns
region_risk_clean = region_risk.dropna(subset=["priority_score", "composite_risk_score", "persistent_anomaly"])

fig_scatter = px.scatter(
    region_risk_clean,
    x="persistent_anomaly",
    y="composite_risk_score",
    size="priority_score",
    hover_name="region",
    color="priority_score",
    color_continuous_scale="YlOrRd",
    title="Risk Score vs Persistent Anomalies",
    labels={
        "persistent_anomaly": "Persistent Anomaly Count",
        "composite_risk_score": "Composite Risk Score",
        "priority_score": "Priority Score"
    }
)
fig_scatter.add_hline(y=0.51, line_dash="dash", line_color="red", 
                      annotation_text="High Risk Threshold (0.51)")
fig_scatter.add_vline(x=100, line_dash="dash", line_color="orange",
                     annotation_text="Persistence Threshold (100 days)")
st.plotly_chart(fig_scatter, use_container_width=True)

st.markdown("""
**💡 Decision Guide**:
- **Top-right quadrant** (high risk + high persistence) → **Policy intervention + infrastructure upgrades**
- **Top-left** (high risk + low persistence) → **Immediate investigation, likely short-term spike**
- **Bottom-right** (low risk + high persistence) → **Process improvements, training**
""")

st.divider()

# Section 3: Region Deep Dive
st.header("🔬 Region Deep Dive")
region_choice = st.selectbox("Select region for detailed analysis", 
                             region_risk.sort_values("priority_score", ascending=False)["region"].unique())

r_anom = anomalies[anomalies["region"] == region_choice]

if not r_anom.empty:
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.subheader("Time Series: Daily Risk Trend")
        daily_risk = r_anom.groupby("date")["compositeriskscore"].mean().reset_index()
        
        fig_ts = go.Figure()
        fig_ts.add_trace(go.Scatter(
            x=daily_risk["date"],
            y=daily_risk["compositeriskscore"],
            mode="lines+markers",
            line=dict(color="firebrick", width=2),
            fill="tozeroy"
        ))
        fig_ts.update_layout(height=350, yaxis_title="Avg Risk Score", xaxis_title="Date")
        st.plotly_chart(fig_ts, use_container_width=True)
    
    with col_b:
        st.subheader("Event Type & Risk Level")
        etype_counts = (
            r_anom.groupby(["event_type", "risk_level"])["compositeriskscore"]
            .count()
            .reset_index(name="anomaly_count")
        )
        
        fig_ev = px.bar(
            etype_counts,
            x="event_type",
            y="anomaly_count",
            color="risk_level",
            barmode="stack",
            color_discrete_map={"critical": "#d62728", "high": "#ff7f0e"}
        )
        fig_ev.update_layout(height=350)
        st.plotly_chart(fig_ev, use_container_width=True)
    
    # Decision Logic
    st.subheader("🧠 AI-Generated Decision")
    pers_row = region_risk[region_risk["region"] == region_choice].iloc[0]
    high_risk_share = (r_anom["risk_level"] == "critical").mean()
    
    decision_box = st.container()
    with decision_box:
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            st.metric("Persistent Anomalies", f"{int(pers_row['persistent_anomaly'])} days")
        with col_m2:
            st.metric("Critical Anomaly Rate", f"{high_risk_share:.0%}")
        
        st.markdown("---")
        
        # Rule-based decision logic
        if pers_row["persistent_anomaly"] > 100 and pers_row["priority_score"] > 5:
            st.error("🚨 **RECOMMENDATION**: Immediate audit + long-term policy intervention required.")
        elif pers_row["persistent_anomaly"] > 50:
            st.warning("⚠️ **RECOMMENDATION**: Operational review + short-term capacity fixes.")
        elif r_anom["event_type"].str.contains("biometric").sum() > r_anom["event_type"].str.contains("demographic").sum():
            st.info("🔧 **RECOMMENDATION**: Focus on biometric device infrastructure.")
        else:
            st.success("✅ **RECOMMENDATION**: Monitor; likely short-term spike or process issue.")
else:
    st.info(f"No anomalies recorded for {region_choice}")

st.divider()
st.caption("Data source: Aadhaar Event Intelligence System | Last updated: Jan 10, 2026")
