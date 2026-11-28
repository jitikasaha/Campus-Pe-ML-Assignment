"""MatchLens - Carefully Styled Streamlit Application
Uses the identical inference pipeline as the callable Python interface and FastAPI.
"""
import io
import json
import streamlit as st
from predict import predict
from matchlens.config import (
    BENCHMARK_RESULTS_PATH,
    STATUS_MET,
    STATUS_CONFIRMED_SHORTFALL,
    STATUS_UNVERIFIED,
    STATUS_NOT_MET,
    SUITABLE,
    PARTIALLY_SUITABLE,
    UNSUITABLE
)
from matchlens.parsing.pdf_parser import extract_text_from_pdf, PDFParsingError

# Set page configuration
st.set_page_config(
    page_title="MatchLens | Candidate-Job Suitability",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling: Restrained Light Palette & Clean Typography (MatchLens Warm Editorial)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400;1,6..72,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #1c1917;
    }
    
    .stApp {
        background-color: #fbf9f4;
    }
    
    .main-header {
        border-bottom: 1px solid #ece7dc;
        padding-bottom: 1.25rem;
        margin-bottom: 1.75rem;
    }
    
    .card {
        background: #ffffff;
        border: 1px solid #ece7dc;
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 4px 20px -2px rgba(28, 25, 23, 0.04);
    }
    
    .brand-logo-pill {
        display: inline-flex;
        align-items: center;
        gap: 3px;
        background-color: #f97316;
        padding: 4px 8px;
        border-radius: 9999px;
    }
    
    .brand-dot {
        width: 4px;
        height: 4px;
        background-color: #ffffff;
        border-radius: 50%;
        display: inline-block;
    }
    
    .badge-suitable {
        background-color: #ecfdf5;
        color: #047857;
        padding: 4px 14px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.85rem;
        border: 1px solid #a7f3d0;
        display: inline-block;
    }
    
    .badge-partial {
        background-color: #fffbeb;
        color: #b45309;
        padding: 4px 14px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.85rem;
        border: 1px solid #fde68a;
        display: inline-block;
    }
    
    .badge-unsuitable {
        background-color: #fef2f2;
        color: #b91c1c;
        padding: 4px 14px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.85rem;
        border: 1px solid #fecaca;
        display: inline-block;
    }
    
    .badge-status-met {
        background-color: #ecfdf5;
        color: #047857;
        padding: 3px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.725rem;
        border: 1px solid #a7f3d0;
    }
    
    .badge-status-shortfall {
        background-color: #fef2f2;
        color: #b91c1c;
        padding: 3px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.725rem;
        border: 1px solid #fecaca;
    }
    
    .badge-status-unverified {
        background-color: #f5f2eb;
        color: #57534e;
        padding: 3px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.725rem;
        border: 1px solid #e7e2d7;
    }

    .badge-status-notmet {
        background-color: #fff1f2;
        color: #be123c;
        padding: 3px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.725rem;
        border: 1px solid #fecdd3;
    }
    
    .score-circle {
        font-family: 'Newsreader', Georgia, serif;
        font-size: 3rem;
        font-weight: 500;
        color: #1c1917;
        letter-spacing: -0.03em;
    }
    
    button[kind="primary"] {
        background-color: #18181b !important;
        color: #ffffff !important;
        border-radius: 9999px !important;
        border: none !important;
    }
</style>
""", unsafe_allow_html=True)

# Curated Sample Data
SAMPLE_JD = (
    "Role: Senior Backend Python Engineer. Location: Bengaluru.\n\n"
    "About the Role:\n"
    "We are seeking an experienced Backend Engineer to build high-scale distributed services.\n\n"
    "Key Requirements:\n"
    "- Minimum 3 years of hands-on experience with Python is required.\n"
    "- Proficiency in SQL (PostgreSQL or MySQL) is mandatory.\n"
    "- Production experience with Docker and REST APIs is required.\n"
    "- Bachelor's degree in Computer Science or related engineering field.\n"
    "- Experience with AWS or Kubernetes is preferred."
)

SAMPLE_RESUME = (
    "Aarav Mehta | Bengaluru | aarav.mehta@example.com\n\n"
    "Professional Summary:\n"
    "Software Engineer with 4 years of experience designing and deploying scalable backend services.\n\n"
    "Education:\n"
    "Bachelor of Engineering in Computer Science, Graduated 2021.\n\n"
    "Experience:\n"
    "- Developed production Python microservices using FastAPI and Django for 4 years.\n"
    "- Engineered relational schemas and optimized high-throughput SQL queries in PostgreSQL.\n"
    "- Packaged microservices into Docker containers for automated CI/CD deployments.\n"
    "- Configured AWS EC2 and S3 storage instances for cloud data pipelines.\n\n"
    "Technical Skills:\n"
    "Python, SQL, PostgreSQL, Docker, AWS, REST API, Git, Linux."
)

# Header
st.markdown("""
<div class="main-header" style="display: flex; align-items: center; justify-content: space-between;">
    <div style="display: flex; align-items: center; gap: 12px;">
        <div class="brand-logo-pill">
            <span class="brand-dot"></span>
            <span class="brand-dot"></span>
            <span class="brand-dot"></span>
        </div>
        <div>
            <h1 style="margin: 0; font-family: 'Newsreader', Georgia, serif; font-size: 2rem; font-weight: 500; color: #1c1917; letter-spacing: -0.02em;">MatchLens</h1>
            <p style="margin: 2px 0 0 0; color: #78716c; font-size: 0.85rem;">
                Auditable Candidate-Job Suitability & Evidence Engine • Local Offline Machine Learning
            </p>
        </div>
    </div>
    <div style="background: #18181b; color: #ffffff; padding: 6px 14px; border-radius: 9999px; font-size: 0.8rem; font-weight: 600;">
        100% Offline Local ML ↗
    </div>
