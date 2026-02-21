import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import subprocess
import os, sys, csv
from collections import defaultdict
from datetime import datetime
from PIL import Image, ImageTk
from openpyxl import Workbook
import matplotlib.pyplot as plt

# ---------------- PATHS ---------------- #
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ATT_FILE = os.path.join(BASE_DIR, "attendance.csv")
LOGO_PATH = os.path.join(BASE_DIR, "care_logo.png")

# ---------------- LOGIN SCREEN ---------------- #
def login_screen():
    win = tk.Tk()
    win.title("Staff Login - CARE")
    win.geometry("700x500")
    win.configure(bg="#1e1e2f")
    win.resizable(False, False)

    img = Image.open(LOGO_PATH)
    img.thumbnail((300, 150))
    logo = ImageTk.PhotoImage(img)

    tk.Label(win, image=logo, bg="#1e1e2f").pack(pady=25)
    win.logo = logo

    tk.Label(win, text="Attendance Management System",
             fg="white", bg="#1e1e2f",
             font=("Segoe UI", 22, "bold")).pack(pady=15)

    tk.Label(win, text="Username", fg="white", bg="#1e1e2f",
             font=("Segoe UI", 14)).pack(pady=(20, 5))
    user = tk.Entry(win, font=("Segoe UI", 14), width=25)
    user.pack(ipady=6)

    tk.Label(win, text="Password", fg="white", bg="#1e1e2f",
             font=("Segoe UI", 14)).pack(pady=(15, 5))
    pwd = tk.Entry(win, show="*", font=("Segoe UI", 14), width=25)
    pwd.pack(ipady=6)

    def login():
        if user.get() == "admin" and pwd.get() == "admin123":
            win.destroy()
            dashboard()
        else:
            messagebox.showerror("Login Failed", "Invalid Username or Password")

    tk.Button(win, text="LOGIN", command=login,
              bg="#4CAF50", fg="white",
              font=("Segoe UI", 16, "bold"),
              width=18, height=2).pack(pady=35)

    win.mainloop()

# ---------------- DATA UTILITIES ---------------- #
def load_attendance():
    if not os.path.exists(ATT_FILE):
        return []
    with open(ATT_FILE, newline="") as f:
        return list(csv.DictReader(f))

def get_class(regno):
    if regno.startswith("81"):
        return "AI & DS"
    elif regno.startswith("82"):
        return "CSE"
    elif regno.startswith("83"):
        return "ECE"
    return "OTHER"

