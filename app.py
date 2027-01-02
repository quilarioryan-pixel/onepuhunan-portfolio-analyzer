import streamlit as st
import pandas as pd
import io
import os

@st.cache_data(show_spinner=False)
def cached_read_excel_path(path, mtime):
    return pd.read_excel(path)

@st.cache_data(show_spinner=False)
def cached_read_loan_bytes(file_bytes, file_name):
    import io as _io
    if file_name.lower().endswith(".csv"):
        return pd.read_csv(_io.BytesIO(file_bytes))
    return pd.read_excel(_io.BytesIO(file_bytes))

st.set_page_config(page_title="Python Data Analyzer", page_icon="📊", layout="wide")

# Custom CSS Theme (Executive Navy, Emerald & Slate)
st.markdown("""
<style>
    .stApp { background-color: #f4f6f9; }
    label, .stTextInput label { color: #0f172a !important; font-weight: 600 !important; }
    .hero-banner {
        background: linear-gradient(135deg, #0f2c59 0%, #1d4ed8 100%);
        padding: 22px 28px;
        border-radius: 12px;
        color: white;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px rgba(15, 44, 89, 0.15);
    }
    .hero-banner h1 { margin: 0; font-size: 26px; font-weight: 700; color: #ffffff; }
    .hero-banner p { margin: 6px 0 0 0; font-size: 14px; color: #dbeafe; }
    .kpi-card {
        background: white;
        padding: 16px 20px;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        border-left: 5px solid #1d4ed8;
        margin-bottom: 12px;
    }
    .kpi-active { border-left-color: #10b981; }
    .kpi-pdp { border-left-color: #f59e0b; }
    .kpi-pdnp { border-left-color: #ef4444; }
    .kpi-total { border-left-color: #0f2c59; }
    .kpi-title { font-size: 12px; font-weight: 600; color: #64748b; text-transform: uppercase; letter-spacing: 0.5px; }
    .kpi-value { font-size: 22px; font-weight: 700; color: #0f172a; margin: 4px 0; }
    .kpi-sub { font-size: 13px; color: #475569; }
    span[data-baseweb="tag"] { background-color: #1e40af !important; color: white !important; }
    .stDownloadButton > button {
        background-color: #059669 !important;
        color: white !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
        border: none !important;
        padding: 8px 20px !important;
    }
    .stDownloadButton > button:hover { background-color: #047857 !important; }
</style>
""", unsafe_allow_html=True)

import hashlib
from datetime import datetime

SECRET_MASTER_SALT = os.environ.get("SECRET_MASTER_SALT", "ONEPUHUNAN_BM_SECRET_2027")

def validate_web_code(user_id, code_str):
    try:
        clean_id = user_id.strip().upper()
        parts = code_str.strip().upper().split("-")
        if not clean_id or len(parts) != 2:
            return False, "Enter both your User ID and Approval Code (YYYYMMDD-XXXXXXXX)."
        exp_str, sig = parts[0], parts[1]
        if len(exp_str) != 8 or not exp_str.isdigit():
            return False, "Invalid expiration date in Approval Code."
        expected_sig = hashlib.sha256(f"{clean_id}:{exp_str}:{SECRET_MASTER_SALT}".encode()).hexdigest().upper()[:8]
        if sig != expected_sig:
            return False, "Approval Code does not match this User ID."
        exp_dt = datetime.strptime(exp_str, "%Y%m%d")
        today_dt = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        if today_dt > exp_dt:
            return False, f"This Approval Code expired on {exp_dt.strftime('%b %d, %Y')}. Request a 3-month renewal."
        st.session_state["exp_dt_obj"] = exp_dt.date()
        return True, exp_dt.strftime("%b %d, %Y")
    except Exception:
        return False, "Invalid Approval Code format."

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.valid_until = ""
    st.session_state.user_id = ""

if not st.session_state.authenticated:
    st.markdown('<div class="hero-banner"><h1>Python Data Analyzer <svg width="32" height="32" viewBox="0 0 110 110" style="vertical-align: middle; margin-left: 10px;"><path fill="#3776ab" d="M54.5 5C30.4 5 32 15.4 32 15.4v10.8h23v3.2H22.8S7 27.6 7 52.3c0 24.7 13.8 23.8 13.8 23.8h8.2V64.6s-.4-13.8 13.6-13.8h23.4s13.1.2 13.1-12.7V17.7S81 5 54.5 5zm-13 7.5c2.4 0 4.3 1.9 4.3 4.3s-1.9 4.3-4.3 4.3-4.3-1.9-4.3-4.3 1.9-4.3 4.3-4.3z"/><path fill="#ffd43b" d="M55.5 105c24.1 0 22.5-10.4 22.5-10.4V83.8H55v-3.2h32.2s15.8 1.8 15.8-22.9c0-24.7-13.8-23.8-13.8-23.8H81v11.5s.4 13.8-13.6 13.8H44s-13.1-.2-13.1 12.7v20.4S29 105 55.5 105zm13-7.5c-2.4 0-4.3-1.9-4.3-4.3s1.9-4.3 4.3-4.3 4.3 1.9 4.3 4.3-1.9 4.3-4.3 4.3z"/></svg></h1><p>Authorized Access Portal • Subscription Plans: 1-MONTH: PHP 150 | 3-MONTHS: PHP 400 | 5-MONTHS: PHP 600</p></div>', unsafe_allow_html=True)
    st.info("First-time users or expired accounts — Choose an Access Plan and request your Approval Code: **1-MONTH: PHP 150** | **3-MONTHS: PHP 400** | **5-MONTHS: PHP 600**")
    col_l, _ = st.columns([1.2, 2])
    with col_l:
        uid = st.text_input("User ID / Branch Name (e.g., BUTUAN-01):", placeholder="Enter your assigned User ID")
        acode = st.text_input("Approval Code:", placeholder="YYYYMMDD-XXXXXXXX", type="password")
        if st.button("Verify & Access Portal", type="primary"):
            ok, msg = validate_web_code(uid, acode)
            if ok:
                st.session_state.authenticated = True
                st.session_state.valid_until = msg
                clean_uid = uid.strip().upper()
                st.session_state.user_id = clean_uid
                import json
                login_log_file = 'user_login_history.json'
                seen_users = []
                if os.path.exists(login_log_file):
                    try:
                        with open(login_log_file, 'r', encoding='utf-8') as lf:
                            seen_users = json.load(lf)
                    except Exception:
                        seen_users = []
                if clean_uid not in seen_users:
                    st.session_state.welcome_msg = 'Hello! Welcome to Python Data Analyzer. I\'m glad to help you.'
                    seen_users.append(clean_uid)
                    with open(login_log_file, 'w', encoding='utf-8') as lf:
                        json.dump(seen_users, lf)
                else:
                    st.session_state.welcome_msg = 'Hi! Nice to see you again.'
                st.rerun()
            else:
                st.error(msg)
    st.stop()

