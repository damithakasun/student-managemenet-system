import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import re
from datetime import datetime

class StudentManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Management System")
        self.root.geometry("1200x800")
        self.root.configure(bg="#f0f2f5")
        
        # Database setup
        self.conn = sqlite3.connect('student_management.db')
        self.create_tables()
        
        # Style configuration
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure colors
        self.primary_color = "#4e73df"
        self.secondary_color = "#858796"
        self.success_color = "#1cc88a"
        self.danger_color = "#e74a3b"
        self.warning_color = "#f6c23e"
        self.light_bg = "#f8f9fc"
        self.dark_bg = "#2e59d9"
        
        # Configure styles
        self.style.configure('Title.TLabel', 
                            font=('Helvetica', 18, 'bold'),
                            foreground='white',
                            background=self.primary_color)
        
        self.style.configure('Header.TFrame', 
                            background=self.primary_color)
        
        self.style.configure('Card.TFrame',
                            background='white',
                            relief='raised',
                            borderwidth=1)
        
        self.style.configure('Primary.TButton',
                            font=('Helvetica', 10, 'bold'),
                            background=self.primary_color,
                            foreground='white')
        
        self.style.configure('Success.TButton',
                            font=('Helvetica', 10, 'bold'),
                            background=self.success_color,
                            foreground='white')
        
        self.style.configure('Danger.TButton',
                            font=('Helvetica', 10, 'bold'),
                            background=self.danger_color,
                            foreground='white')
        
        self.style.configure('Warning.TButton',
                            font=('Helvetica', 10, 'bold'),
                            background=self.warning_color,
                            foreground='white')
        
        self.style.map('Primary.TButton',
                      background=[('active', '#3a56c4')])
        self.style.map('Success.TButton',
                      background=[('active', '#17a673')])
        self.style.map('Danger.TButton',
                      background=[('active', '#be2619')])
        self.style.map('Warning.TButton',
                      background=[('active', '#e0a800')])
        
        # Create UI
        self.create_header()
        self.create_main_content()
        
        # Load initial data
        self.load_students()
        self.load_courses()
        self.load_enrollments()
        
    def create_tables(self):
        cursor = self.conn.cursor()
        
        # Students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT UNIQUE NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                enrollment_date TEXT
            )
        ''')
        
        # Courses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code TEXT UNIQUE NOT NULL,
                course_name TEXT NOT NULL,
                credits INTEGER
            )
        ''')
        
        # Enrollment table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS enrollments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                course_id INTEGER,
                enrollment_date TEXT,
                grade TEXT,
                FOREIGN KEY (student_id) REFERENCES students (id),
                FOREIGN KEY (course_id) REFERENCES courses (id)
            )
        ''')
        
        # Insert sample courses if table is empty
        cursor.execute("SELECT COUNT(*) FROM courses")
        if cursor.fetchone()[0] == 0:
            sample_courses = [
                ('ICT2308', 'Database Systems', 4),
                ('ICT2301', 'Programming', 4),
                ('ICT2305', 'Web Development', 3),
                ('MGT1101', 'Business Management', 3)
            ]
            cursor.executemany("INSERT INTO courses (course_code, course_name, credits) VALUES (?, ?, ?)", sample_courses)
        
        self.conn.commit()
        
    def create_header(self):
        header_frame = ttk.Frame(self.root, style='Header.TFrame', height=80)
        header_frame.pack(fill='x', pady=(0, 10))
        header_frame.pack_propagate(False)
        
        title_label = ttk.Label(header_frame, 
                               text="🎓 Student Management System", 
                               style='Title.TLabel',
                               background=self.primary_color)
        title_label.pack(side='left', padx=20)
        
        # Add database viewer button
        view_db_btn = ttk.Button(header_frame, text="View Database", 
                                command=self.view_database,
                                style='Primary.TButton')
        view_db_btn.pack(side='right', padx=10)
        
        # Add stats button
        stats_btn = ttk.Button(header_frame, text="View Stats", 
                              command=self.show_stats,
                              style='Warning.TButton')
        stats_btn.pack(side='right', padx=10)
        
    def create_main_content(self):
        main_frame = ttk.Frame(self.root, style='Card.TFrame')
        main_frame.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Create tabs for different sections
        tab_control = ttk.Notebook(main_frame)
        
        # Students tab
        students_tab = ttk.Frame(tab_control, style='Card.TFrame')
        tab_control.add(students_tab, text='👨‍🎓 Students')
        
        # Courses tab
        courses_tab = ttk.Frame(tab_control, style='Card.TFrame')
        tab_control.add(courses_tab, text='📚 Courses')
        
        # Enrollment tab
        enrollment_tab = ttk.Frame(tab_control, style='Card.TFrame')
        tab_control.add(enrollment_tab, text='📝 Enrollments')
        
        tab_control.pack(expand=1, fill='both', padx=10, pady=10)
        
        # Build students tab content
        self.build_students_tab(students_tab)
        
        # Build courses tab content
        self.build_courses_tab(courses_tab)
        
        # Build enrollment tab content
        self.build_enrollment_tab(enrollment_tab)
        
    def build_students_tab(self, parent):
        # Main frame with two columns
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left side - Form
        form_frame = ttk.LabelFrame(main_frame, text="Student Form", style='Card.TFrame')
        form_frame.pack(side='left', fill='y', padx=(0, 10), pady=10)
        form_frame.pack_propagate(False)
        form_frame.configure(width=400)
        
        # Form fields
        fields = [
            ("Student ID", "student_id"),
            ("First Name", "first_name"),
            ("Last Name", "last_name"),
            ("Email", "email"),
            ("Phone", "phone")
        ]
        
        self.student_entries = {}
        for label, field in fields:
            frame = ttk.Frame(form_frame)
            frame.pack(fill='x', padx=20, pady=10)
            
            lbl = ttk.Label(frame, text=label, width=12, anchor='w', font=('Helvetica', 10))
            lbl.pack(side='left')
            
            entry = ttk.Entry(frame, font=('Helvetica', 10))
            entry.pack(side='left', fill='x', expand=True, padx=(10, 0))
            self.student_entries[field] = entry
        
        # Buttons frame
        btn_frame = ttk.Frame(form_frame)
        btn_frame.pack(fill='x', padx=20, pady=20)
        
        add_btn = ttk.Button(btn_frame, text="Add Student", 
                            style='Primary.TButton',
                            command=self.add_student)
        add_btn.pack(side='left', padx=(0, 10))
        
        update_btn = ttk.Button(btn_frame, text="Update", 
                               style='Success.TButton',
                               command=self.update_student)
        update_btn.pack(side='left', padx=(0, 10))
        
        clear_btn = ttk.Button(btn_frame, text="Clear", 
                              command=self.clear_student_form)
        clear_btn.pack(side='left')
        
        # Right side - Student list
        list_frame = ttk.LabelFrame(main_frame, text="Student List", style='Card.TFrame')
        list_frame.pack(side='right', fill='both', expand=True, pady=10)
        
        # Search frame
        search_frame = ttk.Frame(list_frame)
        search_frame.pack(fill='x', padx=10, pady=(10, 5))
        
        search_label = ttk.Label(search_frame, text="Search:", font=('Helvetica', 10))
        search_label.pack(side='left')
        
        self.student_search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.student_search_var, font=('Helvetica', 10))
        search_entry.pack(side='left', fill='x', expand=True, padx=(10, 0))
        search_entry.bind('<KeyRelease>', self.search_students)
        
        # Treeview for student list
        columns = ('id', 'student_id', 'first_name', 'last_name', 'email', 'phone', 'enrollment_date')
        self.student_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        self.student_tree.heading('id', text='ID')
        self.student_tree.heading('student_id', text='Student ID')
        self.student_tree.heading('first_name', text='First Name')
        self.student_tree.heading('last_name', text='Last Name')
        self.student_tree.heading('email', text='Email')
        self.student_tree.heading('phone', text='Phone')
        self.student_tree.heading('enrollment_date', text='Enrollment Date')
        
        # Set column widths
        self.student_tree.column('id', width=40, anchor='center')
        self.student_tree.column('student_id', width=100, anchor='center')
        self.student_tree.column('first_name', width=100)
        self.student_tree.column('last_name', width=100)
        self.student_tree.column('email', width=150)
        self.student_tree.column('phone', width=100)
        self.student_tree.column('enrollment_date', width=120)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.student_tree.yview)
        self.student_tree.configure(yscrollcommand=scrollbar.set)
        
        self.student_tree.pack(side='left', fill='both', expand=True, padx=(10, 0))
        scrollbar.pack(side='right', fill='y', padx=(0, 10))
        
        # Bind selection event
        self.student_tree.bind('<<TreeviewSelect>>', self.on_student_tree_select)
        
        # Action buttons for student list
        action_frame = ttk.Frame(list_frame)
        action_frame.pack(fill='x', padx=10, pady=10)
        
        delete_btn = ttk.Button(action_frame, text="Delete Selected", 
                               style='Danger.TButton',
                               command=self.delete_student)
        delete_btn.pack(side='right')
        
    def build_courses_tab(self, parent):
        # Main frame with two columns
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left side - Form
        form_frame = ttk.LabelFrame(main_frame, text="Course Form", style='Card.TFrame')
        form_frame.pack(side='left', fill='y', padx=(0, 10), pady=10)
        form_frame.pack_propagate(False)
        form_frame.configure(width=400)
        
        # Form fields
        fields = [
            ("Course Code", "course_code"),
            ("Course Name", "course_name"),
            ("Credits", "credits")
        ]
        
        self.course_entries = {}
        for label, field in fields:
            frame = ttk.Frame(form_frame)
            frame.pack(fill='x', padx=20, pady=10)
            
            lbl = ttk.Label(frame, text=label, width=12, anchor='w', font=('Helvetica', 10))
            lbl.pack(side='left')
            
            entry = ttk.Entry(frame, font=('Helvetica', 10))
            entry.pack(side='left', fill='x', expand=True, padx=(10, 0))
            self.course_entries[field] = entry
        
        # Buttons frame
        btn_frame = ttk.Frame(form_frame)
        btn_frame.pack(fill='x', padx=20, pady=20)
        
        add_btn = ttk.Button(btn_frame, text="Add Course", 
                            style='Primary.TButton',
                            command=self.add_course)
        add_btn.pack(side='left', padx=(0, 10))
        
        update_btn = ttk.Button(btn_frame, text="Update", 
                               style='Success.TButton',
                               command=self.update_course)
        update_btn.pack(side='left', padx=(0, 10))
        
        clear_btn = ttk.Button(btn_frame, text="Clear", 
                              command=self.clear_course_form)
        clear_btn.pack(side='left')
        
        # Right side - Course list
        list_frame = ttk.LabelFrame(main_frame, text="Course List", style='Card.TFrame')
        list_frame.pack(side='right', fill='both', expand=True, pady=10)
        
        # Search frame
        search_frame = ttk.Frame(list_frame)
        search_frame.pack(fill='x', padx=10, pady=(10, 5))
        
        search_label = ttk.Label(search_frame, text="Search:", font=('Helvetica', 10))
        search_label.pack(side='left')
        
        self.course_search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.course_search_var, font=('Helvetica', 10))
        search_entry.pack(side='left', fill='x', expand=True, padx=(10, 0))
        search_entry.bind('<KeyRelease>', self.search_courses)
        
        # Treeview for course list
        columns = ('id', 'course_code', 'course_name', 'credits')
        self.course_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        self.course_tree.heading('id', text='ID')
        self.course_tree.heading('course_code', text='Course Code')
        self.course_tree.heading('course_name', text='Course Name')
        self.course_tree.heading('credits', text='Credits')
        
        # Set column widths
        self.course_tree.column('id', width=40, anchor='center')
        self.course_tree.column('course_code', width=100)
        self.course_tree.column('course_name', width=200)
        self.course_tree.column('credits', width=60, anchor='center')
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.course_tree.yview)
        self.course_tree.configure(yscrollcommand=scrollbar.set)
        
        self.course_tree.pack(side='left', fill='both', expand=True, padx=(10, 0))
        scrollbar.pack(side='right', fill='y', padx=(0, 10))
        
        # Bind selection event
        self.course_tree.bind('<<TreeviewSelect>>', self.on_course_tree_select)
        
        # Action buttons for course list
        action_frame = ttk.Frame(list_frame)
        action_frame.pack(fill='x', padx=10, pady=10)
        
        delete_btn = ttk.Button(action_frame, text="Delete Selected", 
                               style='Danger.TButton',
                               command=self.delete_course)
        delete_btn.pack(side='right')
        
    def build_enrollment_tab(self, parent):
        # Main frame with two columns
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left side - Form
        form_frame = ttk.LabelFrame(main_frame, text="Enrollment Form", style='Card.TFrame')
        form_frame.pack(side='left', fill='y', padx=(0, 10), pady=10)
        form_frame.pack_propagate(False)
        form_frame.configure(width=400)
        
        # Student selection
        frame = ttk.Frame(form_frame)
        frame.pack(fill='x', padx=20, pady=10)
        
        lbl = ttk.Label(frame, text="Student", width=12, anchor='w', font=('Helvetica', 10))
        lbl.pack(side='left')
        
        self.enrollment_student_var = tk.StringVar()
        self.enrollment_student_combo = ttk.Combobox(frame, textvariable=self.enrollment_student_var, state='readonly', font=('Helvetica', 10))
        self.enrollment_student_combo.pack(side='left', fill='x', expand=True, padx=(10, 0))
        
        # Course selection
        frame = ttk.Frame(form_frame)
        frame.pack(fill='x', padx=20, pady=10)
        
        lbl = ttk.Label(frame, text="Course", width=12, anchor='w', font=('Helvetica', 10))
        lbl.pack(side='left')
        
        self.enrollment_course_var = tk.StringVar()
        self.enrollment_course_combo = ttk.Combobox(frame, textvariable=self.enrollment_course_var, state='readonly', font=('Helvetica', 10))
        self.enrollment_course_combo.pack(side='left', fill='x', expand=True, padx=(10, 0))
        
        # Grade selection
        frame = ttk.Frame(form_frame)
        frame.pack(fill='x', padx=20, pady=10)
        
        lbl = ttk.Label(frame, text="Grade", width=12, anchor='w', font=('Helvetica', 10))
        lbl.pack(side='left')
        
        self.enrollment_grade_var = tk.StringVar()
        grade_combo = ttk.Combobox(frame, textvariable=self.enrollment_grade_var, state='readonly', font=('Helvetica', 10))
        grade_combo['values'] = ('A', 'B', 'C', 'D', 'F', 'Not Graded')
        grade_combo.set('Not Graded')
        grade_combo.pack(side='left', fill='x', expand=True, padx=(10, 0))
        
        # Buttons frame
        btn_frame = ttk.Frame(form_frame)
        btn_frame.pack(fill='x', padx=20, pady=20)
        
        add_btn = ttk.Button(btn_frame, text="Enroll Student", 
                            style='Primary.TButton',
                            command=self.add_enrollment)
        add_btn.pack(side='left', padx=(0, 10))
        
        update_btn = ttk.Button(btn_frame, text="Update Grade", 
                               style='Success.TButton',
                               command=self.update_enrollment)
        update_btn.pack(side='left', padx=(0, 10))
        
        clear_btn = ttk.Button(btn_frame, text="Clear", 
                              command=self.clear_enrollment_form)
        clear_btn.pack(side='left')
        
        # Right side - Enrollment list
        list_frame = ttk.LabelFrame(main_frame, text="Enrollment List", style='Card.TFrame')
        list_frame.pack(side='right', fill='both', expand=True, pady=10)
        
        # Search frame
        search_frame = ttk.Frame(list_frame)
        search_frame.pack(fill='x', padx=10, pady=(10, 5))
        
        search_label = ttk.Label(search_frame, text="Search:", font=('Helvetica', 10))
        search_label.pack(side='left')
        
        self.enrollment_search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.enrollment_search_var, font=('Helvetica', 10))
        search_entry.pack(side='left', fill='x', expand=True, padx=(10, 0))
        search_entry.bind('<KeyRelease>', self.search_enrollments)
        
        # Treeview for enrollment list
        columns = ('id', 'student_id', 'student_name', 'course_code', 'course_name', 'enrollment_date', 'grade')
        self.enrollment_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        self.enrollment_tree.heading('id', text='ID')
        self.enrollment_tree.heading('student_id', text='Student ID')
        self.enrollment_tree.heading('student_name', text='Student Name')
        self.enrollment_tree.heading('course_code', text='Course Code')
        self.enrollment_tree.heading('course_name', text='Course Name')
        self.enrollment_tree.heading('enrollment_date', text='Enrollment Date')
        self.enrollment_tree.heading('grade', text='Grade')
        
        # Set column widths
        self.enrollment_tree.column('id', width=40, anchor='center')
        self.enrollment_tree.column('student_id', width=80, anchor='center')
        self.enrollment_tree.column('student_name', width=150)
        self.enrollment_tree.column('course_code', width=100)
        self.enrollment_tree.column('course_name', width=150)
        self.enrollment_tree.column('enrollment_date', width=120)
        self.enrollment_tree.column('grade', width=80, anchor='center')
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.enrollment_tree.yview)
        self.enrollment_tree.configure(yscrollcommand=scrollbar.set)
        
        self.enrollment_tree.pack(side='left', fill='both', expand=True, padx=(10, 0))
        scrollbar.pack(side='right', fill='y', padx=(0, 10))
        
        # Bind selection event
        self.enrollment_tree.bind('<<TreeviewSelect>>', self.on_enrollment_tree_select)
        
        # Action buttons for enrollment list
        action_frame = ttk.Frame(list_frame)
        action_frame.pack(fill='x', padx=10, pady=10)
        
        delete_btn = ttk.Button(action_frame, text="Delete Enrollment", 
                               style='Danger.TButton',
                               command=self.delete_enrollment)
        delete_btn.pack(side='right')
        
    def load_students(self):
        # Clear existing data
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
            
        # Fetch data from database
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM students")
        rows = cursor.fetchall()
        
        # Insert data into treeview
        for row in rows:
            self.student_tree.insert('', 'end', values=row)
            
        # Update enrollment student combobox
        cursor.execute("SELECT id, student_id, first_name, last_name FROM students")
        students = cursor.fetchall()
        student_values = [f"{sid} - {fname} {lname}" for id, sid, fname, lname in students]
        self.enrollment_student_combo['values'] = student_values
        if student_values:
            self.enrollment_student_combo.set(student_values[0])
            
    def load_courses(self):
        # Clear existing data
        for item in self.course_tree.get_children():
            self.course_tree.delete(item)
            
        # Fetch data from database
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM courses")
        rows = cursor.fetchall()
        
        # Insert data into treeview
        for row in rows:
            self.course_tree.insert('', 'end', values=row)
            
        # Update enrollment course combobox
        cursor.execute("SELECT id, course_code, course_name FROM courses")
        courses = cursor.fetchall()
        course_values = [f"{code} - {name}" for id, code, name in courses]
        self.enrollment_course_combo['values'] = course_values
        if course_values:
            self.enrollment_course_combo.set(course_values[0])
            
    def load_enrollments(self):
        # Clear existing data
        for item in self.enrollment_tree.get_children():
            self.enrollment_tree.delete(item)
            
        # Fetch data from database
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT e.id, s.student_id, s.first_name || ' ' || s.last_name, 
                   c.course_code, c.course_name, e.enrollment_date, e.grade
            FROM enrollments e
            JOIN students s ON e.student_id = s.id
            JOIN courses c ON e.course_id = c.id
        ''')
        rows = cursor.fetchall()
        
        # Insert data into treeview
        for row in rows:
            self.enrollment_tree.insert('', 'end', values=row)
            
    def add_student(self):
        # Get data from form
        data = {}
        for field, entry in self.student_entries.items():
            value = entry.get().strip()
            if not value:
                messagebox.showerror("Error", f"{field.replace('_', ' ').title()} is required!")
                return
            data[field] = value
            
        # Validate email format
        if not self.validate_email(data['email']):
            messagebox.showerror("Error", "Please enter a valid email address!")
            return
            
        # Validate student ID format (example: ITT_2022_001)
        if not re.match(r'^[A-Z]{2,4}_\d{4}_\d{3}$', data['student_id']):
            messagebox.showerror("Error", "Student ID must be in format: ABC_YYYY_NNN (e.g., ITT_2022_001)")
            return
            
        try:
            # Insert into database
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO students (student_id, first_name, last_name, email, phone, enrollment_date)
                VALUES (?, ?, ?, ?, ?, date('now'))
            ''', (data['student_id'], data['first_name'], data['last_name'], 
                 data['email'], data['phone']))
            
            self.conn.commit()
            
            # Refresh student list
            self.load_students()
            
            # Clear form
            self.clear_student_form()
            
            messagebox.showinfo("Success", "Student added successfully!")
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Student ID already exists!")
            
    def update_student(self):
        # Get selected item from treeview
        selected = self.student_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a student to update!")
            return
            
        # Get data from form
        data = {}
        for field, entry in self.student_entries.items():
            value = entry.get().strip()
            if not value:
                messagebox.showerror("Error", f"{field.replace('_', ' ').title()} is required!")
                return
            data[field] = value
            
        # Validate email format
        if not self.validate_email(data['email']):
            messagebox.showerror("Error", "Please enter a valid email address!")
            return
            
        try:
            # Get student ID from selected row
            item = self.student_tree.item(selected[0])
            student_id = item['values'][0]
            
            # Update database
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE students 
                SET student_id=?, first_name=?, last_name=?, email=?, phone=?
                WHERE id=?
            ''', (data['student_id'], data['first_name'], data['last_name'], 
                 data['email'], data['phone'], student_id))
            
            self.conn.commit()
            
            # Refresh student list
            self.load_students()
            
            messagebox.showinfo("Success", "Student updated successfully!")
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Student ID already exists!")
            
    def delete_student(self):
        # Get selected item from treeview
        selected = self.student_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a student to delete!")
            return
            
        # Confirm deletion
        if not messagebox.askyesno("Confirm", "Are you sure you want to delete this student?"):
            return
            
        # Get student ID from selected row
        item = self.student_tree.item(selected[0])
        student_id = item['values'][0]
        
        # Check if student has enrollments
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM enrollments WHERE student_id=?", (student_id,))
        enrollment_count = cursor.fetchone()[0]
        
        if enrollment_count > 0:
            messagebox.showerror("Error", f"Cannot delete student. They are enrolled in {enrollment_count} courses!")
            return
            
        # Delete from database
        cursor.execute("DELETE FROM students WHERE id=?", (student_id,))
        
        self.conn.commit()
        
        # Refresh student list
        self.load_students()
        
        # Clear form
        self.clear_student_form()
        
        messagebox.showinfo("Success", "Student deleted successfully!")
        
    def add_course(self):
        # Get data from form
        data = {}
        for field, entry in self.course_entries.items():
            value = entry.get().strip()
            if not value:
                messagebox.showerror("Error", f"{field.replace('_', ' ').title()} is required!")
                return
            data[field] = value
            
        # Validate credits is a number
        try:
            credits = int(data['credits'])
            if credits <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Credits must be a positive integer!")
            return
            
        try:
            # Insert into database
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO courses (course_code, course_name, credits)
                VALUES (?, ?, ?)
            ''', (data['course_code'], data['course_name'], credits))
            
            self.conn.commit()
            
            # Refresh course list and enrollment list
            self.load_courses()
            self.load_enrollments()
            
            # Clear form
            self.clear_course_form()
            
            messagebox.showinfo("Success", "Course added successfully!")
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Course code already exists!")
            
    def update_course(self):
        # Get selected item from treeview
        selected = self.course_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a course to update!")
            return
            
        # Get data from form
        data = {}
        for field, entry in self.course_entries.items():
            value = entry.get().strip()
            if not value:
                messagebox.showerror("Error", f"{field.replace('_', ' ').title()} is required!")
                return
            data[field] = value
            
        # Validate credits is a number
        try:
            credits = int(data['credits'])
            if credits <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Credits must be a positive integer!")
            return
            
        try:
            # Get course ID from selected row
            item = self.course_tree.item(selected[0])
            course_id = item['values'][0]
            
            # Update database
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE courses 
                SET course_code=?, course_name=?, credits=?
                WHERE id=?
            ''', (data['course_code'], data['course_name'], credits, course_id))
            
            self.conn.commit()
            
            # Refresh course list and enrollment list
            self.load_courses()
            self.load_enrollments()
            
            messagebox.showinfo("Success", "Course updated successfully!")
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Course code already exists!")
            
    def delete_course(self):
        # Get selected item from treeview
        selected = self.course_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a course to delete!")
            return
            
        # Confirm deletion
        if not messagebox.askyesno("Confirm", "Are you sure you want to delete this course?"):
            return
            
        # Get course ID from selected row
        item = self.course_tree.item(selected[0])
        course_id = item['values'][0]
        
        # Check if any students are enrolled in this course
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM enrollments WHERE course_id=?", (course_id,))
        enrollment_count = cursor.fetchone()[0]
        
        if enrollment_count > 0:
            messagebox.showerror("Error", f"Cannot delete course. {enrollment_count} students are enrolled in it!")
            return
            
        # Delete from database
        cursor.execute("DELETE FROM courses WHERE id=?", (course_id,))
        
        self.conn.commit()
        
        # Refresh course list and enrollment list
        self.load_courses()
        self.load_enrollments()
        
        # Clear form
        self.clear_course_form()
        
        messagebox.showinfo("Success", "Course deleted successfully!")
        
    def add_enrollment(self):
        # Get selected student and course
        student_str = self.enrollment_student_var.get()
        course_str = self.enrollment_course_var.get()
        grade = self.enrollment_grade_var.get()
        
        if not student_str or not course_str:
            messagebox.showerror("Error", "Please select both a student and a course!")
            return
            
        # Extract student ID and course ID from the strings
        try:
            student_id = int(student_str.split(' - ')[0])
            course_id = int(course_str.split(' - ')[0])
        except (IndexError, ValueError):
            messagebox.showerror("Error", "Invalid student or course selection!")
            return
            
        # Check if student is already enrolled in this course
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM enrollments WHERE student_id=? AND course_id=?", (student_id, course_id))
        if cursor.fetchone()[0] > 0:
            messagebox.showerror("Error", "This student is already enrolled in this course!")
            return
            
        try:
            # Insert into database
            cursor.execute('''
                INSERT INTO enrollments (student_id, course_id, enrollment_date, grade)
                VALUES (?, ?, date('now'), ?)
            ''', (student_id, course_id, grade))
            
            self.conn.commit()
            
            # Refresh enrollment list
            self.load_enrollments()
            
            # Clear form
            self.clear_enrollment_form()
            
            messagebox.showinfo("Success", "Student enrolled successfully!")
            
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
            
    def update_enrollment(self):
        # Get selected item from treeview
        selected = self.enrollment_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select an enrollment to update!")
            return
            
        # Get new grade
        grade = self.enrollment_grade_var.get()
        if not grade:
            messagebox.showerror("Error", "Please select a grade!")
            return
            
        # Get enrollment ID from selected row
        item = self.enrollment_tree.item(selected[0])
        enrollment_id = item['values'][0]
        
        try:
            # Update database
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE enrollments 
                SET grade=?
                WHERE id=?
            ''', (grade, enrollment_id))
            
            self.conn.commit()
            
            # Refresh enrollment list
            self.load_enrollments()
            
            messagebox.showinfo("Success", "Grade updated successfully!")
            
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
            
    def delete_enrollment(self):
        # Get selected item from treeview
        selected = self.enrollment_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select an enrollment to delete!")
            return
            
        # Confirm deletion
        if not messagebox.askyesno("Confirm", "Are you sure you want to delete this enrollment?"):
            return
            
        # Get enrollment ID from selected row
        item = self.enrollment_tree.item(selected[0])
        enrollment_id = item['values'][0]
        
        # Delete from database
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM enrollments WHERE id=?", (enrollment_id,))
        
        self.conn.commit()
        
        # Refresh enrollment list
        self.load_enrollments()
        
        # Clear form
        self.clear_enrollment_form()
        
        messagebox.showinfo("Success", "Enrollment deleted successfully!")
        
    def on_student_tree_select(self, event):
        # Get selected item
        selected = self.student_tree.selection()
        if not selected:
            return
            
        # Get data from selected row
        item = self.student_tree.item(selected[0])
        values = item['values']
        
        # Fill form with selected data
        fields = ['student_id', 'first_name', 'last_name', 'email', 'phone']
        for i, field in enumerate(fields, 1):  # Start from 1 to skip id
            self.student_entries[field].delete(0, tk.END)
            self.student_entries[field].insert(0, values[i])
                
    def on_course_tree_select(self, event):
        # Get selected item
        selected = self.course_tree.selection()
        if not selected:
            return
            
        # Get data from selected row
        item = self.course_tree.item(selected[0])
        values = item['values']
        
        # Fill form with selected data
        fields = ['course_code', 'course_name', 'credits']
        for i, field in enumerate(fields, 1):  # Start from 1 to skip id
            self.course_entries[field].delete(0, tk.END)
            self.course_entries[field].insert(0, values[i])
                
    def on_enrollment_tree_select(self, event):
        # Get selected item
        selected = self.enrollment_tree.selection()
        if not selected:
            return
            
        # Get data from selected row
        item = self.enrollment_tree.item(selected[0])
        values = item['values']
        
        # Set grade in form
        self.enrollment_grade_var.set(values[6])
                
    def clear_student_form(self):
        # Clear all form fields
        for entry in self.student_entries.values():
            entry.delete(0, tk.END)
                
        # Clear selection in treeview
        self.student_tree.selection_remove(self.student_tree.selection())
        
    def clear_course_form(self):
        # Clear all form fields
        for entry in self.course_entries.values():
            entry.delete(0, tk.END)
                
        # Clear selection in treeview
        self.course_tree.selection_remove(self.course_tree.selection())
        
    def clear_enrollment_form(self):
        # Reset student and course selection
        if self.enrollment_student_combo['values']:
            self.enrollment_student_combo.set(self.enrollment_student_combo['values'][0])
        if self.enrollment_course_combo['values']:
            self.enrollment_course_combo.set(self.enrollment_course_combo['values'][0])
        self.enrollment_grade_var.set('Not Graded')
                
        # Clear selection in treeview
        self.enrollment_tree.selection_remove(self.enrollment_tree.selection())
        
    def search_students(self, event):
        # Get search term
        term = self.student_search_var.get().lower()
        
        # Clear existing data
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
            
        # Fetch data from database
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM students")
        rows = cursor.fetchall()
        
        # Filter and insert matching rows
        for row in rows:
            # Convert all values to string and check if term exists
            if any(term in str(value).lower() for value in row):
                self.student_tree.insert('', 'end', values=row)
                
    def search_courses(self, event):
        # Get search term
        term = self.course_search_var.get().lower()
        
        # Clear existing data
        for item in self.course_tree.get_children():
            self.course_tree.delete(item)
            
        # Fetch data from database
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM courses")
        rows = cursor.fetchall()
        
        # Filter and insert matching rows
        for row in rows:
            # Convert all values to string and check if term exists
            if any(term in str(value).lower() for value in row):
                self.course_tree.insert('', 'end', values=row)
                
    def search_enrollments(self, event):
        # Get search term
        term = self.enrollment_search_var.get().lower()
        
        # Clear existing data
        for item in self.enrollment_tree.get_children():
            self.enrollment_tree.delete(item)
            
        # Fetch data from database
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT e.id, s.student_id, s.first_name || ' ' || s.last_name, 
                   c.course_code, c.course_name, e.enrollment_date, e.grade
            FROM enrollments e
            JOIN students s ON e.student_id = s.id
            JOIN courses c ON e.course_id = c.id
        ''')
        rows = cursor.fetchall()
        
        # Filter and insert matching rows
        for row in rows:
            # Convert all values to string and check if term exists
            if any(term in str(value).lower() for value in row):
                self.enrollment_tree.insert('', 'end', values=row)
                
    def validate_email(self, email):
        # Simple email validation
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
        
    def view_database(self):
        # Create a new window
        db_window = tk.Toplevel(self.root)
        db_window.title("Database Viewer")
        db_window.geometry("800x600")
        
        # Create a notebook for different tables
        notebook = ttk.Notebook(db_window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Fetch and display data from each table
        tables = ['students', 'courses', 'enrollments']
        for table in tables:
            frame = ttk.Frame(notebook)
            notebook.add(frame, text=table.capitalize())
            
            # Create treeview for this table
            cursor = self.conn.cursor()
            cursor.execute(f"PRAGMA table_info({table})")
            columns = [column[1] for column in cursor.fetchall()]
            
            tree = ttk.Treeview(frame, columns=columns, show='headings')
            
            # Set headings
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=100)
            
            # Add scrollbar
            scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            tree.pack(side='left', fill='both', expand=True)
            scrollbar.pack(side='right', fill='y')
            
            # Fetch and insert data
            cursor.execute(f"SELECT * FROM {table}")
            for row in cursor.fetchall():
                tree.insert('', 'end', values=row)
                
    def show_stats(self):
        # Create a new window
        stats_window = tk.Toplevel(self.root)
        stats_window.title("System Statistics")
        stats_window.geometry("400x300")
        
        # Calculate statistics
        cursor = self.conn.cursor()
        
        # Student count
        cursor.execute("SELECT COUNT(*) FROM students")
        student_count = cursor.fetchone()[0]
        
        # Course count
        cursor.execute("SELECT COUNT(*) FROM courses")
        course_count = cursor.fetchone()[0]
        
        # Enrollment count
        cursor.execute("SELECT COUNT(*) FROM enrollments")
        enrollment_count = cursor.fetchone()[0]
        
        # Courses with most enrollments
        cursor.execute('''
            SELECT c.course_code, c.course_name, COUNT(e.id) as enrollment_count
            FROM courses c
            LEFT JOIN enrollments e ON c.id = e.course_id
            GROUP BY c.id
            ORDER BY enrollment_count DESC
            LIMIT 5
        ''')
        popular_courses = cursor.fetchall()
        
        # Create stats frame
        stats_frame = ttk.Frame(stats_window)
        stats_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Basic stats
        ttk.Label(stats_frame, text="System Statistics", font=('Helvetica', 14, 'bold')).pack(pady=(0, 20))
        
        ttk.Label(stats_frame, text=f"Total Students: {student_count}", font=('Helvetica', 12)).pack(anchor='w', pady=5)
        ttk.Label(stats_frame, text=f"Total Courses: {course_count}", font=('Helvetica', 12)).pack(anchor='w', pady=5)
        ttk.Label(stats_frame, text=f"Total Enrollments: {enrollment_count}", font=('Helvetica', 12)).pack(anchor='w', pady=5)
        
        # Popular courses
        ttk.Label(stats_frame, text="Most Popular Courses:", font=('Helvetica', 12, 'bold')).pack(anchor='w', pady=(20, 10))
        
        for code, name, count in popular_courses:
            ttk.Label(stats_frame, text=f"{code} - {name}: {count} enrollments", font=('Helvetica', 10)).pack(anchor='w', pady=2)

if __name__ == "__main__":
    root = tk.Tk()
    app = StudentManagementSystem(root)
    root.mainloop()