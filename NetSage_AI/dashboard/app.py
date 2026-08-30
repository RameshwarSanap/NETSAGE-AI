import streamlit as st
import pandas as pd
from pathlib import Path


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="NetSage AI",
    page_icon="🌐",
    layout="wide"
)


# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

AUDIT_FILE = (
    BASE_DIR
    / "results"
    / "audit_log.csv"
)


# =========================================================
# LOAD DATA
# =========================================================

@st.cache_data
def load_data():

    if not AUDIT_FILE.exists():
        return pd.DataFrame()

    return pd.read_csv(
        AUDIT_FILE
    )


df = load_data()


# =========================================================
# HEADER
# =========================================================

st.title("🌐 NetSage AI")

st.subheader(
    "AI-Powered Network Troubleshooting and Diagnosis"
)

st.write(
    "NetSage AI analyzes network troubleshooting cases, "
    "provides diagnosis and recommended commands, and "
    "supports human verification through an auditable "
    "review workflow."
)


# =========================================================
# REFRESH DATA BUTTON
# =========================================================

if st.button("🔄 Refresh Dashboard Data"):

    st.cache_data.clear()

    st.rerun()


st.divider()


# =========================================================
# CHECK DATA
# =========================================================

if df.empty:

    st.error(
        "Audit data not found. "
        "Run the audit logger first."
    )

    st.stop()


# =========================================================
# CLEAN DATA
# =========================================================

# Replace missing values so "nan" is not displayed
df = df.fillna("")


# Convert confidence safely to numeric
df["confidence"] = pd.to_numeric(
    df["confidence"],
    errors="coerce"
)


# =========================================================
# ISSUE TYPE CLASSIFICATION
# =========================================================

def identify_issue_type(fault):

    text = str(fault).lower()

    if "vlan" in text or "trunk" in text:
        return "VLAN / Trunk"

    if "gateway" in text:
        return "Gateway"

    if "dhcp" in text:
        return "DHCP"

    if "dns" in text:
        return "DNS"

    if (
        "route" in text
        or "routing" in text
        or "routing protocol" in text
    ):
        return "Routing"

    if "acl" in text or "access control" in text:
        return "ACL"

    if "nat" in text:
        return "NAT"

    if (
        "wireless" in text
        or "guest isolation" in text
        or "wi-fi" in text
        or "wifi" in text
    ):
        return "Wireless"

    return "Other"


df["issue_type"] = df["expected_fault"].apply(
    identify_issue_type
)


# =========================================================
# KEY METRICS
# =========================================================

total_cases = len(df)

gemini_cases = (
    df["diagnosis_source"]
    .eq("Gemini")
    .sum()
)

fallback_cases = (
    df["diagnosis_source"]
    .eq("Fallback Rule Engine")
    .sum()
)

accepted = (
    df["human_decision"]
    .eq("Accepted")
    .sum()
)

edited = (
    df["human_decision"]
    .eq("Edited")
    .sum()
)

rejected = (
    df["human_decision"]
    .eq("Rejected")
    .sum()
)


# AI-Human agreement
if total_cases > 0:

    agreement_rate = (
        accepted / total_cases
    ) * 100

else:

    agreement_rate = 0


# =========================================================
# KEY METRICS DISPLAY
# =========================================================

col1, col2, col3, col4, col5 = st.columns(5)


with col1:

    st.metric(
        "Total Cases",
        total_cases
    )


with col2:

    st.metric(
        "Gemini Diagnoses",
        gemini_cases
    )


with col3:

    st.metric(
        "Fallback Diagnoses",
        fallback_cases
    )


with col4:

    st.metric(
        "Human Accepted",
        accepted
    )


with col5:

    st.metric(
        "AI-Human Agreement",
        f"{agreement_rate:.1f}%"
    )


st.divider()


# =========================================================
# SIDEBAR FILTERS
# =========================================================

st.sidebar.header(
    "Filters"
)


source_options = sorted(
    df["diagnosis_source"]
    .dropna()
    .unique()
    .tolist()
)


decision_options = sorted(
    df["human_decision"]
    .dropna()
    .unique()
    .tolist()
)