MASTER_FILE = "centers_master.xlsx"
CENTER_COLS = [
    "Loan group customer effective name",
    "Sales Officer",
    "Collection time",
    "Relation officer",
    "Senior Account officer"
]

def clean_val(val):
    s = str(val).strip()
    return "" if s.lower() in ("nan", "none", "#n/a", "nat") else s

def format_time_12h(val):
    s = clean_val(val)
    if not s:
        return ""
    try:
        return pd.to_datetime(s).strftime("%I:%M %p").lstrip("0")
    except Exception:
        return s

if "df_centers" not in st.session_state:
    if os.path.exists(MASTER_FILE):
        df_c = cached_read_excel_path(MASTER_FILE, os.path.getmtime(MASTER_FILE)).fillna("")
        for col in CENTER_COLS:
            if col not in df_c.columns:
                df_c[col] = ""
        df_c = df_c[CENTER_COLS].map(clean_val)
        df_c["Collection time"] = df_c["Collection time"].apply(format_time_12h)
        st.session_state.df_centers = df_c.sort_values(by="Loan group customer effective name", key=lambda s: s.str.lower()).reset_index(drop=True)
    else:
        st.session_state.df_centers = pd.DataFrame(columns=CENTER_COLS)

st.markdown(f"""
<div class="hero-banner">
    <h1>Python Data Analyzer <svg width="32" height="32" viewBox="0 0 110 110" style="vertical-align: middle; margin-left: 10px;"><path fill="#3776ab" d="M54.5 5C30.4 5 32 15.4 32 15.4v10.8h23v3.2H22.8S7 27.6 7 52.3c0 24.7 13.8 23.8 13.8 23.8h8.2V64.6s-.4-13.8 13.6-13.8h23.4s13.1.2 13.1-12.7V17.7S81 5 54.5 5zm-13 7.5c2.4 0 4.3 1.9 4.3 4.3s-1.9 4.3-4.3 4.3-4.3-1.9-4.3-4.3 1.9-4.3 4.3-4.3z"/><path fill="#ffd43b" d="M55.5 105c24.1 0 22.5-10.4 22.5-10.4V83.8H55v-3.2h32.2s15.8 1.8 15.8-22.9c0-24.7-13.8-23.8-13.8-23.8H81v11.5s.4 13.8-13.6 13.8H44s-13.1-.2-13.1 12.7v20.4S29 105 55.5 105zm13-7.5c-2.4 0-4.3-1.9-4.3-4.3s1.9-4.3 4.3-4.3 4.3 1.9 4.3 4.3-1.9 4.3-4.3 4.3z"/></svg></h1>
    <p>Authorized User: <b>{st.session_state.user_id}</b> • Valid Until: <b>{st.session_state.valid_until}</b></p>
</div>
""", unsafe_allow_html=True)

if "exp_dt_obj" in st.session_state and not st.session_state.get("dismiss_exp_warn", False):
    rem_days = (st.session_state["exp_dt_obj"] - datetime.now().date()).days
    if 0 <= rem_days <= 5:
        day_txt = "TODAY" if rem_days == 0 else f"in {rem_days} day(s)"
        st.warning(f"⚠️ **Access Expiration Notice:** Your license for **{st.session_state.user_id}** expires **{day_txt}** ({st.session_state.valid_until}). Would you like to renew now?")
        rc1, rc2, _ = st.columns([1.2, 1.2, 3])
        with rc1:
            if st.button("🔄 Renew Now", type="primary", key="btn_renew_now"):
                st.session_state["show_renew_box"] = True
        with rc2:
            if st.button("Not Now (Remind Later)", key="btn_renew_later"):
                st.session_state["dismiss_exp_warn"] = True
                st.rerun()

        if st.session_state.get("show_renew_box", False):
            with st.container(border=True):
                st.markdown("**Renew Subscription:** Send your User ID to your Manager (**1-MONTH: PHP 150** | **3-MONTHS: PHP 400** | **5-MONTHS: PHP 600**) and enter your new code below:")
                new_rc = st.text_input("New Approval Code:", placeholder="YYYYMMDD-XXXXXXXX", key="inp_renew_code")
                rb1, rb2, _ = st.columns([1.2, 1.2, 3])
                with rb1:
                    if st.button("✅ Activate Renewal", type="primary", key="btn_act_renew"):
                        ok_r, msg_r = validate_web_code(st.session_state.user_id, new_rc)
                        if ok_r:
                            st.session_state.valid_until = msg_r
                            st.session_state["show_renew_box"] = False
                            st.session_state["dismiss_exp_warn"] = False
                            st.success(f"Renewed! Valid until {msg_r}")
                            st.rerun()
                        else:
                            st.error(msg_r)
                with rb2:
                    if st.button("Cancel", key="btn_cancel_renew"):
                        st.session_state["show_renew_box"] = False
                        st.rerun()

if st.button("🔒 Logout", key="btn_app_logout"):
    st.session_state.authenticated = False
    st.session_state.user_id = ""
    st.session_state.valid_until = ""
    st.rerun()

if 'welcome_msg' in st.session_state:
    st.success(st.session_state.welcome_msg)

tab2, tab1, tab3, tab4 = st.tabs(["🏢 1. Center & Officer Master List", "📊 2. Loan Portfolio Analyzer", "📈 3. Advanced Grant & Portfolio Breakdown", "4. Saved Tab 2 Reports"])
with tab1:
    SAVED_LOAN_FILE = "saved_loan_listing.bin"
    SAVED_LOAN_META = "saved_loan_meta.txt"
    
    loan_file = st.file_uploader("Upload Loan Listing (CSV or Excel)", type=["csv", "xlsx", "xls"])
    if loan_file is not None:
        with open(SAVED_LOAN_FILE, "wb") as f_out:
            f_out.write(loan_file.getvalue())
        with open(SAVED_LOAN_META, "w", encoding="utf-8") as f_meta:
            f_meta.write(f"{loan_file.name}|{datetime.now().strftime('%b %d, %Y %I:%M %p')}")
    elif os.path.exists(SAVED_LOAN_FILE):
        import io
        loan_file = io.BytesIO(open(SAVED_LOAN_FILE, "rb").read())
        if os.path.exists(SAVED_LOAN_META):
            parts = open(SAVED_LOAN_META, "r", encoding="utf-8").read().split("|")
            loan_file.name = parts[0]
            if len(parts) > 1:
                st.caption(f"Saved Loan Listing: **{parts[0]}** (Uploaded: {parts[1]})")
        else:
            loan_file.name = "saved_loan_listing.xlsx"
    if loan_file is not None:
        raw_preview = pd.read_csv(loan_file, header=None, nrows=25, keep_default_na=False) if loan_file.name.lower().endswith(".csv") else pd.read_excel(loan_file, header=None, nrows=25, keep_default_na=False)
        loan_file.seek(0)
        header_idx = 0
        for idx, row in raw_preview.iterrows():
            row_str = " ".join(str(x).lower() for x in row.values)
            if "loan group customer effective name" in row_str and "loan status" in row_str:
                header_idx = idx
                break

        df = pd.read_csv(loan_file, skiprows=header_idx, keep_default_na=False) if loan_file.name.lower().endswith(".csv") else pd.read_excel(loan_file, skiprows=header_idx, keep_default_na=False)
        df.columns = [str(c).strip() for c in df.columns]

        df["Loan principal balance"] = pd.to_numeric(df["Loan principal balance"].astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce").fillna(0.0)
        amt_col = next((c for c in df.columns if c.lower() in ("loan principal amount", "loan amount", "disbursed amount", "principal amount")), None)
        df["_Loan_Amt_Num"] = pd.to_numeric(df[amt_col].astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce").fillna(0.0) if amt_col else df["Loan principal balance"]

        if "Product type" not in df.columns:
            df["Product type"] = "Unspecified"
        df["Product type"] = df["Product type"].astype(str).str.strip()
        htl_mask = (df["Product type"].str.lower() == "group loan fixed plan") & (df["_Loan_Amt_Num"] >= 55000)
        df.loc[htl_mask, "Product type"] = "Group Loan Fixed Plan HTL"

        df["Center_Key"] = df["Loan group customer effective name"].astype(str).str.strip().str.lower()
        df["Status_Clean"] = df["Loan status"].astype(str).str.strip().str.lower()

        # Parse Loan grant date if present
        grant_col = next((c for c in df.columns if "grant date" in c.lower()), None)
        if grant_col:
            df["_Grant_DT"] = pd.to_datetime(df[grant_col], errors="coerce")
            valid_dates = df["_Grant_DT"].dropna()
        else:
            df["_Grant_DT"] = pd.NaT
            valid_dates = pd.Series(dtype="datetime64[ns]")

        grant_col = next((c for c in df.columns if "grant" in c.lower() or "disbursement date" in c.lower()), None)
        if grant_col:
            df["_Grant_Dt"] = pd.to_datetime(df[grant_col], errors="coerce")
            df["Loan grant date"] = df["_Grant_Dt"].dt.strftime("%Y-%m-%d").fillna("")
            df["_Grant_Period"] = df["_Grant_Dt"].dt.to_period("M")
        else:
            df["_Grant_Dt"] = pd.NaT
            df["Loan grant date"] = ""
            df["_Grant_Period"] = pd.NaT

        col1, col2 = st.columns(2)
        with col1:
            selected_role = st.selectbox("Group By Officer Role / Branch:", ["Sales Officer", "Relation officer", "Senior Account officer", "Branch (Overall)"])
        with col2:
            products = ["All Products"] + sorted([p for p in df["Product type"].unique() if p])
            selected_prod = st.selectbox("Filter Product Type:", products)



        all_modules = [
            "Active Count", "Active Principal",
            "PD Performing Count", "PD Performing Principal",
            "PD Non-Performing Count", "PD Non-Performing Principal",
            "Total Clients", "Total Principal Balance", "PAR %"
        ]
        selected_mods = st.multiselect("Select Report Columns (Multi-Select):", all_modules, default=all_modules)
        centers_lookup = st.session_state.df_centers.copy()
        centers_lookup["Center_Key"] = centers_lookup["Loan group customer effective name"].str.strip().str.lower()
        centers_lookup = centers_lookup.drop_duplicates(subset=["Center_Key"])

        merged = pd.merge(df, centers_lookup[["Center_Key", "Sales Officer", "Collection time", "Relation officer", "Senior Account officer"]], on="Center_Key", how="left")

        if selected_role == "Branch (Overall)":
            role_col = "Loan branch name"
            if role_col not in merged.columns:
                merged[role_col] = "OVERALL BRANCH"
            merged[role_col] = merged[role_col].fillna("").astype(str).str.strip()
            merged.loc[merged[role_col] == "", role_col] = "UNSPECIFIED BRANCH"
        else:
            role_col = selected_role
            merged[role_col] = merged[role_col].fillna("").astype(str).str.strip()
            merged.loc[merged[role_col] == "", role_col] = "UNASSIGNED / NO CENTER MATCH"

        if selected_prod != "All Products":
            merged = merged[merged["Product type"] == selected_prod].copy()




        valid_df = merged[merged["Status_Clean"].isin({"active", "past due performing", "past due non performing"})].copy()
        st.session_state["latest_valid_df"] = valid_df

        act_all = valid_df[valid_df["Status_Clean"] == "active"]
        pdp_all = valid_df[valid_df["Status_Clean"] == "past due performing"]
        pdnp_all = valid_df[valid_df["Status_Clean"] == "past due non performing"]
        tot_bal_all = valid_df["Loan principal balance"].sum()
        par_all = ((pdp_all["Loan principal balance"].sum() + pdnp_all["Loan principal balance"].sum()) / tot_bal_all * 100) if tot_bal_all > 0 else 0.0

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(f'<div class="kpi-card kpi-active"><div class="kpi-title">Active Portfolio</div><div class="kpi-value">₱ {act_all["Loan principal balance"].sum():,.2f}</div><div class="kpi-sub">{len(act_all):,} Active Clients</div></div>', unsafe_allow_html=True)
        with k2:
            st.markdown(f'<div class="kpi-card kpi-pdp"><div class="kpi-title">PD Performing</div><div class="kpi-value">₱ {pdp_all["Loan principal balance"].sum():,.2f}</div><div class="kpi-sub">{len(pdp_all):,} Clients</div></div>', unsafe_allow_html=True)
        with k3:
            st.markdown(f'<div class="kpi-card kpi-pdnp"><div class="kpi-title">PD Non-Performing</div><div class="kpi-value">₱ {pdnp_all["Loan principal balance"].sum():,.2f}</div><div class="kpi-sub">{len(pdnp_all):,} Clients</div></div>', unsafe_allow_html=True)
        with k4:
            st.markdown(f'<div class="kpi-card kpi-total"><div class="kpi-title">Total Balance & PAR %</div><div class="kpi-value">₱ {tot_bal_all:,.2f}</div><div class="kpi-sub">{len(valid_df):,} Clients • PAR: <b>{par_all:.2f}%</b></div></div>', unsafe_allow_html=True)
        rows_out = []
        for officer in sorted(valid_df[role_col].unique()):
            sub = valid_df[valid_df[role_col] == officer]
            act = sub[sub["Status_Clean"] == "active"]
            pdp = sub[sub["Status_Clean"] == "past due performing"]
            pdnp = sub[sub["Status_Clean"] == "past due non performing"]

            act_cnt, act_bal = len(act), act["Loan principal balance"].sum()
            pdp_cnt, pdp_bal = len(pdp), pdp["Loan principal balance"].sum()
            pdnp_cnt, pdnp_bal = len(pdnp), pdnp["Loan principal balance"].sum()
            tot_cnt = act_cnt + pdp_cnt + pdnp_cnt
            tot_bal = act_bal + pdp_bal + pdnp_bal
            par_pct = ((pdp_bal + pdnp_bal) / tot_bal * 100) if tot_bal > 0 else 0.0

            r = {role_col: officer}
            if "Active Count" in selected_mods: r["Active Count"] = act_cnt
            if "Active Principal" in selected_mods: r["Active Principal"] = round(act_bal, 2)
            if "PD Performing Count" in selected_mods: r["PD Performing Count"] = pdp_cnt
            if "PD Performing Principal" in selected_mods: r["PD Performing Principal"] = round(pdp_bal, 2)
            if "PD Non-Performing Count" in selected_mods: r["PD Non-Performing Count"] = pdnp_cnt
            if "PD Non-Performing Principal" in selected_mods: r["PD Non-Performing Principal"] = round(pdnp_bal, 2)
            if "Total Clients" in selected_mods: r["Total Clients"] = tot_cnt
            if "Total Principal Balance" in selected_mods: r["Total Principal Balance"] = round(tot_bal, 2)
            if "PAR %" in selected_mods: r["PAR %"] = round(par_pct, 2)
            rows_out.append(r)

        summary = pd.DataFrame(rows_out)
        if not summary.empty:
            tot_row = {role_col: "GRAND TOTAL"}
            for col in summary.columns:
                if col == role_col: continue
                if col == "PAR %":
                    tot_row[col] = round(par_all, 2)
                else:
                    tot_row[col] = round(summary[col].sum(), 2) if ("Principal" in col or "Balance" in col) else int(summary[col].sum())
            summary = pd.concat([summary, pd.DataFrame([tot_row])], ignore_index=True)

            fmt_dict = {}
            for col in summary.columns:
                if "Principal" in col or "Balance" in col: fmt_dict[col] = "₱ {:,.2f}"
                elif "Count" in col or "Clients" in col: fmt_dict[col] = "{:,}"
                elif col == "PAR %": fmt_dict[col] = "{:.2f}%"

            def style_rows(row):
                if row[role_col] == "GRAND TOTAL":
                    return ["background-color: #dbeafe; font-weight: bold; color: #0f2c59;"] * len(row)
                return [""] * len(row)

            def style_par(val):
                if isinstance(val, (int, float)):
                    if val >= 5.0: return "background-color: #fee2e2; color: #991b1b; font-weight: 600;"
                    elif val >= 3.0: return "background-color: #fef3c7; color: #92400e; font-weight: 600;"
                    else: return "background-color: #dcfce7; color: #166534; font-weight: 600;"
                return ""

            styled_df = summary.style.format(fmt_dict).apply(style_rows, axis=1)
            if "PAR %" in summary.columns:
                styled_df = styled_df.map(style_par, subset=["PAR %"])

            st.dataframe(styled_df, use_container_width=True, hide_index=True)

        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            summary.to_excel(writer, sheet_name="Officer_Summary", index=False)
            export_cols = ["Loan branch name", "Loan group customer effective name", "Sales Officer", "Relation officer", "Senior Account officer", "Loan customer customer number", "Loan customer effective name", "Product type", "Loan grant date", "Loan status", "Past due days", "Loan principal amount", "Loan principal balance"]
            merged[[c for c in export_cols if c in merged.columns]].to_excel(writer, sheet_name="Matched_Loan_Details", index=False)

        st.download_button("📥 Download Formatted Excel Report", data=buffer.getvalue(), file_name=f"Portfolio_{role_col.replace(' ', '_')}_{selected_prod.replace(' ', '_')}.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    SAVED_T2_DIR = "saved_tab2_reports"
    if st.button("Save Report to Tab 4 (Excel Folder)", key="save_t2_report_btn"):
        import re
        folder_name = re.sub(r'[^A-Za-z0-9_-]+', '_', str(role_col)).strip('_') or "General"
        target_dir = os.path.join(SAVED_T2_DIR, folder_name)
        os.makedirs(target_dir, exist_ok=True)
        ts = datetime.now().strftime("%Y-%m-%d_%I-%M-%S%p")
        prod_clean = re.sub(r'[^A-Za-z0-9_-]+', '_', str(selected_prod)).strip('_') or "All"
        xlsx_path = os.path.join(target_dir, f"{ts}_{prod_clean}.xlsx")
        with pd.ExcelWriter(xlsx_path, engine="openpyxl") as w_save:
            summary.to_excel(w_save, sheet_name="Summary_Report", index=False)
        st.success(f"Saved Excel file to folder: {folder_name}/{os.path.basename(xlsx_path)}")


        # Interactive Visual Charts Section
        if not summary.empty:
            st.markdown("---")
with tab2:
    st.subheader("Center & Officer Assignment Master List")

    with st.expander("✏️ Add or Update a Specific Center (Quick Form)", expanded=True):
        existing_centers = ["+ Add New Center"] + sorted([c for c in st.session_state.df_centers["Loan group customer effective name"].unique() if c])
        sel_c = st.selectbox("Select Existing Center to Edit (or Add New):", existing_centers)

        if sel_c != "+ Add New Center":
            match_row = st.session_state.df_centers[st.session_state.df_centers["Loan group customer effective name"] == sel_c].iloc[0]
            def_name, def_so, def_time, def_ro, def_sao = match_row["Loan group customer effective name"], match_row["Sales Officer"], match_row["Collection time"], match_row["Relation officer"], match_row["Senior Account officer"]
        else:
            def_name, def_so, def_time, def_ro, def_sao = "", "", "", "", ""

        with st.form("center_edit_form", clear_on_submit=False):
            fc1, fc2 = st.columns(2)
            with fc1:
                in_name = st.text_input("Center Name (Loan group customer effective name):", value=def_name)
                in_time = st.text_input("Collection Time (e.g., 10:00 AM):", value=def_time)
                in_sao = st.text_input("Senior Account Officer:", value=def_sao)
            with fc2:
                in_so = st.text_input("Sales Officer:", value=def_so)
                in_ro = st.text_input("Relation Officer:", value=def_ro)

            b1, b2 = st.columns([1, 4])
            with b1:
                submitted = st.form_submit_button("💾 Save / Update Center", type="primary")
            with b2:
                deleted = st.form_submit_button("🗑️ Delete Selected Center")

            if submitted:
                if not in_name.strip():
                    st.error("Center Name is required.")
                else:
                    clean_time = format_time_12h(in_time)
                    new_vals = [in_name.strip(), in_so.strip(), clean_time, in_ro.strip(), in_sao.strip()]
                    mask = st.session_state.df_centers["Loan group customer effective name"].str.lower() == in_name.strip().lower()
                    if mask.any():
                        idx = st.session_state.df_centers[mask].index[0]
                        st.session_state.df_centers.loc[idx] = new_vals
                        st.success(f"Updated '{in_name.strip()}'! Switch to Tab 2 to see updated totals.")
                    else:
                        st.session_state.df_centers = pd.concat([st.session_state.df_centers, pd.DataFrame([new_vals], columns=CENTER_COLS)], ignore_index=True)
                        st.success(f"Added new center '{in_name.strip()}'!")
                    st.rerun()

            if deleted and sel_c != "+ Add New Center":
                st.session_state.df_centers = st.session_state.df_centers[st.session_state.df_centers["Loan group customer effective name"] != sel_c].reset_index(drop=True)
                st.warning(f"Deleted '{sel_c}'.")
                st.rerun()
    up_centers = st.file_uploader("Upload Updated Centers (Excel/CSV)", type=["xlsx", "xls", "csv"])
    if up_centers is not None:
        xl = pd.ExcelFile(up_centers) if not up_centers.name.lower().endswith(".csv") else None
        uploaded = pd.read_csv(up_centers, keep_default_na=False) if up_centers.name.lower().endswith(".csv") else pd.read_excel(up_centers, sheet_name=("Sheet1" if "Sheet1" in xl.sheet_names else xl.sheet_names[0]), keep_default_na=False)
        col_map = {}
        for c in uploaded.columns:
            cl = str(c).strip().lower()
            if "loan group" in cl or "center" in cl: col_map[c] = "Loan group customer effective name"
            elif "sales" in cl or cl == "so": col_map[c] = "Sales Officer"
            elif "time" in cl: col_map[c] = "Collection time"
            elif "relation" in cl or cl == "ro": col_map[c] = "Relation officer"
            elif "senior" in cl or cl == "sao": col_map[c] = "Senior Account officer"
        uploaded = uploaded.rename(columns=col_map)
        for col in CENTER_COLS:
            if col not in uploaded.columns: uploaded[col] = ""
        uploaded = uploaded[CENTER_COLS].map(clean_val)
        uploaded["Collection time"] = uploaded["Collection time"].apply(format_time_12h)
        st.session_state.df_centers = uploaded[uploaded["Loan group customer effective name"] != ""].sort_values(by="Loan group customer effective name", key=lambda s: s.str.lower()).reset_index(drop=True)
        st.success("Center Master List updated for this session!")

    fc_s1, fc_s2 = st.columns([2, 1])
    with fc_s1:
        search_txt = st.text_input("🔍 Search Center, Officer, or Time:", placeholder="Type center name, officer, or time to filter...", key="t2_search")
    with fc_s2:
        so_list = ["All Sales Officers"] + sorted([s for s in st.session_state.df_centers["Sales Officer"].unique() if s])
        sel_so_filt = st.selectbox("Filter by Sales Officer:", so_list, key="t2_so_filt")

    st.session_state.df_centers = st.session_state.df_centers.sort_values(by="Loan group customer effective name", key=lambda s: s.str.lower()).reset_index(drop=True)
    view_df = st.session_state.df_centers.copy()
    if sel_so_filt != "All Sales Officers":
        view_df = view_df[view_df["Sales Officer"] == sel_so_filt]
    if search_txt.strip():
        q = search_txt.strip().lower()
        view_df = view_df[view_df.apply(lambda r: r.astype(str).str.lower().str.contains(q, na=False)).any(axis=1)]

    st.caption(f"Showing {len(view_df)} of {len(st.session_state.df_centers)} centers")
    edited_df = st.data_editor(view_df, num_rows="dynamic", use_container_width=True, key="centers_editor")

    if sel_so_filt == "All Sales Officers" and not search_txt.strip():
        st.session_state.df_centers = edited_df
    else:
        st.session_state.df_centers.update(edited_df)

    out_c = io.BytesIO()
    st.session_state.df_centers.to_excel(out_c, index=False)
    st.download_button("📥 Export Updated Master Excel", data=out_c.getvalue(), file_name="centers_master.xlsx")


with tab3:
    st.subheader("Advanced Grant Date & Portfolio Breakdown")
    if "latest_valid_df" not in st.session_state or st.session_state["latest_valid_df"] is None or st.session_state["latest_valid_df"].empty:
        st.info("Please upload your Loan Listing file in **Tab 2 (2. Loan Portfolio Analyzer)** first to unlock this breakdown.")
    else:
        adv_df = st.session_state["latest_valid_df"].copy()

        grant_col = next((c for c in adv_df.columns if "grant" in c.lower() or "disbursement date" in c.lower()), None)
        if grant_col:
            adv_df["_Grant_Dt"] = pd.to_datetime(adv_df[grant_col], errors="coerce")
            adv_df["Grant Month"] = adv_df["_Grant_Dt"].dt.strftime("%Y-%m").fillna("Unknown")
        else:
            adv_df["Grant Month"] = "All Dates"

        if "_Loan_Amt_Num" not in adv_df.columns:
            amt_col = next((c for c in adv_df.columns if c.lower() in ("loan principal amount", "loan amount", "disbursed amount", "principal amount")), None)
            adv_df["_Loan_Amt_Num"] = pd.to_numeric(adv_df[amt_col].astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce").fillna(0.0) if amt_col else adv_df["Loan principal balance"]

        c1, c2, c3 = st.columns(3)
        with c1:
            group_dim = st.selectbox(
                "Analyze & Group By:",
                ["Grant Month", "Product type", "Sales Officer", "Relation officer", "Senior Account officer", "Loan group customer effective name"],
                key="t3_group"
            )

        months_avail = sorted([m for m in adv_df["Grant Month"].unique() if m not in ("Unknown", "All Dates")])
        if months_avail:
            with c2:
                m_start = st.selectbox("Filter Grant From (YYYY-MM):", months_avail, index=0, key="t3_mstart")
            with c3:
                m_end = st.selectbox("Filter Grant To (YYYY-MM):", months_avail, index=len(months_avail) - 1, key="t3_mend")
            if m_start <= m_end:
                adv_df = adv_df[(adv_df["Grant Month"] >= m_start) & (adv_df["Grant Month"] <= m_end)].copy()

        all_t3_cols = [
            "Active Count", "Active Principal Amount", "Active Principal Balance",
            "PD Performing Count", "PD Performing Principal Amount", "PD Performing Principal Balance",
            "PD Non-Performing Count", "PD Non-Performing Principal Amount", "PD Non-Performing Principal Balance",
            "Total Clients", "Total Principal Amount", "Total Principal Balance", "PAR %"
        ]
        sel_t3_cols = st.multiselect("Select Columns to Display (Multi-Select):", all_t3_cols, default=all_t3_cols, key="t3_cols")

        adv_df[group_dim] = adv_df[group_dim].fillna("").astype(str).str.strip()
        adv_df.loc[adv_df[group_dim] == "", group_dim] = "UNASSIGNED"

        t3_rows = []
        for grp in sorted(adv_df[group_dim].unique()):
            sub = adv_df[adv_df[group_dim] == grp]
            act = sub[sub["Status_Clean"] == "active"]
            pdp = sub[sub["Status_Clean"] == "past due performing"]
            pdnp = sub[sub["Status_Clean"] == "past due non performing"]

            act_cnt, act_amt, act_bal = len(act), act["_Loan_Amt_Num"].sum(), act["Loan principal balance"].sum()
            pdp_cnt, pdp_amt, pdp_bal = len(pdp), pdp["_Loan_Amt_Num"].sum(), pdp["Loan principal balance"].sum()
            pdnp_cnt, pdnp_amt, pdnp_bal = len(pdnp), pdnp["_Loan_Amt_Num"].sum(), pdnp["Loan principal balance"].sum()

            tot_cnt = act_cnt + pdp_cnt + pdnp_cnt
            tot_amt = act_amt + pdp_amt + pdnp_amt
            tot_bal = act_bal + pdp_bal + pdnp_bal
            par_v = ((pdp_bal + pdnp_bal) / tot_bal * 100) if tot_bal > 0 else 0.0

            row_d = {group_dim: grp}
            if "Active Count" in sel_t3_cols: row_d["Active Count"] = act_cnt
            if "Active Principal Amount" in sel_t3_cols: row_d["Active Principal Amount"] = round(act_amt, 2)
            if "Active Principal Balance" in sel_t3_cols: row_d["Active Principal Balance"] = round(act_bal, 2)
            if "PD Performing Count" in sel_t3_cols: row_d["PD Performing Count"] = pdp_cnt
            if "PD Performing Principal Amount" in sel_t3_cols: row_d["PD Performing Principal Amount"] = round(pdp_amt, 2)
            if "PD Performing Principal Balance" in sel_t3_cols: row_d["PD Performing Principal Balance"] = round(pdp_bal, 2)
            if "PD Non-Performing Count" in sel_t3_cols: row_d["PD Non-Performing Count"] = pdnp_cnt
            if "PD Non-Performing Principal Amount" in sel_t3_cols: row_d["PD Non-Performing Principal Amount"] = round(pdnp_amt, 2)
            if "PD Non-Performing Principal Balance" in sel_t3_cols: row_d["PD Non-Performing Principal Balance"] = round(pdnp_bal, 2)
            if "Total Clients" in sel_t3_cols: row_d["Total Clients"] = tot_cnt
            if "Total Principal Amount" in sel_t3_cols: row_d["Total Principal Amount"] = round(tot_amt, 2)
            if "Total Principal Balance" in sel_t3_cols: row_d["Total Principal Balance"] = round(tot_bal, 2)
            if "PAR %" in sel_t3_cols: row_d["PAR %"] = round(par_v, 2)
            t3_rows.append(row_d)

        t3_df = pd.DataFrame(t3_rows)
        if not t3_df.empty:
            tot_r = {group_dim: "GRAND TOTAL"}
            for col in t3_df.columns:
                if col == group_dim: continue
                if col == "PAR %":
                    pd_all_b = adv_df[adv_df["Status_Clean"].isin({"past due performing", "past due non performing"})]["Loan principal balance"].sum()
                    tot_all_b = adv_df["Loan principal balance"].sum()
                    tot_r[col] = round((pd_all_b / tot_all_b * 100) if tot_all_b > 0 else 0.0, 2)
                else:
                    tot_r[col] = round(t3_df[col].sum(), 2) if ("Principal" in col or "Amount" in col or "Balance" in col) else int(t3_df[col].sum())
            t3_df = pd.concat([t3_df, pd.DataFrame([tot_r])], ignore_index=True)

            fmt3 = {}
            for col in t3_df.columns:
                if "Principal" in col or "Amount" in col or "Balance" in col: fmt3[col] = "₱ {:,.2f}"
                elif "Count" in col or "Clients" in col: fmt3[col] = "{:,}"
                elif col == "PAR %": fmt3[col] = "{:.2f}%"

            def style_t3_rows(row):
                if row[group_dim] == "GRAND TOTAL":
                    return ["background-color: #dbeafe; font-weight: bold; color: #0f2c59;"] * len(row)
                return [""] * len(row)

            st.dataframe(t3_df.style.format(fmt3).apply(style_t3_rows, axis=1), use_container_width=True, hide_index=True)

            buf3 = io.BytesIO()
            with pd.ExcelWriter(buf3, engine="openpyxl") as writer:
                t3_df.to_excel(writer, sheet_name="Grant_Portfolio_Breakdown", index=False)
            st.download_button(
                label="📥 Download Tab 3 Excel Report",
                data=buf3.getvalue(),
                file_name=f"Portfolio_Breakdown_By_{group_dim.replace(' ', '_')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="t3_dl"
            )


with tab4:
    st.subheader("Stored Loan Portfolio Excel Folder (from Tab 2)")
    SAVED_T2_DIR = "saved_tab2_reports"
    os.makedirs(SAVED_T2_DIR, exist_ok=True)

    all_excel_files = []
    branch_dir = os.path.join(SAVED_T2_DIR, "Branch")
    if os.path.isdir(branch_dir) and not os.listdir(branch_dir):
        os.rmdir(branch_dir)
    default_folders = ["Sales_Officer", "Senior_Account_officer", "Loan_branch_name"]
    for df_name in default_folders:
        os.makedirs(os.path.join(SAVED_T2_DIR, df_name), exist_ok=True)
    folders = ["All Folders"] + default_folders
    for root, dirs, files in os.walk(SAVED_T2_DIR):
        rel_folder = os.path.relpath(root, SAVED_T2_DIR)
        if rel_folder != "." and rel_folder not in folders:
            folders.append(rel_folder)
        for fn in files:
            if fn.lower().endswith(".xlsx"):
                full_p = os.path.join(root, fn)
                disp_folder = "Root" if rel_folder == "." else rel_folder
                all_excel_files.append((disp_folder, fn, full_p))

    all_excel_files.sort(key=lambda x: os.path.getmtime(x[2]), reverse=True)

    if not all_excel_files:
        st.info("No saved Excel reports yet. Generate a report in Tab 2 and click 'Save Report to Tab 4 (Excel Folder)'.")
    else:
        f_col1, f_col2 = st.columns([2, 1])
        with f_col1:
            sel_folder = st.selectbox("Filter by Folder:", sorted(folders), key="t4_folder_select")
        filtered_files = [x for x in all_excel_files if sel_folder == "All Folders" or x[0] == sel_folder]

        with f_col2:
            st.write("")
            if st.button(f"Prepare Folder ZIP ({len(filtered_files)} files)", key="t4_prep_zip"):
                import zipfile
                zip_buf = io.BytesIO()
                with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
                    for disp_f, fn, full_p in filtered_files:
                        zf.write(full_p, arcname=os.path.join(disp_f, fn))
                st.session_state["t4_ready_zip"] = (sel_folder, zip_buf.getvalue())
            if "t4_ready_zip" in st.session_state and st.session_state["t4_ready_zip"][0] == sel_folder:
                st.download_button(
                    "Click to Download ZIP",
                    data=st.session_state["t4_ready_zip"][1],
                    file_name=f"Stored_Reports_{sel_folder}.zip",
                    mime="application/zip",
                    key="t4_zip_dl"
                )

        if not filtered_files:
            st.info(f"No Excel reports saved inside '{sel_folder}' yet.")
            st.stop()
        file_map = {f"[{disp_f}] {fn}": (disp_f, fn, full_p) for disp_f, fn, full_p in filtered_files}
        chosen_label = st.selectbox("Select Stored Excel File:", list(file_map.keys()), key="t4_select")
        if not chosen_label or chosen_label not in file_map:
            st.info("Select a stored Excel file from the dropdown above (or save a new report in Tab 2).")
            st.stop()
        chosen_folder, chosen_fn, chosen_path = file_map[chosen_label]

        # --- File Management Expander (Rename / Move / Bulk Delete) ---
        with st.expander("Manage Files & Folders (Rename, Move, or Bulk Delete)"):
            import re as _re
            m_col1, m_col2 = st.columns(2)
            with m_col1:
                st.markdown("**Rename Selected File**")
                new_name_in = st.text_input("New filename (.xlsx):", value=chosen_fn, key="t4_rename_in")
                if st.button("Apply Rename", key="t4_rename_btn"):
                    clean_fn = _re.sub(r'[^A-Za-z0-9_.-]+', '_', new_name_in).strip('_')
                    if clean_fn and not clean_fn.lower().endswith(".xlsx"):
                        clean_fn += ".xlsx"
                    if clean_fn:
                        dest_path = os.path.join(os.path.dirname(chosen_path), clean_fn)
                        os.rename(chosen_path, dest_path)
                        st.success(f"Renamed to {clean_fn}")
                        st.rerun()

            with m_col2:
                st.markdown("**Move to Folder**")
                target_folder_in = st.text_input("Target folder name (existing or new):", value=chosen_folder, key="t4_move_in")
                if st.button("Move File", key="t4_move_btn"):
                    clean_dir = _re.sub(r'[^A-Za-z0-9_-]+', '_', target_folder_in).strip('_') or "General"
                    new_dir_path = os.path.join(SAVED_T2_DIR, clean_dir)
                    os.makedirs(new_dir_path, exist_ok=True)
                    shutil.move(chosen_path, os.path.join(new_dir_path, chosen_fn))
                    st.success(f"Moved to {clean_dir}/{chosen_fn}")
                    st.rerun()

            st.divider()
            st.markdown("**Bulk Delete Multiple Files**")
            to_delete = st.multiselect("Select files to permanently delete:", list(file_map.keys()), key="t4_bulk_del_sel")
            if to_delete and st.button(f"Delete Selected ({len(to_delete)} files)", key="t4_bulk_del_btn"):
                for lbl in to_delete:
                    _, _, del_p = file_map[lbl]
                    if os.path.exists(del_p):
                        os.remove(del_p)
                st.rerun()

        chosen_df = cached_read_excel_path(chosen_path, os.path.getmtime(chosen_path))
        st.dataframe(chosen_df, use_container_width=True, hide_index=True)

        c1, c2 = st.columns([2, 1])
        with c1:
            with open(chosen_path, "rb") as f_xlsx:
                st.download_button(
                    "Download Selected Excel (.xlsx)",
                    data=f_xlsx.read(),
                    file_name=chosen_fn,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    key="t4_dl"
                )
        with c2:
            if st.button("Delete This Excel File", key="t4_del"):
                os.remove(chosen_path)
                st.rerun()
