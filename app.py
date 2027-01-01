import streamlit as st
import pandas as pd
import io
import os

st.set_page_config(page_title="OnePuhunan Portfolio Analyzer", layout="wide")

# Simple Password Gate for Branch Security
APP_PASSWORD = os.environ.get("APP_PASSWORD", "onepuhunan2027")

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("OnePuhunan - Portfolio Analyzer Login")
    pwd = st.text_input("Enter Branch Access Password:", type="password")
    if st.button("Login"):
        if pwd == APP_PASSWORD:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Incorrect password.")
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
        df_c = pd.read_excel(MASTER_FILE).fillna("")
        for col in CENTER_COLS:
            if col not in df_c.columns:
                df_c[col] = ""
        df_c = df_c[CENTER_COLS].map(clean_val)
        df_c["Collection time"] = df_c["Collection time"].apply(format_time_12h)
        st.session_state.df_centers = df_c
    else:
        st.session_state.df_centers = pd.DataFrame(columns=CENTER_COLS)

st.title("OnePuhunan - Center Manager & Loan Portfolio Analyzer")

tab1, tab2 = st.tabs(["1. Loan Portfolio Analyzer", "2. Center & Officer Master List"])

with tab1:
    loan_file = st.file_uploader("Upload Loan Listing (CSV or Excel)", type=["csv", "xlsx", "xls"])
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

        col1, col2 = st.columns(2)
        with col1:
            role_col = st.selectbox("Group By Officer Role:", ["Sales Officer", "Relation officer", "Senior Account officer"])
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
        merged[role_col] = merged[role_col].fillna("").astype(str).str.strip()
        merged.loc[merged[role_col] == "", role_col] = "UNASSIGNED / NO CENTER MATCH"

        if selected_prod != "All Products":
            merged = merged[merged["Product type"] == selected_prod].copy()

        valid_df = merged[merged["Status_Clean"].isin({"active", "past due performing", "past due non performing"})].copy()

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
                    tot_pd = valid_df[valid_df["Status_Clean"].isin({"past due performing", "past due non performing"})]["Loan principal balance"].sum()
                    tot_all = valid_df["Loan principal balance"].sum()
                    tot_row[col] = round((tot_pd / tot_all * 100) if tot_all > 0 else 0.0, 2)
                else:
                    tot_row[col] = round(summary[col].sum(), 2) if ("Principal" in col or "Balance" in col) else int(summary[col].sum())
            summary = pd.concat([summary, pd.DataFrame([tot_row])], ignore_index=True)

        st.dataframe(summary, use_container_width=True, hide_index=True)

        # Download Excel Button
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            summary.to_excel(writer, sheet_name="Officer_Summary", index=False)
            export_cols = ["Loan branch name", "Loan group customer effective name", "Sales Officer", "Relation officer", "Senior Account officer", "Loan customer customer number", "Loan customer effective name", "Product type", "Loan status", "Past due days", "Loan principal amount", "Loan principal balance"]
            merged[[c for c in export_cols if c in merged.columns]].to_excel(writer, sheet_name="Matched_Loan_Details", index=False)

        st.download_button(
            label="Download Excel Report",
            data=buffer.getvalue(),
            file_name=f"Portfolio_{role_col.replace(' ', '_')}_{selected_prod.replace(' ', '_')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

with tab2:
    st.subheader("Center & Officer Assignment Master List")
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
        st.session_state.df_centers = uploaded[uploaded["Loan group customer effective name"] != ""].reset_index(drop=True)
        st.success("Center Master List updated for this session!")

    edited_df = st.data_editor(st.session_state.df_centers, num_rows="dynamic", use_container_width=True)
    st.session_state.df_centers = edited_df

    out_c = io.BytesIO()
    edited_df.to_excel(out_c, index=False)
    st.download_button("Export Updated Master Excel", data=out_c.getvalue(), file_name="centers_master.xlsx")