severity_options = sorted(
    df["severity"]
    .dropna()
    .unique()
    .tolist()
)


issue_options = sorted(
    df["issue_type"]
    .dropna()
    .unique()
    .tolist()
)


source_filter = st.sidebar.multiselect(
    "Diagnosis Source",
    options=source_options,
    default=source_options
)


decision_filter = st.sidebar.multiselect(
    "Human Decision",
    options=decision_options,
    default=decision_options
)


severity_filter = st.sidebar.multiselect(
    "Severity",
    options=severity_options,
    default=severity_options
)


issue_filter = st.sidebar.multiselect(
    "Issue Type",
    options=issue_options,
    default=issue_options
)


# =========================================================
# APPLY FILTERS
# =========================================================

filtered_df = df[
    df["diagnosis_source"].isin(
        source_filter
    )
    &
    df["human_decision"].isin(
        decision_filter
    )
    &
    df["severity"].isin(
        severity_filter
    )
    &
    df["issue_type"].isin(
        issue_filter
    )
]


# =========================================================
# DASHBOARD ANALYTICS
# =========================================================

st.header(
    "📊 Diagnosis Analytics"
)


analytics_col1, analytics_col2 = st.columns(2)


# =========================================================
# ISSUE TYPE DISTRIBUTION
# =========================================================

with analytics_col1:

    st.subheader(
        "Issue Type Distribution"
    )

    issue_counts = (
        filtered_df["issue_type"]
        .value_counts()
        .sort_values(
            ascending=False
        )
    )

    st.bar_chart(
        issue_counts
    )


# =========================================================
# SEVERITY DISTRIBUTION
# =========================================================

with analytics_col2:

    st.subheader(
        "Severity Distribution"
    )

    severity_counts = (
        filtered_df["severity"]
        .value_counts()
    )

    st.bar_chart(
        severity_counts
    )


# =========================================================
# SOURCE AND HUMAN REVIEW ANALYTICS
# =========================================================

analytics_col3, analytics_col4 = st.columns(2)


# =========================================================
# DIAGNOSIS SOURCE
# =========================================================

with analytics_col3:

    st.subheader(
        "Diagnosis Source"
    )

    source_counts = (
        filtered_df["diagnosis_source"]
        .value_counts()
    )

    st.bar_chart(
        source_counts
    )


# =========================================================
# HUMAN REVIEW DISTRIBUTION
# =========================================================

with analytics_col4:

    st.subheader(
        "Human Review Decisions"
    )

    review_counts = (
        filtered_df["human_decision"]
        .value_counts()
    )

    st.bar_chart(
        review_counts
    )


st.divider()


# =========================================================
# AI VS HUMAN AGREEMENT
# =========================================================

st.header(
    "🤝 AI vs Human Agreement"
)

filtered_total = len(filtered_df)

filtered_accepted = (
    filtered_df["human_decision"]
    .eq("Accepted")
    .sum()
)

filtered_edited = (
    filtered_df["human_decision"]
    .eq("Edited")
    .sum()
)

filtered_rejected = (
    filtered_df["human_decision"]
    .eq("Rejected")
    .sum()
)


if filtered_total > 0:

    filtered_agreement = (
        filtered_accepted
        / filtered_total
    ) * 100

else:

    filtered_agreement = 0


agreement_col1, agreement_col2, agreement_col3, agreement_col4 = (
    st.columns(4)
)


with agreement_col1:

    st.metric(
        "Agreement Rate",
        f"{filtered_agreement:.1f}%"
    )


with agreement_col2:

    st.metric(
        "Accepted",
        filtered_accepted
    )


with agreement_col3:

    st.metric(
        "Edited",
        filtered_edited
    )


with agreement_col4:

    st.metric(
        "Rejected",
        filtered_rejected
    )


st.write(
    "Accepted diagnoses represent cases where the human "
    "reviewer agreed with the AI diagnosis. Edited or "
    "rejected diagnoses indicate cases requiring human "
    "correction or intervention."
)


st.divider()


# =========================================================
# CASE OVERVIEW
# =========================================================

st.header(
    "📋 Case Overview"
)