# ---------------- DASHBOARD ---------------- #
def dashboard():
    root = tk.Tk()
    root.title("CARE Attendance Dashboard")
    root.geometry("1200x700")

    sidebar = tk.Frame(root, bg="#2c2f4a", width=260)
    sidebar.pack(side=tk.LEFT, fill=tk.Y)

    main = tk.Frame(root, bg="#f4f6fb")
    main.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    img = Image.open(LOGO_PATH)
    img.thumbnail((200, 90))
    logo = ImageTk.PhotoImage(img)
    tk.Label(sidebar, image=logo, bg="#2c2f4a").pack(pady=15)
    sidebar.logo = logo

    tk.Label(sidebar, text="CARE ATTENDANCE",
             bg="#2c2f4a", fg="white",
             font=("Segoe UI", 14, "bold")).pack(pady=5)

    def clear_main():
        for w in main.winfo_children():
            w.destroy()

    def run_camera():
        subprocess.run([sys.executable, "camera_attendance.py"])

    def register():
        subprocess.run([sys.executable, "register_new_face.py"])

    def today_summary():
        clear_main()
        tk.Label(main, text="Today's Attendance",
                 font=("Segoe UI", 22, "bold"),
                 bg="#f4f6fb").pack(pady=20)

        today = datetime.now().strftime("%Y-%m-%d")
        data = load_attendance()
        present = [d for d in data if d["Date"] == today]

        tk.Label(main, text=f"Total Present: {len(present)}",
                 font=("Segoe UI", 16),
                 bg="#f4f6fb").pack(pady=10)

    def percentage_view():
        clear_main()
        tk.Label(main, text="Attendance Percentage",
                 font=("Segoe UI", 22, "bold"),
                 bg="#f4f6fb").pack(pady=15)

        data = load_attendance()
        total_days = len(set(d["Date"] for d in data))
        student_days = defaultdict(set)

        for d in data:
            student_days[d["RegisterNumber"]].add(d["Date"])

        tree = ttk.Treeview(main, columns=("Reg", "Days", "Percent"), show="headings")
        tree.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)

        tree.heading("Reg", text="Register Number")
        tree.heading("Days", text="Days Present")
        tree.heading("Percent", text="Attendance %")

        for reg, days in student_days.items():
            percent = (len(days) / total_days) * 100 if total_days else 0
            tree.insert("", tk.END, values=(reg, len(days), f"{percent:.2f}%"))

    def class_dashboard():
        clear_main()
        tk.Label(main, text="Class-wise Attendance",
                 font=("Segoe UI", 22, "bold"),
                 bg="#f4f6fb").pack(pady=15)

        data = load_attendance()
        class_count = defaultdict(set)

        for d in data:
            class_count[get_class(d["RegisterNumber"])].add(d["RegisterNumber"])

        for cls, students in class_count.items():
            tk.Label(main,
                     text=f"{cls} : {len(students)} students present",
                     font=("Segoe UI", 16),
                     bg="#f4f6fb").pack(pady=8)

    # ----------- BAR CHART ----------- #
    def show_bar_chart():
        data = load_attendance()
        class_count = defaultdict(int)

        for d in data:
            class_count[get_class(d["RegisterNumber"])] += 1

        plt.figure()
        plt.bar(class_count.keys(), class_count.values())
        plt.title("Class-wise Attendance")
        plt.xlabel("Class")
        plt.ylabel("No. of Students")
        plt.show()

    # ----------- PIE CHART ----------- #
    def show_pie_chart():
        data = load_attendance()
        class_count = defaultdict(int)

        for d in data:
            class_count[get_class(d["RegisterNumber"])] += 1

        plt.figure()
        plt.pie(class_count.values(), labels=class_count.keys(), autopct="%1.1f%%")
        plt.title("Attendance Distribution")
        plt.show()

    def monthly_report():
        clear_main()
        tk.Label(main, text="Monthly Attendance Report",
                 font=("Segoe UI", 22, "bold"),
                 bg="#f4f6fb").pack(pady=15)

        data = load_attendance()
        month = datetime.now().strftime("%Y-%m")
        count = defaultdict(int)

        for d in data:
            if d["Date"].startswith(month):
                count[d["RegisterNumber"]] += 1

        tree = ttk.Treeview(main, columns=("Reg", "Days"), show="headings")
        tree.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)

        tree.heading("Reg", text="Register Number")
        tree.heading("Days", text="Days Present")

        for r, c in count.items():
            tree.insert("", tk.END, values=(r, c))

    def export_excel():
        data = load_attendance()
        if not data:
            messagebox.showwarning("No Data", "No attendance data available")
            return

        file = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel File", "*.xlsx")]
        )
        if not file:
            return

        wb = Workbook()
        ws = wb.active
        ws.append(data[0].keys())

        for d in data:
            ws.append(d.values())

        wb.save(file)
        messagebox.showinfo("Success", "Exported to Excel successfully")

    buttons = [
        ("📷 Camera Attendance", run_camera),
        ("➕ Register Student", register),
        ("📊 Today Summary", today_summary),
        ("🧮 Attendance Percentage", percentage_view),
        ("🏫 Class Dashboard", class_dashboard),
        ("📊 Bar Chart", show_bar_chart),
        ("🥧 Pie Chart", show_pie_chart),
        ("📅 Monthly Report", monthly_report),
        ("📁 Export to Excel", export_excel),
    ]

    for txt, cmd in buttons:
        tk.Button(sidebar, text=txt, command=cmd,
                  bg="#3f4265", fg="white",
                  font=("Segoe UI", 12),
                  relief="flat", height=2)\
            .pack(fill=tk.X, pady=5, padx=15)

    root.mainloop()

# ---------------- START ---------------- #
login_screen()
