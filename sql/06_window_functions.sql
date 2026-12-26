-- 1. ترتيب الطلاب داخل كل قسم حسب الـ GPA باستخدام RANK و DENSE_RANK و ROW_NUMBER
SELECT
    d.dept_name,
    s.full_name,
    s.gpa,
    ROW_NUMBER() OVER (PARTITION BY d.dept_name ORDER BY s.gpa DESC) AS RowNum,
    RANK()       OVER (PARTITION BY d.dept_name ORDER BY s.gpa DESC) AS DeptRank,
    DENSE_RANK() OVER (PARTITION BY d.dept_name ORDER BY s.gpa DESC) AS DenseDeptRank
FROM STUDENTS s
JOIN DEPARTMENTS d ON s.dept_id = d.dept_id;
GO

SELECT
    student_name,
    course_code,
    total_score,
    CAST(AVG(total_score) OVER (PARTITION BY course_code) AS DECIMAL(5,2)) AS CourseAvgScore,
    CAST(total_score - AVG(total_score) OVER (PARTITION BY course_code) AS DECIMAL(5,2)) AS DiffFromAvg
FROM vw_StudentPerformance
WHERE total_score IS NOT NULL;
