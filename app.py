import os
import glob
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- 1. PAGE SETUP & CLEAN STYLING ---
st.set_page_config(
    page_title="CampusPulse | Executive Data Story",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    .story-callout {
        background-color: #F8FAFC;
        border-left: 5px solid #2563EB;
        padding: 1rem 1.25rem;
        border-radius: 0.35rem;
        margin-bottom: 1rem;
        color: #0F172A;
    }
    .alert-callout {
        background-color: #FEF2F2;
        border-left: 5px solid #DC2626;
        padding: 1rem 1.25rem;
        border-radius: 0.35rem;
        margin-bottom: 1rem;
        color: #7F1D1D;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. LOAD DATA (AUTO-FINDS EXCEL FILE & CONVERTS YEAR TO STRING) ---
@st.cache_data
def load_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    exact_path = os.path.join(base_dir, "CampusPulse_Student_Dataset.xlsx")

    if os.path.exists(exact_path):
        file_path = exact_path
    else:
        xlsx_files = glob.glob(os.path.join(base_dir, "**", "*.xlsx"), recursive=True)
        if not xlsx_files:
            st.error(f"No Excel (.xlsx) file found. Files in folder: {os.listdir(base_dir)}")
            st.stop()
        file_path = xlsx_files[0]

    survey = pd.read_excel(file_path, sheet_name="Student Survey")
    inv = pd.read_excel(file_path, sheet_name="Annual Investment")
    usage = pd.read_excel(file_path, sheet_name="Service Usage")
    comp = pd.read_excel(file_path, sheet_name="Complaints")
    act = pd.read_excel(file_path, sheet_name="Campus Activities")

    # Convert Academic Year to string so Plotly treats 2025 & 2026 as discrete categories
    for df in [survey, inv, usage, comp, act]:
        df["Academic Year"] = df["Academic Year"].astype(str)

    return survey, inv, usage, comp, act

survey_df, inv_df, usage_df, comp_df, act_df = load_data()

# Helper: High-contrast readable styling (works in both Dark & Light Streamlit themes)
def style_clean_chart(fig, show_legend=True):
    fig.update_layout(
        template="plotly_white",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="sans-serif", size=13, color="#0F172A"),
        title_font=dict(size=16, color="#0F172A"),
        margin=dict(t=65, b=45, l=45, r=30),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title="",
            font=dict(color="#0F172A", size=13)
        )
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="#94A3B8",
        tickfont=dict(color="#0F172A", size=12),
        title_font=dict(color="#0F172A", size=13)
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#E2E8F0",
        zeroline=False,
        linecolor="#94A3B8",
        tickfont=dict(color="#0F172A", size=12),
        title_font=dict(color="#0F172A", size=13)
    )
    fig.update_traces(textfont=dict(color="#0F172A", size=12))
    return fig

# --- 3. SIDEBAR: LIVE Q&A SLICE & DICE ---
st.sidebar.header("🎛️ Live Q&A Controls")
st.sidebar.caption("Filter any student segment during faculty questioning.")

sel_years = st.sidebar.multiselect(
    "Academic Year", sorted(survey_df["Academic Year"].unique()),
    default=sorted(survey_df["Academic Year"].unique())
)
sel_prog = st.sidebar.multiselect(
    "Programme", sorted(survey_df["Programme"].unique()),
    default=sorted(survey_df["Programme"].unique())
)
sel_yos = st.sidebar.multiselect(
    "Year of Study", sorted(survey_df["Year of Study"].unique()),
    default=sorted(survey_df["Year of Study"].unique())
)
sel_res = st.sidebar.multiselect(
    "Residence Type", sorted(survey_df["Residence"].unique()),
    default=sorted(survey_df["Residence"].unique())
)

f_survey = survey_df[
    (survey_df["Academic Year"].isin(sel_years)) &
    (survey_df["Programme"].isin(sel_prog)) &
    (survey_df["Year of Study"].isin(sel_yos)) &
    (survey_df["Residence"].isin(sel_res))
]
f_inv = inv_df[inv_df["Academic Year"].isin(sel_years)]
f_usage = usage_df[usage_df["Academic Year"].isin(sel_years)]
f_comp = comp_df[comp_df["Academic Year"].isin(sel_years)]
f_act = act_df[act_df["Academic Year"].isin(sel_years)]

if f_survey.empty:
    st.warning("No student records match your current filter combination. Reset filters in the sidebar.")
    st.stop()

# --- 4. EXECUTIVE HOOK & HEADLINE KPIS ---
st.title("📊 CampusPulse: The ₹126 Lakh Investment Paradox")
st.markdown(
    "**Prepared for the Institute Director** | *Budget rose 41% in 2026, yet Overall Satisfaction stalled at 3.21/5. "
    "Here is where our money worked, where it failed, and how to reallocate it.*"
)

def kpi_calc(df, col):
    if "2025" in df["Academic Year"].values and "2026" in df["Academic Year"].values:
        v25 = df[df["Academic Year"] == "2025"][col].mean()
        v26 = df[df["Academic Year"] == "2026"][col].mean()
        return f"{v26:.2f} / 5", f"{v26 - v25:+.2f} vs 2025"
    return f"{df[col].mean():.2f} / 5", None

sat_v, sat_d = kpi_calc(f_survey, "Overall Satisfaction")
plc_v, plc_d = kpi_calc(f_survey, "Placement Confidence")
str_v, str_d = kpi_calc(f_survey, "Stress Level")
bel_v, bel_d = kpi_calc(f_survey, "Sense of Belonging")

