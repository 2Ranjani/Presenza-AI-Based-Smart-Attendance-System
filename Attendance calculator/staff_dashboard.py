import csv
import os
import subprocess
import sys
import tkinter as tk
from collections import defaultdict
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

from openpyxl import Workbook
from PIL import Image, ImageTk
import matplotlib.pyplot as plt

# ---------------- PATHS ---------------- #
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ATT_FILE = os.path.join(BASE_DIR, "attendance.csv")
LOGO_PATH = os.path.join(BASE_DIR, "care_logo.png")

# ---------------- THEME ---------------- #
COLORS = {
    "navy": "#20243f",
    "navy_light": "#2f3558",
    "accent": "#5b6ee1",
    "accent_dark": "#4658c7",
    "background": "#f5f7fb",
    "white": "#ffffff",
    "text": "#202437",
    "muted": "#72798f",
    "success": "#1f9d68",
    "warning": "#d98924",
    "border": "#e2e6f0",
}


def load_attendance():
    """Load attendance rows while tolerating a missing or malformed file."""
    if not os.path.exists(ATT_FILE):
        return []

    try:
        with open(ATT_FILE, newline="", encoding="utf-8-sig") as file:
            return [
                row for row in csv.DictReader(file)
                if row.get("Date") and row.get("RegisterNumber")
            ]
    except (OSError, csv.Error) as error:
        messagebox.showerror("Attendance file error", f"Could not read attendance.csv:\n{error}")
        return []


def get_class(regno):
    regno = str(regno).strip()
    return {"81": "AI & DS", "82": "CSE", "83": "ECE"}.get(regno[:2], "OTHER")


def run_script(script_name):
    """Run companion scripts from this application's directory."""
    script = os.path.join(BASE_DIR, script_name)
    if not os.path.exists(script):
        messagebox.showerror("File not found", f"Could not find {script_name}.")
        return
    try:
        subprocess.Popen([sys.executable, script], cwd=BASE_DIR)
    except OSError as error:
        messagebox.showerror("Could not start", str(error))


def login_screen():
    win = tk.Tk()
    win.title("Staff Login - CARE")
    win.geometry("520x560")
    win.configure(bg=COLORS["navy"])
    win.resizable(False, False)

    card = tk.Frame(win, bg=COLORS["white"], padx=42, pady=28)
    card.place(relx=0.5, rely=0.5, anchor="center")

    if os.path.exists(LOGO_PATH):
        try:
            image = Image.open(LOGO_PATH)
            image.thumbnail((230, 110))
            logo = ImageTk.PhotoImage(image)
            tk.Label(card, image=logo, bg=COLORS["white"]).pack(pady=(0, 12))
            card.logo = logo
        except OSError:
            pass

    tk.Label(card, text="CARE Attendance", bg=COLORS["white"], fg=COLORS["text"],
             font=("Segoe UI", 22, "bold")).pack()
    tk.Label(card, text="Staff dashboard", bg=COLORS["white"], fg=COLORS["muted"],
             font=("Segoe UI", 11)).pack(pady=(3, 22))

    tk.Label(card, text="Username", bg=COLORS["white"], fg=COLORS["text"],
             font=("Segoe UI", 10, "bold"), anchor="w").pack(fill="x")
    user = ttk.Entry(card, width=30)
    user.pack(ipady=6, pady=(5, 14))

    tk.Label(card, text="Password", bg=COLORS["white"], fg=COLORS["text"],
             font=("Segoe UI", 10, "bold"), anchor="w").pack(fill="x")
    pwd = ttk.Entry(card, show="*", width=30)
    pwd.pack(ipady=6, pady=(5, 22))

    def login(event=None):
        if user.get().strip() == "admin" and pwd.get() == "admin123":
            win.destroy()
            dashboard()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")
            pwd.delete(0, tk.END)
            pwd.focus_set()

    ttk.Button(card, text="SIGN IN", command=login, style="Accent.TButton").pack(fill="x", ipady=6)
    tk.Label(card, text="Default staff account: admin", bg=COLORS["white"], fg=COLORS["muted"],
             font=("Segoe UI", 9)).pack(pady=(18, 0))
    pwd.bind("<Return>", login)
    user.focus_set()
    win.mainloop()


