import streamlit as st
import pandas as pd
import hashlib
import os
import io
from datetime import datetime, timedelta

st.set_page_config(page_title="Manager Approval Key Generator", page_icon="🔑", layout="centered")

ADMIN_PASSWORD = os.environ.get("KEYGEN_PASSWORD", "admin2027")
SECRET_MASTER_SALT = os.environ.get("SECRET_MASTER_SALT", "ONEPUHUNAN_BM_SECRET_2027")
ANALYZER_URL = "https://streamlit.app"
AO_TOOL_URL = "https://streamlit.app"

DURATION_OPTIONS = {
    "2 Weeks (14 Days)": (14, 0),
    "1 Month - PHP 150 (30 Days)": (30, 150),
    "3 Months - PHP 400 (90 Days)": (90, 400),
    "5 Months - PHP 600 (150 Days)": (150, 600),
    "5 Months - PHP 200 (150 Days)": (150, 200),
    "10 Months - PHP 300 (300 Days)": (300, 300),
    "Custom Expiration Date": (0, 0),
}

if "kg_auth" not in st.session_state:
    st.session_state.kg_auth = False
if "issued_log" not in st.session_state:
    st.session_state.issued_log = []

st.markdown("""
<div style="background: linear-gradient(135deg, #0f2c59 0%, #1d4ed8 100%); padding: 18px 22px; border-radius: 12px; color: white; margin-bottom: 18px;">
    <h2 style="margin:0; font-size:22px;">🔑 Manager Approval Key Generator</h2>
    <p style="margin:4px 0 0 0; font-size:13px; color:#dbeafe;">Code Issuer • Status Verifier • Sales & Expiration Tracker</p>
</div>
""", unsafe_allow_html=True)

if not st.session_state.kg_auth:
    pwd = st.text_input("Enter Private Manager Password:", type="password")
    if st.button("Unlock Generator", type="primary", use_container_width=True):
        if pwd == ADMIN_PASSWORD:
            st.session_state.kg_auth = True
            st.rerun()
        else:
            st.error("Incorrect Manager Password.")
    st.stop()

if st.button("🔒 Logout", key="btn_kg_logout"):
    st.session_state.kg_auth = False
    st.rerun()

t_gen, t_ao, t_chk, t_log = st.tabs([
    "🔑 Data Analyzer Key",
    "📱 PY-AO Tool Key",
    "🔍 Verify Code Status",
    "📋 Issued Log & Excel"
])
def render_generator_ui(app_label, target_url, key_prefix):
    user_id = st.text_input("User ID / Branch Name (e.g., BUTUAN-01):", value="BUTUAN-01", key=f"{key_prefix}_uid").strip().upper()
    plan = st.selectbox("Select Access Plan / Duration:", list(DURATION_OPTIONS.keys()), key=f"{key_prefix}_plan")

    custom_price = 0
    if plan == "Custom Expiration Date":
        c1, c2 = st.columns(2)
        with c1:
            custom_dt = st.date_input("Select Expiration Date:", value=datetime.now().date() + timedelta(days=30), min_value=datetime.now().date(), key=f"{key_prefix}_dt")
        with c2:
            custom_price = st.number_input("Amount (PHP):", min_value=0, value=150, step=50, key=f"{key_prefix}_pr")
        exp_dt = datetime.combine(custom_dt, datetime.min.time())
        days_valid = (exp_dt.date() - datetime.now().date()).days
    else:
        days_valid, custom_price = DURATION_OPTIONS[plan]
        exp_dt = datetime.now() + timedelta(days=days_valid)

    if st.button(f"Generate {app_label} Code", type="primary", use_container_width=True, key=f"{key_prefix}_btn"):
        if not user_id:
            st.warning("Please enter a User ID first.")
        else:
            exp_str = exp_dt.strftime("%Y%m%d")
            sig = hashlib.sha256(f"{user_id}:{exp_str}:{SECRET_MASTER_SALT}".encode()).hexdigest().upper()[:8]
            code = f"{exp_str}-{sig}"

            st.session_state.issued_log.insert(0, {
                "Issued Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "Module": app_label,
                "User ID": user_id,
                "Plan": plan,
                "Amount (PHP)": custom_price,
                "Approval Code": code,
                "Valid Until": exp_dt.strftime("%Y-%m-%d"),
                "Days": days_valid
            })

            st.success(f"Generated for **{user_id}** ({app_label}) — Valid until **{exp_dt.strftime('%b %d, %Y')}** ({days_valid} days)")
            st.markdown("**1. Tap copy icon for Approval Code only:**")
            st.code(code, language="text")

            invite_msg = (
                f"✅ {app_label.upper()} ACCESS\n"
                f"Web Link: {target_url}\n"
                f"User ID: {user_id}\n"
                f"Approval Code: {code}\n"
                f"Plan: {plan}\n"
                f"Valid Until: {exp_dt.strftime('%b %d, %Y')}"
            )
            st.markdown("**2. Ready-to-Send Messenger / Viber Message (Tap copy icon):**")
            st.code(invite_msg, language="text")

