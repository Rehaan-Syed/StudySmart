
import pandas as pd


def load_student_data(file_path="data/student_data.csv"):
    return pd.read_csv(file_path)


def analyse_performance(df):
    df = df.copy()

    df["percentage"] = (
        df["quiz_score"] / df["total_questions"]
    ) * 100

    return df


def assign_priority(score):
    if score < 40:
        return "High"
    elif score < 60:
        return "Medium"
    elif score < 80:
        return "Low"
    else:
        return "Strong"


def generate_recommendation(row):
    score = row["percentage"]

    if score < 40:
        return "Revisit fundamentals and practise basic questions."
    elif score < 60:
        return "Revise this topic and attempt another practice quiz."
    elif score < 80:
        return "Practise more advanced questions to improve."
    else:
        return "Good performance. Continue regular revision."


def generate_study_time(score):
    if score < 40:
        return 90
    elif score < 60:
        return 60
    elif score < 80:
        return 40
    else:
        return 20


def generate_report(df):
    df = analyse_performance(df)

    df["priority"] = df["percentage"].apply(
        assign_priority
    )

    df["recommendation"] = df.apply(
        generate_recommendation,
        axis=1
    )

    df["suggested_minutes"] = df["percentage"].apply(
        generate_study_time
    )

    return df.sort_values(
        by="percentage",
        ascending=True
    )


def generate_study_plan(df, max_topics=5):
    if df.empty:
        return pd.DataFrame()

    report = generate_report(df)

    plan = report[
        report["percentage"] < 80
    ].head(max_topics).copy()

    plan["study_activity"] = plan["percentage"].apply(
        lambda score:
            "Relearn concepts and solve basic questions"
            if score < 40
            else "Revise concepts and practise questions"
            if score < 60
            else "Solve advanced questions and review mistakes"
    )

    return plan[
        [
            "subject",
            "topic",
            "percentage",
            "priority",
            "suggested_minutes",
            "study_activity"
        ]
    ]
