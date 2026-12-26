
INSERT INTO DEPARTMENTS (dept_name, building, budget, established_date) VALUES
('Communications and Electronics', 'Building A', 1500000.00, '2010-09-01'),
('Computer Engineering', 'Building B', 2000000.00, '2012-09-01');
INSERT INTO USERS (username, password_hash, email, role) VALUES
('admin1', 'hash_admin', 'admin@uni.edu.eg', 'Admin'),
('dr_ahmed', 'hash_dr1', 'ahmed@uni.edu.eg', 'Instructor'),
('student_ali', 'hash_st1', 'ali@uni.edu.eg', 'Student'),
('student_sara', 'hash_st2', 'sara@uni.edu.eg', 'Student');
INSERT INTO INSTRUCTORS (user_id, dept_id, full_name, title, hire_date, specialization) VALUES
(2, 1, 'Dr. Ahmed Hassan', 'Professor', '2015-03-10', 'Database Systems');

INSERT INTO STUDENTS (user_id, dept_id, full_name, academic_level, gpa, enrollment_date) VALUES
(3, 1, 'Ali Mohamed', 4, 3.20, '2023-09-15'),
(4, 1, 'Sara Mahmoud', 4, 3.60, '2023-09-15');


INSERT INTO COURSES (dept_id, course_code, course_name, credit_hours) VALUES
(1, 'DB101', 'Database Systems 1', 3),
(1, 'DB202', 'Advanced Database Systems (DB 2)', 3);

INSERT INTO COURSE_PREREQUISITES (course_id, prereq_course_id) VALUES (2, 1);

INSERT INTO COURSE_OFFERINGS (course_id, instructor_id, semester, academic_year, max_capacity, enrolled_count, room_number) VALUES
(1, 1, 'Spring', 2025, 30, 1, 'Lab 1'),
(2, 1, 'Fall', 2026, 1, 0, 'Lab 2');

INSERT INTO ENROLLMENTS (student_id, offering_id, status) VALUES (1, 1, 'Completed');
INSERT INTO GRADES (enrollment_id, midterm_score, final_score, total_score, letter_grade, academic_year)
VALUES (1, 25.00, 60.00, 85.00, 'A', 2025);
