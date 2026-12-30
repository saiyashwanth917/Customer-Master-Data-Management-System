import io
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from database.db import (
    init_db, fetch_customers, get_customer, insert_customer, update_customer,
    deactivate_customer, log_action, fetch_audit_logs, save_import_history,
    fetch_import_history
)
from modules.data_quality import standardize_record, validate_record, quality_report, detect_duplicates
from modules.import_export import read_upload, prepare_import
from modules.reconciliation import reconcile_import
from utils.helpers import customer_payload


# ---------------------------------------------------------------------
# Application setup
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="Customer 360 | Master Data Management",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)
init_db()

NAV_ITEMS = [
    ("Overview", "⌂"),
    ("Customer Records", "▤"),
    ("Import Data", "⇧"),
    ("Data Quality", "◇"),
    ("Duplicate Management", "⧉"),
    ("Reconciliation", "⇄"),
    ("Audit Logs", "◷"),
    ("Reports", "▥"),
]

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

:root {
    --navy: #142b4a;
    --blue: #2864dc;
    --blue-soft: #edf3ff;
    --ink: #17263c;
    --muted: #718096;
    --line: #e5eaf1;
    --surface: #ffffff;
    --canvas: #f5f7fb;
}
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background: var(--canvas);
    color: var(--ink);
}
[data-testid="stHeader"] {
    background: rgba(245,247,251,.92);
}
.block-container {
    max-width: 1500px;
    padding-top: 1.65rem;
    padding-bottom: 3rem;
}
[data-testid="stSidebar"] {
    background: #10243e;
    border-right: 1px solid #203955;
}
[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.2rem;
}
[data-testid="stSidebar"] * {
    color: #e8eef8;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #9fb0c6;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > label {
    color: #9fb0c6;
    font-size: .72rem;
    font-weight: 700;
    letter-spacing: .12em;
    text-transform: uppercase;
}
[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 5px;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
    border-radius: 9px;
    padding: 8px 10px;
    transition: background .15s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #1b3554;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: #244b7b;
    border: 1px solid #37679e;
}
.brand {
    display:flex; align-items:center; gap:11px;
    padding: 5px 7px 20px 7px;
}
.brand-mark {
    width:39px; height:39px; border-radius:11px;
    display:flex; align-items:center; justify-content:center;
    background:linear-gradient(145deg,#4c8cff,#2454c7);
    color:white; font-size:22px; font-weight:800;
    box-shadow:0 5px 16px rgba(27,87,190,.28);
}
.brand-name {
    font-family:'Manrope',sans-serif; font-size:17px;
    font-weight:800; letter-spacing:-.4px; color:#fff;
}
.brand-caption {
    color:#91a6c0; font-size:10px; letter-spacing:1.2px;
    text-transform:uppercase; margin-top:1px;
}
.sidebar-foot {
    border-top:1px solid #29415d; margin-top:24px;
    padding:15px 7px 0; color:#8ea2ba; font-size:11px;
}
.page-heading {
    display:flex; justify-content:space-between; align-items:flex-start;
    gap:18px; margin:2px 0 22px;
}
.page-title {
    font-family:'Manrope',sans-serif; font-size:27px; line-height:1.25;
    font-weight:800; letter-spacing:-.8px; color:#172b45;
}
.page-subtitle { color:#718096; font-size:13px; margin-top:6px; }
.page-context {
    display:inline-flex; align-items:center; gap:7px;
    padding:7px 11px; border:1px solid #dce6f4; border-radius:20px;
    background:#fff; color:#50647e; font-size:11px; font-weight:600;
    white-space:nowrap;
}
.status-dot {
    width:7px; height:7px; border-radius:50%; background:#22a06b;
    display:inline-block;
}
.section-heading {
    font-family:'Manrope',sans-serif; font-size:16px; font-weight:750;
    color:#1c304b; margin:8px 0 3px;
}
.section-caption { color:#8290a3; font-size:12px; margin-bottom:12px; }
.metric-card {
    background:#fff; border:1px solid #e5eaf1; border-radius:13px;
    padding:17px 18px 15px; min-height:116px;
    box-shadow:0 2px 8px rgba(20,43,74,.025);
}
.metric-label {
    color:#718096; font-size:11px; font-weight:700;
    letter-spacing:.055em; text-transform:uppercase;
}
.metric-value {
    font-family:'Manrope',sans-serif; color:#172b45;
    font-size:28px; font-weight:800; letter-spacing:-.8px;
    margin:8px 0 2px;
}
.metric-note { color:#8a97a8; font-size:11px; }
.metric-icon {
    float:right; display:flex; align-items:center; justify-content:center;
    width:32px; height:32px; border-radius:9px;
    color:#2864dc; background:#edf3ff; font-size:16px;
}
.panel {
    background:#fff; border:1px solid #e5eaf1; border-radius:13px;
    padding:17px 18px; box-shadow:0 2px 8px rgba(20,43,74,.025);
}
.info-strip {
    background:#edf4ff; border:1px solid #d9e7ff; color:#365985;
    border-radius:10px; padding:11px 14px; font-size:12px;
}
div[data-testid="stMetric"] {
    background:#fff; border:1px solid #e5eaf1; border-radius:12px;
    padding:14px 16px;
}
div[data-testid="stMetricLabel"] { color:#718096; font-size:12px; }
div[data-testid="stMetricValue"] { color:#172b45; font-family:'Manrope',sans-serif; }
.stButton > button, .stDownloadButton > button, button[kind="primary"] {
    border-radius:8px; font-weight:650; min-height:39px;
}
.stButton > button[kind="primary"], button[kind="primary"] {
    background:#2864dc; border-color:#2864dc; color:white;
}
.stButton > button[kind="primary"]:hover, button[kind="primary"]:hover {
    background:#1f53bd; border-color:#1f53bd;
}
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div,
.stNumberInput input {
    border-radius:8px;
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
    border:1px solid #e5eaf1; border-radius:9px; overflow:hidden;
}
hr { border-color:#e6ebf2; }
div[data-testid="stTabs"] button {
    font-weight:600; font-size:13px;
}
small, .stCaption { color:#8190a3; }
@media (max-width: 800px) {
    .page-heading { display:block; }
    .page-title { font-size:23px; }
    .page-context { margin-top:12px; }
}

/* Accessible contrast pass: readable text and controls across all pages */
:root {
    --canvas: #f3f6fb;
    --ink: #172b45;
    --muted-ink: #52647b;
    --border: #cbd5e1;
    --surface: #ffffff;
    --accent: #174ea6;
}
html, body, [class*="css"] {
    color: #172b45;
}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background: #f3f6fb !important;
    color: #172b45 !important;
}
[data-testid="stHeader"] { background: #f3f6fb !important; }
[data-testid="stSidebar"] {
    background: #10243e !important;
    color: #f8fafc !important;
}
[data-testid="stSidebar"] * { color: #edf3fb; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] label { color: #edf3fb !important; }
h1, h2, h3, h4, h5, h6,
.page-title, .section-heading { color: #172b45 !important; }
p, li, span, label, .stMarkdown, .stText {
    color: inherit;
}
.page-subtitle, .section-caption, .metric-note,
small, .stCaption, [data-testid="stCaptionContainer"] {
    color: #52647b !important;
}
.panel, .metric-card, .info-card, [data-testid="stForm"] {
    background: #ffffff !important;
    color: #172b45 !important;
    border-color: #cbd5e1 !important;
}
div[data-testid="stMetricLabel"] {
    color: #475569 !important;
    font-weight: 650 !important;
}
div[data-testid="stMetricValue"] {
    color: #172b45 !important;
    font-weight: 750 !important;
}
div[data-testid="stMetricDelta"] { color: #166534 !important; }

/* Inputs, select boxes, date pickers and text areas */
.stTextInput label, .stTextArea label, .stNumberInput label,
.stSelectbox label, .stMultiSelect label, .stDateInput label,
.stFileUploader label, .stCheckbox label, .stRadio label,
.stSlider label, .stToggle label, [data-testid="stWidgetLabel"] {
    color: #24364d !important;
    font-weight: 650 !important;
}
.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stDateInput input, [data-baseweb="select"] > div,
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea {
    background: #ffffff !important;
    color: #172b45 !important;
    -webkit-text-fill-color: #172b45 !important;
    border-color: #9aaabd !important;
    caret-color: #174ea6 !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder,
.stNumberInput input::placeholder, [data-baseweb="input"] input::placeholder {
    color: #64748b !important;
    opacity: 1 !important;
}
[data-baseweb="select"] *, [data-baseweb="popover"] *,
[role="listbox"] *, [role="option"] {
    color: #172b45 !important;
}
[data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"] {
    background: #ffffff !important;
}
[role="option"]:hover, [aria-selected="true"] {
    background: #e8f0fe !important;
}
[data-baseweb="tag"] {
    background: #dbeafe !important;
    color: #173b70 !important;
}
[data-baseweb="tag"] * { color: #173b70 !important; }

/* Buttons and navigation */
.stButton > button, .stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
    background: #174ea6 !important;
    color: #ffffff !important;
    border: 1px solid #174ea6 !important;
    font-weight: 650 !important;
}
.stButton > button *, .stDownloadButton > button *,
[data-testid="stFormSubmitButton"] > button * {
    color: #ffffff !important;
}
.stButton > button:hover, .stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    background: #123d83 !important;
    border-color: #123d83 !important;
}
button[kind="secondary"] {
    background: #ffffff !important;
    color: #174ea6 !important;
    border: 1px solid #8aa4c5 !important;
}
button[kind="secondary"] * { color: #174ea6 !important; }
[data-testid="stTabs"] button {
    color: #42546b !important;
    font-weight: 650 !important;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #174ea6 !important;
}
[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
    background: #174ea6 !important;
}

/* Tables, dataframes, alerts and expanders */
[data-testid="stDataFrame"], [data-testid="stTable"] {
    background: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
}
[data-testid="stDataFrame"] * { color: #172b45; }
[data-testid="stAlert"] {
    color: #172b45 !important;
    border: 1px solid #b8c7d9 !important;
}
[data-testid="stAlert"] p, [data-testid="stAlert"] span {
    color: #172b45 !important;
}
[data-testid="stExpander"] {
    background: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p {
    color: #24364d !important;
}
hr { border-color: #cbd5e1 !important; }
a { color: #174ea6 !important; text-decoration: underline; }
a:hover { color: #0f3978 !important; }

/* Professional visual finish: subtle grid, restrained accent and consistent surfaces */
.stApp {
    background-color: #f3f6fb !important;
    background-image:
      radial-gradient(circle at 8% 0%, rgba(37, 99, 180, .075), transparent 26rem),
      radial-gradient(circle at 96% 12%, rgba(20, 83, 145, .045), transparent 22rem),
      linear-gradient(rgba(148, 163, 184, .055) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148, 163, 184, .055) 1px, transparent 1px) !important;
    background-size: auto, auto, 28px 28px, 28px 28px !important;
}
.block-container { position: relative; }
.page-heading {
    padding: 17px 20px;
    background: linear-gradient(110deg, #ffffff 0%, #f8fbff 100%);
    border: 1px solid #d7e0ec;
    border-left: 4px solid #2459a6;
    border-radius: 13px;
    box-shadow: 0 5px 18px rgba(23, 43, 69, .045);
}
.page-title { color: #142b49 !important; }
.section-heading {
    display: flex; align-items: center; gap: 9px;
    color: #193653 !important;
}
.section-heading:before {
    content: ""; width: 4px; height: 17px; border-radius: 4px;
    background: #2864b2; display: inline-block;
}
.metric-card, .panel, div[data-testid="stMetric"] {
    box-shadow: 0 4px 14px rgba(20, 43, 74, .045) !important;
    transition: box-shadow .18s ease, transform .18s ease;
}
.metric-card:hover, .panel:hover {
    box-shadow: 0 7px 20px rgba(20, 43, 74, .085) !important;
}
.metric-card { border-top: 3px solid #d6e4f7; }
.metric-icon { background: #e7f0ff !important; color: #174ea6 !important; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #10243e 0%, #142f50 58%, #10243e 100%) !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: #244b7b !important;
    border: 1px solid #6b91bd !important;
    box-shadow: inset 3px 0 0 #8db9f1;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #1d3a5c !important;
}
.stTextInput input:focus, .stTextArea textarea:focus,
.stNumberInput input:focus, .stDateInput input:focus,
[data-baseweb="select"] > div:focus-within {
    border-color: #2864b2 !important;
    box-shadow: 0 0 0 2px rgba(40, 100, 178, .16) !important;
}
.stProgress > div > div > div > div { background: #2864b2 !important; }
[data-testid="stNotification"] { color: #172b45 !important; }

</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------
# Navigation
# ---------------------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div class="brand">
      <div class="brand-mark">C</div>
      <div>
        <div class="brand-name">Customer 360</div>
        <div class="brand-caption">Master Data Platform</div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("**WORKSPACE**")
    labels = [f"{icon}   {name}" for name, icon in NAV_ITEMS]
    selected_label = st.radio(
        "Navigation",
        labels,
        label_visibility="collapsed",
        key="main_navigation",
    )
    page = NAV_ITEMS[labels.index(selected_label)][0]
    st.markdown("""
    <div class="sidebar-foot">
      <div style="font-weight:700;color:#d9e4f2;">CUSTOMER DATA OPERATIONS</div>
      <div style="margin-top:5px;">Python&nbsp; · &nbsp;SQLite&nbsp; · &nbsp;Streamlit</div>
      <div style="margin-top:12px;">MDM Workspace&nbsp; <span style="color:#69c69a;">●</span> Ready</div>
    </div>
    """, unsafe_allow_html=True)

customers = fetch_customers()
active = [c for c in customers if c["status"] == "Active"]


def show_title(title, subtitle):
    st.markdown(
        f"""<div class="page-heading">
          <div>
            <div class="page-title">{title}</div>
            <div class="page-subtitle">{subtitle}</div>
          </div>
          <div class="page-context"><span class="status-dot"></span> Workspace operational</div>
        </div>""",
        unsafe_allow_html=True,
    )


def section(title, caption=None):
    st.markdown(f'<div class="section-heading">{title}</div>', unsafe_allow_html=True)
    if caption:
        st.markdown(f'<div class="section-caption">{caption}</div>', unsafe_allow_html=True)


def metric_card(label, value, note, icon):
    st.markdown(
        f"""<div class="metric-card">
          <span class="metric-icon">{icon}</span>
          <div class="metric-label">{label}</div>
          <div class="metric-value">{value}</div>
          <div class="metric-note">{note}</div>
        </div>""",
        unsafe_allow_html=True,
    )


def empty_state(message, detail=None):
    st.markdown(
        f'<div class="panel"><div style="font-weight:700;color:#31445e;">{message}</div>'
        + (f'<div style="font-size:12px;color:#8492a5;margin-top:5px;">{detail}</div>' if detail else "")
        + '</div>',
        unsafe_allow_html=True,
    )


def customer_form(prefix, existing=None):
    c = existing or {}
    with st.form(prefix, clear_on_submit=existing is None):
        st.markdown("**Customer identity**")
        col1, col2 = st.columns(2)
        with col1:
            external_id = st.text_input(
                "External ID", value=c.get("external_id") or "",
                help="Optional identifier from a source system.",
                placeholder="e.g. CRM-1001",
            )
            customer_name = st.text_input(
                "Customer name *", value=c.get("customer_name") or "",
                placeholder="Enter full customer name",
            )
            email = st.text_input(
                "Email address", value=c.get("email") or "",
                placeholder="name@example.com",
            )
            phone = st.text_input(
                "Phone number", value=c.get("phone") or "",
                placeholder="Enter contact number",
            )
        with col2:
            address = st.text_input("Address", value=c.get("address") or "", placeholder="Street and building")
            city = st.text_input("City", value=c.get("city") or "", placeholder="City")
            state = st.text_input("State", value=c.get("state") or "", placeholder="State")
            postal_code = st.text_input("Postal code", value=c.get("postal_code") or "", placeholder="Postal / ZIP code")
            country = st.text_input("Country", value=c.get("country") or "", placeholder="Country")
        status = st.selectbox(
            "Record status", ["Active", "Inactive"],
            index=0 if c.get("status", "Active") == "Active" else 1,
        )
        submitted = st.form_submit_button(
            "Save changes" if existing else "Create customer",
            type="primary",
            use_container_width=True,
        )
    if submitted:
        data = customer_payload({
            "external_id": external_id, "customer_name": customer_name,
            "email": email, "phone": phone, "address": address, "city": city,
            "state": state, "postal_code": postal_code, "country": country, "status": status
        })
        data = standardize_record(data)
        issues = validate_record(data)
        hard_issues = [x for x in issues if x != "At least one of email or phone is recommended"]
        if hard_issues:
            st.error("Please correct the following: " + "; ".join(hard_issues))
        else:
            try:
                if existing:
                    update_customer(existing["customer_id"], data)
                    st.success("Customer record updated.")
                else:
                    new_id = insert_customer(data)
                    st.success(f"Customer created. Master ID: {new_id}")
                st.rerun()
            except Exception as exc:
                st.error(f"Unable to save customer. Check that the External ID is unique. Details: {exc}")


# ---------------------------------------------------------------------
# Overview
# ---------------------------------------------------------------------
if page == "Overview":
    show_title("Master Data Overview", "Monitor customer records, data health and master-data operations.")
    total = len(customers)
    inactive = total - len(active)
    qdf = quality_report(active)
    duplicates = detect_duplicates(active)
    quality_pct = max(0, round((1 - len(qdf) / max(len(active), 1)) * 100, 1))

    cards = st.columns(4)
    with cards[0]:
        metric_card("Total customers", total, "All master records", "▤")
    with cards[1]:
        metric_card("Active customers", len(active), "Currently active records", "✓")
    with cards[2]:
        metric_card("Potential duplicates", len(duplicates), "Pairs requiring review", "⧉")
    with cards[3]:
        metric_card("Quality pass rate", f"{quality_pct}%", "Active records passing checks", "◇")

    st.write("")
    left, right = st.columns([1.15, 1])
    with left:
        with st.container(border=True):
            section("Customer status", "Distribution of active and inactive master records.")
            if total:
                status_df = pd.DataFrame([
                    {"Status": "Active", "Customers": len(active)},
                    {"Status": "Inactive", "Customers": inactive},
                ])
                fig = px.pie(
                    status_df, names="Status", values="Customers", hole=.68,
                    color="Status",
                    color_discrete_map={"Active": "#2864dc", "Inactive": "#cbd5e1"},
                )
                fig.update_traces(textposition="inside", textinfo="percent", marker=dict(line=dict(color="#ffffff", width=3)))
                fig.update_layout(
                    margin=dict(t=8, b=8, l=8, r=8), height=270,
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    legend=dict(orientation="h", y=-.08, x=.25),
                    font=dict(family="DM Sans", color="#53657c"),
                )
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                empty_state("No customer records yet", "Add a customer or import your sample CSV to get started.")
    with right:
        with st.container(border=True):
            section("Data quality", "Current validation status for active customers.")
            if qdf.empty:
                st.markdown("""
                <div style="padding:25px 8px;text-align:center;">
                  <div style="font-size:30px;color:#20a36b;">✓</div>
                  <div style="font-weight:700;color:#24415f;margin-top:8px;">All checks passed</div>
                  <div style="font-size:12px;color:#8794a5;margin-top:5px;">No validation issues found in active records.</div>
                </div>""", unsafe_allow_html=True)
            else:
                issue_counts = qdf["issues"].str.split("; ").explode().value_counts().reset_index()
                issue_counts.columns = ["Issue", "Count"]
                fig = px.bar(issue_counts, x="Count", y="Issue", orientation="h", text="Count")
                fig.update_traces(marker_color="#e49b43", textposition="outside")
                fig.update_layout(
                    margin=dict(t=10, b=10, l=5, r=25), height=270,
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    xaxis=dict(showgrid=False, visible=False),
                    yaxis=dict(title=None, autorange="reversed"),
                    font=dict(family="DM Sans", color="#53657c"),
                )
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    section("Recently added customers", "Latest customer records in the master database.")
    if customers:
        recent = pd.DataFrame(customers).head(6)
        cols = [c for c in ["customer_id", "customer_name", "email", "city", "status", "created_at"] if c in recent.columns]
        st.dataframe(recent[cols], use_container_width=True, hide_index=True)
    else:
        empty_state("Your customer workspace is ready", "Use Customer Records to create a record or Import Data to load a file.")


# ---------------------------------------------------------------------
# Customer records
# ---------------------------------------------------------------------
elif page == "Customer Records":
    show_title("Customer Records", "Manage customer profiles and maintain a reliable master record.")
    tab1, tab2, tab3 = st.tabs(["All customers", "＋  Add customer", "Edit / deactivate"])
    with tab1:
        search_col, filter_col = st.columns([2, 1])
        with search_col:
            search = st.text_input(
                "Search records",
                placeholder="Search name, email, phone, city or external ID",
                label_visibility="visible",
            )
        with filter_col:
            status_filter = st.selectbox("Record status", ["All statuses", "Active", "Inactive"])
        view = customers
        if status_filter != "All statuses":
            view = [c for c in view if c["status"] == status_filter]
        if search:
            s = search.strip().lower()
            view = [
                c for c in view
                if any(s in str(c.get(k) or "").lower()
                       for k in ("customer_name", "email", "phone", "city", "external_id"))
            ]
        st.caption(f"Showing {len(view)} of {len(customers)} customer records")
        if view:
            display = pd.DataFrame(view)
            preferred = ["customer_id", "external_id", "customer_name", "email", "phone", "city", "state", "status"]
            display = display[[c for c in preferred if c in display.columns]]
            st.dataframe(display, use_container_width=True, hide_index=True)
        else:
            empty_state("No matching customers", "Try a different search term or status filter.")
    with tab2:
        with st.container(border=True):
            section("Create customer profile", "Fields marked with * are required.")
            customer_form("add_customer")
    with tab3:
        if not customers:
            empty_state("No customer records available", "Create or import a customer before editing.")
        else:
            options = {f'{c["customer_id"]}  ·  {c["customer_name"]}': c["customer_id"] for c in customers}
            selected = st.selectbox("Select a customer record", list(options))
            current = get_customer(options[selected])
            with st.container(border=True):
                section("Update customer profile", "Changes are recorded in the audit log.")
                customer_form("edit_customer", current)
            if current["status"] == "Active":
                st.warning("Deactivating a customer keeps the record in the database but excludes it from active operations.")
                if st.button("Deactivate customer", type="secondary"):
                    deactivate_customer(current["customer_id"])
                    st.success("Customer marked as inactive.")
                    st.rerun()


# ---------------------------------------------------------------------
# Import data
# ---------------------------------------------------------------------
elif page == "Import Data":
    show_title("Import Customer Data", "Load source-system records, review validation and add accepted records to the master.")
    with st.container(border=True):
        section("Upload source file", "Supported formats: CSV and Excel. Review the preview before importing.")
        uploaded = st.file_uploader("Choose customer data file", type=["csv", "xlsx", "xls"])
        if uploaded:
            try:
                df = read_upload(uploaded)
                st.caption(f"File: {uploaded.name}  ·  {len(df)} source row(s)")
                section("Source data preview")
                st.dataframe(df.head(20), use_container_width=True, hide_index=True)
                accepted, rejected = prepare_import(df)
                a, r, total_col = st.columns(3)
                a.metric("Ready to import", len(accepted))
                r.metric("Validation issues", len(rejected))
                total_col.metric("Total source rows", len(df))
                if rejected:
                    st.warning("Rows with validation errors need correction before they can be imported.")
                    st.dataframe(pd.DataFrame(rejected), use_container_width=True, hide_index=True)
                if st.button("Import accepted records", type="primary", disabled=not accepted):
                    existing = fetch_customers()
                    existing_emails = {str(c.get("email") or "").lower() for c in existing if c.get("email")}
                    existing_external = {str(c.get("external_id") or "").lower() for c in existing if c.get("external_id")}
                    inserted, skipped = 0, 0
                    for rec in accepted:
                        email = str(rec.get("email") or "").lower()
                        ext = str(rec.get("external_id") or "").lower()
                        if (email and email in existing_emails) or (ext and ext in existing_external):
                            skipped += 1
                            continue
                        try:
                            insert_customer(rec)
                            inserted += 1
                            if email:
                                existing_emails.add(email)
                            if ext:
                                existing_external.add(ext)
                        except Exception:
                            skipped += 1
                    not_imported = len(df) - inserted
                    save_import_history(uploaded.name, len(df), inserted, not_imported)
                    log_action("IMPORT", f"File {uploaded.name}: imported {inserted}; skipped/rejected {not_imported}")
                    st.success(f"Import completed: {inserted} record(s) added; {not_imported} skipped or rejected.")
                    st.rerun()
            except Exception as exc:
                st.error(f"Unable to read this file: {exc}")
    st.markdown(
        '<div class="info-strip">Expected customer fields include customer_name, email, phone, address, city, state, postal_code, country and external_id. The sample file is available in the sample_data folder.</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------
# Data quality
# ---------------------------------------------------------------------
elif page == "Data Quality":
    show_title("Data Quality Management", "Identify incomplete or invalid customer information before it affects downstream systems.")
    qdf = quality_report(active)
    good_count = len(active) - len(qdf)
    c1, c2, c3 = st.columns(3)
    c1.metric("Active records reviewed", len(active))
    c2.metric("Records passing checks", good_count)
    c3.metric("Records with issues", len(qdf))
    section("Validation results", "Current rules check customer name, email format and phone-number length.")
    if qdf.empty:
        st.success("All active customer records passed the current validation rules.")
    else:
        st.dataframe(qdf, use_container_width=True, hide_index=True)
        st.download_button(
            "Download quality issues (CSV)",
            qdf.to_csv(index=False).encode("utf-8"),
            "data_quality_issues.csv",
            "text/csv",
        )
    st.caption("Email or phone is recommended. Missing both is treated as a recommendation rather than a hard import rejection.")


# ---------------------------------------------------------------------
# Duplicate management
# ---------------------------------------------------------------------
elif page == "Duplicate Management":
    show_title("Duplicate Management", "Review potential duplicate customer profiles and resolve conflicts carefully.")
    dup = detect_duplicates(active)
    c1, c2 = st.columns(2)
    c1.metric("Active customer records", len(active))
    c2.metric("Potential duplicate pairs", len(dup))
    if dup.empty:
        st.success("No potential duplicates detected in active customer records.")
    else:
        st.warning(f"{len(dup)} potential duplicate pair(s) require review.")
        st.dataframe(dup, use_container_width=True, hide_index=True)
        section("Resolve a potential duplicate", "After reviewing the source details, select the record that should be marked inactive.")
        all_ids = {f'{c["customer_id"]}  ·  {c["customer_name"]}': c["customer_id"] for c in active}
        chosen = st.selectbox("Record to deactivate", list(all_ids))
        if st.button("Mark selected record inactive", type="primary"):
            deactivate_customer(all_ids[chosen])
            st.success("Record marked inactive. No data was permanently deleted.")
            st.rerun()
    st.caption("Duplicate suggestions are based on matching email or phone. The application does not automatically merge customer records.")


# ---------------------------------------------------------------------
# Reconciliation
# ---------------------------------------------------------------------
elif page == "Reconciliation":
    show_title("Data Reconciliation", "Compare an incoming customer file with the existing master data.")
    with st.container(border=True):
        section("Source comparison file", "Upload a CSV or Excel file to identify existing and new customer records.")
        uploaded = st.file_uploader("Choose comparison file", type=["csv", "xlsx"], key="recon_upload")
        if uploaded:
            try:
                df = read_upload(uploaded)
                records, rejected = prepare_import(df)
                result = reconcile_import(records, customers)
                matched = int((result["Result"] == "Existing master record").sum()) if not result.empty else 0
                new_records = int((result["Result"] == "New customer").sum()) if not result.empty else 0
                a, b, c = st.columns(3)
                a.metric("Existing matches", matched)
                b.metric("New customers", new_records)
                c.metric("Rows needing correction", len(rejected))
                section("Reconciliation results")
                st.dataframe(result, use_container_width=True, hide_index=True)
                if rejected:
                    st.warning("Some source rows could not be included because of validation issues.")
                    st.dataframe(pd.DataFrame(rejected), use_container_width=True, hide_index=True)
                st.download_button(
                    "Download reconciliation report",
                    result.to_csv(index=False).encode("utf-8"),
                    "reconciliation_report.csv",
                    "text/csv",
                )
            except Exception as exc:
                st.error(f"Could not reconcile file: {exc}")
        else:
            empty_state("Waiting for a comparison file", "Upload a source file to begin reconciliation.")


# ---------------------------------------------------------------------
# Audit logs
# ---------------------------------------------------------------------
elif page == "Audit Logs":
    show_title("Audit Logs", "Maintain traceability of customer master changes and import activity.")
    logs = fetch_audit_logs()
    imports = fetch_import_history()
    c1, c2 = st.columns(2)
    c1.metric("Recorded activities", len(logs))
    c2.metric("Import jobs", len(imports))
    tab1, tab2 = st.tabs(["Customer activity", "Import history"])
    with tab1:
        if logs:
            st.dataframe(pd.DataFrame(logs), use_container_width=True, hide_index=True)
        else:
            empty_state("No audit activity recorded", "Customer changes and imports will appear here.")
    with tab2:
        if imports:
            st.dataframe(pd.DataFrame(imports), use_container_width=True, hide_index=True)
        else:
            empty_state("No import history available", "Completed import jobs will appear here.")


# ---------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------
elif page == "Reports":
    show_title("Reports & Exports", "Export customer master data and operational data-quality summaries.")
    all_df = pd.DataFrame(customers)
    if all_df.empty:
        empty_state("No data available to export", "Add or import customer records to generate reports.")
    else:
        section("Customer master export", "Download the complete customer list for reporting or downstream review.")
        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                "Download customer data (CSV)",
                all_df.to_csv(index=False).encode("utf-8"),
                "customer_master_data.csv",
                "text/csv",
                use_container_width=True,
            )
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            all_df.to_excel(writer, sheet_name="Customers", index=False)
            quality_report(active).to_excel(writer, sheet_name="Quality Issues", index=False)
            detect_duplicates(active).to_excel(writer, sheet_name="Potential Duplicates", index=False)
        with col2:
            st.download_button(
                "Download complete report (Excel)",
                output.getvalue(),
                "customer_mdm_report.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
        section("Master data summary")
        summary = pd.DataFrame([
            {"Metric": "Total customer records", "Value": len(customers)},
            {"Metric": "Active customer records", "Value": len(active)},
            {"Metric": "Inactive customer records", "Value": len(customers) - len(active)},
            {"Metric": "Potential duplicate pairs", "Value": len(detect_duplicates(active))},
            {"Metric": "Active records with quality issues", "Value": len(quality_report(active))},
        ])
        st.dataframe(summary, use_container_width=True, hide_index=True)

st.markdown(
    '<div style="text-align:center;color:#9aa6b5;font-size:10px;padding-top:30px;">CUSTOMER 360&nbsp; · &nbsp;MASTER DATA MANAGEMENT WORKSPACE</div>',
    unsafe_allow_html=True,
)
