
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from recommender import generate_report, generate_study_plan


# =========================================================
# 1. PROJECT PATHS AND CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "data" / "student_data.csv"
MODEL_PATH = BASE_DIR / "models" / "performance_model.joblib"

st.set_page_config(
    page_title="StudySmart | AI Learning Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# 2. CUSTOM DARK THEME
# =========================================================

st.markdown(
    """
    <style>
    .stApp {
        background-color: #0B1020;
        color: #F4F5FA;
    }

    [data-testid="stSidebar"] {
        background-color: #101729;
        border-right: 1px solid #263149;
    }

    [data-testid="stMetric"] {
        background-color: #121A2B;
        border: 1px solid #263149;
        padding: 20px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #A8B3C7;
    }

    [data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    .main-title {
        font-size: 34px;
        font-weight: 750;
        color: #FFFFFF;
        margin-bottom: 4px;
    }

    .subtitle {
        color: #9CAAC2;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .section-title {
        font-size: 22px;
        font-weight: 650;
        color: #FFFFFF;
        margin-top: 15px;
        margin-bottom: 12px;
    }

    .recommendation-card {
        background-color: #121A2B;
        border: 1px solid #263149;
        border-radius: 12px;
        padding: 18px;
        margin-bottom: 12px;
    }

    .recommendation-topic {
        font-size: 18px;
        font-weight: 650;
        color: #FFFFFF;
    }

    .recommendation-detail {
        color: #A8B3C7;
        font-size: 14px;
        margin-top: 5px;
    }

    div.stButton > button {
        background-color: #8B5CF6;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 9px 20px;
    }

    div.stButton > button:hover {
        background-color: #7545DF;
        color: white;
        border: none;
    }

    h1, h2, h3 {
        color: #FFFFFF !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# 3. DATA LOADING AND PROCESSING
# =========================================================

@st.cache_data
def get_data():
    if DATA_PATH.exists():
        return pd.read_csv(DATA_PATH)

    return pd.DataFrame(
        columns=[
            "student_id",
            "subject",
            "topic",
            "quiz_score",
            "total_questions",
            "study_hours"
        ]
    )


def get_report(data):
    if data.empty:
        return data.copy()

    return generate_report(data.copy())


def save_result(result):
    new_data = pd.DataFrame([result])

    if DATA_PATH.exists():
        new_data.to_csv(
            DATA_PATH,
            mode="a",
            header=False,
            index=False
        )
    else:
        DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        new_data.to_csv(DATA_PATH, index=False)

    get_data.clear()


# =========================================================
# 4. MACHINE LEARNING MODEL
# =========================================================

@st.cache_resource
def load_ml_model():
    if not MODEL_PATH.exists():
        return None

    return joblib.load(MODEL_PATH)


# =========================================================
# 5. REUSABLE COMPONENTS
# =========================================================

def page_header(title, description):
    st.markdown(
        f'<div class="main-title">{title}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="subtitle">{description}</div>',
        unsafe_allow_html=True
    )


def recommendation_card(row):
    priority = row["priority"]

    if priority == "High":
        priority_color = "#EF4444"
    elif priority == "Medium":
        priority_color = "#F59E0B"
    elif priority == "Low":
        priority_color = "#3B82F6"
    else:
        priority_color = "#10B981"

    st.markdown(
        f"""
        <div class="recommendation-card">
            <div class="recommendation-topic">
                {row['subject']} — {row['topic']}
            </div>

            <div class="recommendation-detail">
                Score: {row['percentage']:.1f}%
                &nbsp; | &nbsp;
                Priority:
                <span style="color:{priority_color}; font-weight:700;">
                    {priority}
                </span>
            </div>

            <div class="recommendation-detail">
                {row['recommendation']}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_empty_message():
    st.info(
        "No student records are available yet. "
        "Add a quiz result from the Add Results page to get started."
    )


# =========================================================
# 6. SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.markdown(
        """
        <div style="padding: 10px 0 22px 0;">
            <div style="font-size:28px; font-weight:800; color:white;">
                🎓 StudySmart
            </div>
            <div style="color:#9CAAC2; font-size:13px;">
                AI Learning Assistant
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Performance",
            "Recommendations",
            "Study Planner",
            "Progress Tracking",
            "Add Results",
            "Performance Prediction",
            "About"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.caption("Study smarter. Improve continuously.")


# =========================================================
# 7. LOAD CURRENT DATA
# =========================================================

data = get_data()
report = get_report(data)


# =========================================================
# 8. DASHBOARD
# =========================================================

if page == "Dashboard":

    page_header(
        "Dashboard",
        "Your academic performance at a glance."
    )

    if report.empty:
        show_empty_message()

    else:

        total_records = len(report)
        average_score = report["percentage"].mean()

        weak_topics = len(
            report[report["percentage"] < 60]
        )

        strong_topics = len(
            report[report["percentage"] >= 80]
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Records",
            total_records
        )

        col2.metric(
            "Average Performance",
            f"{average_score:.1f}%"
        )

        col3.metric(
            "Topics to Improve",
            weak_topics
        )

        col4.metric(
            "Strong Topics",
            strong_topics
        )

        st.divider()

        left, right = st.columns(
            [1.5, 1]
        )

        with left:

            st.subheader("Performance by Topic")

            chart_data = (
                report.groupby("topic")["percentage"]
                .mean()
                .sort_values(ascending=False)
            )

            st.bar_chart(
                chart_data,
                y_label="Score (%)",
                height=350
            )

        with right:

            st.subheader("Topics Needing Attention")

            weak_data = report[
                report["percentage"] < 60
            ].sort_values(
                by="percentage"
            )

            if weak_data.empty:
                st.success(
                    "Great work! No topics currently fall below 60%."
                )
            else:
                st.dataframe(
                    weak_data[
                        [
                            "subject",
                            "topic",
                            "percentage",
                            "priority"
                        ]
                    ],
                    use_container_width=True,
                    hide_index=True
                )

        st.divider()

        st.subheader("Recent Results")

        st.dataframe(
            report[
                [
                    "student_id",
                    "subject",
                    "topic",
                    "quiz_score",
                    "total_questions",
                    "percentage"
                ]
            ].tail(10),
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# 9. PERFORMANCE PAGE
# =========================================================

elif page == "Performance":

    page_header(
        "Performance Analysis",
        "Explore your scores across subjects and topics."
    )

    if report.empty:
        show_empty_message()

    else:

        subjects = [
            "All Subjects"
        ] + sorted(
            report["subject"].dropna().unique().tolist()
        )

        selected_subject = st.selectbox(
            "Select Subject",
            subjects
        )

        if selected_subject == "All Subjects":
            filtered_data = report.copy()
        else:
            filtered_data = report[
                report["subject"] == selected_subject
            ].copy()

        average = filtered_data["percentage"].mean()
        highest = filtered_data["percentage"].max()
        lowest = filtered_data["percentage"].min()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Average Score",
            f"{average:.1f}%"
        )

        col2.metric(
            "Highest Score",
            f"{highest:.1f}%"
        )

        col3.metric(
            "Lowest Score",
            f"{lowest:.1f}%"
        )

        st.divider()

        st.subheader("Topic-wise Performance")

        topic_chart = (
            filtered_data.groupby("topic")["percentage"]
            .mean()
            .sort_values(ascending=False)
        )

        st.bar_chart(
            topic_chart,
            y_label="Score (%)",
            height=400
        )

        st.subheader("Detailed Performance")

        st.dataframe(
            filtered_data[
                [
                    "subject",
                    "topic",
                    "quiz_score",
                    "total_questions",
                    "study_hours",
                    "percentage",
                    "priority"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Download Performance Report")

        export_columns = [
            "student_id",
            "subject",
            "topic",
            "quiz_score",
            "total_questions",
            "study_hours",
            "percentage",
            "priority",
            "recommendation",
            "suggested_minutes"
        ]

        export_data = filtered_data[
            [column for column in export_columns if column in filtered_data.columns]
        ]

        csv_data = export_data.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            label="Download CSV Report",
            data=csv_data,
            file_name="studysmart_performance_report.csv",
            mime="text/csv",
            use_container_width=True,
            key="download_performance_report"
        )

        st.caption(
            "The report contains the records for the subject currently selected above."
        )


# =========================================================
# 10. RECOMMENDATIONS PAGE
# =========================================================

elif page == "Recommendations":

    page_header(
        "Personalised Recommendations",
        "Identify topics that need more attention."
    )

    if report.empty:
        show_empty_message()

    else:

        st.subheader("Your Learning Priorities")

        high_priority = report[
            report["priority"] == "High"
        ]

        medium_priority = report[
            report["priority"] == "Medium"
        ]

        low_priority = report[
            report["priority"] == "Low"
        ]

        strong_priority = report[
            report["priority"] == "Strong"
        ]

        st.markdown("### 🔴 High Priority")

        if high_priority.empty:
            st.success("No high-priority topics.")
        else:
            for _, row in high_priority.iterrows():
                recommendation_card(row)

        st.markdown("### 🟠 Medium Priority")

        if medium_priority.empty:
            st.info("No medium-priority topics.")
        else:
            for _, row in medium_priority.iterrows():
                recommendation_card(row)

        st.markdown("### 🔵 Low Priority")

        if low_priority.empty:
            st.info("No low-priority topics.")
        else:
            for _, row in low_priority.iterrows():
                recommendation_card(row)

        st.markdown("### 🟢 Strong Topics")

        if strong_priority.empty:
            st.info("Keep practising to build strong topics.")
        else:
            for _, row in strong_priority.iterrows():
                recommendation_card(row)


# =========================================================
# 11. PERSONALISED STUDY PLANNER
# =========================================================

elif page == "Study Planner":

    page_header(
        "Personalised Study Planner",
        "Your study priorities, generated from your performance."
    )

    if report.empty:
        show_empty_message()

    else:

        st.subheader("Your Recommended Study Plan")

        plan = generate_study_plan(data, max_topics=5)

        if plan.empty:
            st.success(
                "Excellent! All recorded topics have scores of 80% or above."
            )

        else:

            total_minutes = int(
                plan["suggested_minutes"].sum()
            )

            col1, col2 = st.columns(2)

            col1.metric(
                "Topics to Revise",
                len(plan)
            )

            col2.metric(
                "Suggested Study Time",
                f"{total_minutes // 60}h {total_minutes % 60}m"
            )

            st.divider()

            for index, row in plan.iterrows():

                with st.container(border=True):

                    st.markdown(
                        f"### {row['subject']} — {row['topic']}"
                    )

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Current Score",
                        f"{row['percentage']:.1f}%"
                    )

                    col2.metric(
                        "Suggested Time",
                        f"{int(row['suggested_minutes'])} minutes"
                    )

                    st.write(
                        f"**Priority:** {row['priority']}"
                    )

                    st.write(
                        f"**Activity:** {row['study_activity']}"
                    )

            st.divider()

            st.subheader("Your Study Schedule")

            st.write(
                "Use these suggested sessions as a starting point. "
                "You can adjust them according to your available time."
            )

            for index, row in plan.iterrows():

                st.markdown(
                    f"- **{row['topic']}** "
                    f"({int(row['suggested_minutes'])} minutes)"
                )

            st.caption(
                "Study durations are heuristic suggestions based on "
                "score ranges, not scientifically optimised schedules."
            )

# =========================================================
# 12. ADD RESULTS PAGE
# =========================================================

elif page == "Add Results":

    page_header(
        "Add Quiz Results",
        "Record a student's latest quiz performance."
    )

    with st.form("add_result_form"):

        student_id = st.text_input(
            "Student ID",
            placeholder="Example: S001"
        )

        col1, col2 = st.columns(2)

        with col1:
            subject = st.selectbox(
                "Subject",
                [
                    "Mathematics",
                    "Physics",
                    "Chemistry",
                    "Computer Science",
                    "Biology",
                    "Other"
                ]
            )

        with col2:
            topic = st.text_input(
                "Topic",
                placeholder="Example: Algebra"
            )

        col3, col4 = st.columns(2)

        with col3:
            quiz_score = st.number_input(
                "Score Obtained",
                min_value=0,
                max_value=100,
                value=15,
                step=1
            )

        with col4:
            total_questions = st.number_input(
                "Total Questions",
                min_value=1,
                max_value=100,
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
            "Save Result",
            use_container_width=True
        )

        if submitted:

            if not student_id.strip():
                st.error("Please enter a Student ID.")

            elif not topic.strip():
                st.error("Please enter a topic.")

            elif quiz_score > total_questions:
                st.error(
                    "Score obtained cannot exceed total questions."
                )

            else:

                result = {
                    "student_id": student_id.strip(),
                    "subject": subject,
                    "topic": topic.strip(),
                    "quiz_score": int(quiz_score),
                    "total_questions": int(total_questions),
                    "study_hours": float(study_hours)
                }

                try:
                    save_result(result)

                    st.success(
                        "Quiz result saved successfully!"
                    )

                    st.rerun()

                except Exception as error:
                    st.error(
                        f"Unable to save the result: {error}"
                    )


# =========================================================
# 13. STUDENT PROGRESS TRACKING
# =========================================================

elif page == "Progress Tracking":

    page_header(
        "Student Progress Tracking",
        "Track performance changes across multiple quiz attempts."
    )

    if data.empty:
        show_empty_message()

    else:

        progress_data = data.copy()

        progress_data["percentage"] = (
            progress_data["quiz_score"]
            / progress_data["total_questions"]
        ) * 100

        student_ids = sorted(
            progress_data["student_id"].dropna().unique().tolist()
        )

        selected_student = st.selectbox(
            "Select Student",
            student_ids
        )

        student_data = progress_data[
            progress_data["student_id"] == selected_student
        ].copy()

        topics = sorted(
            student_data["topic"].dropna().unique().tolist()
        )

        selected_topic = st.selectbox(
            "Select Topic",
            topics
        )

        topic_data = student_data[
            student_data["topic"] == selected_topic
        ].copy()

        topic_data = topic_data.reset_index(drop=True)

        if len(topic_data) < 2:

            st.info(
                "Add at least two quiz results for this topic "
                "to see your progress over multiple attempts."
            )

        else:

            topic_data["Attempt"] = [
                f"Attempt {i + 1}"
                for i in range(len(topic_data))
            ]

            first_score = topic_data["percentage"].iloc[0]
            latest_score = topic_data["percentage"].iloc[-1]

            improvement = latest_score - first_score

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "First Attempt",
                f"{first_score:.1f}%"
            )

            col2.metric(
                "Latest Attempt",
                f"{latest_score:.1f}%"
            )

            col3.metric(
                "Change",
                f"{improvement:+.1f} percentage points"
            )

            st.divider()

            st.subheader("Your Progress Over Time")

            chart_data = topic_data.set_index("Attempt")[
                ["percentage"]
            ]

            st.line_chart(
                chart_data,
                y="percentage",
                y_label="Score (%)",
                height=400
            )

            st.divider()

            st.subheader("Progress Analysis")

            if improvement > 0:
                st.success(
                    f"Your score has improved by "
                    f"{improvement:.1f} percentage points "
                    f"since your first recorded attempt."
                )

            elif improvement < 0:
                st.warning(
                    f"Your latest score is "
                    f"{abs(improvement):.1f} percentage points "
                    f"below your first recorded attempt. "
                    "Review this topic and practise again."
                )

            else:
                st.info(
                    "Your first and latest recorded scores are equal."
                )

            st.subheader("Attempt History")

            st.dataframe(
                topic_data[
                    [
                        "Attempt",
                        "quiz_score",
                        "total_questions",
                        "percentage",
                        "study_hours"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

# =========================================================
# 14. PERFORMANCE PREDICTION PAGE
# =========================================================

elif page == "Performance Prediction":

    page_header(
        "AI Performance Prediction",
        "Explore how study-related inputs relate to a predicted score."
    )

    model = load_ml_model()

    if model is None:

        st.error(
            "The trained ML model was not found. "
            "Please run ml_model.py first."
        )

    else:

        st.subheader("Enter Your Learning Information")

        col1, col2 = st.columns(2)

        with col1:

            study_hours = st.slider(
                "Daily Study Hours",
                min_value=0.5,
                max_value=8.0,
                value=2.0,
                step=0.5
            )

            previous_score = st.slider(
                "Previous Test Score (%)",
                min_value=0,
                max_value=100,
                value=60
            )

        with col2:

            previous_average = st.slider(
                "Previous Average (%)",
                min_value=0,
                max_value=100,
                value=65
            )

            previous_attempts = st.number_input(
                "Previous Practice Attempts",
                min_value=0,
                max_value=50,
                value=3
            )

        st.divider()

        if st.button(
            "Predict My Performance",
            use_container_width=True
        ):

            try:

                input_data = pd.DataFrame(
                    [[
                        study_hours,
                        previous_score,
                        previous_average,
                        previous_attempts
                    ]],
                    columns=[
                        "study_hours",
                        "previous_score",
                        "previous_average",
                        "previous_attempts"
                    ]
                )

                prediction = float(
                    model.predict(input_data)[0]
                )

                prediction = max(
                    0,
                    min(100, prediction)
                )

                st.session_state.prediction_result = {
                    "prediction": prediction,
                    "previous_score": previous_score,
                    "previous_average": previous_average
                }

            except Exception as error:

                st.error(
                    f"Prediction failed: {error}"
                )

        # DISPLAY PREDICTION AFTER BUTTON CLICK

        if "prediction_result" in st.session_state:

            result = st.session_state.prediction_result

            prediction = result["prediction"]
            previous_score = result["previous_score"]
            previous_average = result["previous_average"]

            st.divider()

            st.subheader("Prediction Result")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Predicted Score",
                f"{prediction:.1f}%"
            )

            col2.metric(
                "Previous Score",
                f"{previous_score:.1f}%"
            )

            col3.metric(
                "Previous Average",
                f"{previous_average:.1f}%"
            )

            st.progress(
                int(round(prediction))
            )

            if prediction >= previous_average:
                st.success(
                    "The model predicts a score at or above your previous average."
                )
            else:
                st.info(
                    "The model predicts a score below your previous average. "
                    "Use this as a prompt to review your preparation."
                )

            # ---------------------------------------------
            # LINE GRAPH: SCORE COMPARISON
            # ---------------------------------------------

            st.divider()

            st.subheader("Performance Comparison")

            comparison_data = pd.DataFrame(
                {
                    "Your Score": [
                        previous_score,
                        prediction
                    ],
                    "Previous Average": [
                        previous_average,
                        previous_average
                    ]
                },
                index=[
                    "Previous Score",
                    "Predicted Score"
                ]
            )

            st.line_chart(
                comparison_data,
                y=[
                    "Your Score",
                    "Previous Average"
                ],
                x_label="Performance",
                y_label="Score (%)",
                height=400
            )

            # ---------------------------------------------
            # FEATURE IMPORTANCE
            # ---------------------------------------------

            st.divider()

            st.subheader("🧠 ML Feature Importance")

            st.write(
                "These values show the relative importance "
                "of each input feature in the trained model."
            )

            feature_names = [
                "Daily Study Hours",
                "Previous Test Score",
                "Previous Average",
                "Previous Attempts"
            ]

            importance_values = model.feature_importances_

            importance_data = pd.DataFrame(
                {
                    "Feature": feature_names,
                    "Importance": importance_values
                }
            ).sort_values(
                by="Importance",
                ascending=False
            )

            st.bar_chart(
                importance_data.set_index("Feature")["Importance"],
                horizontal=True
            )

            st.dataframe(
                importance_data,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Feature importance describes the model's relative use "
                "of each feature. It does not establish causation."
            )

            st.warning(
                "Important: This model was trained using synthetic "
                "sample data. Its predictions are demonstrations of "
                "a machine-learning workflow, not reliable forecasts "
                "of actual academic performance."
            )


# =========================================================
# 15. ABOUT PAGE
# =========================================================

elif page == "About":

    page_header(
        "About StudySmart",
        "An intelligent learning assistant built to support better study decisions."
    )

    st.subheader("🎓 What is StudySmart?")

    st.write(
        """
        StudySmart is a student performance analysis and learning
        assistance application built using Python, Streamlit,
        Pandas and Scikit-learn.

        It helps students record quiz results, understand their
        performance, identify topics that need improvement and
        explore machine-learning-based score predictions.
        """
    )

    st.divider()

    st.subheader("✨ Key Features")

    features = [
        "Interactive academic performance dashboard",
        "Subject-wise and topic-wise analysis",
        "Automated learning recommendations",
        "Quiz result recording",
        "Random Forest-based performance prediction",
        "Machine-learning feature importance analysis"
    ]

    for feature in features:
        st.markdown(f"- {feature}")

    st.divider()

    st.subheader("🛠️ Technology Stack")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
            - **Python** — Core programming language
            - **Streamlit** — Interactive web application
            - **Pandas** — Data processing
            """
        )

    with col2:
        st.markdown(
            """
            - **Scikit-learn** — Machine learning
            - **Joblib** — Model persistence
            - **CSV** — Sample data storage
            """
        )

    st.divider()

    st.subheader("⚠️ Project Limitations")

    st.write(
        """
        The current machine-learning model is trained on
        synthetically generated sample data. Its evaluation
        metrics and predictions should not be interpreted as
        evidence of real-world predictive accuracy.

        The project is a prototype demonstrating data analysis,
        model training, prediction and an interactive application.
        """
    )

    st.divider()

    st.caption(
        "StudySmart | Built with Python and Machine Learning"
    )
