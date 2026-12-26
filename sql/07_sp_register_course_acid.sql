USE UniversityDB;
GO

CREATE OR ALTER PROCEDURE sp_RegisterCourse
    @StudentID INT,
    @OfferingID INT,
    @UserID INT
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRY
        SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
        BEGIN TRANSACTION;

        DECLARE @MaxCap INT, @Enrolled INT;

    
        SELECT @MaxCap = max_capacity, @Enrolled = enrolled_count
        FROM COURSE_OFFERINGS WITH (UPDLOCK, ROWLOCK)
        WHERE offering_id = @OfferingID;

        IF @Enrolled >= @MaxCap
        BEGIN
            THROW 50001, 'Registration Failed: Course is already full!', 1;
        END

        INSERT INTO ENROLLMENTS (student_id, offering_id, status)
        VALUES (@StudentID, @OfferingID, 'Registered');

        DECLARE @NewEnrollmentID INT = SCOPE_IDENTITY();

    
        UPDATE COURSE_OFFERINGS
        SET enrolled_count = enrolled_count + 1
        WHERE offering_id = @OfferingID;

      
        INSERT INTO ACADEMIC_TRANSACTIONS (user_id, student_id, enrollment_id, transaction_type, operation_details)
        VALUES (@UserID, @StudentID, @NewEnrollmentID, 'COURSE_REGISTER', CONCAT('Registered in offering ', @OfferingID));

        COMMIT TRANSACTION;
        PRINT 'Registration Successful!';
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        PRINT ERROR_MESSAGE();
    END CATCH
END;
GO

EXEC sp_RegisterCourse @StudentID = 1, @OfferingID = 2, @UserID = 3;
EXEC sp_RegisterCourse @StudentID = 2, @OfferingID = 2, @UserID = 4;