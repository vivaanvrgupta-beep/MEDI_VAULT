import streamlit as st
import time
from datetime import datetime, timedelta

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="ABHA Consent Vault | DEPA 2026",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS FOR RESPONSIVE & MODERN UI ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {font-family: 'Inter', sans-serif;}
    
    .main-header {
        background: linear-gradient(90deg, #0ea5e9 0%, #0284c7 100%);
        padding: 1.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 25px -5px rgba(14, 165, 233, 0.3);
    }
    
    .status-badge {
        display: inline-flex;
        align-items: center;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-left: 10px;
    }
    
    .status-pending { background: #fef3c7; color: #92400e; border: 1px solid #fcd34d; }
    .status-approved { background: #d1fae5; color: #065f46; border: 1px solid #6ee7b7; }
    .status-denied { background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }
    
    .consent-card {
        background: white;
        border-radius: 16px;
        padding: 2rem;
        border: 1px solid #e2e8f0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        margin: 1rem 0;
        transition: all 0.3s ease;
    }
    
    .consent-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
    }
    
    .security-shield {
        animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: .7; }
    }
    
    .doctor-panel {
        background: #f8fafc;
        border-right: 1px solid #e2e8f0;
        padding: 2rem;
        height: 100vh;
    }
    
    .patient-view {
        background: #ffffff;
        padding: 2rem;
    }
    
    /* Mobile Responsiveness */
    @media (max-width: 768px) {
        .main-header { padding: 1rem; }
        .consent-card { padding: 1rem; margin: 0.5rem 0; }
        .doctor-panel { border-right: none; border-bottom: 1px solid #e2e8f0; height: auto; }
        h1 { font-size: 1.5rem !important; }
        h2 { font-size: 1.25rem !important; }
    }
    
    .golden-record {
        background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
        border: 2px solid #0ea5e9;
        border-radius: 12px;
        padding: 1.5rem;
        margin-top: 1rem;
    }
    
    .timeline-item {
        border-left: 3px solid #0ea5e9;
        padding-left: 1rem;
        margin-left: 0.5rem;
        margin-bottom: 1rem;
        position: relative;
    }
    
    .timeline-item::before {
        content: '';
        width: 12px;
        height: 12px;
        background: #0ea5e9;
        border-radius: 50%;
        position: absolute;
        left: -7.5px;
        top: 0;
    }
    
    .btn-primary {
        background: #0284c7;
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.2s;
        width: 100%;
    }
    
    .btn-primary:hover {
        background: #0369a1;
        transform: translateY(-1px);
    }
    
    .btn-danger {
        background: #fee2e2;
        color: #dc2626;
        border: 1px solid #fecaca;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        font-weight: 600;
        cursor: pointer;
        width: 100%;
    }
    
    .stAlert {
        border-radius: 12px !important;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE MANAGEMENT ---
if 'consent_status' not in st.session_state:
    st.session_state.consent_status = "Pending"
    st.session_state.consent_history = []
    st.session_state.data_unlocked = False
    st.session_state.request_time = None
    st.session_state.approved_time = None

# --- MOCK DATA ---
MOCK_PATIENT = {
    "name": "Arjun Sharma",
    "abha_id": "12-3456-7890-1234",
    "age": 34,
    "blood_group": "O+",
    "existing_conditions": ["Hypertension", "Type 2 Diabetes"]
}

HOSPITAL_INFO = {
    "name": "AIIMS New Delhi",
    "hfr_id": "HFR-12345-ABCD",
    "verified": True,
    "specialty": "Multi-Specialty"
}

# --- HEADER ---
st.markdown("""
    <div class="main-header">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
            <div>
                <h1 style="margin: 0; font-size: 2rem; font-weight: 700;">🛡️ ABHA Consent Vault</h1>
                <p style="margin: 0.5rem 0 0 0; opacity: 0.9; font-size: 1.1rem;">DEPA 2026 Compliant • DPDP Act 2023 Enabled</p>
            </div>
            <div style="text-align: right; margin-top: 1rem;">
                <div style="background: rgba(255,255,255,0.2); padding: 0.5rem 1rem; border-radius: 20px; font-size: 0.9rem;">
                    🔒 End-to-End Encrypted
                </div>
            </div>
        </div>
    </div>
""", unsafe_allow_html=True)

# --- RESPONSIVE LAYOUT ---
col1, col2 = st.columns([1, 2], gap="large")

# --- SIDEBAR: DOCTOR'S TERMINAL (Left Column) ---
with col1:
    st.markdown("""
        <div style="background: #f1f5f9; padding: 1.5rem; border-radius: 12px; margin-bottom: 1rem;">
            <h3 style="margin: 0 0 1rem 0; color: #1e293b;">👨‍⚕️ Healthcare Provider</h3>
            <div style="font-size: 0.9rem; color: #64748b; margin-bottom: 1rem;">
                Verified Digital Doctor ID: DOC-98765
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    with st.container():
        st.subheader("New Consent Request")
        
        # Form inputs with better styling
        patient_abha = st.text_input("Patient ABHA ID", value=MOCK_PATIENT["abha_id"], disabled=True, 
                                    help="Auto-populated via QR scan")
        
        purpose = st.selectbox("Purpose of Access", 
                              ["Emergency Care", "Routine Checkup", "Specialist Referral", "Insurance Claim"],
                              index=0)
        
        urgency = st.select_slider("Request Priority", 
                                  options=["Low", "Normal", "High", "Critical"],
                                  value="Normal")
        
        data_type = st.multiselect("Data Categories Requested", 
                                  ["OPD Records", "Prescriptions", "Lab Reports", "Radiology", 
                                   "Discharge Summaries", "Immunization History"],
                                  default=["OPD Records", "Prescriptions"])
        
        retention = st.selectbox("Data Retention Period", 
                              ["24 Hours", "7 Days", "30 Days", "As per treatment duration"])
        
        st.divider()
        
        # Animated request button
        if st.session_state.consent_status == "Pending":
            if st.button("🚀 Initiate Consent Request", type="primary", use_container_width=True):
                st.session_state.consent_status = "Requested"
                st.session_state.request_time = datetime.now()
                st.session_state.consent_history.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "event": "Consent Request Initiated",
                    "actor": "Dr. Provider",
                    "icon": "📤"
                })
                st.rerun()
        
        # Show active request status
        elif st.session_state.consent_status == "Requested":
            st.info("⏳ Awaiting Patient Approval...")
            st.caption(f"Requested at: {st.session_state.request_time.strftime('%H:%M:%S')}")
            if st.button("🚫 Cancel Request", use_container_width=True):
                st.session_state.consent_status = "Pending"
                st.rerun()
        
        elif st.session_state.consent_status == "Approved":
            st.success("✅ Access Granted")
            st.caption(f"Approved at: {st.session_state.approved_time.strftime('%H:%M:%S') if st.session_state.approved_time else 'N/A'}")
            if st.button("🔄 Request New Access", use_container_width=True):
                st.session_state.consent_status = "Pending"
                st.session_state.data_unlocked = False
                st.rerun()

    # Audit Trail in Sidebar
    if st.session_state.consent_history:
        st.divider()
        st.subheader("📋 Audit Trail")
        for item in reversed(st.session_state.consent_history[-5:]):  # Show last 5
            st.markdown(f"""
                <div class="timeline-item">
                    <div style="font-size: 0.8rem; color: #64748b;">{item['time']}</div>
                    <div style="font-size: 0.9rem; color: #1e293b; font-weight: 500;">
                        {item['icon']} {item['event']}
                    </div>
                </div>
            """, unsafe_allow_html=True)

# --- MAIN: PATIENT VIEW (Right Column) ---
with col2:
    # Patient Dashboard Header
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        st.markdown(f"""
            <div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem;">
                <div style="width: 60px; height: 60px; background: linear-gradient(135deg, #0ea5e9, #0284c7); 
                            border-radius: 50%; display: flex; align-items: center; justify-content: center;
                            color: white; font-size: 1.5rem; font-weight: bold;">
                    {MOCK_PATIENT["name"][0]}
                </div>
                <div>
                    <div style="font-size: 1.3rem; font-weight: 700; color: #1e293b;">{MOCK_PATIENT["name"]}</div>
                    <div style="font-size: 0.9rem; color: #64748b;">ABHA: {MOCK_PATIENT["abha_id"]} • {MOCK_PATIENT["age"]} yrs</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with c2:
        st.metric("Active Consents", "1" if st.session_state.consent_status == "Approved" else "0")
    with c3:
        st.metric("Data Shared", "4KB" if st.session_state.data_unlocked else "0KB")
    
    # Dynamic Status Bar
    status_color = {
        "Pending": ("⏸️", "Awaiting Request"),
        "Requested": ("🔔", "Action Required"),
        "Approved": ("✅", "Access Active"),
        "Denied": ("❌", "Access Denied")
    }
    
    icon, text = status_color[st.session_state.consent_status]
    st.markdown(f"""
        <div style="background: {'#fef3c7' if st.session_state.consent_status == 'Requested' else '#f0fdf4' if st.session_state.consent_status == 'Approved' else '#f1f5f9'}; 
                    padding: 1rem; border-radius: 8px; margin: 1rem 0; border-left: 4px solid {'#f59e0b' if st.session_state.consent_status == 'Requested' else '#10b981' if st.session_state.consent_status == 'Approved' else '#64748b'};">
            <div style="font-weight: 600; color: #1e293b;">
                {icon} Current Status: {text}
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # CONSENT REQUEST CARD
    if st.session_state.consent_status == "Requested":
        st.markdown("""
            <div class="consent-card" style="border: 2px solid #f59e0b; background: #fffbeb;">
                <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 1rem;">
                    <div>
                        <h3 style="margin: 0; color: #92400e; font-size: 1.2rem;">🔔 New Access Request</h3>
                        <p style="margin: 0.5rem 0 0 0; color: #92400e; opacity: 0.8; font-size: 0.9rem;">
                            Under DEPA 2026 & DPDP Act 2023
                        </p>
                    </div>
                    <div class="security-shield" style="font-size: 2rem;">🛡️</div>
                </div>
        """, unsafe_allow_html=True)
        
        # Request Details
        st.markdown(f"""
            <div style="background: white; padding: 1rem; border-radius: 8px; margin: 1rem 0;">
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; font-size: 0.9rem;">
                    <div>
                        <div style="color: #64748b; font-size: 0.8rem;">Requesting Entity</div>
                        <div style="font-weight: 600; color: #1e293b;">{HOSPITAL_INFO['name']}</div>
                        <div style="font-size: 0.8rem; color: #059669;">✓ {HOSPITAL_INFO['hfr_id']}</div>
                    </div>
                    <div>
                        <div style="color: #64748b; font-size: 0.8rem;">Purpose</div>
                        <div style="font-weight: 600; color: #1e293b;">{purpose}</div>
                    </div>
                    <div>
                        <div style="color: #64748b; font-size: 0.8rem;">Data Categories</div>
                        <div style="font-weight: 600; color: #1e293b;">{', '.join(data_type)}</div>
                    </div>
                    <div>
                        <div style="color: #64748b; font-size: 0.8rem;">Valid For</div>
                        <div style="font-weight: 600; color: #1e293b;">{retention}</div>
                    </div>
                </div>
            </div>
            
            <div style="background: #fee2e2; border-left: 4px solid #dc2626; padding: 0.75rem; border-radius: 4px; font-size: 0.85rem; color: #7f1d1d; margin-bottom: 1rem;">
                <strong>Privacy Notice:</strong> You can revoke this consent anytime. Your data will be automatically encrypted and access logs maintained as per Digital Personal Data Protection Act 2023.
            </div>
        """, unsafe_allow_html=True)
        
        # Action Buttons
        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            if st.button("✅ Grant Access", type="primary", use_container_width=True):
                st.session_state.consent_status = "Approved"
                st.session_state.data_unlocked = True
                st.session_state.approved_time = datetime.now()
                st.session_state.consent_history.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "event": "Consent Granted by Patient",
                    "actor": MOCK_PATIENT["name"],
                    "icon": "✅"
                })
                st.balloons()
                st.rerun()
        
        with btn_col2:
            if st.button("❌ Deny Access", use_container_width=True):
                st.session_state.consent_status = "Denied"
                st.session_state.consent_history.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "event": "Consent Denied",
                    "actor": MOCK_PATIENT["name"],
                    "icon": "❌"
                })
                st.rerun()
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    # APPROVED STATE - AGENTIC DATA RETRIEVAL
    elif st.session_state.consent_status == "Approved" and st.session_state.data_unlocked:
        st.markdown("""
            <div class="consent-card" style="border-color: #10b981;">
                <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1rem;">
                    <span style="background: #d1fae5; color: #065f46; padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.8rem; font-weight: 600;">
                        ● LIVE ACCESS
                    </span>
                    <span style="color: #059669; font-size: 0.9rem;">Token expires in 23:59:59</span>
                </div>
        """, unsafe_allow_html=True)
        
        # Agentic Process Visualization
        with st.status("🔍 Agentic Investigator initiating federated search...", expanded=True) as status:
            
            st.markdown('<div style="font-family: monospace; background: #1e293b; color: #10b981; padding: 1rem; border-radius: 8px; font-size: 0.9rem;">', unsafe_allow_html=True)
            
            steps = [
                ("🔗 Connecting to ABHA Registry...", 1),
                ("🔐 Verifying DPDP-compliant consent token...", 1.5),
                ("📡 Querying Legacy Hospital Information System (HIS)...", 2),
                ("🤖 Running NLP on unstructured discharge summaries...", 1.5),
                ("🧬 Executing Soundex algorithm on phonetic name matches...", 1),
                ("📊 Merging longitudinal health records...", 1),
                ("✅ Golden Record construction complete", 0.5)
            ]
            
            for step_text, duration in steps:
                st.text(f"[{datetime.now().strftime('%H:%M:%S')}] {step_text}")
                time.sleep(duration)
            
            st.markdown('</div>', unsafe_allow_html=True)
            status.update(label="✅ Unified Golden Record Retrieved", state="complete", expanded=False)
        
        # Golden Record Display
        st.markdown("""
            <div class="golden-record">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                    <h3 style="margin: 0; color: #0369a1;">📋 Unified Health Record</h3>
                    <span style="background: #0ea5e9; color: white; padding: 0.25rem 0.5rem; border-radius: 6px; font-size: 0.75rem;">AI-VERIFIED</span>
                </div>
        """, unsafe_allow_html=True)
        
        # Display as attractive cards instead of raw JSON
        rec_col1, rec_col2 = st.columns(2)
        with rec_col1:
            st.metric("Patient Verified", MOCK_PATIENT["name"])
            st.metric("ABHA Linked", "✓ Active")
            st.metric("Records Found", "3 Silos Unified")
        
        with rec_col2:
            st.json({
                "unified_conditions": MOCK_PATIENT["existing_conditions"],
                "last_updated": datetime.now().strftime("%Y-%m-%d"),
                "data_quality_score": "98.4%",
                "agent_trace_id": "AGENT-2026-X890"
            }, expanded=False)
        
        st.info("🤖 **Agent Reasoning:** *Linked legacy PDF records (2022-2023) to current ABHA via phonetic name matching (Soundex: A625) and temporal symptom overlap analysis. Confidence: 94.2%*")
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Revoke Option
        if st.button("🔒 Revoke Access Immediately", type="secondary", use_container_width=True):
            st.session_state.consent_status = "Pending"
            st.session_state.data_unlocked = False
            st.session_state.consent_history.append({
                "time": datetime.now().strftime("%H:%M:%S"),
                "event": "Consent Revoked",
                "actor": MOCK_PATIENT["name"],
                "icon": "🔒"
            })
            st.rerun()
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    elif st.session_state.consent_status == "Denied":
        st.error("🚫 Access Request Denied. The healthcare provider has been notified.")
        if st.button("Reset Demo", use_container_width=True):
            st.session_state.consent_status = "Pending"
            st.session_state.data_unlocked = False
            st.rerun()
    
    else:
        # Empty State
        st.markdown("""
            <div style="text-align: center; padding: 4rem 2rem; background: #f8fafc; border-radius: 12px; border: 2px dashed #cbd5e1; margin-top: 2rem;">
                <div style="font-size: 3rem; margin-bottom: 1rem;">📱</div>
                <h3 style="color: #475569; margin: 0;">No Active Requests</h3>
                <p style="color: #64748b; margin-top: 0.5rem;">Your health data is secure. You will be notified when a provider requests access.</p>
            </div>
        """, unsafe_allow_html=True)

# --- FOOTER ---
st.divider()
st.markdown("""
    <div style="text-align: center; color: #64748b; font-size: 0.8rem; padding: 2rem;">
        <p>🔒 Built for India's Digital Health Mission | DEPA 2026 Compliant Architecture</p>
        <p>Uses: ABHA v2.0 • DPDP Act 2023 • HL7 FHIR R4 • Agentic AI Framework</p>
    </div>
""", unsafe_allow_html=True)
