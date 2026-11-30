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

# Custom CSS for clean typography, callout boxes, and clutter-free KPI cards
st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    .story-callout {
        background-color: #F8FAFC;
        border-left: 5px solid #2563EB;
        padding: 1rem 1.25rem;
        border-radius: 0.35rem;
        margin-bottom: 1rem;
        color: #1E293B;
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

# --- 2. LOAD DATA ---
@st.cache_data
def load_data():
    file_path = "CampusPulse_Student_Dataset.xlsx"
    survey = pd.read_excel(file_path, sheet_name="Student Survey")
    inv = pd.read_excel(file_path, sheet_name="Annual Investment")
    usage = pd.read_excel(file_path, sheet_name="Service Usage")
    comp = pd.read_excel(file_path, sheet_name="Complaints")
    act = pd.read_excel(file_path, sheet_name="Campus Activities")
    return survey, inv, usage, comp, act

survey_df, inv_df, usage_df, comp_df, act_df = load_data()

# Helper to declutter Plotly charts (Storytelling with Data best practice)
def style_clean_chart(fig, show_legend=True):
    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family="sans-serif", size=13, color="#334155"),
        title_font=dict(size=16, color="#0F172A"),
        margin=dict(t=55, b=30, l=20, r=20),
        showlegend=show_legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title="")
    )
    fig.update_xaxes(showgrid=False, linecolor="#CBD5E1")
    fig.update_yaxes(showgrid=True, gridcolor="#F1F5F9", zeroline=False)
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

# Filter datasets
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

# Calculate 2025 vs 2026 KPI Deltas
def kpi_calc(df, col):
    if 2025 in df["Academic Year"].values and 2026 in df["Academic Year"].values:
        v25 = df[df["Academic Year"] == 2025][col].mean()
        v26 = df[df["Academic Year"] == 2026][col].mean()
        return f"{v26:.2f} / 5", f"{v26 - v25:+.2f} vs 2025"
    return f"{df[col].mean():.2f} / 5", None

sat_v, sat_d = kpi_calc(f_survey, "Overall Satisfaction")
plc_v, plc_d = kpi_calc(f_survey, "Placement Confidence")
str_v, str_d = kpi_calc(f_survey, "Stress Level")
bel_v, bel_d = kpi_calc(f_survey, "Sense of Belonging")

inv25 = f_inv[f_inv["Academic Year"] == 2025]["Annual Investment (INR lakh)"].sum()
inv26 = f_inv[f_inv["Academic Year"] == 2026]["Annual Investment (INR lakh)"].sum()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Annual Budget", f"₹{inv26}L" if inv26 > 0 else f"₹{inv25}L", f"+₹{inv26-inv25}L (+41%)" if (inv25>0 and inv26>0) else None)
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

