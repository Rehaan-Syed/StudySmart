
import streamlit as st
import pandas as pd

from recommender import load_student_data, generate_report


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="StudySmart",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. CUSTOM STYLING
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0B1020;
}

[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid #29364C;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #F4F5FA;
}

.metric-card {
    background-color: #151E30;
    border: 1px solid #29364C;
    border-radius: 15px;
    padding: 18px;
}

.brand {
    color: #A78BFA;
    font-size: 27px;
    font-weight: 800;
}

.hero {
    background: linear-gradient(120deg, #171C35, #25204A);
    border: 1px solid #39305F;
    border-radius: 16px;
    padding: 25px;
    margin-bottom: 20px;
}

.hero p {
    color: #C4B7E8;
}

div[data-testid="stMetric"] {
    background-color: #151E30;
    border: 1px solid #29364C;
    padding: 18px;
    border-radius: 14px;
}

div[data-testid="stMetricLabel"] {
    color: #AAB4C8;
}

div[data-testid="stMetricValue"] {
    color: #FFFFFF;
}

.stProgress > div > div > div > div {
    background-color: #8B5CF6;
}

.footer {
    text-align: center;
    color: #8491A8;
    padding: 25px;
    border-top: 1px solid #29364C;
    margin-top: 35px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. LOAD DATA
# ==========================================

@st.cache_data
def get_data():

    raw_data = load_student_data()

    report = generate_report(raw_data)

    return report


try:

    data = get_data()

except Exception as error:

    st.error(f"Unable to load student data: {error}")

    st.stop()


if data.empty:

    st.error("No student data available.")

    st.stop()


# ==========================================
# 4. SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.markdown(
        '<div class="brand">📚 StudySmart</div>',
        unsafe_allow_html=True
    )

    st.caption("YOUR PERSONAL STUDY ASSISTANT")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Performance",
            "Recommendations",
            "About"
        ]
    )

    st.divider()

    students = sorted(data["student_id"].unique())

    selected_student = st.selectbox(
        "SELECT STUDENT",
        students
    )

    st.divider()

    st.caption("StudySmart v2.1")


# ==========================================
# 5. FILTER STUDENT DATA
# ==========================================

student_data = data[
    data["student_id"] == selected_student
].copy()

average_score = student_data["percentage"].mean()

weak_topics = student_data[
    student_data["percentage"] < 60
]

strong_topics = student_data[
    student_data["percentage"] >= 80
]

total_topics = len(student_data)


# ==========================================
# 6. REUSABLE FUNCTIONS
# ==========================================

