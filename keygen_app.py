import streamlit as st
import hashlib
import os
from datetime import datetime, timedelta

st.set_page_config(page_title="Manager Approval Key Generator", page_icon="🔑", layout="centered")

ADMIN_PASSWORD = os.environ.get("KEYGEN_PASSWORD", "admin2027")
SECRET_MASTER_SALT = os.environ.get("SECRET_MASTER_SALT", "ONEPUHUNAN_BM_SECRET_2027")

DURATION_OPTIONS = {
    "2 Weeks (14 Days)": 14,
    "1 Month - PHP 150 (30 Days)": 30,
    "3 Months - PHP 400 (90 Days)": 90,
    "5 Months - PHP 600 (150 Days)": 150,
}

if "kg_auth" not in st.session_state:
    st.session_state.kg_auth = False

st.markdown("""
<div style="background: linear-gradient(135deg, #0f2c59 0%, #1d4ed8 100%); padding: 18px 22px; border-radius: 12px; color: white; margin-bottom: 18px;">
    <h2 style="margin:0; font-size:22px;">🔑 Manager Approval Key Generator</h2>
    <p style="margin:4px 0 0 0; font-size:13px; color:#dbeafe;">Mobile & Desktop Access Code Portal</p>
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

user_id = st.text_input("User ID / Branch Name (e.g., BUTUAN-01):", value="BUTUAN-01").strip().upper()
plan = st.selectbox("Select Access Duration:", list(DURATION_OPTIONS.keys()))

if st.button("Generate Approval Code", type="primary", use_container_width=True):
    if not user_id:
        st.warning("Please enter a User ID first.")
    else:
        days = DURATION_OPTIONS[plan]
        exp_dt = datetime.now() + timedelta(days=days)
        exp_str = exp_dt.strftime("%Y%m%d")
        sig = hashlib.sha256(f"{user_id}:{exp_str}:{SECRET_MASTER_SALT}".encode()).hexdigest().upper()[:8]
        code = f"{exp_str}-{sig}"

        st.success(f"Generated for **{user_id}** ({plan}) — Valid until **{exp_dt.strftime('%b %d, %Y')}**")
        st.markdown("**Tap the copy icon on the right of the code box below:**")
        st.code(code, language="text")
        st.caption("Shareable Message Preview:")
        st.code(f"User ID: {user_id}\nApproval Code: {code}\nValid Until: {exp_dt.strftime('%b %d, %Y')}", language="text")
