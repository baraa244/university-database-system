USE UniversityDB;
GO


IF NOT EXISTS (SELECT 1 FROM DEPARTMENTS WHERE dept_name = 'Civil Engineering')
    INSERT INTO DEPARTMENTS (dept_name, building, budget, established_date) VALUES
    ('Civil Engineering', 'Building C', 1800000.00, '2011-09-01'),
    ('Mechanical Engineering', 'Building D', 1700000.00, '2013-09-01');
GO


INSERT INTO USERS (username, password_hash, email, role) VALUES
('dr_mona', 'hash_dr2', 'mona@uni.edu.eg', 'Instructor'),
('dr_karim', 'hash_dr3', 'karim@uni.edu.eg', 'Instructor'),
('st_omar', 'hash_s3', 'omar@uni.edu.eg', 'Student'),
('st_youssef', 'hash_s4', 'youssef@uni.edu.eg', 'Student'),
('st_nada', 'hash_s5', 'nada@uni.edu.eg', 'Student'),
('st_hassan', 'hash_s6', 'hassan@uni.edu.eg', 'Student'),
('st_salma', 'hash_s7', 'salma@uni.edu.eg', 'Student'),
('st_mahmoud', 'hash_s8', 'mahmoud@uni.edu.eg', 'Student'),
('st_reem', 'hash_s9', 'reem@uni.edu.eg', 'Student'),
('st_ziad', 'hash_s10', 'ziad@uni.edu.eg', 'Student');
GO

INSERT INTO INSTRUCTORS (user_id, dept_id, full_name, title, hire_date, specialization)
SELECT u.user_id, 2, 'Dr. Mona Adel', 'Associate Professor', '2016-09-01', 'AI & Big Data'
FROM USERS u WHERE u.username = 'dr_mona';

INSERT INTO INSTRUCTORS (user_id, dept_id, full_name, title, hire_date, specialization)
SELECT u.user_id, 1, 'Dr. Karim Samir', 'Lecturer', '2018-02-15', 'Distributed Systems'
FROM USERS u WHERE u.username = 'dr_karim';
GO


INSERT INTO STUDENTS (user_id, dept_id, full_name, academic_level, gpa, enrollment_date)
SELECT u.user_id, v.dept_id, v.full_name, v.lvl, v.gpa, v.enr_date
FROM (VALUES
    ('st_omar',    1, 'Omar Tarek',      4, 3.85, '2023-09-15'),
    ('st_youssef', 2, 'Youssef Nabil',   3, 2.75, '2024-09-15'),
    ('st_nada',    1, 'Nada Sherif',     4, 3.45, '2023-09-15'),
    ('st_hassan',  2, 'Hassan Mostafa',  2, 2.10, '2025-09-15'),
    ('st_salma',   3, 'Salma Ibrahim',   3, 3.60, '2024-09-15'),
    ('st_mahmoud', 3, 'Mahmoud Fawzy',   4, 2.95, '2023-09-15'),
    ('st_reem',    4, 'Reem Khaled',     2, 3.30, '2025-09-15'),
    ('st_ziad',    4, 'Ziad Amr',        1, 2.40, '2026-09-15')
) AS v(username, dept_id, full_name, lvl, gpa, enr_date)
JOIN USERS u ON u.username = v.username;
GO


INSERT INTO COURSES (dept_id, course_code, course_name, credit_hours) VALUES
(2, 'CS301', 'Big Data Analytics', 3),
(2, 'CS305', 'Machine Learning', 3),
(1, 'EC401', 'Computer Networks', 3),
(3, 'CV201', 'Structural Analysis', 3),
(4, 'ME202', 'Thermodynamics', 3);
GO


INSERT INTO COURSE_OFFERINGS (course_id, instructor_id, semester, academic_year, max_capacity, enrolled_count, room_number)
SELECT c.course_id, 1, v.sem, v.yr, 30, 0, v.room
FROM (VALUES
    ('CS301', 'Fall',   2024, 'Lab 3'),
    ('CS305', 'Spring', 2025, 'Lab 4'),
    ('EC401', 'Fall',   2025, 'Hall A'),
    ('CV201', 'Spring', 2026, 'Hall B'),
    ('ME202', 'Fall',   2026, 'Hall C')
) AS v(code, sem, yr, room)
JOIN COURSES c ON c.course_code = v.code;
GO

INSERT INTO ENROLLMENTS (student_id, offering_id, status, attendance_rate)
SELECT s.student_id, co.offering_id, 'Completed',
       CAST(60 + (ABS(CHECKSUM(NEWID())) % 41) AS DECIMAL(5,2))
FROM STUDENTS s
CROSS JOIN COURSE_OFFERINGS co
WHERE co.offering_id >= 3
  AND NOT EXISTS (
      SELECT 1 FROM ENROLLMENTS e
      WHERE e.student_id = s.student_id AND e.offering_id = co.offering_id
  );
GO

-- إدخال الدرجات لكل التسجيلات الجديدة
INSERT INTO GRADES (enrollment_id, midterm_score, final_score, total_score, letter_grade, academic_year)
SELECT
    e.enrollment_id,
    m.mid_s,
    f.fin_s,
    m.mid_s + f.fin_s AS total_s,
    CASE
        WHEN m.mid_s + f.fin_s >= 85 THEN 'A'
        WHEN m.mid_s + f.fin_s >= 75 THEN 'B'
        WHEN m.mid_s + f.fin_s >= 65 THEN 'C'
        WHEN m.mid_s + f.fin_s >= 50 THEN 'D'
        ELSE 'F'
    END,
    co.academic_year
FROM ENROLLMENTS e
JOIN COURSE_OFFERINGS co ON e.offering_id = co.offering_id
CROSS APPLY (SELECT CAST(12 + (ABS(CHECKSUM(NEWID())) % 19) AS DECIMAL(5,2)) AS mid_s) m
CROSS APPLY (SELECT CAST(25 + (ABS(CHECKSUM(NEWID())) % 46) AS DECIMAL(5,2)) AS fin_s) f
WHERE NOT EXISTS (
    SELECT 1 FROM GRADES g WHERE g.enrollment_id = e.enrollment_id
);
GO

SELECT
    (SELECT COUNT(*) FROM DEPARTMENTS) AS Departments,
    (SELECT COUNT(*) FROM STUDENTS) AS Students,
    (SELECT COUNT(*) FROM COURSES) AS Courses,
    (SELECT COUNT(*) FROM ENROLLMENTS) AS Enrollments,
    (SELECT COUNT(*) FROM GRADES) AS Grades;
GO