def render_header(title, description):

    st.markdown(
        f"""
        <div class="hero">
            <h1>{title}</h1>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_metrics():

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Average Score",
        f"{average_score:.1f}%"
    )

    col2.metric(
        "Topics to Improve",
        len(weak_topics)
    )

    col3.metric(
        "Strong Topics",
        len(strong_topics)
    )

    col4.metric(
        "Total Topics",
        total_topics
    )


def recommendation_card(row):

    priority = str(row["priority"]).upper()

    with st.container(border=True):

        col1, col2 = st.columns([3, 1])

        with col1:

            st.markdown(
                f"### {row['subject']} — {row['topic']}"
            )

        with col2:

            if priority == "HIGH":

                st.error("HIGH PRIORITY")

            elif priority == "MEDIUM":

                st.warning("MEDIUM PRIORITY")

            elif priority == "LOW":

                st.info("LOW PRIORITY")

            else:

                st.success("STRONG")

        score = float(row["percentage"])

        st.progress(
            max(0.0, min(score / 100, 1.0))
        )

        st.write(f"**Performance:** {score:.1f}%")

        st.caption(row["recommendation"])


# ==========================================
# 7. DASHBOARD PAGE
# ==========================================

if page == "Dashboard":

    render_header(
        "Welcome to StudySmart 👋",
        "Your academic performance, intelligently analysed."
    )

    st.subheader(
        f"Student: {selected_student}"
    )

    render_metrics()

    st.divider()

    st.subheader("Performance Analytics")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("##### Subject Performance")

        subject_performance = (
            student_data.groupby("subject")["percentage"]
            .mean()
            .sort_values(ascending=False)
        )

        st.bar_chart(
            subject_performance,
            color="#8B5CF6"
        )

    with col2:

        st.markdown("##### Topic Performance")

        topic_performance = (
            student_data.set_index("topic")["percentage"]
        )

        st.bar_chart(
            topic_performance,
            color="#06B6D4"
        )

    st.divider()

    st.subheader("Recommended Focus Areas")

    if not weak_topics.empty:

        for _, row in weak_topics.sort_values(
            "percentage"
        ).head(3).iterrows():

            recommendation_card(row)

    else:

        st.success(
            "Great work! No topics currently fall below 60%."
        )


# ==========================================
# 8. PERFORMANCE PAGE
# ==========================================

elif page == "Performance":

    render_header(
        "Performance Analytics",
        "Explore your academic strengths and improvement areas."
    )

    render_metrics()

    st.divider()

    st.subheader("Subject-wise Performance")

    subject_performance = (
        student_data.groupby("subject")["percentage"]
        .mean()
        .sort_values(ascending=False)
    )

    st.bar_chart(
        subject_performance,
        color="#8B5CF6"
    )

    st.divider()

    st.subheader("Topic-wise Performance")

    topic_performance = (
        student_data.set_index("topic")["percentage"]
    )

    st.bar_chart(
        topic_performance,
        color="#06B6D4"
    )

    st.divider()

    st.subheader("Detailed Performance Report")

    display_data = student_data[
        [
            "subject",
            "topic",
            "quiz_score",
            "total_questions",
            "percentage",
            "priority"
        ]
    ].copy()

    display_data["percentage"] = (
        display_data["percentage"].round(1)
    )

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 9. RECOMMENDATIONS PAGE
# ==========================================

elif page == "Recommendations":

    render_header(
        "Personalised Recommendations",
        "Find out which topics deserve your attention."
    )

    st.subheader("Filter Recommendations")

    priority_filter = st.selectbox(
        "Select Priority",
        [
            "All",
            "High",
            "Medium",
            "Low",
            "Strong"
        ]
    )

    filtered_data = student_data.copy()

    if priority_filter != "All":

        filtered_data = filtered_data[
            filtered_data["priority"] == priority_filter
        ]

    filtered_data = filtered_data.sort_values(
        "percentage",
        ascending=True
    )

    st.divider()

    if filtered_data.empty:

        st.info("No topics found for this priority.")

    else:

        st.write(
            f"Showing {len(filtered_data)} topics"
        )

        for _, row in filtered_data.iterrows():

            recommendation_card(row)


# ==========================================
# 10. ABOUT PAGE
# ==========================================

elif page == "About":

    render_header(
        "About StudySmart",
        "Smarter learning through performance analysis."
    )

    st.subheader("What is StudySmart?")

    st.write(
        """
        StudySmart is a personalised study recommendation
        system designed to help students understand and
        improve their academic performance.

        The application analyses student performance data
        and identifies topics that require additional attention.
        """
    )

    st.divider()

    st.subheader("Core Features")

    st.markdown("""
    - Student performance analysis
    - Weak topic identification
    - Personalised study recommendations
    - Subject-wise analytics
    - Topic-wise performance tracking
    """)

    st.divider()

    st.subheader("Technology Stack")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
        - Python
        - Pandas
        - Scikit-learn
        """)

    with col2:

        st.markdown("""
        - Streamlit
        - Matplotlib
        """)

    st.divider()

    st.subheader("Project Vision")

    st.write(
        """
        Our goal is to develop an intelligent learning
        assistant that uses student performance data
        to generate useful and personalised study plans.
        """
    )


# ==========================================
# 11. FOOTER
# ==========================================

st.markdown(
    """
    <div class="footer">
        StudySmart © 2026
        <br>
        Intelligent Learning Assistant
        <br>
        Built with Python and Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
