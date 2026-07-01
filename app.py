import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

# 1. UI Configuration
st.set_page_config(page_title="Behavioral Intelligence Engine", layout="wide", initial_sidebar_state="expanded")

# --- CUSTOM CSS INJECTION ---
st.markdown("""
<style>
    /* Hide default Streamlit components */
    header {visibility: hidden;}
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display:none;}
    
    /* Backgrounds */
    .stApp { background-color: #000000; }
    [data-testid="stSidebar"] { background-color: #050505; border-right: 1px solid #111111; }
    
    /* Typography */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    h1, h2, h3, h4, h5, h6 { color: #FFFFFF !important; font-weight: 600 !important; }
    p, span, label { color: #A0A0A0; }
    
    /* Metrics */
    [data-testid="stMetricValue"] { color: #FFFFFF !important; font-weight: 800; font-size: 2rem;}
    [data-testid="stMetricLabel"] { color: #888888 !important; text-transform: uppercase; font-size: 0.8rem; letter-spacing: 1px;}
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { background-color: transparent; gap: 20px;}
    .stTabs [data-baseweb="tab"] { color: #888888; font-weight: 600; }
    .stTabs [data-baseweb="tab"][aria-selected="true"] { color: #00FFAA; border-bottom: 2px solid #00FFAA; }
    
    /* Custom Title matching the image aesthetic */
    .hero-title {
        font-size: 3.5rem;
        font-weight: 800;
        color: #FFFFFF;
        line-height: 1.1;
        margin-bottom: 1rem;
    }
    .hero-subtitle {
        font-size: 1.1rem;
        color: #888888;
        font-weight: 300;
        margin-bottom: 2rem;
        max-width: 800px;
    }
    .neon-green { color: #00FFAA; }
    .alert-red { color: #FF3D00; }
</style>
""", unsafe_allow_html=True)

# --- DB CONNECTION ---
@st.cache_data
def load_data(query):
    conn = sqlite3.connect('analytics_engine.db')
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

df_master = load_data("SELECT * FROM vw_employee_master")
df_nlp = load_data("SELECT * FROM pulse_surveys_nlp")
df_osint = load_data("SELECT * FROM market_osint")

# --- SIDEBAR ---
st.sidebar.title("Filters")
st.sidebar.markdown("---")
roles = ["All Roles"] + list(df_master['Job_Role'].unique())
selected_role = st.sidebar.selectbox("Job Role", roles)

if selected_role != "All Roles":
    df_master = df_master[df_master['Job_Role'] == selected_role]
    df_nlp = df_nlp[df_nlp['Employee_ID'].isin(df_master['Employee_ID'])]

# --- MAIN HEADER ---
st.markdown("""
<div class="hero-title">
    Stop Bleeding <span class="neon-green">Talent</span> You Didn't Know You <span class="alert-red">Had.</span>
</div>
<div class="hero-subtitle">
    This platform merges financial TCO modeling, biometric EDA, and NLP sentiment analysis to identify and retain your most valuable engineering talent. Watching thousands of dollars vanish in turnover costs should make you uncomfortable.
</div>
""", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Employees", f"{len(df_master)}")
col2.metric("Attrition Rate", f"{round(len(df_master[df_master['Attrition_Status'] == 'Left']) / len(df_master) * 100, 1)}%")
col3.metric("Avg Wellness", f"{round(df_master['Avg_Physical_Wellness_Score'].mean(), 1)}")
col4.metric("Organization KPI", f"{round(df_master['Avg_KPI_Score'].mean(), 1)}")

st.markdown("<br>", unsafe_allow_html=True)

# --- PLOTLY HELPER ---
def apply_dark_theme(fig):
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Inter, sans-serif", color='#FFFFFF'),
        xaxis=dict(showgrid=True, gridcolor='#1A1A1A', zerolinecolor='#1A1A1A', title_font=dict(color='#888888')),
        yaxis=dict(showgrid=True, gridcolor='#1A1A1A', zerolinecolor='#1A1A1A', title_font=dict(color='#888888')),
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(font=dict(color='#888888'))
    )
    return fig

COLOR_MAP = {"Left": "#FF3D00", "Stayed": "#00FFAA"}

# --- TABS ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Cohort & Retention", 
    "TCO & ROI", 
    "Sentiment & NLP", 
    "Biometric & Performance", 
    "Talent OSINT"
])

