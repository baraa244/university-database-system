# University Management System (SQL Server)

A relational database for a university — students, departments, courses, course offerings, enrollments and grades — implemented in SQL Server and used to work through the core topics of a database course: schema design, views and aggregates, window functions, ACID transactions under concurrent access, replication between two databases, partitioning, and Python analysis on top of the data.

The repository holds the T-SQL scripts, two Python analytics scripts, a Tkinter desktop front end for the database, and the outputs those scripts produced.

## Contents

```
sql/     T-SQL scripts, numbered in the order they are run
python/  Tkinter desktop app + pandas/matplotlib analytics
output/  CSV summaries and dashboard charts generated from the database
docs/    Relational schema and ER diagram
```

## Schema

Ten tables, normalized to 3NF, with one deliberate exception: `COURSE_OFFERINGS.enrolled_count` keeps a running seat count so registration does not count rows on every call, guarded by a `CHECK (enrolled_count <= max_capacity)` constraint.

| Table | Purpose |
| --- | --- |
| `USERS` | Login accounts (username, password hash, role: Student / Instructor / Admin) |
| `DEPARTMENTS` | Departments with building, budget and established date |
| `STUDENTS` | Student records linked to a user account and a department |
| `INSTRUCTORS` | Instructor records linked to a user account and a department |
| `COURSES` | Course catalogue (code, name, credit hours, owning department) |
| `COURSE_PREREQUISITES` | Self-referencing many-to-many between courses |
| `COURSE_OFFERINGS` | A course taught by an instructor in a semester/year, with capacity and enrolled count |
| `ENROLLMENTS` | Student ↔ offering, with status and attendance rate |
| `GRADES` | Midterm, final and total score, letter grade (one per enrollment) |
| `ACADEMIC_TRANSACTIONS` | Audit trail of registration operations, tagged with the node that wrote them |

Constraints do real work here: `CHECK` constraints on GPA, scores, capacity and role values, a `UNIQUE (student_id, offering_id)` pair on enrollments so a student cannot register twice, `CHECK (course_id <> prereq_course_id)` so a course cannot be its own prerequisite, and `CHECK (enrolled_count <= max_capacity)`.

![Relational schema](docs/relational-schema.jpg)

The same model as a Chen-style ER diagram (entities, attributes, relationship diamonds and cardinalities):

![ER diagram](docs/er-diagram.jpg)

## What each script demonstrates

| File | Topic | What it does |
| --- | --- | --- |
| `sql/01_schema.sql` | DDL | Creates `UniversityDB` and the ten tables with primary keys, foreign keys and check constraints |
| `sql/02_seed_data.sql` | DML | Seeds departments, users, instructors, students, courses and a first offering |
| `sql/03_sample_data.sql` | DML | Adds the rest of the dataset and generates enrollments and grades across offerings with `CROSS APPLY` and `CHECKSUM(NEWID())` |
| `sql/04_views.sql` | Views | `vw_StudentPerformance` joins five tables into one row per enrollment; `vw_DepartmentSummary` rolls up students, GPA and course counts per department |
| `sql/05_aggregates.sql` | Aggregation | Per-department pass rates with `CASE` inside `SUM`, grade distribution, and a `GROUP BY ROLLUP` over course and academic year |
| `sql/06_window_functions.sql` | Window functions | `ROW_NUMBER`, `RANK` and `DENSE_RANK` over GPA partitioned by department, plus each score's distance from the course average using `AVG() OVER (PARTITION BY ...)` |
| `sql/07_sp_register_course_acid.sql` | Transactions | `sp_RegisterCourse`: `SERIALIZABLE` isolation, `UPDLOCK, ROWLOCK` on the offering row, capacity check, insert enrollment, bump `enrolled_count`, write the audit row, `COMMIT`; any failure hits `CATCH` and `ROLLBACK`s |
| `sql/08_replication_trigger.sql` | Replication | Creates `UniversityDB_Replica` with `STUDENTS_REPLICA`, seeds it, then an `AFTER INSERT, UPDATE, DELETE` trigger on `UniversityDB.dbo.STUDENTS` keeps the replica in sync (upsert on insert/update, delete on delete) |

The registration procedure is the concurrency case: two sessions that call it at the same time for the last seat of an offering serialize on the locked offering row, so one commits and the other is rejected with `Registration Failed: Course is already full!` instead of both seats being sold. Run the `EXEC` at the bottom of the script from two SSMS windows at the same time to reproduce it.

## Python

`python/analytics_pandas.py` pulls `vw_StudentPerformance` into a DataFrame and produces the per-department and per-course summaries in `output/`, with pass rate, standard deviation and attendance rolled in, then renders a two-panel dashboard.

`python/analytics_matplotlib.py` runs a join across grades, enrollments, students, departments, offerings and courses and charts average score by department against the grade distribution.

![Pandas dashboard](output/pandas_analytics_dashboard.png)

`python/app.py` is a Tkinter desktop front end over the same database, with a dashboard of row counts, a searchable student list, an add-student form, a courses view showing seats taken versus capacity, a registration screen that calls `sp_RegisterCourse` and reports `COMMIT` or `ROLLBACK` to the user, a partitioning view, a replication view that compares the primary and replica tables side by side, and an audit log of `ACADEMIC_TRANSACTIONS`.

## Sample output

Averages per department, from `output/pandas_dept_summary.csv`:

| Department | Students | Exams taken | Avg score | Median | Pass rate |
| --- | --- | --- | --- | --- | --- |
| Mechanical Engineering | 2 | 10 | 71.40 | 67.0 | 100.00% |
| Civil Engineering | 2 | 10 | 69.00 | 70.5 | 90.00% |
| Communications and Electronics | 4 | 23 | 67.57 | 69.0 | 86.96% |
| Computer Engineering | 4 | 21 | 66.48 | 65.0 | 80.95% |

## Running it

**Database.** In SQL Server Management Studio, run the scripts in `sql/` in numerical order against a local instance. `01_schema.sql` creates the database itself, so start there on a clean instance. `08_replication_trigger.sql` creates a second database, `UniversityDB_Replica`, on the same instance.

**Python.** Python 3.9+ with the packages in `python/requirements.txt`:

```
pip install -r python/requirements.txt
```

Both analytics scripts write their CSV and PNG output into the working directory; run them from `output/` to overwrite the files in place.

The connection strings use Windows authentication against a local `SQLEXPRESS` instance:

```python
"SERVER=DESKTOP-5EH2KT7\SQLEXPRESS; DATABASE=UniversityDB; Trusted_Connection=yes;"
```

Change `SERVER_NAME` in `python/app.py`, and the connection string in the analytics scripts, to your own instance name.

## Notes

- The seed users carry placeholder password hashes (`hash_admin`, `hash_st1`, …). No real credentials are stored anywhere in this repository.
- Scores and attendance in `03_sample_data.sql` are randomly generated so the analytics have something to chew on; they are not real student records.
- The Tkinter app's Partitioning tab reads the partitioned `GRADES_PARTITIONED` table through `$PARTITION.pf_AcademicYear`; that table is created by a separate setup script that is not part of this repository yet.
