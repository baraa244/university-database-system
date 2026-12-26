-- 1. View شاملة لأداء الطلاب (تربط 5 جداول معاً في استعلام واحد سهل)
CREATE OR ALTER VIEW vw_StudentPerformance AS
SELECT
    s.student_id,
    s.full_name AS student_name,
    d.dept_name AS department,
    c.course_code,
    c.course_name,
    co.semester,
    co.academic_year,
    e.attendance_rate,
    g.midterm_score,
    g.final_score,
    g.total_score,
    g.letter_grade,
    CASE WHEN g.total_score >= 50 THEN 'Pass' ELSE 'Fail' END AS result_status
FROM STUDENTS s
JOIN DEPARTMENTS d ON s.dept_id = d.dept_id
JOIN ENROLLMENTS e ON s.student_id = e.student_id
JOIN COURSE_OFFERINGS co ON e.offering_id = co.offering_id
JOIN COURSES c ON co.course_id = c.course_id
LEFT JOIN GRADES g ON e.enrollment_id = g.enrollment_id;
GO

CREATE OR ALTER VIEW vw_DepartmentSummary AS
SELECT
    d.dept_id,
    d.dept_name,
    d.building,
    COUNT(DISTINCT s.student_id) AS student_count,
    CAST(AVG(s.gpa) AS DECIMAL(3,2)) AS avg_gpa,
    COUNT(DISTINCT c.course_id) AS total_courses
FROM DEPARTMENTS d
LEFT JOIN STUDENTS s ON d.dept_id = s.dept_id
LEFT JOIN COURSES c ON d.dept_id = c.dept_id
GROUP BY d.dept_id, d.dept_name, d.building;
GO

-- تجربة تشغيل الـ Views
SELECT * FROM vw_StudentPerformance ORDER BY total_score DESC;
SELECT * FROM vw_DepartmentSummary ORDER BY avg_gpa DESC;
GO