-- 1. إنشاء قاعدة البيانات الثانية (Replica / Node 2)
CREATE DATABASE UniversityDB_Replica;
GO

USE UniversityDB_Replica;
GO

-- إنشاء نسخة من جدول الطلاب (أو أي جدول تريد إثبات المزامنة عليه)
CREATE TABLE STUDENTS_REPLICA (
    student_id INT PRIMARY KEY,
    user_id INT,
    dept_id INT,
    full_name VARCHAR(100),
    academic_level INT,
    gpa DECIMAL(3, 2),
    enrollment_date DATE,
    status VARCHAR(20),
    replicated_at DATETIME DEFAULT GETDATE()
);
GO

-- نسخ البيانات الحالية لأول مرة (Initial Snapshot)
INSERT INTO UniversityDB_Replica.dbo.STUDENTS_REPLICA (student_id, user_id, dept_id, full_name, academic_level, gpa, enrollment_date, status)
SELECT student_id, user_id, dept_id, full_name, academic_level, gpa, enrollment_date, status
FROM UniversityDB.dbo.STUDENTS;
GO

-- 2. تفعيل المزامنة التلقائية (Real-time Replication Trigger) في القاعدة الأساسية
USE UniversityDB;
GO

CREATE OR ALTER TRIGGER trg_Replicate_Students
ON UniversityDB.dbo.STUDENTS
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    -- حالة الإضافة أو التعديل
    IF EXISTS (SELECT * FROM inserted)
    BEGIN
        -- حذف الصف القديم إن وجد ثم إدخال الجديد (Upsert)
        DELETE R
        FROM UniversityDB_Replica.dbo.STUDENTS_REPLICA R
        INNER JOIN inserted I ON R.student_id = I.student_id;

        INSERT INTO UniversityDB_Replica.dbo.STUDENTS_REPLICA (student_id, user_id, dept_id, full_name, academic_level, gpa, enrollment_date, status, replicated_at)
        SELECT student_id, user_id, dept_id, full_name, academic_level, gpa, enrollment_date, status, GETDATE()
        FROM inserted;
    END

    -- حالة الحذف فقط
    IF EXISTS (SELECT * FROM deleted) AND NOT EXISTS (SELECT * FROM inserted)
    BEGIN
        DELETE R
        FROM UniversityDB_Replica.dbo.STUDENTS_REPLICA R
        INNER JOIN deleted D ON R.student_id = D.student_id;
    END
END;
GO

USE UniversityDB;
UPDATE STUDENTS SET gpa = 3.95 WHERE student_id = 1;


SELECT * FROM UniversityDB.dbo.STUDENTS WHERE student_id = 1;
SELECT * FROM UniversityDB_Replica.dbo.STUDENTS_REPLICA WHERE student_id = 1;