# 1. Cohort & Retention
with tab1:
    colA, colB = st.columns(2)
    with colA:
        fig1 = px.scatter(
            df_master, x="Avg_BICS_Mastery", y="Avg_CALP_Mastery", 
            color="Attrition_Status", color_discrete_map=COLOR_MAP,
            opacity=0.7, title="Skill Mastery Velocity (BICS vs CALP)"
        )
        st.plotly_chart(apply_dark_theme(fig1), use_container_width=True)
    with colB:
        fig2 = px.histogram(
            df_master, x="Avg_Hours_Worked_Per_Month", color="Attrition_Status",
            barmode="overlay", nbins=30, color_discrete_map=COLOR_MAP,
            title="Burnout Distribution (Hours vs Attrition)"
        )
        st.plotly_chart(apply_dark_theme(fig2), use_container_width=True)

# 2. TCO & ROI
with tab2:
    colA, colB = st.columns([1, 2])
    with colA:
        st.markdown("<h4 style='color:#FFF;'>Financial Inputs</h4>", unsafe_allow_html=True)
        replace_cost = st.slider("Cost to Replace Employee ($)", 15000, 150000, 45000, 5000)
        upskill_rate = st.slider("Internal Upskilling Rate ($/hr)", 20, 200, 65, 5)
        
    with colB:
        df_master['Upskill_Cost_Total'] = df_master['Total_Training_Hours'] * upskill_rate
        df_master['ROI_Delta'] = replace_cost - df_master['Upskill_Cost_Total']
        
        fig3 = px.histogram(
            df_master, x="ROI_Delta", nbins=40, 
            color_discrete_sequence=["#00FFAA"],
            title="ROI Distribution (Replacement vs Upskill Cost)"
        )
        fig3.add_vline(x=0, line_dash="dash", line_color="#FF3D00")
        st.plotly_chart(apply_dark_theme(fig3), use_container_width=True)

# 3. Sentiment & NLP
with tab3:
    df_nlp_joined = pd.merge(df_nlp, df_master[['Employee_ID', 'Job_Role']], on='Employee_ID', how='inner')
    colA, colB = st.columns(2)
    with colA:
        fig4 = px.box(
            df_nlp_joined, x="Attrition_Status", y="NLP_Sentiment_Score", 
            color="Attrition_Status", color_discrete_map=COLOR_MAP,
            points="all", title="NLP Sentiment Polarity by Attrition"
        )
        st.plotly_chart(apply_dark_theme(fig4), use_container_width=True)
        
    with colB:
        avg_sent_role = df_nlp_joined.groupby('Job_Role')['NLP_Sentiment_Score'].mean().reset_index()
        fig5 = px.bar(
            avg_sent_role, x="NLP_Sentiment_Score", y="Job_Role", orientation='h',
            color="NLP_Sentiment_Score", color_continuous_scale=["#FF3D00", "#00FFAA"],
            title="Avg Sentiment by Role"
        )
        st.plotly_chart(apply_dark_theme(fig5), use_container_width=True)

# 4. Biometric & Performance EDA
with tab4:
    fig6 = px.scatter(
        df_master, x="Avg_Physical_Wellness_Score", y="Avg_KPI_Score", 
        color="Avg_Hours_Worked_Per_Month", size="Final_Salary", 
        hover_name="Job_Role", color_continuous_scale=["#00FFAA", "#FF3D00"],
        title="Wellness vs KPIs (Color: Work Hours | Size: Salary)"
    )
    st.plotly_chart(apply_dark_theme(fig6), use_container_width=True)

# 5. Talent OSINT
with tab5:
    internal_salary = df_master.groupby('Job_Role')['Final_Salary'].mean().reset_index()
    internal_salary.rename(columns={'Final_Salary': 'Internal_Average'}, inplace=True)
    osint_merged = pd.merge(df_osint, internal_salary, on='Job_Role', how='inner')
    
    osint_melted = osint_merged.melt(id_vars=['Job_Role'], value_vars=['Internal_Average', 'Market_Avg_Salary', 'Market_Max_Salary'], 
                                     var_name='Salary_Type', value_name='Amount')
    
    fig7 = px.bar(
        osint_melted, x="Job_Role", y="Amount", color="Salary_Type", barmode="group",
        color_discrete_sequence=["#1A1A1A", "#00FFAA", "#FF3D00"],
        title="Market OSINT vs Internal Salary"
    )
    st.plotly_chart(apply_dark_theme(fig7), use_container_width=True)
    
    st.markdown("<h4 style='color:#FFF; margin-top:2rem;'>Critical Flight-Risk Alerts</h4>", unsafe_allow_html=True)
    flight_risk_df = df_master[(df_master['Attrition_Status'] == 'Stayed') & (df_master['Avg_Physical_Wellness_Score'] < 60) & (df_master['Avg_Hours_Worked_Per_Month'] > 180)]
    st.dataframe(flight_risk_df[['Employee_ID', 'Name', 'Job_Role', 'Final_Salary', 'Avg_Hours_Worked_Per_Month', 'Avg_Physical_Wellness_Score']], use_container_width=True)
