import pyodbc
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

conn = pyodbc.connect(
    "DRIVER={SQL Server};"
    "SERVER=DESKTOP-5EH2KT7\SQLEXPRESS;"       
    "DATABASE=UniversityDB;"
    "Trusted_Connection=yes;"
)

df = pd.read_sql("SELECT * FROM vw_StudentPerformance WHERE total_score IS NOT NULL", conn)
conn.close()

print(f"Loaded {len(df)} records from UniversityDB.vw_StudentPerformance\n")

df['is_pass'] = (df['total_score'] >= 50).astype(int)


dept_agg = df.groupby('department').agg(
    students_count=('student_id', 'nunique'),
    exams_taken=('total_score', 'count'),
    avg_score=('total_score', 'mean'),
    median_score=('total_score', 'median'),
    min_score=('total_score', 'min'),
    max_score=('total_score', 'max'),
    std_score=('total_score', 'std'),
    avg_attendance=('attendance_rate', 'mean'),
    pass_rate_pct=('is_pass', lambda x: x.mean() * 100)
).round(2).sort_values(by='avg_score', ascending=False)

print("=== 1. Department Performance Summary ===")
print(dept_agg, "\n")

course_agg = df.groupby(['course_code', 'course_name']).agg(
    total_students=('student_id', 'nunique'),
    avg_midterm=('midterm_score', 'mean'),
    avg_final=('final_score', 'mean'),
    avg_total=('total_score', 'mean'),
    pass_rate_pct=('is_pass', lambda x: x.mean() * 100)
).round(2).sort_values(by='pass_rate_pct')

print("=== 2. Course Difficulty Analysis (Sorted by Pass Rate) ===")
print(course_agg, "\n")

year_pivot = pd.pivot_table(
    df,
    values='total_score',
    index='department',
    columns='academic_year',
    aggfunc='mean',
    fill_value=0
).round(2)

print("=== 3. Average Score Pivot Table (Department x Academic Year) ===")
print(year_pivot, "\n")

grade_crosstab = pd.crosstab(df['department'], df['letter_grade'])
print("=== 4. Grade Distribution by Department (Crosstab) ===")
print(grade_crosstab, "\n")


df['attendance_bucket'] = pd.cut(
    df['attendance_rate'],
    bins=[0, 70, 85, 100],
    labels=['Low (<70%)', 'Medium (70-85%)', 'High (>85%)']
)
attendance_agg = df.groupby('attendance_bucket', observed=False).agg(
    records=('total_score', 'count'),
    avg_score=('total_score', 'mean'),
    pass_rate_pct=('is_pass', lambda x: x.mean() * 100)
).round(2)

print("=== 5. Impact of Attendance on Academic Performance ===")
print(attendance_agg, "\n")

dept_agg.to_csv("pandas_dept_summary.csv")
course_agg.to_csv("pandas_course_summary.csv")

sns.set_theme(style="whitegrid")
fig, axes = plt.subplots(2, 2, figsize=(15, 10))
fig.suptitle("UniversityDB — Pandas Aggregations & Analytics Dashboard", fontsize=16, fontweight="bold")

sns.barplot(x=dept_agg.index, y=dept_agg['avg_score'], ax=axes[0, 0], palette="Blues_d")
axes[0, 0].set_title("Average Total Score by Department")
axes[0, 0].set_ylim(0, 100)
axes[0, 0].tick_params(axis='x', rotation=15)

sns.barplot(x=course_agg.index.get_level_values(0), y=course_agg['pass_rate_pct'], ax=axes[0, 1], palette="Greens_d")
axes[0, 1].set_title("Pass Rate (%) by Course")
axes[0, 1].set_ylim(0, 100)
axes[0, 1].tick_params(axis='x', rotation=15)

sns.heatmap(year_pivot, annot=True, fmt=".1f", cmap="YlGnBu", ax=axes[1, 0])
axes[1, 0].set_title("Avg Score Heatmap (Department x Year)")

sns.barplot(x=attendance_agg.index, y=attendance_agg['avg_score'], ax=axes[1, 1], palette="Oranges_d")
axes[1, 1].set_title("Attendance Level vs Average Score")
axes[1, 1].set_ylim(0, 100)

plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.savefig("pandas_analytics_dashboard.png", dpi=300)
print("Dashboard saved as pandas_analytics_dashboard.png")
plt.show()