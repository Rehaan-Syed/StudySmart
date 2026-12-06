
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
            "Add Results",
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
# 10. ADD STUDENT RESULTS
# ==========================================

elif page == "Add Results":

    render_header(
        "Add Quiz Results",
        "Enter academic results to update your performance analysis."
    )

    st.subheader("Student Information")

    with st.form("quiz_results_form"):

        student_id = st.text_input(
            "Student ID",
            placeholder="Example: S004"
        ).strip().upper()

        subject = st.text_input(
            "Subject",
            placeholder="Example: Physics"
        ).strip()

        topic = st.text_input(
            "Topic",
            placeholder="Example: Optics"
        ).strip()

        col1, col2 = st.columns(2)

        with col1:
            quiz_score = st.number_input(
                "Quiz Score",
                min_value=0,
                value=0,
                step=1
            )

        with col2:
            total_questions = st.number_input(
                "Total Questions",
                min_value=1,
                value=20,
                step=1
            )

        study_hours = st.number_input(
            "Study Hours",
            min_value=0.0,
            max_value=24.0,
            value=2.0,
            step=0.5
        )

        submitted = st.form_submit_button(
            "Save Quiz Results",
            use_container_width=True
        )

    if submitted:

        if not student_id or not subject or not topic:

            st.error("Please fill in all student and topic details.")

        elif quiz_score > total_questions:

            st.error(
                "Quiz score cannot exceed total questions."
            )

        else:

            file_path = "data/student_data.csv"

            new_record = {
                "student_id": student_id,
                "subject": subject,
                "topic": topic,
                "quiz_score": quiz_score,
                "total_questions": total_questions,
                "study_hours": study_hours
            }

            try:

                existing_data = pd.read_csv(file_path)

                duplicate = (
                    (existing_data["student_id"] == student_id) &
                    (existing_data["subject"].str.lower() == subject.lower()) &
                    (existing_data["topic"].str.lower() == topic.lower())
                )

                if duplicate.any():

                    existing_data.loc[
                        duplicate,
                        [
                            "quiz_score",
                            "total_questions",
                            "study_hours"
                        ]
                    ] = [
                        quiz_score,
                        total_questions,
                        study_hours
                    ]

                    updated_data = existing_data

                    st.info(
                        "Existing topic result updated."
                    )

                else:

                    updated_data = pd.concat(
                        [
                            existing_data,
                            pd.DataFrame([new_record])
                        ],
                        ignore_index=True
                    )

                updated_data.to_csv(
                    file_path,
                    index=False
                )

                get_data.clear()

                st.success(
                    "Quiz results saved successfully!"
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"Unable to save results: {error}"
                )


# ==========================================
# 11. ABOUT PAGE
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
# 12. FOOTER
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
