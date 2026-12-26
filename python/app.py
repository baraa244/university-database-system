import tkinter as tk
from tkinter import ttk, messagebox
import pyodbc

SERVER_NAME = "DESKTOP-5EH2KT7\SQLEXPRESS"
DB_NAME = "UniversityDB"

def get_connection(db=DB_NAME):
    return pyodbc.connect(
        f"DRIVER={{SQL Server}};"
        f"SERVER={SERVER_NAME};"
        f"DATABASE={db};"
        f"Trusted_Connection=yes;"
    )


class UniversityTkinterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Distributed University Management System — DB 2 Project")
        self.geometry("1180x700")
        self.minsize(1000, 620)
        self.configure(bg="#f1f5f9")


        self.sidebar_bg = "#0f172a"
        self.sidebar_hover = "#1e3a8a"
        self.accent = "#2563eb"
        self.card_bg = "#ffffff"
        self.text_dark = "#0f172a"

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background="white",
            foreground="#0f172a",
            rowheight=30,
            fieldbackground="white",
            font=("Segoe UI", 10)
        )
        style.configure(
            "Treeview.Heading",
            background="#1e3a8a",
            foreground="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat"
        )
        style.map("Treeview", background=[("selected", "#2563eb")], foreground=[("selected", "white")])

        # --- الشريط الجانبي (Sidebar) ---
        self.sidebar = tk.Frame(self, bg=self.sidebar_bg, width=235)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="🎓 University\nDBMS Portal",
            bg=self.sidebar_bg,
            fg="white",
            font=("Segoe UI", 16, "bold"),
            pady=20
        ).pack(fill="x")

        tk.Frame(self.sidebar, bg="#334155", height=1).pack(fill="x", padx=15, pady=(0, 12))

        nav_items = [
            ("📊  Dashboard", self.show_dashboard),
            ("👨‍🎓  Students", self.show_students),
            ("➕  Add Student", self.show_add_student),
            ("📚  Courses & Capacity", self.show_courses),
            ("⚡  Register (ACID)", self.show_register),
            ("🧩  Partitioning", self.show_partitioning),
            ("🔁  Replication", self.show_replication),
            ("📝  Audit Log", self.show_logs),
        ]

        for text, cmd in nav_items:
            btn = tk.Button(
                self.sidebar,
                text=text,
                command=cmd,
                bg=self.sidebar_bg,
                fg="#e2e8f0",
                activebackground=self.sidebar_hover,
                activeforeground="white",
                bd=0,
                anchor="w",
                padx=20,
                pady=11,
                font=("Segoe UI", 11, "bold"),
                cursor="hand2"
            )
            btn.pack(fill="x", padx=8, pady=2)

        tk.Label(
            self.sidebar,
            text=f"SQL Server: {SERVER_NAME}\nDB: {DB_NAME}",
            bg=self.sidebar_bg,
            fg="#94a3b8",
            font=("Segoe UI", 9),
            justify="left",
            pady=15
        ).pack(side="bottom", fill="x", padx=15)

        # --- مساحة العمل الرئيسية ---
        self.main_area = tk.Frame(self, bg="#f1f5f9")
        self.main_area.pack(side="right", fill="both", expand=True, padx=22, pady=20)

        self.show_dashboard()

    def clear_main(self):
        for w in self.main_area.winfo_children():
            w.destroy()

    def make_header(self, title, subtitle=""):
        hdr = tk.Frame(self.main_area, bg="#f1f5f9")
        hdr.pack(fill="x", pady=(0, 15))
        tk.Label(hdr, text=title, bg="#f1f5f9", fg=self.text_dark, font=("Segoe UI", 20, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(hdr, text=subtitle, bg="#f1f5f9", fg="#475569", font=("Segoe UI", 10)).pack(anchor="w")

    def make_table(self, parent, columns, rows, col_widths=None):
        frame = tk.Frame(parent, bg="white", bd=1, relief="solid")
        frame.pack(fill="both", expand=True)

        tree = ttk.Treeview(frame, columns=columns, show="headings")
        vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        for idx, col in enumerate(columns):
            tree.heading(col, text=col)
            w = col_widths[idx] if col_widths else 130
            tree.column(col, anchor="center", width=w)

        for r in rows:
            tree.insert("", "end", values=[str(x) if x is not None else "-" for x in r])

        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        return tree

    # -------------------------------------------------
    # 1. Dashboard Overview
    # -------------------------------------------------
    def show_dashboard(self):
        self.clear_main()
        self.make_header(
            "Dashboard Overview",
            "Live statistics from SQL Server (UniversityDB) covering all DB 2 project modules."
        )

        try:
            conn = get_connection()
            cur = conn.cursor()
            n_students = cur.execute("SELECT COUNT(*) FROM STUDENTS").fetchone()[0]
            n_courses = cur.execute("SELECT COUNT(*) FROM COURSES").fetchone()[0]
            n_enroll = cur.execute("SELECT COUNT(*) FROM ENROLLMENTS").fetchone()[0]
            n_tx = cur.execute("SELECT COUNT(*) FROM ACADEMIC_TRANSACTIONS").fetchone()[0]
            try:
                n_part = cur.execute("SELECT COUNT(*) FROM GRADES_PARTITIONED").fetchone()[0]
            except Exception:
                n_part = 0
            conn.close()
        except Exception as e:
            messagebox.showerror("Connection Error", f"فشل الاتصال بـ SQL Server:\n{e}")
            return

        cards_row = tk.Frame(self.main_area, bg="#f1f5f9")
        cards_row.pack(fill="x", pady=(5, 20))

        kpis = [
            ("Total Students", n_students, "#1e40af"),
            ("Total Courses", n_courses, "#0f766e"),
            ("Enrollments", n_enroll, "#6d28d9"),
            ("Audit Logs", n_tx, "#334155"),
            ("Partitioned Rows", f"{n_part:,}", "#b45309"),
        ]
        for title, val, color in kpis:
            card = tk.Frame(cards_row, bg=color, width=180, height=110)
            card.pack(side="left", fill="both", expand=True, padx=6)
            card.pack_propagate(False)
            tk.Label(card, text=title, bg=color, fg="#e2e8f0", font=("Segoe UI", 10, "bold")).pack(pady=(22, 4))
            tk.Label(card, text=str(val), bg=color, fg="white", font=("Segoe UI", 24, "bold")).pack()

        summary = tk.Frame(self.main_area, bg="white", bd=1, relief="solid", padx=20, pady=18)
        summary.pack(fill="x", pady=5)
 
    def show_students(self):
        self.clear_main()
        self.make_header("Students Directory", "View and search registered students.")

        bar = tk.Frame(self.main_area, bg="#f1f5f9")
        bar.pack(fill="x", pady=(0, 10))
        tk.Label(bar, text="Search by name:", bg="#f1f5f9", font=("Segoe UI", 10, "bold")).pack(side="left")
        search_var = tk.StringVar()
        ent = tk.Entry(bar, textvariable=search_var, font=("Segoe UI", 10), width=30)
        ent.pack(side="left", padx=8)

        table_container = tk.Frame(self.main_area, bg="#f1f5f9")
        table_container.pack(fill="both", expand=True)

        def load_students():
            for w in table_container.winfo_children():
                w.destroy()
            q = search_var.get().strip()
            conn = get_connection()
            cur = conn.cursor()
            if q:
                rows = cur.execute("""
                    SELECT s.student_id, s.full_name, d.dept_name, s.academic_level, s.gpa, s.status
                    FROM STUDENTS s JOIN DEPARTMENTS d ON s.dept_id = d.dept_id
                    WHERE s.full_name LIKE ?
                """, (f"%{q}%",)).fetchall()
            else:
                rows = cur.execute("""
                    SELECT s.student_id, s.full_name, d.dept_name, s.academic_level, s.gpa, s.status
                    FROM STUDENTS s JOIN DEPARTMENTS d ON s.dept_id = d.dept_id
                """).fetchall()
            conn.close()
            self.make_table(
                table_container,
                ["ID", "Full Name", "Department", "Level", "GPA", "Status"],
                rows,
                [60, 200, 240, 80, 80, 100]
            )

        tk.Button(bar, text="Search", command=load_students, bg=self.accent, fg="white", bd=0, padx=14, pady=4, font=("Segoe UI", 9, "bold")).pack(side="left")
        load_students()

    # -------------------------------------------------
    # 3. Add Student (Transaction: USERS + STUDENTS)
    # -------------------------------------------------
    def show_add_student(self):
        self.clear_main()
        self.make_header("Add New Student", "Creates user account in USERS and student profile in STUDENTS inside a single transaction.")

        conn = get_connection()
        depts = conn.execute("SELECT dept_id, dept_name FROM DEPARTMENTS").fetchall()
        conn.close()
        dept_map = {f"{d[0]} - {d[1]}": d[0] for d in depts}

        card = tk.Frame(self.main_area, bg="white", bd=1, relief="solid", padx=30, pady=25)
        card.pack(anchor="w", fill="x")

        labels = ["Full Name", "Username", "Email", "Academic Level (1-5)", "Initial GPA (0.00-4.00)"]
        entries = {}
        for i, lbl in enumerate(labels):
            tk.Label(card, text=lbl, bg="white", font=("Segoe UI", 10, "bold")).grid(row=i, column=0, sticky="w", pady=8, padx=(0, 20))
            e = tk.Entry(card, font=("Segoe UI", 11), width=38)
            e.grid(row=i, column=1, pady=8, sticky="w")
            entries[lbl] = e

        entries["Academic Level (1-5)"].insert(0, "1")
        entries["Initial GPA (0.00-4.00)"].insert(0, "0.00")

        tk.Label(card, text="Department", bg="white", font=("Segoe UI", 10, "bold")).grid(row=5, column=0, sticky="w", pady=8, padx=(0, 20))
        dept_cb = ttk.Combobox(card, values=list(dept_map.keys()), state="readonly", width=36, font=("Segoe UI", 10))
        if dept_map:
            dept_cb.current(0)
        dept_cb.grid(row=5, column=1, pady=8, sticky="w")

        def save():
            name = entries["Full Name"].get().strip()
            user = entries["Username"].get().strip()
            mail = entries["Email"].get().strip()
            if not name or not user or not mail:
                messagebox.showwarning("Validation", "من فضلك املا الاسم و Username و Email.")
                return
            try:
                lvl = int(entries["Academic Level (1-5)"].get().strip())
                gpa = float(entries["Initial GPA (0.00-4.00)"].get().strip())
                dept_id = dept_map[dept_cb.get()]

                conn = get_connection()
                cur = conn.cursor()
                cur.execute(
                    "INSERT INTO USERS (username, password_hash, email, role) OUTPUT INSERTED.user_id VALUES (?, 'hash_default', ?, 'Student')",
                    (user, mail)
                )
                uid = cur.fetchone()[0]
                cur.execute(
                    "INSERT INTO STUDENTS (user_id, dept_id, full_name, academic_level, gpa, enrollment_date) VALUES (?, ?, ?, ?, ?, CAST(GETDATE() AS DATE))",
                    (uid, dept_id, name, lvl, gpa)
                )
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", f"تم إضافة الطالب '{name}' بنجاح!")
                self.show_students()
            except Exception as e:
                messagebox.showerror("Error / Rollback", f"فشل الإضافة وتم التراجع:\n{e}")

        tk.Button(
            card, text="Save Student (Commit Transaction)", command=save,
            bg="#0f766e", fg="white", bd=0, padx=20, pady=10,
            font=("Segoe UI", 11, "bold"), cursor="hand2"
        ).grid(row=6, column=1, sticky="w", pady=(18, 5))

    # -------------------------------------------------
    # 4. Courses & Capacity
    # -------------------------------------------------
    def show_courses(self):
        self.clear_main()
        self.make_header("Course Offerings & Capacity", "Inspect available seats before and after registration transactions.")
        conn = get_connection()
        rows = conn.execute("""
            SELECT co.offering_id, c.course_code, c.course_name, co.semester,
                   co.academic_year, CONCAT(co.enrolled_count, ' / ', co.max_capacity), co.room_number
            FROM COURSE_OFFERINGS co JOIN COURSES c ON co.course_id = c.course_id
        """).fetchall()
        conn.close()
        self.make_table(
            self.main_area,
            ["Offering ID", "Code", "Course Name", "Semester", "Year", "Enrolled / Max", "Room"],
            rows,
            [90, 90, 260, 90, 80, 120, 100]
        )

    # -------------------------------------------------
    # 5. Course Registration (ACID & Concurrency)
    # -------------------------------------------------
    def show_register(self):
        self.clear_main()
        self.make_header(
            "Course Registration (ACID Transaction)",
            "Executes sp_RegisterCourse using SERIALIZABLE isolation & UPDLOCK to prevent race conditions."
        )

        conn = get_connection()
        students = conn.execute("SELECT student_id, full_name, user_id FROM STUDENTS").fetchall()
        offerings = conn.execute("""
            SELECT co.offering_id, c.course_code, c.course_name, co.enrolled_count, co.max_capacity
            FROM COURSE_OFFERINGS co JOIN COURSES c ON co.course_id = c.course_id
        """).fetchall()
        conn.close()

        student_map = {f"{s[0]} - {s[1]}": (s[0], s[2]) for s in students}
        offering_map = {f"{o[0]} - {o[1]} ({o[3]}/{o[4]} seats)": o[0] for o in offerings}

        card = tk.Frame(self.main_area, bg="white", bd=1, relief="solid", padx=30, pady=25)
        card.pack(anchor="w", fill="x")

        tk.Label(card, text="Select Student:", bg="white", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 5))
        st_cb = ttk.Combobox(card, values=list(student_map.keys()), state="readonly", width=48, font=("Segoe UI", 10))
        if student_map:
            st_cb.current(0)
        st_cb.pack(anchor="w", pady=(0, 15))

        tk.Label(card, text="Select Course Offering:", bg="white", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 5))
        co_cb = ttk.Combobox(card, values=list(offering_map.keys()), state="readonly", width=48, font=("Segoe UI", 10))
        if offering_map:
            co_cb.current(0)
        co_cb.pack(anchor="w", pady=(0, 20))

        def run_tx():
            st_id, u_id = student_map[st_cb.get()]
            off_id = offering_map[co_cb.get()]
            try:
                conn = get_connection()
                cur = conn.cursor()

                # فحص سريع للسعة قبل تنفيذ الـ Transaction
                cap_row = cur.execute(
                    "SELECT enrolled_count, max_capacity FROM COURSE_OFFERINGS WHERE offering_id = ?",
                    (off_id,)
                ).fetchone()

                if cap_row and cap_row[0] >= cap_row[1]:
                    conn.close()
                    messagebox.showerror(
                        "Course Full",
                        f"لا يمكن التسجيل: الكورس ممتلئ ({cap_row[0]}/{cap_row[1]} مقعد)!"
                    )
                    return

                # تنفيذ الـ ACID Transaction داخل SQL Server
                cur.execute(
                    "EXEC sp_RegisterCourse @StudentID=?, @OfferingID=?, @UserID=?",
                    (st_id, off_id, u_id)
                )
                conn.commit()
                conn.close()
                messagebox.showinfo("COMMIT", "تم تسجيل الطالب في الكورس بنجاح!")
                self.show_register()
            except Exception as e:
                messagebox.showerror(
                    "ROLLBACK",
                    f"فشل التسجيل وتم التراجع للحفاظ على سلامة البيانات:\n{e}"
                )

        tk.Button(
            card, text="⚡ Execute ACID Registration Transaction", command=run_tx,
            bg=self.accent, fg="white", bd=0, padx=20, pady=10,
            font=("Segoe UI", 11, "bold"), cursor="hand2"
        ).pack(anchor="w")

    # -------------------------------------------------
    # 6. Partitioning Monitor
    # -------------------------------------------------
    def show_partitioning(self):
        self.clear_main()
        self.make_header(
            "Horizontal Partitioning (GRADES_PARTITIONED)",
            "Distribution of records across SQL Server partitions by academic_year."
        )
        try:
            conn = get_connection()
            rows = conn.execute("""
                SELECT
                    $PARTITION.pf_AcademicYear(academic_year) AS PartitionNumber,
                    MIN(academic_year) AS MinYear,
                    MAX(academic_year) AS MaxYear,
                    COUNT(*) AS RowCountInPartition,
                    CAST(AVG(total_score) AS DECIMAL(5,2)) AS AvgScore
                FROM GRADES_PARTITIONED
                GROUP BY $PARTITION.pf_AcademicYear(academic_year)
                ORDER BY PartitionNumber
            """).fetchall()
            conn.close()
            self.make_table(
                self.main_area,
                ["Partition #", "Min Year", "Max Year", "Rows Count", "Avg Total Score"],
                rows,
                [120, 120, 120, 150, 150]
            )
        except Exception as e:
            tk.Label(
                self.main_area,
                text=f"جدول GRADES_PARTITIONED غير موجود أو لم يتم إنشاء pf_AcademicYear بعد.\nالتفاصيل: {e}",
                bg="white", fg="#b91c1c", font=("Segoe UI", 11), padx=20, pady=20
            ).pack(fill="x")

    # -------------------------------------------------
    # 7. Replication Comparison (Primary vs Replica)
    # -------------------------------------------------
    def show_replication(self):
        self.clear_main()
        self.make_header(
            "Database Replication (Primary vs Replica)",
            "Live comparison between UniversityDB.dbo.STUDENTS and UniversityDB_Replica.dbo.STUDENTS_REPLICA."
        )
        try:
            conn = get_connection()
            cur = conn.cursor()
            primary_rows = cur.execute("SELECT student_id, full_name, gpa, status FROM UniversityDB.dbo.STUDENTS").fetchall()
            replica_rows = cur.execute("SELECT student_id, full_name, gpa, status, replicated_at FROM UniversityDB_Replica.dbo.STUDENTS_REPLICA").fetchall()
            conn.close()

            tk.Label(self.main_area, text="Primary: UniversityDB.dbo.STUDENTS", bg="#f1f5f9", fg="#1e40af", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(5, 4))
            f1 = tk.Frame(self.main_area, bg="#f1f5f9", height=200)
            f1.pack(fill="both", expand=True, pady=(0, 12))
            self.make_table(f1, ["ID", "Full Name", "GPA", "Status"], primary_rows, [70, 220, 100, 120])

            tk.Label(self.main_area, text="Replica: UniversityDB_Replica.dbo.STUDENTS_REPLICA", bg="#f1f5f9", fg="#0f766e", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(5, 4))
            f2 = tk.Frame(self.main_area, bg="#f1f5f9", height=200)
            f2.pack(fill="both", expand=True)
            self.make_table(f2, ["ID", "Full Name", "GPA", "Status", "Replicated At"], replica_rows, [70, 220, 100, 120, 180])
        except Exception as e:
            tk.Label(
                self.main_area,
                text=f"قاعدة بيانات UniversityDB_Replica غير موجودة بعد.\nالتفاصيل: {e}",
                bg="white", fg="#b91c1c", font=("Segoe UI", 11), padx=20, pady=20
            ).pack(fill="x")

    # -------------------------------------------------
    # 8. Audit Transactions Log
    # -------------------------------------------------
    def show_logs(self):
        self.clear_main()
        self.make_header("Academic Transactions Audit Log", "Latest 40 transactions logged automatically in ACADEMIC_TRANSACTIONS.")
        conn = get_connection()
        rows = conn.execute("""
            SELECT TOP 40 transaction_id, transaction_type, student_id, enrollment_id, operation_details, timestamp
            FROM ACADEMIC_TRANSACTIONS ORDER BY transaction_id DESC
        """).fetchall()
        conn.close()
        self.make_table(
            self.main_area,
            ["Tx ID", "Type", "Student ID", "Enrollment ID", "Details", "Timestamp"],
            rows,
            [70, 150, 90, 100, 260, 170]
        )

if __name__ == "__main__":
    app = UniversityTkinterApp()
    app.mainloop()