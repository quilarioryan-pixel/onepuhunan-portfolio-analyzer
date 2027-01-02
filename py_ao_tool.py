import streamlit as st
import hashlib, re
from datetime import datetime

st.set_page_config(page_title="PY-AO Tool", page_icon="📱", layout="centered")
SECRET_MASTER_SALT = "ONEPUHUNAN_BM_SECRET_2027"

def verify_code(uid, code):
    u = uid.strip().upper()
    parts = code.strip().upper().split("-")
    if not u or len(parts) != 2 or len(parts[0]) != 8 or not parts[0].isdigit():
        return False, "Invalid format. Enter User ID and YYYYMMDD-XXXXXXXX."
    exp_s, sig_s = parts[0], parts[1]
    expected = hashlib.sha256(f"{u}:{exp_s}:{SECRET_MASTER_SALT}".encode()).hexdigest().upper()[:8]
    if sig_s != expected:
        return False, "Invalid Approval Code for this User ID."
    exp_d = datetime.strptime(exp_s, "%Y%m%d").date()
    rem = (exp_d - datetime.now().date()).days
    if rem < 0:
        return False, f"EXPIRED on {exp_d.strftime('%b %d, %Y')}."
    return True, f"Authorized User: {u} • Valid Until: {exp_d.strftime('%b %d, %Y')} ({rem} days left)"

if "ao_auth" not in st.session_state:
    st.session_state.ao_auth = False
    st.session_state.ao_banner = ""

st.markdown("""
<div style="background: linear-gradient(135deg, #0f2c59 0%, #1d4ed8 100%); padding: 16px 20px; border-radius: 12px; color: white; margin-bottom: 16px;">
    <h2 style="margin:0; font-size:22px;">📱 PY-AO Tool</h2>
    <p style="margin:4px 0 0 0; font-size:13px; color:#dbeafe;">Loan & DBR Calculator • Bulk SMS Number Cleaner</p>
</div>
""", unsafe_allow_html=True)

if not st.session_state.ao_auth:
    st.markdown("""
    <div style="background:#f8fafc; border:1px solid #cbd5e1; border-left:5px solid #1d4ed8; padding:12px 16px; border-radius:8px; margin-bottom:14px;">
        <div style="font-weight:700; color:#0f172a; font-size:15px; margin-bottom:4px;">💳 Access Subscription Plans</div>
        <div style="color:#334155; font-size:14px;">• <b>5-Month Access:</b> PHP 200 &nbsp;&nbsp;|&nbsp;&nbsp; • <b>10-Month Access:</b> PHP 300</div>
    </div>
    """, unsafe_allow_html=True)
    uid_in = st.text_input("User ID / Branch Name:", placeholder="e.g. RYAN")
    code_in = st.text_input("Approval Code:", placeholder="YYYYMMDD-XXXXXXXX")
    if st.button("Unlock PY-AO Tool", type="primary", use_container_width=True):
        ok, msg = verify_code(uid_in, code_in)
        if ok:
            st.session_state.ao_auth = True
            st.session_state.ao_banner = msg
            st.rerun()
        else:
            st.error(msg)
    st.stop()

st.success(st.session_state.ao_banner)
if st.button("🔒 Logout"):
    st.session_state.ao_auth = False
    st.rerun()

t_calc, t_sms = st.tabs(["🧮 Loan & DBR Calculator", "📲 Bulk SMS Formatter"])

with t_calc:
    prod = st.selectbox("Select Loan Product:", ["Regular Loan (OPL)", "Business Expansion Loan (GL2)", "Motorcycle Cash Loan (MCL)"])
    term = st.selectbox("Select MCL Term:", ["1 yr (26 payments)", "2 yrs (48 payments)", "3 yrs (72 payments)"]) if prod == "Motorcycle Cash Loan (MCL)" else ""
    gs = st.number_input("Gross Sales (GS):", min_value=0.0, step=1000.0)
    ol_txt = st.text_input("Other Loans Monthly (comma or +):", placeholder="e.g. 1500, 800")

    if st.button("Calculate Eligibility", type="primary", use_container_width=True):
        if gs <= 0:
            st.error("Gross Sales must be greater than 0.")
        else:
            ol = sum(float(x) for x in re.split(r'[+,\s]+', ol_txt.strip()) if x) if ol_txt.strip() else 0.0
            pm = gs * 0.25
            if prod == "Regular Loan (OPL)":
                tiers, code_n, min_a = list(range(9000, 27001, 3000)) + list(range(30000, 300001, 5000)), "OPL", 9000
            else:
                tiers, code_n, min_a = list(range(30000, 200001, 5000)), ("GL2" if "GL2" in prod else "MCL"), 30000

            elig = []
            for a in tiers:
                if prod == "Regular Loan (OPL)": mo = a * 0.20
                elif prod == "Business Expansion Loan (GL2)": mo = a * 0.10
                elif term == "1 yr (26 payments)": mo = a * 0.10
                elif term == "2 yrs (48 payments)": mo = a * 0.06
                else:
                    mo = 1600 + ((a - 30000) // 5000) * 200 + (100 if a >= 105000 else 0) + (100 if a >= 120000 else 0)
                dbr = ((mo + ol) / pm) * 100
                if dbr <= 40.000001:
                    elig.append({"Product": code_n, "Loan Amount": f"₱{a:,.2f}", "Monthly": f"₱{mo:,.2f}", "DBR": f"{dbr:.2f}%"})

            if not elig:
                st.error(f"NOT ELIGIBLE (PM: ₱{pm:,.2f} | OL Mo: ₱{ol:,.2f}) — Below ₱{min_a:,} minimum.")
            else:
                best = elig[-1]
                st.success(f"MAX {code_n}: {best['Loan Amount']} | Monthly: {best['Monthly']} | DBR: {best['DBR']}")
                st.dataframe(list(reversed(elig)), use_container_width=True, hide_index=True)

with t_sms:
    st.info("Paste numbers from Excel or your Master List to clean them for Smart, TNT, Globe, TM, and DITO.")
    raw = st.text_area("Paste Mobile Numbers:", height=160, placeholder="09171234567\n9981234567\n+639911234567")
    if st.button("Clean & Format Numbers", type="primary", use_container_width=True):
        valid, seen = [], set()
        for t in re.split(r'[\n,;\t\s]+', raw.strip()):
            d = re.sub(r'\D', '', t)
            if d.startswith("63") and len(d) == 12: d = "0" + d[2:]
            elif d.startswith("9") and len(d) == 10: d = "0" + d
            if d.startswith("09") and len(d) == 11 and d not in seen:
                seen.add(d); valid.append(d)
        if valid:
            st.success(f"Found {len(valid)} valid PH numbers!")
            st.code("\n".join(valid), language="text")
        else:
            st.warning("No valid 11-digit Philippine numbers found.")