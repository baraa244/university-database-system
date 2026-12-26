import pyodbc
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
conn = pyodbc.connect(
    'DRIVER={SQL Server};'
    'SERVER=DESKTOP-5EH2KT7\SQLEXPRESS;'          
    'DATABASE=UniversityDB;'
    'Trusted_Connection=yes;'
)
query = """
SELECT 
    s.student_id,
    d.dept_name AS department,
    c.course_code,
    co.academic_year,
    e.attendance_rate,
    g.midterm_score,
    g.final_score,
    g.total_score,
    g.letter_grade
FROM GRADES g
JOIN ENROLLMENTS e ON g.enrollment_id = e.enrollment_id
JOIN STUDENTS s ON e.student_id = s.student_id
JOIN DEPARTMENTS d ON s.dept_id = d.dept_id
JOIN COURSE_OFFERINGS co ON e.offering_id = co.offering_id
JOIN COURSES c ON co.course_id = c.course_id;
"""

df = pd.read_sql(query, conn)
conn.close()

print(f"تم سحب {len(df)} sucsessfully")
print(df.head())

if len(df) > 0:
    df['status'] = df['total_score'].apply(lambda x: 'Pass' if x >= 50 else 'Fail')

    dept_summary = df.groupby('department').agg(
        total_records=('student_id', 'count'),
        avg_score=('total_score', 'mean'),
        pass_rate=('status', lambda x: (x == 'Pass').mean() * 100)
    ).round(2)

    print("\n=== summary==")
    print(dept_summary)


    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle('Analytics Dashboard (Live from SQL Server - UniversityDB)', fontsize=14, fontweight='bold')

    sns.barplot(x=dept_summary.index, y=dept_summary['avg_score'], ax=axes[0], palette='Blues_d')
    axes[0].set_title('Average Score by Department')
    axes[0].set_ylim(0, 100)

    grade_order = ['A', 'B', 'C', 'D', 'F']
    sns.countplot(x='letter_grade', data=df, order=grade_order, ax=axes[1], palette='viridis')
    axes[1].set_title('Grade Distribution')

    plt.tight_layout()
    plt.savefig('sql_analytics_dashboard.png', dpi=300)
    plt.show()
else:
    print("missed! ")