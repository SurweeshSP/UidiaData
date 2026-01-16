import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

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
    
    # Add temporal features
    anomalies["month"] = anomalies["date"].dt.month
    anomalies["month_name"] = anomalies["date"].dt.strftime("%B")
    anomalies["quarter"] = anomalies["date"].dt.quarter
    anomalies["day_of_week"] = anomalies["date"].dt.day_name()
    
    return region_risk, anomalies

# Contextual event calendar (Indian context)
EVENT_CALENDAR = {
    "Jan": ["Republic Day (26th)", "Exam Season Starts"],
    "Feb": ["Board Exams Peak", "University Admissions Begin"],
    "Mar": ["Financial Year End", "School Admissions Start", "Holi"],
    "Apr": ["New Financial Year", "Election Season (State/General)", "School Session Starts"],
    "May": ["University Admissions Peak", "Election Results"],
    "Jun": ["Monsoon Migration", "College Admissions"],
    "Jul": ["Budget Session", "Admission Deadlines"],
    "Aug": ["Independence Day (15th)", "Raksha Bandhan"],
    "Sep": ["Ganesh Chaturthi", "Navratri"],
    "Oct": ["Dussehra/Diwali", "Festive Season Peak"],
    "Nov": ["Post-Diwali Registration", "Winter Migration Begins"],
    "Dec": ["Year-End Updates", "Aadhaar Seeding Deadlines"]
}

region_risk, anomalies = load_data()

# Header
st.title("🔍 Aadhaar Anomaly Intelligence – Context-Aware Decision Dashboard")
st.markdown("**Temporal Trends → Pattern Recognition → Strategic Action Plans**")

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

# ============ NEW: TEMPORAL TREND ANALYSIS ============
st.header("📅 Temporal Trend Analysis")
st.markdown("**Understanding when and why anomalies spike**")

col_t1, col_t2 = st.columns([2, 1])

with col_t1:
    # Monthly trend with events overlay
    monthly_trend = (
        anomalies.groupby(["month_name", "month"])
        .agg({"compositeriskscore": ["mean", "count"]})
        .reset_index()
    )
    monthly_trend.columns = ["month_name", "month", "avg_risk", "anomaly_count"]
    monthly_trend = monthly_trend.sort_values("month")
    
    fig_monthly = go.Figure()
    
    # Bar: Anomaly count
    fig_monthly.add_trace(go.Bar(
        x=monthly_trend["month_name"],
        y=monthly_trend["anomaly_count"],
        name="Anomaly Count",
        marker_color="lightsalmon",
        yaxis="y"
    ))
    
    # Line: Average risk
    fig_monthly.add_trace(go.Scatter(
        x=monthly_trend["month_name"],
        y=monthly_trend["avg_risk"],
        name="Avg Risk Score",
        mode="lines+markers",
        line=dict(color="red", width=3),
        yaxis="y2"
    ))
    
    fig_monthly.update_layout(
        title="Monthly Anomaly Patterns (Volume & Severity)",
        xaxis_title="Month",
        yaxis=dict(title="Anomaly Count", side="left"),
        yaxis2=dict(title="Average Risk Score", overlaying="y", side="right"),
        hovermode="x unified",
        height=400
    )
    
    st.plotly_chart(fig_monthly, use_container_width=True)

with col_t2:
    st.subheader("📌 Event Calendar")
    st.markdown("**Key events that drive Aadhaar activity:**")
    
    selected_month = st.selectbox(
        "Select month",
        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    )
    
    st.info(f"**{selected_month} Typical Events:**")
    for event in EVENT_CALENDAR[selected_month]:
        st.markdown(f"• {event}")
    
    # Show current month stats
    current_month_data = monthly_trend[monthly_trend["month"] == list(EVENT_CALENDAR.keys()).index(selected_month) + 1]
    if not current_month_data.empty:
        st.metric(
            f"{selected_month} Anomalies",
            f"{int(current_month_data['anomaly_count'].values[0]):,}",
            f"Risk: {current_month_data['avg_risk'].values[0]:.3f}"
        )

st.divider()

# ============ PATTERN-BASED INSIGHTS ============
st.header("🧩 Pattern Recognition & Root Cause Analysis")

tab1, tab2, tab3 = st.tabs(["📊 Event Type Patterns", "📍 Geographic Hotspots", "⏰ Day-of-Week Trends"])

