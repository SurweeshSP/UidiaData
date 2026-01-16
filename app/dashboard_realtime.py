import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
import os

# Add implementation folder to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'implementation'))

try:
    from real_time_predictor import RealTimePredictor
    from decision_framework import DecisionFramework
    from news_integrator import NewsIntegrator
    REALTIME_AVAILABLE = True
    print("✅ Real-time modules loaded successfully")
except ImportError as e:
    REALTIME_AVAILABLE = False
    print(f"⚠️ Real-time modules import error: {e}")

# Page config
st.set_page_config(
    page_title="Aadhaar Hybrid Intelligence",
    layout="wide",
    initial_sidebar_state="expanded",
    page_icon="🎯"
)

# Custom CSS
st.markdown("""
<style>
    .insight-box {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
    }
    .historical-badge {
        background-color: #90EE90;
        padding: 5px 10px;
        border-radius: 5px;
        color: black;
        font-weight: bold;
        text-align: center;
    }
    .realtime-badge {
        background-color: #FFD700;
        padding: 5px 10px;
        border-radius: 5px;
        color: black;
        font-weight: bold;
        text-align: center;
    }
    .hybrid-badge {
        background-color: #FF6347;
        padding: 5px 10px;
        border-radius: 5px;
        color: white;
        font-weight: bold;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_results_data():
    """Load data from results folder at root level"""
    try:
        base_path = os.path.dirname(os.path.dirname(__file__))
        results_path = os.path.join(base_path, 'results')
        
        anomaly_file = os.path.join(results_path, 'anomaly_report_20260110_201717.csv')
        region_file = os.path.join(results_path, 'region_risk_20260110_201717.csv')
        
        if os.path.exists(anomaly_file) and os.path.exists(region_file):
            anomalies = pd.read_csv(anomaly_file)
            region_risk = pd.read_csv(region_file)
            
            # Process dates
            anomalies['date'] = pd.to_datetime(anomalies['date'])
            anomalies['month_name'] = anomalies['date'].dt.strftime('%B')
            anomalies['month'] = anomalies['date'].dt.month
            
            # Handle column name variations
            risk_col = None
            for col_name in ['compositeriskscore', 'composite_risk_score', 'risk_score']:
                if col_name in anomalies.columns:
                    risk_col = col_name
                    break
            
            if risk_col:
                anomalies['risk_score'] = anomalies[risk_col]
            else:
                st.error(f"Risk column not found. Available: {anomalies.columns.tolist()}")
                return None, None, None
            
            # Clean NaN values
            region_risk['priority_score'] = region_risk['priority_score'].fillna(0)
            region_risk['composite_risk_score'] = region_risk['composite_risk_score'].fillna(0.5)
            region_risk['persistent_anomaly'] = region_risk['persistent_anomaly'].fillna(0)
            
            return anomalies, region_risk, results_path
        else:
            st.error(f"Files not found at: {results_path}")
            return None, None, None
        
    except Exception as e:
        st.error(f"❌ Error loading data: {e}")
        import traceback
        st.code(traceback.format_exc())
        return None, None, None

# Load data
anomalies, region_risk, data_path = load_results_data()

if anomalies is None:
    st.error("❌ Cannot proceed without data")
    st.stop()
else:
    st.sidebar.success(f"✅ Data loaded from: {os.path.basename(data_path)}")

# Initialize real-time components
if REALTIME_AVAILABLE:
    try:
        predictor = RealTimePredictor()
        decision_framework = DecisionFramework()
        news_integrator = NewsIntegrator()
        st.sidebar.success("✅ Real-time modules initialized")
    except Exception as e:
        st.sidebar.error(f"⚠️ Error initializing: {e}")
        REALTIME_AVAILABLE = False

# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("🎯 Aadhaar Hybrid Intelligence")
st.sidebar.markdown("**Historical + Real-Time Analysis**")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Hybrid Analysis", "Historical Trends", "Predictions", "Hybrid Decisions"]
)

st.sidebar.markdown("---")

# System status
st.sidebar.metric("Last Analysis", "Jan 10, 2026")
st.sidebar.metric("Real-time Check", datetime.now().strftime("%H:%M:%S"))
st.sidebar.metric("Total Regions", len(region_risk))

if REALTIME_AVAILABLE:
    st.sidebar.success("✅ Hybrid Mode ACTIVE")
    st.sidebar.info("📡 Live predictions enabled")
else:
    st.sidebar.warning("⚠️ Historical Mode Only")

st.sidebar.markdown("---")
st.sidebar.caption(f"Analysis ID: {datetime.now().strftime('%Y%m%d%H%M')}")

# ============================================================
# PAGE 1: DASHBOARD
# ============================================================

if page == "Dashboard":
    st.title("Hybrid Intelligence Dashboard")
    st.markdown("**Combining Historical Patterns + Real-Time Predictions for Smarter Decisions**")
    
    # Key metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 📊 Historical Analysis")
        st.metric("Total Anomalies", f"{len(anomalies):,}")
        st.metric("Critical Regions", len(region_risk[region_risk['priority_score'] > 5]))
        st.metric("Avg Risk Score", f"{anomalies['risk_score'].mean():.3f}")
    
    with col2:
        st.markdown("### ⚡ Real-Time Status")
        status = "🟢 ACTIVE" if REALTIME_AVAILABLE else "🔴 OFFLINE"
        st.metric("Live Monitoring", status)
        st.metric("Current Time", datetime.now().strftime("%H:%M:%S"))
        
        # Calculate data freshness
        latest_date = anomalies['date'].max()
        days_old = (datetime.now() - latest_date).days
        st.metric("Data Freshness", f"{days_old} days old")
    
    with col3:
        st.markdown("### 🔄 Hybrid Insights")
        if REALTIME_AVAILABLE:
            # Count upcoming events across all regions
            total_upcoming = 0
            for region in region_risk['region'].head(5):
                preds = predictor.get_all_predictions(region, anomalies)
                total_upcoming += preds.get('total_predictions', 0)
            
            st.metric("Upcoming Events", total_upcoming)
            st.metric("Active Predictions", f"{len(region_risk)} regions")
        else:
            st.metric("Upcoming Events", "N/A")
            st.metric("Active Predictions", "Offline")
        
        st.metric("Decision Rules", "7 active")
    
    st.divider()
    
    # Top priority regions
    st.subheader("🔴 Top 10 Priority Regions")
    
    top_10 = region_risk.nlargest(10, 'priority_score')
    
    fig = px.bar(
        top_10,
        x='region',
        y='priority_score',
        color='composite_risk_score',
        title='Priority Score by Region (Historical Data)',
        color_continuous_scale='Reds',
        text='priority_score'
    )
    fig.update_traces(texttemplate='%{text:.2f}', textposition='outside')
    fig.update_layout(
        xaxis_tickangle=-45, 
        height=450,
        showlegend=True
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Regional distribution
    st.divider()
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Risk Distribution")
        
        risk_bins = pd.cut(region_risk['composite_risk_score'], 
                          bins=[0, 0.3, 0.6, 0.9, 1.0],
                          labels=['Low', 'Medium', 'High', 'Critical'])
        risk_counts = risk_bins.value_counts()
        
        fig = px.pie(
            values=risk_counts.values,
            names=risk_counts.index,
            title='Regions by Risk Level',
            color_discrete_sequence=px.colors.sequential.Reds
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Persistence Analysis")
        
        persistence_bins = pd.cut(region_risk['persistent_anomaly'],
                                 bins=[0, 30, 90, 180, 365],
                                 labels=['<1 month', '1-3 months', '3-6 months', '6+ months'])
        persist_counts = persistence_bins.value_counts()
        
        fig = px.bar(
            x=persist_counts.index,
            y=persist_counts.values,
            title='Issue Persistence Duration',
            color=persist_counts.values,
            color_continuous_scale='Oranges'
        )
        st.plotly_chart(fig, use_container_width=True)

# ============================================================
# PAGE 2: HYBRID ANALYSIS
# ============================================================

elif page == "Hybrid Analysis":
    st.title("Hybrid Regional Analysis")
    st.markdown("**Historical Patterns + Real-Time Predictions = Smarter Decisions**")
    
    if not REALTIME_AVAILABLE:
        st.warning("⚠️ Real-time modules not available - showing historical only")
    
    # Region selector
    selected_region = st.selectbox(
        "Select Region",
        region_risk.sort_values('priority_score', ascending=False)['region'].unique()
    )
    
    if REALTIME_AVAILABLE:
        with st.spinner("🔄 Running hybrid analysis..."):
            predictions = predictor.get_all_predictions(selected_region, anomalies)
            region_data = region_risk[region_risk['region'] == selected_region].iloc[0]
            region_anomalies = anomalies[anomalies['region'] == selected_region]
        
        # Display badges
        col_b1, col_b2, col_b3 = st.columns(3)
        
        with col_b1:
            st.markdown('<div class="historical-badge">📊 HISTORICAL DATA</div>', unsafe_allow_html=True)
        
        with col_b2:
            if predictions['total_predictions'] > 0:
                st.markdown('<div class="realtime-badge">⚡ REAL-TIME EVENTS</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div style="text-align:center">⚪ No Active Events</div>', unsafe_allow_html=True)
        
        with col_b3:
            st.markdown('<div class="hybrid-badge">🔄 HYBRID ANALYSIS</div>', unsafe_allow_html=True)
        
        st.divider()
        
        # Historical Analysis
        st.subheader("📊 Historical Pattern Analysis")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Priority Score", f"{region_data['priority_score']:.2f}",
                     delta="High" if region_data['priority_score'] > 5 else "Normal")
        
        with col2:
            st.metric("Risk Score", f"{region_data['composite_risk_score']:.3f}",
                     delta="Critical" if region_data['composite_risk_score'] > 0.8 else "Moderate")
        
        with col3:
            st.metric("Persistence", f"{int(region_data['persistent_anomaly'])} days",
                     delta="Chronic" if region_data['persistent_anomaly'] > 100 else "Recent")
        
        with col4:
            total_vol = region_anomalies['count'].sum() if len(region_anomalies) > 0 else 0
            st.metric("Total Volume", f"{total_vol:,}")
        
        if len(region_anomalies) > 0:
            with st.expander("📈 Historical Insights", expanded=True):
                monthly_trend = region_anomalies.groupby('month')['count'].sum()
                peak_month = monthly_trend.idxmax() if len(monthly_trend) > 0 else 'N/A'
                
                event_breakdown = region_anomalies['event_type'].value_counts()
                dominant_type = event_breakdown.index[0] if len(event_breakdown) > 0 else 'N/A'
                
                st.markdown(f"""
                - **Peak Activity Month**: {peak_month}
                - **Dominant Issue**: {dominant_type}
                - **Average Daily Risk**: {region_anomalies['risk_score'].mean():.3f}
                - **Total Incidents**: {len(region_anomalies)}
                - **First Detected**: {region_anomalies['date'].min().strftime('%Y-%m-%d')}
                - **Last Detected**: {region_anomalies['date'].max().strftime('%Y-%m-%d')}
                """)
        
        st.divider()
        
        # Real-Time Predictions
        st.subheader("⚡ Real-Time Predictions")
        
        if predictions['total_predictions'] > 0:
            st.success(f"✅ Found {predictions['total_predictions']} upcoming events affecting this region")
            
            # Event type icons
            event_type_icons = {
                'school_admission': '🎒',
                'financial_year': '💰',
                'biometric_milestone': '👶',
                'scheme_deadline': '📋',
                'election': '🗳️'
            }
            
            for event in predictions['predictions']:
                icon = event_type_icons.get(event['event_type'], '📌')
                
                # Urgency status
                urgency_label = {
                    'CRITICAL': '🔴 URGENT',
                    'HIGH': '🟠 HIGH PRIORITY',
                    'MEDIUM': '🟡 UPCOMING',
                    'LOW': '🟢 PLANNED'
                }.get(event['urgency'], '⚪ SCHEDULED')

                with st.expander(
                    f"{icon} {event['event_name']} - {urgency_label}",
                    expanded=(event['urgency'] in ['CRITICAL', 'HIGH'])
                ):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Start Date", event['spike_start'].strftime('%b %d, %Y'))
                        st.metric("Peak Date", event['peak_date'].strftime('%b %d, %Y'))
                    
                    with col2:
                        st.metric("Estimated Volume", f"{event['estimated_volume']:,}")
                        st.metric("Baseline", f"{event['baseline_volume']:,}")
                    
                    with col3:
                        st.metric("Volume Multiplier", f"{event['volume_multiplier']}x")
                        st.metric("Region Factor", f"{event.get('regional_factor', 1.0)}x")
                    
                    st.info(f"**Description:** {event['description']}")
                    st.success(f"**Recommended Action:** {event['recommended_action']}")
                    
                    # Progress bar
                    confidence = event.get('confidence', 0.8)
                    st.progress(confidence, text=f"Prediction Confidence: {confidence:.0%}")
                    
                    # Context
                    if event.get('region_type'):
                        st.caption(f"Region: {event['region_type']} | Priority: {event['priority']} | Starts: {event['spike_start'].strftime('%B %d')}")
        else:
            st.info("✅ No major spikes predicted in next 90 days")
        
        st.divider()
        
        # Regional Intelligence
        st.subheader("🌍 Regional Intelligence")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            region_type = predictions.get('region_type', 'UNKNOWN')
            type_emoji = {'METRO': '🏙️', 'URBAN': '🏘️', 'RURAL': '🌾'}.get(region_type, '📍')
            st.metric("Region Classification", f"{type_emoji} {region_type}")
        
        with col2:
            analysis_id = predictions.get('analysis_id', 'N/A')
            st.metric("Analysis ID", analysis_id)
        
        with col3:
            timestamp = predictions.get('timestamp', 'N/A')
            st.metric("Generated At", timestamp)
        
        # Regional profile
        if predictions.get('region_profile'):
            profile = predictions['region_profile']
            with st.expander("📊 Regional Profile Details", expanded=False):
                st.markdown(f"""
                **Demographic Characteristics:**
                - Population Density: {profile['population_density'].title()}
                - Tech Adoption: {profile['tech_adoption'].title()}
                - Scheme Awareness: {profile['scheme_awareness'].title()}
                
                **Event Multipliers for {region_type}:**
                """)
                for event_type, multiplier in profile['multipliers'].items():
                    st.markdown(f"- {event_type.replace('_', ' ').title()}: **{multiplier}x**")
        
        # Live news context
        if predictions.get('live_context') and predictions['live_context'].get('news_available'):
            st.divider()
            st.subheader("📰 Live News Context")
            
            live_ctx = predictions['live_context']
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("News Mentions", live_ctx.get('articles_found', 0))
            
            with col2:
                alert = live_ctx.get('alert_level', 'LOW')
                alert_emoji = {'HIGH': '🔴', 'MEDIUM': '🟡', 'LOW': '🟢'}.get(alert, '⚪')
                st.metric("Alert Level", f"{alert_emoji} {alert}")
            
            with col3:
                if live_ctx.get('news_boost_applied'):
                    st.metric("News Impact", "+15% boost")
                else:
                    st.metric("News Impact", "Normal")
            
            # Recent articles
            if live_ctx.get('recent_events'):
                with st.expander("Recent News Articles", expanded=False):
                    for article in live_ctx['recent_events']:
                        st.markdown(f"""
                        **[{article['title']}]({article['link']})**  
                        *Source: {article['source']} | Type: {article['event_type'].title()}*  
                        {article['summary']}...
                        """)
                        st.divider()
        
        st.divider()
        
        # Hybrid Decision Recommendations
        st.subheader("🔄 Hybrid Decision Recommendations")
        
        if hasattr(decision_framework, 'evaluate_indicators'):
            indicators = {
                'region': selected_region,
                'volume': region_anomalies['count'].sum() if len(region_anomalies) > 0 else 0,
                'priority_score': region_data['priority_score'],
                'risk_score': region_data['composite_risk_score'],
                'persistence_days': region_data['persistent_anomaly'],
                'upcoming_events': predictions['total_predictions']
            }
            
            decisions = decision_framework.evaluate_indicators(indicators)
            
            for i, decision in enumerate(decisions[:3], 1):
                priority_color = {
                    'CRITICAL': '🔴',
                    'HIGH': '🟠',
                    'MEDIUM': '🟡',
                    'LOW': '🟢'
                }.get(decision['priority'], '⚪')
                
                with st.expander(
                    f"{priority_color} Decision {i}: {decision['action']} [{decision['priority']}]",
                    expanded=(i == 1)
                ):
                    st.markdown(f"**Timeline:** {decision['timeline']}")
                    st.markdown(f"**Rationale:** {decision['rationale']}")
                    
                    # Context indicators
                    if predictions['total_predictions'] > 0:
                        col1, col2 = st.columns(2)
                        with col1:
                            st.warning(f"📊 **Historical Context**  \n{int(region_data['persistent_anomaly'])} days persistence")
                        with col2:
                            st.info(f"⚡ **Real-Time Context**  \n{predictions['total_predictions']} upcoming events")
                    
                    st.markdown("**Required Resources:**")
                    for resource in decision['resources']:
                        st.markdown(f"- {resource}")
    
    else:
        # Historical only view
        st.warning("⚠️ Showing historical analysis only")
        region_data = region_risk[region_risk['region'] == selected_region].iloc[0]
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Priority Score", f"{region_data['priority_score']:.2f}")
        
        with col2:
            st.metric("Risk Score", f"{region_data['composite_risk_score']:.3f}")
        
        with col3:
            st.metric("Persistence", f"{int(region_data['persistent_anomaly'])} days")

# ============================================================
# PAGE 3: HISTORICAL TRENDS
# ============================================================

elif page == "Historical Trends":
    st.title("📊 Historical Trend Analysis")
    st.markdown("**Based on anomaly data from past months**")
    
    # Monthly trends
    st.subheader("Monthly Volume vs Risk Score")
    
    monthly = anomalies.groupby('month_name').agg({
        'count': 'sum',
        'risk_score': 'mean'
    }).reset_index()
    
    # Reorder by calendar month
    month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    monthly['month_name'] = pd.Categorical(monthly['month_name'], categories=month_order, ordered=True)
    monthly = monthly.sort_values('month_name')
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=monthly['month_name'],
        y=monthly['count'],
        name='Update Volume',
        marker_color='lightblue',
        yaxis='y'
    ))
    fig.add_trace(go.Scatter(
        x=monthly['month_name'],
        y=monthly['risk_score'],
        name='Avg Risk Score',
        mode='lines+markers',
        line=dict(color='red', width=3),
        marker=dict(size=8),
        yaxis='y2'
    ))
    
    fig.update_layout(
        title='Monthly Volume vs Risk Score (Historical)',
        yaxis=dict(title='Update Volume', side='left'),
        yaxis2=dict(title='Avg Risk Score', overlaying='y', side='right'),
        hovermode='x unified',
        height=450,
        showlegend=True
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # Event type analysis
    st.subheader("Event Type Distribution")
    
    col1, col2 = st.columns(2)
    
    with col1:
        event_counts = anomalies['event_type'].value_counts()
        
        fig = px.pie(
            values=event_counts.values,
            names=event_counts.index,
            title='Anomalies by Event Type',
            hole=0.3
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        event_risk = anomalies.groupby('event_type')['risk_score'].mean().sort_values(ascending=False)
        
        fig = px.bar(
            x=event_risk.values,
            y=event_risk.index,
            orientation='h',
            title='Average Risk Score by Event Type',
            color=event_risk.values,
            color_continuous_scale='Reds'
        )
        st.plotly_chart(fig, use_container_width=True)

# ============================================================
# PAGE 4: PREDICTIONS
# ============================================================

elif page == "Predictions":
    st.title("📈 Real-Time Predictions")
    st.markdown("**Based on real-world Aadhaar update patterns**")
    
    if not REALTIME_AVAILABLE:
        st.error("⚠️ Real-time prediction modules not available")
        st.stop()
    
    pred_region = st.selectbox(
        "Select Region for Predictions",
        region_risk.sort_values('priority_score', ascending=False)['region'].unique(),
        key='pred'
    )
    
    try:
        with st.spinner("🔍 Analyzing event calendar..."):
            predictions = predictor.get_all_predictions(pred_region, anomalies)
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Predictions", predictions['total_predictions'])
        
        with col2:
            critical = sum(1 for p in predictions['predictions'] if p['urgency'] == 'CRITICAL')
            st.metric("Critical Events", critical)
        
        with col3:
            total_est_volume = sum(p['estimated_volume'] for p in predictions['predictions'])
            st.metric("Est. Total Volume", f"{total_est_volume:,}")
        
        with col4:
            region_type = predictions.get('region_type', 'N/A')
            st.metric("Region Type", region_type)
        
        st.divider()
        
        # Show upcoming predictions
        if predictions.get('predictions'):
            st.subheader("Upcoming Volume Spikes")
            
            # Group by event type
            event_types = {
                'school_admission': '🎒 School Admissions',
                'financial_year': '💰 Financial Year End',
                'biometric_milestone': '👶 Biometric Milestones',
                'scheme_deadline': '📋 Scheme Deadlines',
                'election': '🗳️ Elections'
            }
            
            for event_type, emoji_name in event_types.items():
                type_preds = [p for p in predictions['predictions'] if p['event_type'] == event_type]
                
                if type_preds:
                    st.markdown(f"### {emoji_name}")
                    
                    for pred in type_preds:
                        # Urgency status
                        urgency_label = {
                            'CRITICAL': '🔴 URGENT',
                            'HIGH': '🟠 HIGH PRIORITY',
                            'MEDIUM': '🟡 UPCOMING',
                            'LOW': '🟢 PLANNED'
                        }.get(pred['urgency'], '⚪ SCHEDULED')
                        
                        with st.expander(
                            f"{pred['event_name']} - {urgency_label}",
                            expanded=(pred['urgency'] in ['CRITICAL', 'HIGH'])
                        ):
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.metric("Start Date", pred['spike_start'].strftime('%b %d, %Y'))
                            
                            with col2:
                                st.metric("Estimated Volume", f"{pred['estimated_volume']:,}")
                            
                            with col3:
                                st.metric("Volume Multiplier", f"{pred['volume_multiplier']}x")
                            
                            st.info(f"**Description:** {pred['description']}")
                            st.success(f"**Action:** {pred['recommended_action']}")
                            
                            confidence = pred.get('confidence', 0.8)
                            st.progress(confidence, text=f"Confidence: {confidence:.0%}")
                            
                            # Event period
                            st.caption(f"Event period: {pred['spike_start'].strftime('%B %d')} - {pred['spike_end'].strftime('%B %d, %Y')}")
        else:
            st.success("✅ No major spikes predicted in next 90 days")
        
        st.divider()
        
        # Monthly forecast
        st.subheader("12-Month Volume Forecast")
        
        try:
            months = pd.date_range(datetime.now(), periods=12, freq='MS')
            monthly_multipliers = []
            
            for month in months:
                if hasattr(predictor, 'get_monthly_multiplier'):
                    multiplier = predictor.get_monthly_multiplier(month.month)
                else:
                    peak_months = {3: 2.0, 4: 1.8, 5: 1.6, 6: 1.5}
                    multiplier = peak_months.get(month.month, 1.0)
                
                monthly_multipliers.append({
                    'month': month.strftime('%B %Y'),
                    'multiplier': multiplier,
                    'status': '🔴 Peak' if multiplier > 2.0 else '🟡 High' if multiplier > 1.5 else '🟢 Normal'
                })
            
            monthly_df = pd.DataFrame(monthly_multipliers)
            
            fig = px.bar(
                monthly_df,
                x='month',
                y='multiplier',
                color='multiplier',
                title='Expected Volume Multiplier by Month',
                color_continuous_scale='Reds',
                text='status'
            )
            fig.update_traces(textposition='outside')
            fig.update_layout(xaxis_tickangle=-45, height=450)
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            st.warning(f"Could not generate monthly forecast: {e}")
    
    except Exception as e:
        st.error(f"❌ Error generating predictions: {e}")
        import traceback
        with st.expander("Error Details"):
            st.code(traceback.format_exc())

# ============================================================
# PAGE 5: HYBRID DECISIONS
# ============================================================

elif page == "Hybrid Decisions":
    st.title("🧠 Hybrid Decision Matrix")
    st.markdown("**Intelligent decisions combining historical patterns + real-time events**")
    
    if not REALTIME_AVAILABLE:
        st.error("⚠️ Hybrid mode not available - real-time modules required")
        st.stop()
    
    # Region selection
    dec_region = st.selectbox(
        "Select Region for Decision Analysis",
        region_risk.sort_values('priority_score', ascending=False)['region'].unique(),
        key='dec'
    )
    
    with st.spinner("🧠 Generating hybrid decisions..."):
        # Get data
        predictions = predictor.get_all_predictions(dec_region, anomalies)
        region_data = region_risk[region_risk['region'] == dec_region].iloc[0]
        region_anomalies = anomalies[anomalies['region'] == dec_region]
        
        # Build indicators
        indicators = {
            'region': dec_region,
            'volume': region_anomalies['count'].sum() if len(region_anomalies) > 0 else 0,
            'priority_score': region_data['priority_score'],
            'risk_score': region_data['composite_risk_score'],
            'persistence_days': region_data['persistent_anomaly'],
            'upcoming_events': predictions['total_predictions']
        }
        
        # Get decisions
        decisions = decision_framework.evaluate_indicators(indicators)
    
    # Display decisions
    st.subheader(f"🎯 Recommended Actions for {dec_region}")
    
    for i, decision in enumerate(decisions, 1):
        priority_color = {
            'CRITICAL': '🔴',
            'HIGH': '🟠',
            'MEDIUM': '🟡',
            'LOW': '🟢'
        }.get(decision['priority'], '⚪')
        
        with st.container():
            st.markdown(f"### {priority_color} Decision {i}: {decision['action']}")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**Priority Level:** {decision['priority']}")
                st.markdown(f"**Timeline:** {decision['timeline']}")
                st.markdown(f"**Rationale:** {decision['rationale']}")
            
            with col2:
                # Data sources
                if predictions['total_predictions'] > 0:
                    st.success("📊 Historical Data")
                    st.info("⚡ Real-Time Events")
                    st.warning("🔄 Hybrid Analysis")
                else:
                    st.success("📊 Historical Data")
            
            # Resources
            st.markdown("**Required Resources:**")
            for resource in decision['resources']:
                st.markdown(f"- {resource}")
            
            # Context
            with st.expander("Decision Context"):
                st.markdown(f"""
                **Regional Indicators:**
                - Total Volume: {indicators['volume']:,}
                - Priority Score: {indicators['priority_score']:.2f}
                - Risk Score: {indicators['risk_score']:.3f}
                - Persistence: {int(indicators['persistence_days'])} days
                - Upcoming Events: {indicators['upcoming_events']}
                """)
            
            st.divider()

# ============================================================
# FOOTER
# ============================================================

st.divider()

footer_col1, footer_col2, footer_col3 = st.columns(3)

with footer_col1:
    st.caption(f"📊 Historical Analysis: Jan 10, 2026")

with footer_col2:
    st.caption(f"⚡ Real-Time Update: {datetime.now().strftime('%H:%M:%S')}")

with footer_col3:
    if REALTIME_AVAILABLE:
        st.caption("✅ Hybrid Intelligence System ACTIVE")
    else:
        st.caption("⚠️ Historical Mode Only")