# ==============================================================================
# ACT 1: THE SETUP — WHERE DID THE MONEY GO VS. WHAT IMPROVED?
# ==============================================================================
with act1:
    st.markdown(
        '<div class="story-callout"><b>The Big Picture:</b> Not all investments created equal value. '
        '<b>Campus Wi-Fi (+₹23L)</b> delivered a clear satisfaction boost (+0.32 pts) and cut complaints by 38%. '
        'Meanwhile, <b>Library (+₹48L)</b> absorbed 38% of all new funding, yet satisfaction slipped and daily footfall fell.</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        # Sort by 2026 investment descending for clean visual hierarchy
        inv_order = inv_df[inv_df["Academic Year"] == 2026].sort_values("Annual Investment (INR lakh)", ascending=True)["Service Area"]
        fig_inv = px.bar(
            f_inv,
            y="Service Area",
            x="Annual Investment (INR lakh)",
            color="Academic Year",
            barmode="group",
            orientation="h",
            text="Annual Investment (INR lakh)",
            category_orders={"Service Area": list(inv_order)},
            color_discrete_map={2025: "#CBD5E1", 2026: "#2563EB"},
            title="Library & Teaching Absorbed the Most Capital in 2026 (INR Lakh)"
        )
        fig_inv.update_traces(texttemplate="₹%{text}L", textposition="outside")
        fig_inv.update_xaxes(range=[0, 140], visible=False)
        fig_inv.update_yaxes(title="")
        st.plotly_chart(style_clean_chart(fig_inv), use_container_width=True)

    with col2:
        # Dumbbell / Slope comparison of 2025 vs 2026 Ratings
        rating_cols = [
            "Teaching Rating", "Placement Support Rating", "Campus Wi-Fi Rating",
            "Library Rating", "Cafeteria Rating", "Student Clubs Rating", "Administration Rating"
        ]
        m_rat = f_survey.melt(id_vars=["Academic Year"], value_vars=rating_cols, var_name="Service", value_name="Score")
        m_rat["Service"] = m_rat["Service"].str.replace(" Rating", "")
        avg_rat = m_rat.groupby(["Service", "Academic Year"])["Score"].mean().reset_index()

        # Highlight biggest winner (Wi-Fi) and biggest loser (Placement Support)
        fig_rat = px.bar(
            avg_rat,
            y="Service",
            x="Score",
            color="Academic Year",
            barmode="group",
            orientation="h",
            text="Score",
            category_orders={"Service": list(inv_order)},
            color_discrete_map={2025: "#CBD5E1", 2026: "#0D9488"},
            title="Wi-Fi Ratings Jumped (+0.32), While Placement Crashed (-0.38)"
        )
        fig_rat.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig_rat.update_xaxes(range=[0, 4.5], visible=False)
        fig_rat.update_yaxes(title="")
        st.plotly_chart(style_clean_chart(fig_rat), use_container_width=True)

    # Usage proof: Library footfall vs Wi-Fi usage
    st.subheader("Proof in Facility Usage: Digital Demand Surged While Physical Library Visits Fell")
    u_sub = f_usage[f_usage["Service Area"].isin(["Library", "Campus Wi-Fi", "Student Clubs"])]
    u_agg = u_sub.groupby(["Service Area", "Usage Metric", "Academic Year"])["Value"].mean().reset_index()
    u_agg["Label"] = u_agg["Service Area"] + " (" + u_agg["Usage Metric"] + ")"

    fig_u_comp = px.bar(
        u_agg,
        x="Label",
        y="Value",
        color="Academic Year",
        barmode="group",
        text="Value",
        color_discrete_map={2025: "#CBD5E1", 2026: "#2563EB"},
        title="Average Daily/Monthly Usage: Wi-Fi (+32%) & Clubs (+51%) Boomed; Library Visits Fell (-12.5%)"
    )
    fig_u_comp.update_traces(texttemplate="%{text:.0f}", textposition="outside")
    fig_u_comp.update_xaxes(title="")
    fig_u_comp.update_yaxes(range=[0, 1150], visible=False)
    st.plotly_chart(style_clean_chart(fig_u_comp), use_container_width=True)

# ==============================================================================
# ACT 2: THE CONFLICT — WHO IS STRUGGLING MOST?
# ==============================================================================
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
            color_discrete_map={2025: "#CBD5E1", 2026: "#DC2626"},
            title="MBA Placement Confidence Dropped Twice as Fast as BBA (-0.48 pts)"
        )
        fig_mba.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig_mba.update_yaxes(range=[0, 4.3], visible=False)
        fig_mba.update_xaxes(title="")
        st.plotly_chart(style_clean_chart(fig_mba), use_container_width=True)

    with c_right:
        res_df = f_survey.groupby(["Residence", "Academic Year"])[["Stress Level", "Sense of Belonging"]].mean().reset_index()
        fig_comm = px.bar(
            res_df,
            x="Residence",
            y="Stress Level",
            color="Academic Year",
            barmode="group",
            text="Stress Level",
            color_discrete_map={2025: "#CBD5E1", 2026: "#D97706"},
            title="Commuters Experience Significantly Higher Stress Than Hostellers (3.85 vs 3.62)"
        )
        fig_comm.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig_comm.update_yaxes(range=[0, 4.5], visible=False)
        fig_comm.update_xaxes(title="")
        st.plotly_chart(style_clean_chart(fig_comm), use_container_width=True)

    # What actually drives Overall Satisfaction? (Correlation visual)
    st.subheader("What Actually Drives Student Satisfaction?")
    st.caption("Correlation with Overall Satisfaction (2026 Survey) — Belonging & daily touchpoints matter 7x more than raw placement confidence.")
    
    drivers = [
        "Sense of Belonging", "Cafeteria Rating", "Campus Wi-Fi Rating",
        "Placement Support Rating", "Library Rating", "Student Clubs Rating",
        "Teaching Rating", "Administration Rating"
    ]
    corr_vals = f_survey[drivers + ["Overall Satisfaction"]].corr()["Overall Satisfaction"].drop("Overall Satisfaction").sort_values(ascending=True)
    corr_df = pd.DataFrame({"Driver": corr_vals.index.str.replace(" Rating", ""), "Correlation": corr_vals.values})
    corr_df["Color"] = ["#2563EB" if x >= 0.20 else "#94A3B8" for x in corr_df["Correlation"]]

    fig_corr = go.Figure(go.Bar(
        x=corr_df["Correlation"],
        y=corr_df["Driver"],
        orientation="h",
        marker_color=corr_df["Color"],
        text=corr_df["Correlation"].round(2),
        textposition="outside"
    ))
    fig_corr.update_layout(title="Sense of Belonging Is the #1 Driver of Overall Satisfaction")
    fig_corr.update_xaxes(range=[0, 0.42], visible=False)
    st.plotly_chart(style_clean_chart(fig_corr, show_legend=False), use_container_width=True)

