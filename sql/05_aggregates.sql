USE UniversityDB;
GO
------- summary
SELECT
    d.dept_name AS Department,
    COUNT(DISTINCT s.student_id) AS TotalStudents,
    COUNT(g.grade_id) AS TotalGradedRecords,
    CAST(AVG(g.total_score) AS DECIMAL(5,2)) AS AvgScore,
    MIN(g.total_score) AS MinScore,
    MAX(g.total_score) AS MaxScore,
    CAST(
        SUM(CASE WHEN g.total_score >= 50 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(g.grade_id), 0)
        AS DECIMAL(5,2)
    ) AS PassRatePct
FROM DEPARTMENTS d
LEFT JOIN STUDENTS s ON d.dept_id = s.dept_id
LEFT JOIN ENROLLMENTS e ON s.student_id = e.student_id
LEFT JOIN GRADES g ON e.enrollment_id = g.enrollment_id
GROUP BY d.dept_name
ORDER BY AvgScore DESC;
GO

----التقديرات
SELECT
    g.letter_grade AS Grade,
    COUNT(*) AS StudentCount,
    CAST(AVG(e.attendance_rate) AS DECIMAL(5,2)) AS AvgAttendance
FROM GRADES g
JOIN ENROLLMENTS e ON g.enrollment_id = e.enrollment_id
GROUP BY g.letter_grade
HAVING COUNT(*) >= 1
ORDER BY Grade;
GO

--متوسط الدرجات 
SELECT
    COALESCE(c.course_code, 'ALL COURSES') AS CourseCode,
    COALESCE(CAST(co.academic_year AS VARCHAR(10)), 'ALL YEARS') AS AcademicYear,
    COUNT(g.grade_id) AS TotalGrades,
    CAST(AVG(g.total_score) AS DECIMAL(5,2)) AS AvgScore
FROM COURSES c
JOIN COURSE_OFFERINGS co ON c.course_id = co.course_id
JOIN ENROLLMENTS e ON co.offering_id = e.offering_id
JOIN GRADES g ON e.enrollment_id = g.enrollment_id
GROUP BY ROLLUP (c.course_code, co.academic_year);
GO