def dashboard():
    root = tk.Tk()
    root.title("CARE Attendance Dashboard")
    root.geometry("1280x760")
    root.minsize(1000, 620)
    root.configure(bg=COLORS["background"])

    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Treeview", background=COLORS["white"], fieldbackground=COLORS["white"],
                    foreground=COLORS["text"], rowheight=34, borderwidth=0)
    style.configure("Treeview.Heading", background=COLORS["navy_light"], foreground="white",
                    font=("Segoe UI", 10, "bold"), padding=8)
    style.map("Treeview", background=[("selected", "#dfe4ff")], foreground=[("selected", COLORS["text"])])
    style.configure("Accent.TButton", background=COLORS["accent"], foreground="white",
                    font=("Segoe UI", 10, "bold"), padding=9, borderwidth=0)
    style.map("Accent.TButton", background=[("active", COLORS["accent_dark"])])
    style.configure("TEntry", padding=7)

    sidebar = tk.Frame(root, bg=COLORS["navy"], width=250)
    sidebar.pack(side=tk.LEFT, fill=tk.Y)
    sidebar.pack_propagate(False)
    content = tk.Frame(root, bg=COLORS["background"])
    content.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    logo_label = tk.Label(sidebar, text="CARE", bg=COLORS["navy"], fg="white",
                          font=("Segoe UI", 25, "bold"))
    logo_label.pack(pady=(28, 2))
    if os.path.exists(LOGO_PATH):
        try:
            image = Image.open(LOGO_PATH)
            image.thumbnail((165, 70))
            logo = ImageTk.PhotoImage(image)
            logo_label.configure(image=logo, text="")
            sidebar.logo = logo
        except OSError:
            pass
    tk.Label(sidebar, text="ATTENDANCE MANAGEMENT", bg=COLORS["navy"], fg="#b9bfdd",
             font=("Segoe UI", 9, "bold")).pack(pady=(0, 25))

    def clear_content():
        for child in content.winfo_children():
            child.destroy()

    def page_header(title, subtitle=""):
        header = tk.Frame(content, bg=COLORS["background"])
        header.pack(fill="x", padx=32, pady=(28, 16))
        tk.Label(header, text=title, bg=COLORS["background"], fg=COLORS["text"],
                 font=("Segoe UI", 24, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(header, text=subtitle, bg=COLORS["background"], fg=COLORS["muted"],
                     font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 0))

    def card(parent, title, value, color):
        frame = tk.Frame(parent, bg=COLORS["white"], highlightbackground=COLORS["border"], highlightthickness=1)
        frame.pack(side=tk.LEFT, fill="both", expand=True, padx=6)
        tk.Frame(frame, bg=color, width=5).pack(side=tk.LEFT, fill="y")
        body = tk.Frame(frame, bg=COLORS["white"], padx=16, pady=13)
        body.pack(fill="both", expand=True)
        tk.Label(body, text=title.upper(), bg=COLORS["white"], fg=COLORS["muted"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(body, text=value, bg=COLORS["white"], fg=COLORS["text"],
                 font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(5, 0))

    def build_table(parent, columns, rows, widths=None):
        wrapper = tk.Frame(parent, bg=COLORS["white"])
        wrapper.pack(fill="both", expand=True, padx=32, pady=(0, 25))
        tree = ttk.Treeview(wrapper, columns=columns, show="headings")
        scrollbar = ttk.Scrollbar(wrapper, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side=tk.LEFT, fill="both", expand=True)
        scrollbar.pack(side=tk.RIGHT, fill="y")
        for index, column in enumerate(columns):
            tree.heading(column, text=column)
            tree.column(column, width=(widths[index] if widths else 150), anchor="center")
        for row in rows:
            tree.insert("", tk.END, values=row)
        return tree

    def home():
        data = load_attendance()
        today = datetime.now().strftime("%Y-%m-%d")
        today_rows = [row for row in data if row.get("Date") == today]
        unique_today = {row.get("RegisterNumber") for row in today_rows}
        students = {row.get("RegisterNumber") for row in data if row.get("RegisterNumber")}
        days = {row.get("Date") for row in data if row.get("Date")}

        clear_content()
        page_header("Dashboard overview", f"Good day, staff · {datetime.now().strftime('%d %B %Y')}")
        cards = tk.Frame(content, bg=COLORS["background"])
        cards.pack(fill="x", padx=26, pady=(0, 24))
        card(cards, "Present today", len(unique_today), COLORS["success"])
        card(cards, "Total students", len(students), COLORS["accent"])
        card(cards, "Attendance records", len(data), COLORS["warning"])
        card(cards, "Tracked days", len(days), "#8b5cf6")

        section = tk.Frame(content, bg=COLORS["white"], highlightbackground=COLORS["border"], highlightthickness=1)
        section.pack(fill="both", expand=True, padx=32, pady=(0, 25))
        tk.Label(section, text="Today's check-ins", bg=COLORS["white"], fg=COLORS["text"],
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=18, pady=15)
        rows = [(row.get("RegisterNumber", ""), row.get("Date", ""), row.get("Time", ""),
                 get_class(row.get("RegisterNumber", ""))) for row in today_rows]
        if rows:
            build_table(section, ("Register Number", "Date", "Time", "Class"), rows, (180, 150, 130, 150)).pack_forget()
        else:
            tk.Label(section, text="No attendance recorded today.", bg=COLORS["white"], fg=COLORS["muted"],
                     font=("Segoe UI", 11)).pack(pady=45)

    def percentage_view():
        data = load_attendance()
        total_days = len({row.get("Date") for row in data if row.get("Date")})
        student_days = defaultdict(set)
        for row in data:
            student_days[row.get("RegisterNumber", "")].add(row.get("Date"))
        rows = [(reg, len(days), f"{(len(days) / total_days * 100) if total_days else 0:.2f}%")
                for reg, days in sorted(student_days.items())]
        clear_content()
        page_header("Attendance percentage", "Unique attendance days by student")
        build_table(content, ("Register Number", "Days Present", "Attendance %"), rows, (220, 180, 180))

    def class_dashboard():
        data = load_attendance()
        class_students = defaultdict(set)
        for row in data:
            class_students[get_class(row.get("RegisterNumber", ""))].add(row.get("RegisterNumber"))
        rows = [(name, len(students)) for name, students in sorted(class_students.items())]
        clear_content()
        page_header("Class dashboard", "Unique students recorded in each class")
        build_table(content, ("Class", "Students Present"), rows, (260, 220))

    def monthly_report():
        month = datetime.now().strftime("%Y-%m")
        count = defaultdict(set)
        for row in load_attendance():
            if row.get("Date", "").startswith(month):
                count[row.get("RegisterNumber", "")].add(row.get("Date"))
        rows = [(reg, len(days)) for reg, days in sorted(count.items())]
        clear_content()
        page_header("Monthly report", datetime.now().strftime("%B %Y"))
        build_table(content, ("Register Number", "Days Present"), rows, (260, 220))

    def show_chart(kind):
        data = load_attendance()
        class_count = defaultdict(set)
        for row in data:
            class_count[get_class(row.get("RegisterNumber", ""))].add(row.get("RegisterNumber"))
        if not class_count:
            messagebox.showinfo("No data", "There is no attendance data to chart.")
            return
        labels = list(class_count)
        values = [len(class_count[label]) for label in labels]
        figure, axis = plt.subplots(figsize=(8, 5))
        if kind == "bar":
            axis.bar(labels, values, color="#5b6ee1")
            axis.set_ylabel("Unique students")
            axis.set_xlabel("Class")
        else:
            axis.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
        axis.set_title("Class-wise attendance")
        figure.tight_layout()
        plt.show()

    def export_excel():
        data = load_attendance()
        if not data:
            messagebox.showwarning("No Data", "No attendance data available")
            return
        file = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel File", "*.xlsx")])
        if not file:
            return
        try:
            workbook = Workbook()
            sheet = workbook.active
            headers = list(data[0].keys())
            sheet.append(headers)
            for row in data:
                sheet.append([row.get(header, "") for header in headers])
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            workbook.save(file)
            messagebox.showinfo("Success", "Attendance exported to Excel successfully.")
        except OSError as error:
            messagebox.showerror("Export failed", str(error))

    def logout():
        root.destroy()
        login_screen()

    nav_items = [
        ("⌂  Overview", home), ("📷  Camera attendance", lambda: run_script("camera_attendance.py")),
        ("＋  Register student", lambda: run_script("register_new_face.py")),
        ("▣  Attendance percentage", percentage_view), ("▤  Class dashboard", class_dashboard),
        ("▥  Monthly report", monthly_report), ("▦  Bar chart", lambda: show_chart("bar")),
        ("◉  Pie chart", lambda: show_chart("pie")), ("⇩  Export to Excel", export_excel),
    ]
    for text, command in nav_items:
        button = tk.Button(sidebar, text=text, command=command, anchor="w", padx=22, bg=COLORS["navy"],
                           activebackground=COLORS["navy_light"], activeforeground="white", fg="#e7e9f5",
                           relief="flat", borderwidth=0, font=("Segoe UI", 10), cursor="hand2")
        button.pack(fill="x", ipady=9, pady=1)

    tk.Frame(sidebar, bg=COLORS["navy"]).pack(fill="both", expand=True)
    tk.Button(sidebar, text="⇥  Log out", command=logout, anchor="w", padx=22, bg=COLORS["navy"],
              activebackground=COLORS["navy_light"], activeforeground="white", fg="#e7e9f5",
              relief="flat", font=("Segoe UI", 10), cursor="hand2").pack(fill="x", ipady=10, pady=12)

    home()
    root.mainloop()


if __name__ == "__main__":
    login_screen()
