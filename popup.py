import streamlit as st
import time

# --- MOCK DATABASE ---
if 'consent_status' not in st.session_state:
    st.session_state.consent_status = "Pending"
if 'data_unlocked' not in st.session_state:
    st.session_state.data_unlocked = False

st.set_page_config(page_title="ABHA Consent Manager", page_icon="🛡️")

st.title("🛡️ ABDM Consent Manager (DEPA 2026)")
st.write("Ensuring patient privacy via India's Data Empowerment & Protection Architecture.")

# --- STEP 1: DOCTOR REQUESTS ACCESS ---
with st.sidebar:
    st.header("Doctor's Terminal")
    st.info("Requesting access to Patient ABHA: **12-3456-7890-1234**")
    purpose = st.selectbox("Purpose of Access", ["Emergency Care", "Routine Checkup", "Insurance Claim"])
    data_type = st.multiselect("Data Requested", ["Prescriptions", "Lab Reports", "Discharge Summary"], default=["Prescriptions"])
    
    if st.button("🚀 Trigger Consent Request"):
        st.session_state.consent_status = "Requested"
        st.toast("Consent Request Sent to Patient!")

# --- STEP 2: PATIENT VIEW (THE "POP-UP") ---
st.divider()
st.subheader("Patient View (Mobile/Web App)")

if st.session_state.consent_status == "Requested":
    # Using st.expander or st.container to simulate a pop-up dialog
    with st.container(border=True):
        st.warning("🔔 **New Access Request Received**")
        st.markdown(f"**Hospital:** City General Hospital (Verified HFR)")
        st.markdown(f"**Purpose:** {purpose}")
        st.markdown(f"**Data:** {', '.join(data_type)}")
        st.caption("This request is valid for the next 24 hours under the DPDP Act 2023.")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Approve Access", type="primary"):
                st.session_state.consent_status = "Approved"
                st.session_state.data_unlocked = True
                st.balloons()
        with col2:
            if st.button("❌ Deny Access"):
                st.session_state.consent_status = "Denied"
                st.error("Access Request Denied.")

# --- STEP 3: AGENTIC DATA RETRIEVAL ---
if st.session_state.data_unlocked:
    st.success("🔓 **Access Granted.** Fetching Golden Record...")
    with st.status("Agentic Investigator patrolling silos...", expanded=True) as status:
        st.write("Verifying ABHA ID...")
        time.sleep(1)
        st.write("Extracting clinical notes from Legacy PDFs...")
        time.sleep(1)
        st.write("Merging Soundex-matched voice records...")
        status.update(label="Golden Record Unified!", state="complete", expanded=False)
    
    # Show the "Winning" Golden Record
    st.json({
        "Patient": "John Doe",
        "ABHA_ID": "12-3456-7890-1234",
        "Unified_Condition": "Chronic Hypertension",
        "Agent_Reasoning": "Linked legacy record (PDF_2023) to current ABHA via phonetic name match and symptoms overlap."
    })