with tab1:
    event_type_analysis = (
        anomalies.groupby(["event_type", "risk_level"])
        .size()
        .reset_index(name="count")
    )
    
    fig_event = px.sunburst(
        event_type_analysis,
        path=["event_type", "risk_level"],
        values="count",
        title="Event Type Hierarchy (Click to drill down)",
        color="count",
        color_continuous_scale="Reds"
    )
    st.plotly_chart(fig_event, use_container_width=True)
    
    st.markdown("""
    **💡 Interpretation:**
    - **Demographic updates spike** → Elections, admissions, address changes
    - **Biometric updates spike** → Infrastructure issues, device failures, or authentication failures
    - **Mixed spikes** → Systemic issues or fraudulent activity
    """)

with tab2:
    # Top regions by month
    region_month = (
        anomalies.groupby(["region", "month_name"])
        .size()
        .reset_index(name="anomaly_count")
    )
    
    top_regions_list = region_risk.nlargest(10, "priority_score")["region"].tolist()
    region_month_filtered = region_month[region_month["region"].isin(top_regions_list)]
    
    fig_heatmap = px.density_heatmap(
        region_month_filtered,
        x="month_name",
        y="region",
        z="anomaly_count",
        title="Top 10 Regions: Anomaly Seasonality Heatmap",
        color_continuous_scale="Reds"
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)
    
    st.markdown("""
    **💡 Interpretation:**
    - **Consistent red patches** → Chronic infrastructure/governance issues
    - **Seasonal spikes** → Event-driven (elections, admissions, festivals)
    - **Random spikes** → Investigate for fraudulent activity or operational failures
    """)

with tab3:
    dow_analysis = (
        anomalies.groupby("day_of_week")
        .agg({"compositeriskscore": ["mean", "count"]})
        .reset_index()
    )
    dow_analysis.columns = ["day", "avg_risk", "count"]
    
    # Reorder days
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow_analysis["day"] = pd.Categorical(dow_analysis["day"], categories=day_order, ordered=True)
    dow_analysis = dow_analysis.sort_values("day")
    
    fig_dow = px.bar(
        dow_analysis,
        x="day",
        y="count",
        color="avg_risk",
        title="Anomaly Distribution by Day of Week",
        color_continuous_scale="YlOrRd"
    )
    st.plotly_chart(fig_dow, use_container_width=True)
    
    st.markdown("""
    **💡 Interpretation:**
    - **Monday/Tuesday spikes** → Weekend backlog processing
    - **Friday spikes** → Deadline-driven updates
    - **Weekend spikes** → Unusual - investigate potential fraudulent activity
    """)

st.divider()

# ============ STRATEGIC ACTION PLAN ============
st.header("🎯 Strategic Action Plan Generator")
st.markdown("**AI-Generated recommendations based on temporal & spatial patterns**")

# Select region for detailed plan
region_choice = st.selectbox(
    "Select region for action plan",
    region_risk.sort_values("priority_score", ascending=False)["region"].unique(),
    key="action_plan_region"
)

r_anom = anomalies[anomalies["region"] == region_choice]
pers_row = region_risk[region_risk["region"] == region_choice].iloc[0]

