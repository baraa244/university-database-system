CREATE DATABASE UniversityDB;
USE UniversityDB;
CREATE TABLE USERS (
    user_id INT IDENTITY(1,1) PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('Student', 'Instructor', 'Admin')),
    created_at DATETIME DEFAULT GETDATE(),
    status VARCHAR(20) DEFAULT 'Active' CHECK (status IN ('Active', 'Inactive', 'Suspended'))
);

CREATE TABLE DEPARTMENTS (
    dept_id INT IDENTITY(1,1) PRIMARY KEY,
    dept_name VARCHAR(100) NOT NULL UNIQUE,
    building VARCHAR(50) NOT NULL,
    budget DECIMAL(12, 2) CHECK (budget >= 0),
    established_date DATE
);

CREATE TABLE STUDENTS (
    student_id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    dept_id INT NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    academic_level INT NOT NULL CHECK (academic_level BETWEEN 1 AND 5),
    gpa DECIMAL(3, 2) DEFAULT 0.00 CHECK (gpa BETWEEN 0.00 AND 4.00),
    enrollment_date DATE NOT NULL,
    status VARCHAR(20) DEFAULT 'Active' CHECK (status IN ('Active', 'Graduated', 'Suspended')),
    CONSTRAINT FK_Students_Users FOREIGN KEY (user_id) REFERENCES USERS(user_id),
    CONSTRAINT FK_Students_Departments FOREIGN KEY (dept_id) REFERENCES DEPARTMENTS(dept_id)
);

CREATE TABLE INSTRUCTORS (
    instructor_id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    dept_id INT NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    title VARCHAR(50) NOT NULL,
    hire_date DATE NOT NULL,
    specialization VARCHAR(100),
    CONSTRAINT FK_Instructors_Users FOREIGN KEY (user_id) REFERENCES USERS(user_id),
    CONSTRAINT FK_Instructors_Departments FOREIGN KEY (dept_id) REFERENCES DEPARTMENTS(dept_id)
);

CREATE TABLE COURSES (
    course_id INT IDENTITY(1,1) PRIMARY KEY,
    dept_id INT NOT NULL,
    course_code VARCHAR(20) NOT NULL UNIQUE,
    course_name VARCHAR(100) NOT NULL,
    credit_hours INT NOT NULL CHECK (credit_hours > 0),
    CONSTRAINT FK_Courses_Departments FOREIGN KEY (dept_id) REFERENCES DEPARTMENTS(dept_id)
);

CREATE TABLE COURSE_PREREQUISITES (
    course_id INT NOT NULL,
    prereq_course_id INT NOT NULL,
    CONSTRAINT PK_CoursePrerequisites PRIMARY KEY (course_id, prereq_course_id),
    CONSTRAINT FK_Prereq_Course FOREIGN KEY (course_id) REFERENCES COURSES(course_id),
    CONSTRAINT FK_Prereq_Required FOREIGN KEY (prereq_course_id) REFERENCES COURSES(course_id),
    CONSTRAINT CHK_NotSelfPrereq CHECK (course_id <> prereq_course_id)
);

CREATE TABLE COURSE_OFFERINGS (
    offering_id INT IDENTITY(1,1) PRIMARY KEY,
    course_id INT NOT NULL,
    instructor_id INT NOT NULL,
    semester VARCHAR(15) NOT NULL CHECK (semester IN ('Fall', 'Spring', 'Summer')),
    academic_year INT NOT NULL,
    max_capacity INT NOT NULL CHECK (max_capacity > 0),
    enrolled_count INT DEFAULT 0 CHECK (enrolled_count >= 0),
    room_number VARCHAR(20),
    CONSTRAINT FK_Offerings_Courses FOREIGN KEY (course_id) REFERENCES COURSES(course_id),
    CONSTRAINT FK_Offerings_Instructors FOREIGN KEY (instructor_id) REFERENCES INSTRUCTORS(instructor_id),
    CONSTRAINT CHK_Capacity CHECK (enrolled_count <= max_capacity)
);

CREATE TABLE ENROLLMENTS (
    enrollment_id INT IDENTITY(1,1) PRIMARY KEY,
    student_id INT NOT NULL,
    offering_id INT NOT NULL,
    enrollment_date DATETIME DEFAULT GETDATE(),
    status VARCHAR(20) DEFAULT 'Registered' CHECK (status IN ('Registered', 'Dropped', 'Completed')),
    attendance_rate DECIMAL(5, 2) DEFAULT 100.00 CHECK (attendance_rate BETWEEN 0 AND 100),
    CONSTRAINT FK_Enrollments_Students FOREIGN KEY (student_id) REFERENCES STUDENTS(student_id),
    CONSTRAINT FK_Enrollments_Offerings FOREIGN KEY (offering_id) REFERENCES COURSE_OFFERINGS(offering_id),
    CONSTRAINT UQ_Student_Offering UNIQUE (student_id, offering_id)
);

CREATE TABLE GRADES (
    grade_id INT IDENTITY(1,1) PRIMARY KEY,
    enrollment_id INT NOT NULL UNIQUE,
    midterm_score DECIMAL(5, 2) CHECK (midterm_score BETWEEN 0 AND 100),
    final_score DECIMAL(5, 2) CHECK (final_score BETWEEN 0 AND 100),
    total_score DECIMAL(5, 2) CHECK (total_score BETWEEN 0 AND 100),
    letter_grade VARCHAR(5),
    academic_year INT NOT NULL,
    CONSTRAINT FK_Grades_Enrollments FOREIGN KEY (enrollment_id) REFERENCES ENROLLMENTS(enrollment_id)
);

CREATE TABLE ACADEMIC_TRANSACTIONS (
    transaction_id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    student_id INT NULL,
    enrollment_id INT NULL,
    timestamp DATETIME DEFAULT GETDATE(),
    transaction_type VARCHAR(50) NOT NULL,
    operation_details VARCHAR(MAX),
    node_id VARCHAR(20) DEFAULT 'Node_1',
    CONSTRAINT FK_Transactions_Users FOREIGN KEY (user_id) REFERENCES USERS(user_id),
    CONSTRAINT FK_Transactions_Students FOREIGN KEY (student_id) REFERENCES STUDENTS(student_id),
    CONSTRAINT FK_Transactions_Enrollments FOREIGN KEY (enrollment_id) REFERENCES ENROLLMENTS(enrollment_id)
);