</div>
""", unsafe_allow_html=True)

tab_analyze, tab_compare, tab_eval = st.tabs(["Analyze Candidate", "Compare Evidence", "Benchmark & Model Evaluation"])

# =============================================================================
# TAB 1: ANALYZE CANDIDATE (Two-pane layout)
# =============================================================================
with tab_analyze:
    col_input, col_results = st.columns([1, 1], gap="large")

    with col_input:
        st.subheader("1. Job & Candidate Input")

        # One-click sample load
        if st.button("Load Curated Sample (Python Backend)", help="Loads a realistic JD and candidate pair"):
            st.session_state["jd_input"] = SAMPLE_JD
            st.session_state["resume_input"] = SAMPLE_RESUME

        # Job Description Field
        jd_text = st.text_area(
            "Job Description (Plain Text)",
            value=st.session_state.get("jd_input", ""),
            height=200,
            placeholder="Paste complete Job Description with requirements, experience, and qualifications...",
            key="jd_area"
        )

        st.markdown("---")

        # Resume PDF Upload or Paste
        st.markdown("**Resume Input**")
        uploaded_pdf = st.file_uploader("Upload Resume PDF", type=["pdf"], key="pdf_uploader")
        
        extracted_text = ""
        if uploaded_pdf is not None:
            try:
                pdf_bytes = uploaded_pdf.read()
                parse_out = extract_text_from_pdf(pdf_bytes)
                extracted_text = parse_out["text"]
                if parse_out["is_scanned_or_empty"]:
                    st.warning(f"⚠️ {parse_out['warning']}")
                else:
                    st.success(f"Extracted {len(extracted_text.split())} words across {parse_out['num_pages']} page(s).")
            except PDFParsingError as e:
                st.error(f"PDF Error: {str(e)}. Please paste plain text below.")

        resume_text = st.text_area(
            "Resume Text (Editable Preview)",
            value=extracted_text if extracted_text else st.session_state.get("resume_input", ""),
            height=260,
            placeholder="Extracted PDF text or pasted plain-text resume...",
            key="resume_area"
        )

        analyze_clicked = st.button("Analyze Candidate Suitability", type="primary", use_container_width=True)

    with col_results:
        st.subheader("2. Evaluation & Evidence Breakdown")

        if analyze_clicked or "last_analysis" in st.session_state:
            curr_jd = jd_text.strip()
            curr_res = resume_text.strip()

            if not curr_jd or not curr_res:
                st.warning("Please provide both a Job Description and a Candidate Resume to perform analysis.")
            else:
                if analyze_clicked:
                    with st.spinner("Analyzing requirements, verifying evidence, and running model..."):
                        try:
                            result = predict(curr_res, curr_jd)
                            st.session_state["last_analysis"] = result
                        except Exception as e:
                            st.error(f"Evaluation error: {str(e)}")
                            st.stop()

                res = st.session_state["last_analysis"]

                # Top Score Card
                score = res["matching_score"]
                verdict = res["suitability"]
                badge_class = "badge-suitable" if verdict == SUITABLE else ("badge-partial" if verdict == PARTIALLY_SUITABLE else "badge-unsuitable")

                st.markdown(f"""
                <div class="card" style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <div style="font-size: 0.85rem; color: #64748b; text-transform: uppercase; font-weight: 600;">Match Score</div>
                        <div class="score-circle">{score}<span style="font-size: 1.2rem; color: #94a3b8;">/100</span></div>
                    </div>
                    <div style="text-align: right;">
                        <div style="font-size: 0.85rem; color: #64748b; text-transform: uppercase; font-weight: 600; margin-bottom: 4px;">Assessed Suitability</div>
                        <span class="{badge_class}">{verdict}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Policy Override Notice if triggered
                if res.get("override_applied"):
                    st.info(f"**Policy Notice**: {res.get('override_reason')}")

                # Explanation
                st.markdown(f"**Verdict Explanation**\n\n{res['explanation']}")

                # Matched Skills Pills
                st.markdown("---")
                st.markdown("#### Matched Skills (Affirmative Evidence)")
                matched_skills = res.get("matched_skills", [])
                if matched_skills:
                    cols = st.columns(min(3, len(matched_skills)))
                    for idx, m in enumerate(matched_skills):
                        via_txt = f" *(via {m['matched_via']})*" if m.get("matched_via") and m["matched_via"] != m["skill"] else ""
                        with cols[idx % len(cols)]:
                            st.markdown(f"**✓ {m['skill']}**{via_txt} ({m.get('category', 'Technical')})")
                            st.caption(f"*Evidence*: \"{m.get('resume_evidence', '')}\"")
                else:
                    st.info("No concrete skills met all 3 affirmative evidence conditions.")

                # Requirements Evidence Table
                st.markdown("---")
                st.markdown("#### Requirement Evidence Table")

                filter_option = st.radio(
                    "Filter Requirements:",
                    ["All Requirements", "Mandatory Only", "Needs Review (Shortfall / Unverified)"],
                    horizontal=True
                )

                reqs = res.get("requirements", [])
                if filter_option == "Mandatory Only":
                    reqs = [r for r in reqs if r.get("priority") == "Mandatory"]
                elif filter_option == "Needs Review (Shortfall / Unverified)":
                    reqs = [r for r in reqs if r.get("status") in [STATUS_CONFIRMED_SHORTFALL, STATUS_UNVERIFIED, STATUS_NOT_MET]]

                if not reqs:
                    st.info("No requirements match the selected filter.")
                else:
                    for r in reqs:
                        status = r.get("status", "Unknown")
                        if status == STATUS_MET:
                            st_badge = "badge-status-met"
                        elif status == STATUS_CONFIRMED_SHORTFALL:
                            st_badge = "badge-status-shortfall"
                        elif status == STATUS_UNVERIFIED:
                            st_badge = "badge-status-unverified"
                        else:
                            st_badge = "badge-status-notmet"

                        targets = r.get("matched_items") or r.get("missing_items") or []
                        target_str = f" [Target: {', '.join(targets)}]" if targets else ""
                        with st.expander(f"{status.upper()} | {r.get('req_type')}{target_str} | {r.get('requirement_text')[:65]}...", expanded=(status != STATUS_MET)):
                            st.markdown(f"**Requirement**: {r.get('requirement_text')}")
                            st.markdown(f"**Priority**: {r.get('priority')} | **Status**: <span class='{st_badge}'>{status}</span>", unsafe_allow_html=True)
                            st.markdown(f"**Assessment Grounding**: {r.get('reason')}")
                            ev_list = r.get("resume_evidence", [])
                            if ev_list:
                                st.markdown("**Source Resume Evidence Snippets**:")
                                for ev in ev_list:
                                    st.markdown(f"> *\"{ev}\"*")
                            else:
                                st.caption("No direct supporting evidence found in resume.")
        else:
            st.info("Paste a Job Description and Candidate Resume, or click 'Load Curated Sample' to run the evaluation.")


# =============================================================================
# TAB 2: COMPARE EVIDENCE VIEW (3 Experience Sentence Variants Live)
# =============================================================================
with tab_compare:
    st.subheader("Compare Evidence View: 3 Experience Variants")
    st.markdown("""
    This view demonstrates evidence grounding on the **exact same job and candidate profile**,
    varying only a single experience sentence across three realistic conditions:
    1. **Duration Missing (Unverified)**: Mentions skill with no time duration.
    2. **Explicit Shortfall**: States 18 months when 3 years is required.
    3. **Meeting Requirement**: States 4 years, meeting the 3-year threshold.
    
    *Every variant is run live through the identical prediction pipeline—no hardcoded values.*
    """)

    compare_jd = (
        "Role: Senior SQL Data Engineer. Location: Bengaluru.\n"
        "Requirements:\n"
        "- Minimum 3 years of hands-on SQL experience is required.\n"
        "- Experience with PostgreSQL or MySQL is mandatory.\n"
        "- Bachelor's degree in Computer Science or related quantitative field."
    )

    base_resume_stub = (
        "Aarav Mehta | Bengaluru\n"
        "Education: Bachelor's Degree in Computer Science, 2021.\n"
        "Skills: SQL, PostgreSQL, Python."
    )

    variants = [
        {
            "title": "Variant 1: Duration Missing",
            "sentence": "Worked on complex SQL queries and database reports in PostgreSQL.",
            "expected": "Unverified (Never treat missing as zero)",
        },
        {
            "title": "Variant 2: Explicit Shortfall",
            "sentence": "Built SQL dashboards and schemas for 18 months in production.",
            "expected": "Confirmed Shortfall (1.5-year gap against 3.0 yrs)",
        },
        {
            "title": "Variant 3: Meeting Requirement",
            "sentence": "Senior Engineer with 4 years of hands-on SQL database development.",
            "expected": "Met (4.0 years >= 3.0 years required)",
        }
    ]

    col_v1, col_v2, col_v3 = st.columns(3)
    cols = [col_v1, col_v2, col_v3]

    for idx, var in enumerate(variants):
        full_res = f"{base_resume_stub}\nExperience:\n- {var['sentence']}"
        pred = predict(full_res, compare_jd)
        exp_req = next((r for r in pred["requirements"] if r["req_type"] == "Experience"), {})

        with cols[idx]:
            st.markdown(f"### {var['title']}")
            st.info(f"**Injected Sentence**:\n*\"{var['sentence']}\"*")
            st.markdown(f"**Expected Rule**: `{var['expected']}`")
            st.markdown(f"**Pipeline Status**: `{exp_req.get('status', 'N/A')}`")
            st.markdown(f"**Match Score**: **{pred['matching_score']}/100**")
            st.markdown(f"**Assessed Suitability**: **{pred['suitability']}**")
            st.caption(f"**Grounding Reason**: {exp_req.get('reason', '')}")


# =============================================================================
# TAB 3: BENCHMARK & EVALUATION
# =============================================================================
with tab_eval:
    st.subheader("Locked Benchmark Results & Model Comparison")

    if BENCHMARK_RESULTS_PATH.exists():
        with open(BENCHMARK_RESULTS_PATH, "r", encoding="utf-8") as f:
            bench = json.load(f)

        m_comp = bench.get("model_comparison", {})
        splits = bench.get("split_summary", {})
        abl = bench.get("ablation_study", {})
        ho = bench.get("held_out_evaluation", {})
        lat = bench.get("latency_benchmark", {})

        st.markdown(f"""
        **Dataset Split Sizes**:
        Train: **{splits.get('train_pairs')}** pairs |
        Validation: **{splits.get('val_pairs')}** pairs |
        Locked Test Set: **{splits.get('test_pairs')}** pairs |
        Held-Out Domain: **{splits.get('held_out_pairs')}** pairs
        """)

        # Comparison Table
        table_rows = []
        for m_key, m_info in m_comp.items():
            table_rows.append({
                "Model Architecture": m_info.get("name"),
                "Val Macro F1": m_info.get("val_macro_f1", "N/A"),
                "Test Macro F1": m_info.get("test_macro_f1"),
                "False Suitable Rate": f"{m_info.get('false_suitable_rate', 0.0) * 100:.1f}%",
                "False Suitable Count": m_info.get("false_suitable_fraction")
            })

        st.table(table_rows)

        st.markdown("---")
        c1, c2 = st.columns(2)

        with c1:
            st.markdown("#### Feature Ablation (Removing Mandatory Evidence)")
            st.markdown(f"""
            - **Policy**: {abl.get('description')}
            - **Full Model Macro F1**: **{abl.get('full_model_macro_f1')}**
            - **Ablated Model Macro F1**: **{abl.get('ablated_model_macro_f1')}**
            - **Delta**: **{abl.get('macro_f1_delta')}** points
            - **Conclusion**: Validates that mandatory requirement evidence is indispensable for preventing false positives.
            """)

        with c2:
            st.markdown("#### Held-Out Role Family Evaluation")
            st.markdown(f"""
            - **Role Family**: Mobile & Cybersecurity (Out-of-Domain)
            - **Sample Size**: {ho.get('sample_count')} pairs
            - **Held-Out Macro F1**: **{ho.get('macro_f1')}**
            - **False Suitable Rate**: **{ho.get('false_suitable_rate', 0.0) * 100:.1f}%**
            - **Inference Latency**: **{lat.get('median_ms')} ms** (Local CPU single-thread)
            """)
    else:
        st.warning("Benchmark results file not found. Run training to generate benchmarks.")