if not r_anom.empty:
    # Analyze patterns
    monthly_pattern = r_anom.groupby("month_name").size().to_dict()
    top_month = max(monthly_pattern, key=monthly_pattern.get) if monthly_pattern else "N/A"
    
    event_type_breakdown = r_anom["event_type"].value_counts().to_dict()
    dominant_event = max(event_type_breakdown, key=event_type_breakdown.get) if event_type_breakdown else "N/A"
    
    critical_ratio = (r_anom["risk_level"] == "critical").mean()
    
    # Display analysis
    col_a1, col_a2, col_a3 = st.columns(3)
    
    with col_a1:
        st.metric("Peak Month", top_month)
        st.caption(f"Events: {', '.join(EVENT_CALENDAR.get(top_month[:3], ['N/A']))}")
    
    with col_a2:
        st.metric("Dominant Issue", dominant_event.replace("update", "").title())
        st.caption(f"{event_type_breakdown.get(dominant_event, 0):,} cases")
    
    with col_a3:
        st.metric("Critical Anomaly Rate", f"{critical_ratio:.0%}")
        severity = "🔴 Severe" if critical_ratio > 0.5 else "🟡 Moderate" if critical_ratio > 0.3 else "🟢 Low"
        st.caption(f"Severity: {severity}")
    
    st.markdown("---")
    
    # Generate action plan
    st.subheader("📋 Recommended Action Plan")
    
    # Rule-based decision tree
    plan = []
    
    # Priority classification
    if pers_row["priority_score"] > 5:
        plan.append(("🚨 IMMEDIATE", "Priority Level: CRITICAL - Deploy rapid response team within 48 hours"))
    elif pers_row["priority_score"] > 3:
        plan.append(("⚠️ HIGH", "Priority Level: HIGH - Schedule field audit within 1 week"))
    else:
        plan.append(("✅ ROUTINE", "Priority Level: ROUTINE - Continue standard monitoring"))
    
    # Temporal context
    if top_month in ["Apr", "May"]:
        plan.append(("📅 Temporal Context", f"**Election Season Spike Detected** in {top_month}. This is expected behavior. Actions:\n- Pre-position additional staff during April-May\n- Extend center hours\n- Deploy mobile units to rural areas"))
    elif top_month in ["Feb", "Mar", "Jun", "Jul"]:
        plan.append(("📅 Temporal Context", f"**Admission Season Spike** in {top_month}. Actions:\n- Coordinate with educational institutions\n- Set up Aadhaar camps in colleges/schools\n- Fast-track student Aadhaar updates"))
    elif top_month in ["Oct", "Nov"]:
        plan.append(("📅 Temporal Context", f"**Festive Season Activity** in {top_month}. Actions:\n- Normal seasonal variation\n- Monitor for subsidy-related fraud\n- Ensure smooth bank account linking"))
    else:
        plan.append(("📅 Temporal Context", f"Peak in {top_month} **does not align** with typical events. **Requires investigation** for:\n- Unusual policy changes\n- Local governance initiatives\n- Potential fraudulent activity patterns"))
    
    # Event type specific
    if "demographic" in dominant_event:
        plan.append(("🔧 Root Cause", "**Demographic Update Dominance** suggests:\n- Address change requests (migration, relocation)\n- Name/DOB corrections\n- **Actions**: Strengthen document verification process, deploy additional staff for verification"))
    elif "biometric" in dominant_event:
        plan.append(("🔧 Root Cause", "**Biometric Update Dominance** suggests:\n- Device malfunction or poor maintenance\n- Poor fingerprint quality (manual workers)\n- **Actions**: Replace/calibrate biometric devices, train operators, consider iris scan as backup"))
    
    # Severity-based actions
    if critical_ratio > 0.5:
        plan.append(("⚡ Immediate Actions", """
**Critical anomaly rate exceeds 50%** - Systemic failure detected:
1. **Day 1-3**: Suspend non-essential operations, audit all systems
2. **Day 4-7**: Deploy senior officers for investigation
3. **Week 2**: Implement corrective measures based on audit findings
4. **Month 1**: Full operational review and staff retraining
        """))
    elif pers_row["persistent_anomaly"] > 100:
        plan.append(("📊 Long-term Strategy", """
**Persistent anomalies exceed 100 days** - Chronic issues require policy intervention:
1. **Infrastructure Upgrade**: Allocate budget for new enrollment centers, devices
2. **Staff Capacity**: Hire additional operators, provide advanced training
3. **Process Reengineering**: Review and optimize workflows
4. **Technology**: Implement AI-based quality checks, automated alerts
        """))
    else:
        plan.append(("📊 Monitoring Plan", """
**Moderate risk - Continue enhanced monitoring**:
1. Weekly trend analysis and reporting
2. Quarterly performance review
3. Proactive maintenance of infrastructure
4. Regular staff training and quality audits
        """))
    
    # Display action plan
    for category, action in plan:
        st.markdown(f"### {category}")
        st.info(action)
    
    st.markdown("---")
    
    # Timeline visualization
    st.subheader("📈 Historical Trend for Context")
    
    daily_risk = r_anom.groupby("date")["compositeriskscore"].mean().reset_index()
    
    fig_timeline = go.Figure()
    fig_timeline.add_trace(go.Scatter(
        x=daily_risk["date"],
        y=daily_risk["compositeriskscore"],
        mode="lines",
        fill="tozeroy",
        line=dict(color="firebrick", width=2)
    ))
    
    # Add event markers (example for March = admissions)
    if not daily_risk.empty:
        march_dates = daily_risk[daily_risk["date"].dt.month == 3]
        if not march_dates.empty:
            fig_timeline.add_vrect(
                x0=march_dates["date"].min(),
                x1=march_dates["date"].max(),
                fillcolor="yellow",
                opacity=0.2,
                annotation_text="Admission Season",
                annotation_position="top left"
            )
    
    fig_timeline.update_layout(
        title=f"Risk Score Timeline - {region_choice}",
        xaxis_title="Date",
        yaxis_title="Average Risk Score",
        height=350
    )
    st.plotly_chart(fig_timeline, use_container_width=True)

else:
    st.info(f"No anomaly data available for {region_choice}")

st.divider()

# ============ EXPORT & SHARING ============
st.header("📤 Export Action Plans")

if st.button("Generate PDF Report (Coming Soon)"):
    st.success("Report generation feature will be added. For now, use browser print (Ctrl+P)")

st.divider()
st.caption("Data source: Aadhaar Event Intelligence System | Last updated: Jan 10, 2026 | Context-aware decision engine v2.0")