if filtered_df.empty:

    st.warning(
        "No cases match the selected filters."
    )

else:

    st.dataframe(

        filtered_df[
            [
                "case_id",
                "diagnosis_source",
                "issue_type",
                "confidence",
                "evaluation_result",
                "human_decision",
                "severity"
            ]
        ],

        use_container_width=True,

        hide_index=True
    )


# =========================================================
# DIAGNOSIS DETAILS
# =========================================================

st.header(
    "🔎 Diagnosis Details"
)


case_ids = filtered_df[
    "case_id"
].tolist()


if case_ids:

    selected_case = st.selectbox(
        "Select a case",
        case_ids
    )


    case = df[
        df["case_id"] == selected_case
    ].iloc[0]


    col1, col2 = st.columns(2)


    # =====================================================
    # LEFT COLUMN
    # =====================================================

    with col1:

        st.markdown(
            "### AI Diagnosis"
        )

        st.write(
            case["ai_diagnosis"]
        )


        st.markdown(
            "### Expected Fault"
        )

        st.write(
            case["expected_fault"]
        )


        st.markdown(
            "### Issue Type"
        )

        st.write(
            case["issue_type"]
        )


        st.markdown(
            "### Confidence"
        )

        confidence_value = case["confidence"]

        if pd.notna(confidence_value):

            st.metric(
                "Confidence",
                f"{float(confidence_value) * 100:.0f}%"
            )

        else:

            st.write("Not available")


    # =====================================================
    # RIGHT COLUMN
    # =====================================================

    with col2:

        st.markdown(
            "### Diagnosis Source"
        )

        st.write(
            case["diagnosis_source"]
        )


        st.markdown(
            "### Severity"
        )

        st.write(
            case["severity"]
        )


        st.markdown(
            "### Recommended Command"
        )

        st.code(
            case["next_command"]
        )


        st.markdown(
            "### Human Decision"
        )

        st.write(
            case["human_decision"]
        )


    # =====================================================
    # HUMAN CORRECTION
    # =====================================================

    corrected_diagnosis = (
        case["corrected_diagnosis"]
    )


    if (
        pd.notna(corrected_diagnosis)
        and str(corrected_diagnosis).strip()
    ):

        st.markdown(
            "### ✏️ Human-Corrected Diagnosis"
        )

        st.info(
            str(corrected_diagnosis)
        )


    # =====================================================
    # REVIEWER COMMENT
    # =====================================================

    human_comment = (
        case["human_comment"]
    )


    if (
        pd.notna(human_comment)
        and str(human_comment).strip()
    ):

        st.markdown(
            "### 💬 Reviewer Comment"
        )

        st.write(
            str(human_comment)
        )


# =========================================================
# RESPONSIBLE AI SUMMARY
# =========================================================

st.divider()

st.header(
    "🛡️ Responsible AI Summary"
)


summary_col1, summary_col2, summary_col3, summary_col4 = (
    st.columns(4)
)


with summary_col1:

    st.metric(
        "Accepted",
        accepted
    )


with summary_col2:

    st.metric(
        "Edited",
        edited
    )


with summary_col3:

    st.metric(
        "Rejected",
        rejected
    )


with summary_col4:

    st.metric(
        "Agreement",
        f"{agreement_rate:.1f}%"
    )


st.write(
    "NetSage AI uses human-in-the-loop verification to "
    "ensure that AI-generated network diagnoses can be "
    "reviewed, corrected, or rejected. The audit log "
    "records the diagnosis source, confidence, expected "
    "fault, human decision, corrections, comments, and "
    "timestamps."
)


# =========================================================
# AUDIT INFORMATION
# =========================================================

st.subheader(
    "Audit Information"
)


audit_col1, audit_col2, audit_col3 = st.columns(3)


with audit_col1:

    st.write(
        f"**Total audit records:** {total_cases}"
    )


with audit_col2:

    st.write(
        f"**Gemini records:** {gemini_cases}"
    )


with audit_col3:

    st.write(
        f"**Fallback records:** {fallback_cases}"
    )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "NetSage AI — Network Diagnosis and "
    "Responsible AI Monitoring System"
)