with t_gen:
    render_generator_ui("Python Data Analyzer", ANALYZER_URL, "da")

with t_ao:
    render_generator_ui("PY-AO Tool (Calculator & Bulk SMS)", AO_TOOL_URL, "ao")

with t_chk:
    st.subheader("Check Existing Code Status")
    chk_uid = st.text_input("User ID to Verify:", placeholder="e.g., BUTUAN-01", key="chk_u").strip().upper()
    chk_code = st.text_input("Approval Code to Verify:", placeholder="YYYYMMDD-XXXXXXXX", key="chk_c").strip().upper()

    if st.button("Check Status", type="primary", use_container_width=True):
        parts = chk_code.split("-")
        if not chk_uid or len(parts) != 2 or len(parts[0]) != 8 or not parts[0].isdigit():
            st.error("Invalid format. Enter both User ID and YYYYMMDD-XXXXXXXX code.")
        else:
            exp_s, sig_s = parts[0], parts[1]
            expected = hashlib.sha256(f"{chk_uid}:{exp_s}:{SECRET_MASTER_SALT}".encode()).hexdigest().upper()[:8]
            if sig_s != expected:
                st.error("❌ INVALID CODE: Signature does not match this User ID.")
            else:
                exp_d = datetime.strptime(exp_s, "%Y%m%d").date()
                today_d = datetime.now().date()
                rem_days = (exp_d - today_d).days
                if rem_days < 0:
                    st.error(f"⛔ EXPIRED: Expired on **{exp_d.strftime('%b %d, %Y')}** ({abs(rem_days)} days ago).")
                else:
                    st.success(f"✅ ACTIVE: Valid until **{exp_d.strftime('%b %d, %Y')}** (**{rem_days} days remaining**).")