inv25 = f_inv[f_inv["Academic Year"] == "2025"]["Annual Investment (INR lakh)"].sum()
inv26 = f_inv[f_inv["Academic Year"] == "2026"]["Annual Investment (INR lakh)"].sum()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Annual Budget", f"₹{inv26}L" if inv26 > 0 else f"₹{inv25}L", f"+₹{inv26-inv25}L (+41%)" if (inv25 > 0 and inv26 > 0) else None)
k2.metric("Overall Satisfaction", sat_v, sat_d, delta_color="off")
k3.metric("Placement Confidence", plc_v, plc_d)
k4.metric("Student Stress Level", str_v, str_d, delta_color="inverse")
k5.metric("Sense of Belonging", bel_v, bel_d)

st.markdown("---")

# --- 5. THREE-ACT DATA STORYTELLING TABS ---
act1, act2, act3, act4 = st.tabs([
    "Act 1: The Spending Paradox",
    "Act 2: The Hidden Crisis (MBA & Commuters)",
    "Act 3: Operational Bottlenecks",
    "Act 4: Executive Action Plan"
])

# === ACT 1 ===
with act1:
    st.markdown(
        '<div class="story-callout"><b>The Big Picture:</b> Not all investments created equal value. '
        '<b>Campus Wi-Fi (+₹23L)</b> delivered a clear satisfaction boost (+0.32 pts) and cut complaints by 38%. '
        'Meanwhile, <b>Library (+₹48L)</b> absorbed 38% of all new funding, yet satisfaction slipped and daily footfall fell.</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        inv_order = inv_df[inv_df["Academic Year"] == "2026"].sort_values("Annual Investment (INR lakh)", ascending=True)["Service Area"]
        fig_inv = px.bar(
            f_inv,
            y="Service Area",
            x="Annual Investment (INR lakh)",
            color="Academic Year",
            barmode="group",
            orientation="h",
            text="Annual Investment (INR lakh)",
            category_orders={"Service Area": list(inv_order), "Academic Year": ["2025", "2026"]},
            color_discrete_map={"2025": "#94A3B8", "2026": "#2563EB"},
            title="Library & Teaching Absorbed the Most Capital in 2026"
        )
        fig_inv.update_traces(texttemplate="₹%{text}L", textposition="outside")
        fig_inv.update_xaxes(range=[0, 140], title="Annual Investment (INR Lakh)")
        fig_inv.update_yaxes(title="")
        st.plotly_chart(style_clean_chart(fig_inv), use_container_width=True)

    with col2:
        rating_cols = [
            "Teaching Rating", "Placement Support Rating", "Campus Wi-Fi Rating",
            "Library Rating", "Cafeteria Rating", "Student Clubs Rating", "Administration Rating"
        ]
        m_rat = f_survey.melt(id_vars=["Academic Year"], value_vars=rating_cols, var_name="Service", value_name="Score")
        m_rat["Service"] = m_rat["Service"].str.replace(" Rating", "")
        avg_rat = m_rat.groupby(["Service", "Academic Year"])["Score"].mean().reset_index()

        fig_rat = px.bar(
            avg_rat,
            y="Service",
            x="Score",
            color="Academic Year",
            barmode="group",
            orientation="h",
            text="Score",
            category_orders={"Service": list(inv_order), "Academic Year": ["2025", "2026"]},
            color_discrete_map={"2025": "#94A3B8", "2026": "#0D9488"},
            title="Wi-Fi Ratings Jumped (+0.32), While Placement Crashed (-0.38)"
        )
        fig_rat.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig_rat.update_xaxes(range=[0, 4.6], title="Mean Rating (1–5 Scale)")
        fig_rat.update_yaxes(title="")
        st.plotly_chart(style_clean_chart(fig_rat), use_container_width=True)

    st.subheader("Proof in Facility Usage: Digital Demand Surged While Physical Library Visits Fell")
    u_sub = f_usage[f_usage["Service Area"].isin(["Library", "Campus Wi-Fi", "Student Clubs"])]
    u_agg = u_sub.groupby(["Service Area", "Usage Metric", "Academic Year"])["Value"].mean().reset_index()
    u_agg["Label"] = u_agg["Service Area"] + "<br>(" + u_agg["Usage Metric"] + ")"

    fig_u_comp = px.bar(
        u_agg,
        x="Label",
        y="Value",
        color="Academic Year",
        barmode="group",
        text="Value",
        category_orders={"Academic Year": ["2025", "2026"]},
        color_discrete_map={"2025": "#94A3B8", "2026": "#2563EB"},
        title="Wi-Fi (+32%) & Clubs (+51%) Boomed; Physical Library Visits Fell (-12.5%)"
    )
    fig_u_comp.update_traces(texttemplate="%{text:.0f}", textposition="outside")
    fig_u_comp.update_xaxes(title="")
    fig_u_comp.update_yaxes(range=[0, 1180], title="Average Usage Count")
    st.plotly_chart(style_clean_chart(fig_u_comp), use_container_width=True)

# === ACT 2 ===
with act2:
    st.markdown(
        '<div class="alert-callout"><b>The Human Cost Behind Flat Averages:</b> Overall satisfaction looks stable at 3.21 only because '
        'gains in Wi-Fi and Clubs masked two acute pain points: <b>MBA Placement Confidence collapsed (3.50 → 3.02)</b>, '
        'and <b>Commuter Stress hit an alarming 3.85 / 5</b>.</div>',
        unsafe_allow_html=True
    )

    c_left, c_right = st.columns(2)

    with c_left:
        prog_df = f_survey.groupby(["Programme", "Academic Year"])["Placement Confidence"].mean().reset_index()
        fig_mba = px.bar(
            prog_df,
            x="Programme",
            y="Placement Confidence",
            color="Academic Year",
            barmode="group",
            text="Placement Confidence",
            category_orders={"Academic Year": ["2025", "2026"]},
            color_discrete_map={"2025": "#94A3B8", "2026": "#DC2626"},
            title="MBA Placement Confidence Dropped