# ==============================================================================
# ACT 3: ROOT CAUSE — OPERATIONAL BOTTLENECKS & SERVICE DELAYS
# ==============================================================================
with act3:
    st.markdown(
        '<div class="story-callout"><b>Why Did Placement & Admin Ratings Drop Despite Higher Budgets?</b> '
        'Throwing money at staff or events didn’t fix process delays. In 2026, <b>Administration resolution times stretched to 84.7 hours</b> '
        'and <b>Placement Support delays hit 71.9 hours</b>—creating frustration at the exact moment students needed fast answers.</div>',
        unsafe_allow_html=True
    )

    # Summary comparison of Resolution Times across all services (2025 vs 2026)
    comp_summary = f_comp.groupby(["Service Area", "Academic Year"])[["Complaint Count", "Mean Resolution Time (hours)"]].mean().reset_index()
    
    c1, c2 = st.columns(2)
    with c1:
        res_order = comp_summary[comp_summary["Academic Year"] == 2026].sort_values("Mean Resolution Time (hours)", ascending=True)["Service Area"]
        fig_res_time = px.bar(
            comp_summary,
            y="Service Area",
            x="Mean Resolution Time (hours)",
            color="Academic Year",
            barmode="group",
            orientation="h",
            text="Mean Resolution Time (hours)",
            category_orders={"Service Area": list(res_order)},
            color_discrete_map={2025: "#CBD5E1", 2026: "#DC2626"},
            title="Admin (85h) & Placement (72h) Take 3+ Days to Resolve Issues"
        )
        fig_res_time.update_traces(texttemplate="%{text:.1f}h", textposition="outside")
        fig_res_time.update_xaxes(range=[0, 100], visible=False)
        fig_res_time.update_yaxes(title="")
        st.plotly_chart(style_clean_chart(fig_res_time), use_container_width=True)

    with c2:
        fig_comp_cnt = px.bar(
            comp_summary,
            y="Service Area",
            x="Complaint Count",
            color="Academic Year",
            barmode="group",
            orientation="h",
            text="Complaint Count",
            category_orders={"Service Area": list(res_order)},
            color_discrete_map={2025: "#CBD5E1", 2026: "#D97706"},
            title="Wi-Fi Complaints Fell 38%, While Admin (+23%) & Placement (+31%) Rose"
        )
        fig_comp_cnt.update_traces(texttemplate="%{text:.1f}/mo", textposition="outside")
        fig_comp_cnt.update_xaxes(range=[0, 75], visible=False)
        fig_comp_cnt.update_yaxes(title="")
        st.plotly_chart(style_clean_chart(fig_comp_cnt), use_container_width=True)

    # Interactive Drill-Down for Live Faculty Q&A
    st.subheader("🔍 Interactive Service Drill-Down (For Live Q&A)")
    chosen_svc = st.selectbox(
        "Select any service area to inspect monthly complaint & resolution trends:",
        sorted(comp_df["Service Area"].unique()),
        index=5
    )
    svc_df = f_comp[f_comp["Service Area"] == chosen_svc]
    fig_line = px.line(
        svc_df,
        x="Month",
        y=["Complaint Count", "Mean Resolution Time (hours)"],
        markers=True,
        color_discrete_map={"Complaint Count": "#2563EB", "Mean Resolution Time (hours)": "#DC2626"},
        title=f"{chosen_svc}: Monthly Trend of Complaints vs. Resolution Delay (2025–2026)"
    )
    fig_line.update_xaxes(title="")
    fig_line.update_yaxes(title="Count / Hours")
    st.plotly_chart(style_clean_chart(fig_line), use_container_width=True)

# ==============================================================================
# ACT 4: RESOLUTION — DATA-DRIVEN RECOMMENDATIONS
# ==============================================================================
with act4:
    st.subheader("Four High-Impact Moves for Academic Year 2027")
    st.markdown("Every recommendation below is directly backed by our 2025–2026 dataset and requires **zero net budget increase**—funded by reallocating underperforming Library capex.")

    r1, r2 = st.columns(2)
    with r1:
        st.markdown("""
        #### 1. Fix the MBA Placement Funnel
        * **Evidence:** MBA Placement Confidence dropped **0.48 points** (3.50 → 3.02), even as monthly counselling visits rose **32%** (192 → 254).
        * **Action:** Shift Placement funds from generic workshops to **1-on-1 recruiter mock interviews** and enforce a **24-hour SLA** on student placement queries (down from 71.9 hrs).

        #### 2. Reallocate ₹25L from Physical Library Capex
        * **Evidence:** Library got the largest budget hike (**+₹48L**, up 69%), yet daily visits fell **12.5%** (313 → 274) and ratings slipped.
        * **Action:** Freeze physical library expansion; redirect **₹25L** into remote digital research access and commuter-friendly study pods.
        """)

    with r2:
        st.markdown("""
        #### 3. Target Commuter Belonging & Well-Being
        * **Evidence:** **Sense of Belonging** is the #1 driver of Overall Satisfaction ($r = 0.35$), yet Commuters score lower (**3.26 vs. 3.59**) and report peak stress (**3.85**).
        * **Action:** Move 50% of Student Club & Well-being events into **midday campus slots (12 PM – 4 PM)** so commuters can participate before heading home.

        #### 4. Automate Routine Admin Requests
        * **Evidence:** Administration complaints rose **23%** and mean resolution slowed to **84.7 hours** (3.5 days).
        * **Action:** Digitize routine paperwork (transcripts, bonafide letters, fee receipts) via a self-service portal to cut resolution time under 12 hours.
        """)