with t_log:
    st.subheader("Session Issued Codes & Sales Summary")
    if not st.session_state.issued_log:
        st.info("No codes generated yet in this session. Generate a code in Tab 1 or Tab 2 to record it here.")
    else:
        df_log = pd.DataFrame(st.session_state.issued_log)
        m1, m2 = st.columns(2)
        m1.metric("Codes Issued", len(df_log))
        m2.metric("Total Amount (PHP)", f"₱ {df_log['Amount (PHP)'].sum():,.2f}")
        st.dataframe(df_log, use_container_width=True, hide_index=True)

        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as w:
            df_log.to_excel(w, sheet_name="Issued_Codes", index=False)
        st.download_button(
            "📥 Download Issued Codes Excel",
            data=buf.getvalue(),
            file_name=f"Issued_Codes_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )def render_generator_ui(app_label, target_url, key_prefix):
    user_id = st.text_input("User ID / Branch Name (e.g., BUTUAN-01):", value="BUTUAN-01", key=f"{key_prefix}_uid").strip().upper()
    plan = st.selectbox("Select Access Plan / Duration:", list(DURATION_OPTIONS.keys()), key=f"{key_prefix}_plan")

    custom_price = 0
    if plan == "Custom Expiration Date":
        c1, c2 = st.columns(2)
        with c1:
            custom_dt = st.date_input("Select Expiration Date:", value=datetime.now().date() + timedelta(days=30), min_value=datetime.now().date(), key=f"{key_prefix}_dt")
        with c2:
            custom_price = st.number_input("Amount (PHP):", min_value=0, value=150, step=50, key=f"{key_prefix}_pr")
        exp_dt = datetime.combine(custom_dt, datetime.min.time())
        days_valid = (exp_dt.date() - datetime.now().date()).days
    else:
        days_valid, custom_price = DURATION_OPTIONS[plan]
        exp_dt = datetime.now() + timedelta(days=days_valid)

    if st.button(f"Generate {app_label} Code", type="primary", use_container_width=True, key=f"{key_prefix}_btn"):
        if not user_id:
            st.warning("Please enter a User ID first.")
        else:
            exp_str = exp_dt.strftime("%Y%m%d")
            sig = hashlib.sha256(f"{user_id}:{exp_str}:{SECRET_MASTER_SALT}".encode()).hexdigest().upper()[:8]
            code = f"{exp_str}-{sig}"

            st.session_state.issued_log.insert(0, {
                "Issued Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "Module": app_label,
                "User ID": user_id,
                "Plan": plan,
                "Amount (PHP)": custom_price,
                "Approval Code": code,
                "Valid Until": exp_dt.strftime("%Y-%m-%d"),
                "Days": days_valid
            })

            st.success(f"Generated for **{user_id}** ({app_label}) — Valid until **{exp_dt.strftime('%b %d, %Y')}** ({days_valid} days)")
            st.markdown("**1. Tap copy icon for Approval Code only:**")
            st.code(code, language="text")

            invite_msg = (
                f"✅ {app_label.upper()} ACCESS\n"
                f"Web Link: {target_url}\n"
                f"User ID: {user_id}\n"
                f"Approval Code: {code}\n"
                f"Plan: {plan}\n"
                f"Valid Until: {exp_dt.strftime('%b %d, %Y')}"
            )
            st.markdown("**2. Ready-to-Send Messenger / Viber Message (Tap copy icon):**")
            st.code(invite_msg, language="text")

with t_gen:
    render_generator_ui("Python Data Analyzer", ANALYZER_URL, "da")

with t_ao:
    render_generator_ui("PY-AO Tool (Calculator & Bulk SMS)", AO_TOOL_URL, "ao")

with t_chk:
    st.subheader("Check Existing Code Status")
    chk_uid = st.text_input("User ID to Verify:", placeholder="e.g., BUTUAN-01", key="chk_u").strip().upper()
    chk_code = st.text_input("Approval Code to Verify:", placeholder="YYYYMMDD-XXXXXXXX", key="chk_c").strip().upper()

    if st.button("Check Status", type="primary", use_container_width=True):
        parts = chk_code.split("-")
        if not chk_uid or len(parts) != 2 or len(parts[0]) != 8 or not parts[0].isdigit():
            st.error("Invalid format. Enter both User ID and YYYYMMDD-XXXXXXXX code.")
        else:
            exp_s, sig_s = parts[0], parts[1]
            expected = hashlib.sha256(f"{chk_uid}:{exp_s}:{SECRET_MASTER_SALT}".encode()).hexdigest().upper()[:8]
            if sig_s != expected:
                st.error("❌ INVALID CODE: Signature does not match this User ID.")
            else:
                exp_d = datetime.strptime(exp_s, "%Y%m%d").date()
                today_d = datetime.now().date()
                rem_days = (exp_d - today_d).days
                if rem_days < 0:
                    st.error(f"⛔ EXPIRED: Expired on **{exp_d.strftime('%b %d, %Y')}** ({abs(rem_days)} days ago).")
                else:
                    st.success(f"✅ ACTIVE: Valid until **{exp_d.strftime('%b %d, %Y')}** (**{rem_days} days remaining**).")

with t_log:
    st.subheader("Session Issued Codes & Sales Summary")
    if not st.session_state.issued_log:
        st.info("No codes generated yet in this session. Generate a code in Tab 1 or Tab 2 to record it here.")
    else:
        df_log = pd.DataFrame(st.session_state.issued_log)
        m1, m2 = st.columns(2)
        m1.metric("Codes Issued", len(df_log))
        m2.metric("Total Amount (PHP)", f"₱ {df_log['Amount (PHP)'].sum():,.2f}")
        st.dataframe(df_log, use_container_width=True, hide_index=True)

        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as w:
            df_log.to_excel(w, sheet_name="Issued_Codes", index=False)
        st.download_button(
            "📥 Download Issued Codes Excel",
            data=buf.getvalue(),
            file_name=f"Issued_Codes_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )