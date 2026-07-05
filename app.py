import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import json
from sec_crawler import get_recent_10k_filings
from sec_parser import extract_risk_factors
from analyzer import run_risk_analysis
from sample_data import SAMPLES

# Page configuration
st.set_page_config(
    page_title="SEC Filing Risk-Shift Auditor",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling Injection
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

.title-container {
    background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
    padding: 30px;
    border-radius: 16px;
    margin-bottom: 25px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
    color: white;
}

.app-title {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 2.8rem;
    margin: 0;
}

.app-subtitle {
    font-size: 1.15rem;
    opacity: 0.9;
    margin-top: 5px;
    margin-bottom: 0;
}

/* Card components */
.stat-card {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 20px;
    text-align: center;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
    transition: transform 0.25s ease, border-color 0.25s ease;
}
.stat-card:hover {
    transform: translateY(-3px);
    border-color: rgba(30, 82, 152, 0.3);
    box-shadow: 0 10px 20px rgba(30, 82, 152, 0.1);
}
.stat-val {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.2rem;
    font-weight: 700;
    color: #2a5298;
}
.stat-lbl {
    font-size: 0.85rem;
    color: #718096;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    font-weight: 600;
}

/* Badges styling */
.badge {
    padding: 4px 10px;
    border-radius: 4px;
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
}
.badge-critical { background-color: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.3); }
.badge-high { background-color: rgba(249, 115, 22, 0.15); color: #f97316; border: 1px solid rgba(249, 115, 22, 0.3); }
.badge-medium { background-color: rgba(234, 179, 8, 0.15); color: #eab308; border: 1px solid rgba(234, 179, 8, 0.3); }
.badge-low { background-color: rgba(59, 130, 246, 0.15); color: #3b82f6; border: 1px solid rgba(59, 130, 246, 0.3); }

.badge-new { background-color: rgba(16, 185, 129, 0.15); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.3); }
.badge-escalated { background-color: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.3); }
.badge-deescalated { background-color: rgba(59, 130, 246, 0.15); color: #3b82f6; border: 1px solid rgba(59, 130, 246, 0.3); }
.badge-wording { background-color: rgba(139, 92, 246, 0.15); color: #8b5cf6; border: 1px solid rgba(139, 92, 246, 0.3); }

/* Diff boxes */
.diff-box {
    padding: 15px;
    border-radius: 8px;
    font-family: monospace;
    font-size: 0.9rem;
    margin-bottom: 10px;
    overflow-x: auto;
}
.diff-prev {
    background-color: rgba(239, 68, 68, 0.05);
    border-left: 4px solid #ef4444;
    color: #c53030;
}
.diff-curr {
    background-color: rgba(16, 185, 129, 0.05);
    border-left: 4px solid #10b981;
    color: #22543d;
}
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if "audit_result" not in st.session_state:
    st.session_state.audit_result = None
if "current_ticker" not in st.session_state:
    st.session_state.current_ticker = ""
if "current_years" not in st.session_state:
    st.session_state.current_years = ("", "")
if "raw_prev_text" not in st.session_state:
    st.session_state.raw_prev_text = ""
if "raw_curr_text" not in st.session_state:
    st.session_state.raw_curr_text = ""

# Sidebar Layout
with st.sidebar:
    st.title("⚖️ SEC Risk Auditor")
    st.markdown("---")
    
    # Select Source Mode
    mode = st.radio(
        "Data Source Mode",
        ["Use Pre-cached Sample (Recommended)", "Fetch Live from SEC EDGAR"],
        index=0
    )
    
    selected_model = st.selectbox(
        "Active Gemini Model",
        ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash"],
        index=0
    )
    
    st.markdown("---")
    
    if mode == "Use Pre-cached Sample (Recommended)":
        ticker_choice = st.selectbox(
            "Select Sample Company",
            ["AAPL (Apple Inc.)", "TSLA (Tesla Inc.)"],
            index=0
        )
        ticker = ticker_choice.split()[0]
    else:
        ticker = st.text_input("Enter Company Ticker (e.g. NVDA, MSFT, AMZN)", value="NVDA").strip().upper()
        email_input = st.text_input("SEC User-Agent Email (Required)", value="ishita.developer@example.com")
        if email_input:
            os.environ["SEC_USER_EMAIL"] = email_input
            
    st.markdown("---")
    st.markdown("### 🔍 About the Project")
    st.write("This app compares the **Item 1A (Risk Factors)** section of a company's two most recent 10-K filings. It isolates wording changes and feeds them to Gemini to map shifts in management disclosures.")

# Main Header
st.markdown("""
<div class="title-container">
    <div class="app-title">SEC Filing Risk-Shift Auditor</div>
    <div class="app-subtitle">Forensic text-mining tool to audit shifts and hidden changes in corporate risk factor disclosures.</div>
</div>
""", unsafe_allow_html=True)

# Main Actions
col_act_left, col_act_right = st.columns([1, 4])
with col_act_left:
    trigger_audit = st.button("⚖️ Run Risk Audit", type="primary")

if trigger_audit:
    if not ticker:
        st.error("Please enter or select a valid company ticker symbol.")
    else:
        with st.spinner(f"Initiating risk factor audit for {ticker}..."):
            try:
                prev_text = ""
                curr_text = ""
                years = ("", "")
                
                if mode == "Use Pre-cached Sample (Recommended)":
                    sample_info = SAMPLES[ticker]
                    prev_text = sample_info[sample_info["years"][0]]
                    curr_text = sample_info[sample_info["years"][1]]
                    years = sample_info["years"]
                else:
                    # Live scrape
                    st.info("Querying SEC EDGAR API (resolving ticker to CIK)...")
                    filings = get_recent_10k_filings(ticker)
                    
                    st.info("Isolating Item 1A Risk Factors from raw HTML documents...")
                    curr_text = extract_risk_factors(filings[0]['html'])
                    prev_text = extract_risk_factors(filings[1]['html'])
                    years = (filings[1]['year'], filings[0]['year'])
                    
                st.info("Running paragraph comparative alignment...")
                analysis = run_risk_analysis(prev_text, curr_text, ticker, selected_model)
                
                # Update Session State
                st.session_state.audit_result = analysis
                st.session_state.current_ticker = ticker
                st.session_state.current_years = years
                st.session_state.raw_prev_text = prev_text
                st.session_state.raw_curr_text = curr_text
                
                st.success("Risk audit complete!")
                st.rerun()
            except Exception as e:
                st.error(f"Audit execution failed: {str(e)}")
                st.info("Tip: SEC servers can sometimes rate-limit calls. Try using the 'Pre-cached Sample' mode to demonstrate the dashboard features instantly.")

# Display Results
if st.session_state.audit_result:
    ticker = st.session_state.current_ticker
    years = st.session_state.current_years
    analysis = st.session_state.audit_result
    shifts = analysis.get("risk_shifts", [])
    
    st.markdown(f"### 📊 Risk Factor Audit Results for **{ticker}** ({years[0]} vs {years[1]})")
    
    # Tabs
    tab_dash, tab_shifts, tab_raw = st.tabs([
        "📊 Executive Audit Dashboard", 
        "🔍 Detailed Risk Shifts", 
        "📄 Raw Extracted Text"
    ])
    
    with tab_dash:
        # Stat cards
        col_c1, col_c2, col_c3, col_c4 = st.columns(4)
        
        # Calculate metric values
        total_shifts = len(shifts)
        new_risks = sum(1 for s in shifts if s.get('shift_type') == 'New Risk')
        escalated_risks = sum(1 for s in shifts if s.get('shift_type') == 'Escalated Risk')
        critical_risks = sum(1 for s in shifts if s.get('severity') == 'Critical')
        
        with col_c1:
            st.markdown(f"""<div class="stat-card"><div class="stat-val">{total_shifts}</div><div class="stat-lbl">Disclosed Wording Shifts</div></div>""", unsafe_allow_html=True)
        with col_c2:
            st.markdown(f"""<div class="stat-card"><div class="stat-val" style="color: #10b981;">{new_risks}</div><div class="stat-lbl">Brand New Risks</div></div>""", unsafe_allow_html=True)
        with col_c3:
            st.markdown(f"""<div class="stat-card"><div class="stat-val" style="color: #ef4444;">{escalated_risks}</div><div class="stat-lbl">Escalated Risk Levels</div></div>""", unsafe_allow_html=True)
        with col_c4:
            st.markdown(f"""<div class="stat-card"><div class="stat-val" style="color: #ef4444; font-weight: 900;">{critical_risks}</div><div class="stat-lbl">Critical Risk Warnings</div></div>""", unsafe_allow_html=True)
            
        st.markdown("---")
        
        col_dash_left, col_dash_right = st.columns([5, 4])
        
        with col_dash_left:
            st.subheader("💡 Strategic Risk Shift Trend")
            st.info(analysis.get("overall_risk_trend", "No trend details provided."))
            
            st.subheader("📌 Key Audit Findings")
            for finding in analysis.get("key_findings", []):
                st.markdown(f"- {finding}")
                
        with col_dash_right:
            st.subheader("📊 Category & Severity Breakdown")
            
            if shifts:
                df = pd.DataFrame(shifts)
                
                # Chart 1: Category Distribution
                fig_cat = px.bar(
                    df['category'].value_counts().reset_index(),
                    x='count',
                    y='category',
                    orientation='h',
                    title="Risk Shifts by Category",
                    labels={'count': 'Number of Shifts', 'category': 'Category'},
                    color_discrete_sequence=['#2a5298'],
                    height=250
                )
                fig_cat.update_layout(margin=dict(l=20, r=20, t=40, b=20), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig_cat, use_container_width=True)
                
                # Chart 2: Severity Pie Chart
                fig_sev = px.pie(
                    df['severity'].value_counts().reset_index(),
                    values='count',
                    names='severity',
                    title="Shifts by Severity Level",
                    color='severity',
                    color_discrete_map={'Critical': '#ef4444', 'High': '#f97316', 'Medium': '#eab308', 'Low': '#3b82f6'},
                    height=250
                )
                fig_sev.update_layout(margin=dict(l=20, r=20, t=40, b=20), paper_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig_sev, use_container_width=True)
            else:
                st.write("No graphical breakdown available (0 shifts detected).")
                
    with tab_shifts:
        st.subheader("🔍 Audit Log of Detected Risk Shifts")
        
        if not shifts:
            st.info("No significant risk shifts detected between these two filing periods.")
        else:
            for idx, shift in enumerate(shifts):
                severity = shift.get('severity', 'Medium')
                shift_type = shift.get('shift_type', 'Wording Shift')
                
                # CSS badge class selection
                sev_class = f"badge-{severity.lower()}"
                type_class = f"badge-{shift_type.lower().replace(' ', '')}"
                
                with st.expander(f"**{shift.get('risk_name', 'Risk Shift')}**"):
                    col_det1, col_det2 = st.columns([1, 1])
                    with col_det1:
                        st.markdown(f"**Category:** {shift.get('category')}")
                    with col_det2:
                        st.markdown(f"""
                        **Severity:** <span class="badge {sev_class}">{severity}</span> | 
                        **Type:** <span class="badge {type_class}">{shift_type}</span>
                        """, unsafe_allow_html=True)
                        
                    st.markdown("---")
                    
                    # Wording Comparison Diff Box
                    if shift.get('prev_snippet'):
                        st.markdown("**Prior Year Disclosure Wording:**")
                        st.markdown(f'<div class="diff-box diff-prev">- {shift.get("prev_snippet")}</div>', unsafe_allow_html=True)
                        
                    st.markdown("**Current Year Disclosure Wording:**")
                    st.markdown(f'<div class="diff-box diff-curr">+ {shift.get("curr_snippet")}</div>', unsafe_allow_html=True)
                    
                    st.markdown("---")
                    st.markdown(f"**🕵️ Auditor Analysis:** {shift.get('shift_explanation')}")
                    st.markdown(f"**💼 Investor Implication:** *{shift.get('investor_implication')}*")
                    
    with tab_raw:
        col_raw1, col_raw2 = st.columns(2)
        with col_raw1:
            st.subheader(f"Raw Extracted Text - {years[0]}")
            st.text_area("Prior Year text block", st.session_state.raw_prev_text, height=500, key="raw_prev_area", disabled=True)
        with col_raw2:
            st.subheader(f"Raw Extracted Text - {years[1]}")
            st.text_area("Current Year text block", st.session_state.raw_curr_text, height=500, key="raw_curr_area", disabled=True)
else:
    st.info("👋 Select a company and click **⚖️ Run Risk Audit** to start the forensic risk factor diffing process!")
