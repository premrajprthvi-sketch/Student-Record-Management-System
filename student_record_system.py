import csv
import os
import tkinter as tk
from tkinter import ttk, messagebox

FILE_NAME = "students.csv"
FIELDS = ["enrollment", "name", "branch", "marks"]


def grade_for(marks):
    if marks >= 90:
        return "A+"
    if marks >= 80:
        return "A"
    if marks >= 70:
        return "B"
    if marks >= 60:
        return "C"
    if marks >= 50:
        return "D"
    return "F"


class StudentRecordApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Record Management System")
        self.root.geometry("900x560")
        self.root.minsize(780, 480)

        self.enrollment_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.branch_var = tk.StringVar()
        self.marks_var = tk.StringVar()
        self.search_var = tk.StringVar()

        self.build_ui()
        self.load_students()

    def build_ui(self):
        heading = ttk.Label(
            self.root, text="Student Record Management System",
            font=("Arial", 18, "bold")
        )
        heading.pack(pady=(14, 10))

        form = ttk.LabelFrame(self.root, text="Student Details", padding=12)
        form.pack(fill="x", padx=16, pady=6)

        labels = [
            ("Enrollment No.", self.enrollment_var),
            ("Student Name", self.name_var),
            ("Branch", self.branch_var),
            ("Marks (0-100)", self.marks_var),
        ]
        for index, (label_text, variable) in enumerate(labels):
            row, col = divmod(index, 2)
            ttk.Label(form, text=label_text).grid(
                row=row, column=col * 2, sticky="w", padx=(8, 5), pady=7
            )
            ttk.Entry(form, textvariable=variable, width=30).grid(
                row=row, column=col * 2 + 1, sticky="ew", padx=(0, 18), pady=7
            )
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        buttons = ttk.Frame(self.root)
        buttons.pack(fill="x", padx=16, pady=6)
        ttk.Button(buttons, text="Add Student", command=self.add_student).pack(side="left", padx=4)
        ttk.Button(buttons, text="Update Selected", command=self.update_student).pack(side="left", padx=4)
        ttk.Button(buttons, text="Delete Selected", command=self.delete_student).pack(side="left", padx=4)
        ttk.Button(buttons, text="Clear Form", command=self.clear_form).pack(side="left", padx=4)

        search_frame = ttk.Frame(self.root)
        search_frame.pack(fill="x", padx=16, pady=(8, 4))
        ttk.Label(search_frame, text="Search by enrollment or name:").pack(side="left")
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=32)
        search_entry.pack(side="left", padx=8)
        search_entry.bind("<KeyRelease>", lambda event: self.refresh_table())
        ttk.Button(search_frame, text="Show All", command=self.show_all).pack(side="left")

        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=16, pady=(4, 12))
        columns = ("enrollment", "name", "branch", "marks", "percentage", "grade")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        headings = {
            "enrollment": "Enrollment No.",
            "name": "Student Name",
            "branch": "Branch",
            "marks": "Marks",
            "percentage": "Percentage",
            "grade": "Grade",
        }
        widths = {"enrollment": 140, "name": 190, "branch": 120, "marks": 80,
                  "percentage": 100, "grade": 70}
        for column in columns:
            self.table.heading(column, text=headings[column])
            self.table.column(column, width=widths[column], anchor="center")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.table.bind("<<TreeviewSelect>>", self.select_record)

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w").pack(
            fill="x", side="bottom"
        )

    def read_students(self):
        if not os.path.exists(FILE_NAME):
            return []
        with open(FILE_NAME, "r", newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))

    def save_students(self, students):
        with open(FILE_NAME, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(students)

    def load_students(self):
        self.refresh_table()
        self.status_var.set(f"Loaded {len(self.read_students())} student record(s).")

    def get_form_data(self):
        enrollment = self.enrollment_var.get().strip()
        name = self.name_var.get().strip()
        branch = self.branch_var.get().strip()
        marks_text = self.marks_var.get().strip()

        if not all([enrollment, name, branch, marks_text]):
            messagebox.showerror("Input Error", "Please fill in all fields.")
            return None
        try:
            marks = float(marks_text)
        except ValueError:
            messagebox.showerror("Input Error", "Marks must be a number.")
            return None
        if not 0 <= marks <= 100:
            messagebox.showerror("Input Error", "Marks must be between 0 and 100.")
            return None
        return {
            "enrollment": enrollment,
            "name": name,
            "branch": branch,
            "marks": str(marks),
        }

    def add_student(self):
        student = self.get_form_data()
        if student is None:
            return
        students = self.read_students()
        if any(item["enrollment"] == student["enrollment"] for item in students):
            messagebox.showerror("Duplicate Record", "That enrollment number already exists.")
            return
        students.append(student)
        self.save_students(students)
        self.refresh_table()
        self.clear_form()
        self.status_var.set("Student added successfully.")

    def selected_enrollment(self):
        selection = self.table.selection()
        if not selection:
            messagebox.showwarning("Select Record", "Select a student from the table first.")
            return None
        return self.table.item(selection[0], "values")[0]

    def update_student(self):
        old_enrollment = self.selected_enrollment()
        if old_enrollment is None:
            return
        student = self.get_form_data()
        if student is None:
            return
        students = self.read_students()
        if student["enrollment"] != old_enrollment and any(
            item["enrollment"] == student["enrollment"] for item in students
        ):
            messagebox.showerror("Duplicate Record", "That enrollment number already exists.")
            return
        for index, item in enumerate(students):
            if item["enrollment"] == old_enrollment:
                students[index] = student
                break
        self.save_students(students)
        self.refresh_table()
        self.clear_form()
        self.status_var.set("Student record updated.")

    def delete_student(self):
        enrollment = self.selected_enrollment()
        if enrollment is None:
            return
        if not messagebox.askyesno("Confirm Delete", f"Delete record {enrollment}?"):
            return
        students = [item for item in self.read_students() if item["enrollment"] != enrollment]
        self.save_students(students)
        self.refresh_table()
        self.clear_form()
        self.status_var.set("Student record deleted.")

    def select_record(self, event=None):
        selection = self.table.selection()
        if not selection:
            return
        values = self.table.item(selection[0], "values")
        self.enrollment_var.set(values[0])
        self.name_var.set(values[1])
        self.branch_var.set(values[2])
        self.marks_var.set(values[3])

    def refresh_table(self):
        for item in self.table.get_children():
            self.table.delete(item)
        search_text = self.search_var.get().strip().lower()
        for student in self.read_students():
            if search_text and search_text not in student["enrollment"].lower() and search_text not in student["name"].lower():
                continue
            marks = float(student["marks"])
            self.table.insert("", "end", values=(
                student["enrollment"],
                student["name"],
                student["branch"],
                f"{marks:g}",
                f"{marks:.2f}%",
                grade_for(marks),
            ))

    def clear_form(self):
        self.enrollment_var.set("")
        self.name_var.set("")
        self.branch_var.set("")
        self.marks_var.set("")
        self.table.selection_remove(self.table.selection())

    def show_all(self):
        self.search_var.set("")
        self.refresh_table()


if __name__ == "__main__":
    root = tk.Tk()
    app = StudentRecordApp(root)
    root.mainloop()
