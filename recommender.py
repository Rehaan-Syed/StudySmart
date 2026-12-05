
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


def generate_report(df):
    df = analyse_performance(df)

    df["priority"] = df["percentage"].apply(assign_priority)

    df["recommendation"] = df.apply(
        generate_recommendation, axis=1
    )

    return df.sort_values(
        by="percentage", ascending=True
    )


if __name__ == "__main__":
    data = load_student_data()

    report = generate_report(data)

    print("\n========== STUDYSMART PERFORMANCE REPORT ==========\n")

    for _, row in report.iterrows():
        print(f"Student: {row['student_id']}")
        print(f"Subject: {row['subject']}")
        print(f"Topic: {row['topic']}")
        print(f"Score: {row['percentage']:.1f}%")
        print(f"Priority: {row['priority']}")
        print(f"Recommendation: {row['recommendation']}")
        print("-" * 50)
