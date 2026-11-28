
import streamlit as st
import pandas as pd

from pdf_extractor import extract_text_from_pdf
from contract_analyzer import analyze_contract
from database import initialize_database, save_audit, get_audit_history
from report_generator import generate_report
from gemini_analyzer import analyze_contract_with_gemini


# ==========================================
# PAGE SETTINGS
# ==========================================

st.set_page_config(
    page_title="Legal Contract Risk Auditor",
    page_icon="⚖️",
    layout="wide"
)

initialize_database()


# ==========================================
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg,#10152f,#202b55,#30245c);
    color: white;
}

h1,h2,h3,p,label {
    color: white !important;
}

.main-title {
    font-size: 36px;
    font-weight: 800;
    color: #a78bfa;
}

.card {
    background: linear-gradient(135deg,#293765,#443477);
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #6573a9;
    margin-bottom: 15px;
}

.metric {
    font-size: 30px;
    font-weight: bold;
    color: #67e8f9;
}

.stButton>button {
    background: linear-gradient(90deg,#7c3aed,#2563eb);
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">⚖️ Legal Contract Risk Auditor</div>',
    unsafe_allow_html=True
)

st.write("AI-Assisted Intelligent Contract Analysis System")

st.divider()


# ==========================================
# NAVIGATION
# ==========================================

menu = st.sidebar.selectbox(
    "Navigation",
    ["Dashboard", "Contract Analysis", "Audit History"]
)


# ==========================================
# DASHBOARD
# ==========================================

if menu == "Dashboard":

    st.header("📊 Dashboard Overview")

    history = get_audit_history()

    total = len(history)

    total_risks = sum(row[5] for row in history)

    high_risks = sum(
        1 for row in history if row[4] == "High"
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(f"""
        <div class="card">
        <h3>📄 Total Contracts</h3>
        <div class="metric">{total}</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="card">
        <h3>⚠️ Risks Detected</h3>
        <div class="metric">{total_risks}</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="card">
        <h3>🔴 High Risk Audits</h3>
        <div class="metric">{high_risks}</div>
        </div>
        """, unsafe_allow_html=True)

    st.info("Navigate to Contract Analysis to upload a PDF.")


# ==========================================
# CONTRACT ANALYSIS
# ==========================================

elif menu == "Contract Analysis":

    st.header("📤 Upload Your Legal Contract")

    uploaded_file = st.file_uploader(
        "Choose a PDF contract",
        type=["pdf"]
    )

    if uploaded_file:

        st.success("PDF uploaded successfully!")

        st.write("File:", uploaded_file.name)

        if st.button("🔍 Analyze Contract"):

            with st.spinner("Extracting and analyzing contract..."):

                extracted_text = extract_text_from_pdf(uploaded_file)

                if extracted_text.startswith(
                    ("PDF extraction error:", "OCR_ERROR:")
                ) or extracted_text == "No readable text found.":

                    st.error(extracted_text)

                else:

                    # RULE-BASED CONTRACT ANALYSIS

                    result = analyze_contract(extracted_text)

                    # RESET PREVIOUS GEMINI RESULT

                    st.session_state["gemini_result"] = None
                    st.session_state["gemini_error"] = None

                    # GEMINI AI ANALYSIS

                    try:

                        with st.spinner(
                            "Gemini AI is analyzing the contract..."
                        ):

                            gemini_result = analyze_contract_with_gemini(
                                extracted_text
                            )

                            st.session_state["gemini_result"] = gemini_result

                    except Exception as e:

                        st.session_state["gemini_error"] = str(e)

                    # SAVE ANALYSIS RESULTS

                    st.session_state["extracted_text"] = extracted_text

                    st.session_state["audit_result"] = result

                    st.session_state["audit_filename"] = uploaded_file.name

                    save_audit(uploaded_file.name, result)

                    st.success("Contract analysis completed!")


    # ==========================================
    # SHOW RESULTS
    # ==========================================

    if "audit_result" in st.session_state:

        result = st.session_state["audit_result"]

        st.divider()

        # GEMINI AI ANALYSIS

        st.subheader("🤖 Gemini AI Contract Analysis")

        if st.session_state.get("gemini_result"):

            st.markdown(
                st.session_state["gemini_result"]
            )

        elif st.session_state.get("gemini_error"):

            st.warning("Gemini AI analysis could not be completed.")

            with st.expander("View Gemini error details"):
                st.code(st.session_state["gemini_error"])

        else:

            st.info("Gemini AI analysis is not available for this audit.")

        st.divider()

        # RISK ASSESSMENT

        st.subheader("📊 Risk Assessment")

        c1, c2, c3 = st.columns(3)

        with c1:

            st.metric(
                "Risk Score",
                f"{result['score']}/100"
            )

        with c2:

            st.metric(
                "Risk Level",
                result["overall"]
            )

        with c3:

            st.metric(
                "Detected Risks",
                len(result["risks"])
            )

        st.progress(result["score"] / 100)

        # DETECTED RISKS

        st.subheader("🚨 Detected Risks")

        if result["risks"]:

            for risk in result["risks"]:

                if risk["level"] == "High":

                    st.error("🔴 " + risk["risk"])

                elif risk["level"] == "Medium":

                    st.warning("🟡 " + risk["risk"])

                else:

                    st.info("🟢 " + risk["risk"])

                st.write("**Clause:**", risk["clause"])

                st.write(
                    "**Recommendation:**",
                    risk["recommendation"]
                )

                st.divider()

        else:

            st.success(
                "No matching risks detected by the initial screening."
            )

        # CLAUSE CLASSIFICATION

        st.subheader("📋 Clause Classification")

        if result["clauses"]:

            clause_df = pd.DataFrame(result["clauses"])

            st.dataframe(
                clause_df,
                use_container_width=True
            )

        else:

            st.info("No clauses were classified.")

        # MISSING CLAUSES

        st.subheader("🔍 Missing Clauses")

        if result["missing"]:

            for item in result["missing"]:

                st.warning(
                    "Missing or not identified: " + item
                )

        else:

            st.success(
                "No missing clauses identified by the screening."
            )

        # EXTRACTED CONTRACT TEXT

        st.subheader("📄 Extracted Contract Text")

        with st.expander("View complete extracted text"):

            st.text_area(
                "Contract Content",
                st.session_state["extracted_text"],
                height=300
            )

        # REPORT DOWNLOAD

        pdf_report = generate_report(
        st.session_state["audit_filename"],
        result,
        st.session_state.get("gemini_result")
        )

        st.download_button(
        "⬇️ Download Audit Report",
        data=pdf_report,
        file_name="Legal_Contract_Audit_Report.pdf",
        mime="application/pdf"
)

# ==========================================
# AUDIT HISTORY
# ==========================================

elif menu == "Audit History":

    st.header("📚 Previous Audit History")

    history = get_audit_history()

    if history:

        df = pd.DataFrame(
            history,
            columns=[
                "ID",
                "Filename",
                "Date",
                "Risk Score",
                "Risk Level",
                "Total Risks"
            ]
        )

        st.dataframe(
            df,
            use_container_width=True
        )

    else:

        st.info("No previous audits available.")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "⚖️ Agentic Legal Contract Risk Auditor | MCA Mini Project 2026"
)

st.caption(
    "Note: This system provides preliminary contract screening "
    "and is not a substitute for professional legal advice."
)
