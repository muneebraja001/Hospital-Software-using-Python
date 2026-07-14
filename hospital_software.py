"""
🏥 AMAAN MEDICAL COMPLEX - Complete Hospital Management System
Version: 4.0 Professional Full Screen Edition (FIXED - All Errors Resolved)
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, font, simpledialog, filedialog
from datetime import datetime, timedelta
import sqlite3
import os
import tempfile
import subprocess
import sys
import hashlib
import time
from typing import Optional, Dict, List, Tuple, Any

# ------------------ CONSTANTS ------------------
APP_NAME = "🏥 AMAAN Medical Complex"
APP_VERSION = "4.0 Professional"
HOSPITAL_NAME = "AMAAN Medical Complex"
HOSPITAL_ADDRESS = "123 Main Street, City, Pakistan"
HOSPITAL_PHONE = "123-4567890"
HOSPITAL_EMAIL = "info@amaanmedical.com"

# Doctor Configuration
DOCTORS = {
    'Dr. Muhammad Haleem': {
        'fee': 2000,
        'specialty': 'Heart Specialist',
        'qualification': 'MBBS, FCPS (Cardiology)',
        'room': 'Room 101',
        'timing': '9:00 AM - 5:00 PM'
    },
    'Dr. Syeda Rubia Haleem': {
        'fee': 1500,
        'specialty': 'Gynecologist',
        'qualification': 'MBBS, FCPS (Gynae)',
        'room': 'Room 102',
        'timing': '9:00 AM - 5:00 PM'
    },
    'Dr. Ahmed Khan': {
        'fee': 1000,
        'specialty': 'General Physician',
        'qualification': 'MBBS, MD',
        'room': 'Room 103',
        'timing': '10:00 AM - 6:00 PM'
    }
}

# Time slots (15 minutes each)
TIME_SLOTS = []
start_time = datetime.strptime("09:00", "%H:%M")
end_time = datetime.strptime("17:00", "%H:%M")
while start_time < end_time:
    slot = start_time.strftime("%H:%M")
    end_slot = (start_time + timedelta(minutes=15)).strftime("%H:%M")
    TIME_SLOTS.append(f"{slot}-{end_slot}")
    start_time += timedelta(minutes=15)

# ------------------ DATABASE CLASS ------------------
class Database:
    def __init__(self):
        self.db_path = 'amaan_medical_v4.db'
        self.conn = None
        self.cursor = None
        self.connect()
        self.create_tables()
        self.insert_default_data()

    def connect(self):
        try:
            self.conn = sqlite3.connect(self.db_path, timeout=10)
            self.conn.row_factory = sqlite3.Row
            self.cursor = self.conn.cursor()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to connect: {str(e)}")
            sys.exit(1)

    def execute(self, query: str, params: tuple = ()):
        try:
            self.cursor.execute(query, params)
            return self.cursor
        except sqlite3.OperationalError as e:
            if "database is locked" in str(e):
                time.sleep(0.1)
                self.cursor.execute(query, params)
                return self.cursor
            else:
                raise

    def commit(self):
        try:
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to commit: {str(e)}")
            return False

    def fetchone(self):
        return self.cursor.fetchone()

    def fetchall(self):
        return self.cursor.fetchall()

    def lastrowid(self):
        return self.cursor.lastrowid

    def create_tables(self):
        # First drop existing tables to fix schema issues
        tables_to_drop = ['patients', 'appointments', 'prescriptions', 'pharmacy_bills', 'pharmacy_transactions']
        for table in tables_to_drop:
            try:
                self.execute(f"DROP TABLE IF EXISTS {table}")
            except:
                pass

        tables = [
            """CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                full_name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                created_at TEXT,
                is_active INTEGER DEFAULT 1
            )""",

            """CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                age INTEGER DEFAULT 0,
                gender TEXT,
                address TEXT,
                city TEXT,
                blood_group TEXT,
                allergies TEXT,
                emergency_contact TEXT,
                emergency_phone TEXT,
                reg_date TEXT,
                updated_at TEXT
            )""",

            """CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor TEXT NOT NULL,
                fee INTEGER DEFAULT 0,
                token_no INTEGER,
                date TEXT NOT NULL,
                time_slot TEXT NOT NULL,
                status TEXT DEFAULT 'Pending',
                check_in TEXT,
                check_out TEXT,
                waiting_time INTEGER DEFAULT 0,
                notes TEXT,
                FOREIGN KEY (patient_id) REFERENCES patients(id)
            )""",

            """CREATE TABLE IF NOT EXISTS prescriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                appointment_id INTEGER,
                patient_id INTEGER NOT NULL,
                doctor TEXT NOT NULL,
                diagnosis TEXT,
                medicines TEXT,
                tests TEXT,
                advice TEXT,
                follow_up_date TEXT,
                date TEXT,
                is_active INTEGER DEFAULT 1,
                FOREIGN KEY (patient_id) REFERENCES patients(id),
                FOREIGN KEY (appointment_id) REFERENCES appointments(id)
            )""",

            """CREATE TABLE IF NOT EXISTS medicines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT,
                company TEXT,
                qty INTEGER DEFAULT 0,
                price INTEGER DEFAULT 0,
                purchase_price INTEGER DEFAULT 0,
                expiry TEXT,
                batch_no TEXT,
                location TEXT,
                min_qty INTEGER DEFAULT 5,
                created_at TEXT,
                updated_at TEXT
            )""",

            """CREATE TABLE IF NOT EXISTS pharmacy_bills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER,
                bill_no TEXT UNIQUE NOT NULL,
                med_name TEXT,
                qty INTEGER,
                price INTEGER,
                total_price INTEGER,
                date TEXT,
                payment_method TEXT DEFAULT 'Cash',
                status TEXT DEFAULT 'Paid',
                FOREIGN KEY (patient_id) REFERENCES patients(id)
            )""",

            """CREATE TABLE IF NOT EXISTS pharmacy_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                medicine_id INTEGER,
                transaction_type TEXT,
                qty INTEGER,
                price INTEGER,
                total_price INTEGER,
                date TEXT,
                notes TEXT,
                FOREIGN KEY (medicine_id) REFERENCES medicines(id)
            )""",

            """CREATE TABLE IF NOT EXISTS tests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price INTEGER DEFAULT 0,
                category TEXT,
                description TEXT,
                is_active INTEGER DEFAULT 1
            )""",

            """CREATE TABLE IF NOT EXISTS app_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_key TEXT UNIQUE NOT NULL,
                setting_value TEXT,
                description TEXT,
                updated_at TEXT
            )"""
        ]

        for table in tables:
            self.execute(table)
        self.commit()

    def insert_default_data(self):
        try:
            # Default Users
            users = [
                ('admin', hashlib.md5('admin123'.encode()).hexdigest(), 'Admin', 'System Administrator', 'admin@amaan.com', '123-4567890', datetime.now().isoformat()),
                ('reception', hashlib.md5('rec123'.encode()).hexdigest(), 'Receptionist', 'Front Desk Manager', 'reception@amaan.com', '123-4567891', datetime.now().isoformat()),
                ('dr_haleem', hashlib.md5('doc123'.encode()).hexdigest(), 'Doctor', 'Dr. Muhammad Haleem', 'dr.haleem@amaan.com', '123-4567892', datetime.now().isoformat()),
                ('dr_rubia', hashlib.md5('doc123'.encode()).hexdigest(), 'Doctor', 'Dr. Syeda Rubia Haleem', 'dr.rubia@amaan.com', '123-4567893', datetime.now().isoformat()),
                ('dr_ahmed', hashlib.md5('doc123'.encode()).hexdigest(), 'Doctor', 'Dr. Ahmed Khan', 'dr.ahmed@amaan.com', '123-4567894', datetime.now().isoformat()),
                ('pharma', hashlib.md5('phar123'.encode()).hexdigest(), 'Pharmacist', 'Pharmacy Manager', 'pharma@amaan.com', '123-4567895', datetime.now().isoformat()),
            ]

            for user in users:
                self.execute("INSERT OR IGNORE INTO users (username, password, role, full_name, email, phone, created_at) VALUES (?,?,?,?,?,?,?)", user)

            # Default Tests
            default_tests = [
                ('Complete Blood Count (CBC)', 500, 'Hematology', 'Complete blood count test'),
                ('Blood Sugar Fasting', 300, 'Biochemistry', 'Fasting blood sugar test'),
                ('Lipid Profile', 800, 'Biochemistry', 'Complete lipid profile'),
                ('ECG', 1000, 'Cardiology', 'Electrocardiogram'),
                ('Echocardiography', 2500, 'Cardiology', 'Heart ultrasound'),
                ('X-Ray Chest', 1200, 'Radiology', 'Chest X-ray'),
                ('Ultrasound', 2000, 'Radiology', 'General ultrasound'),
            ]

            for test in default_tests:
                self.execute("INSERT OR IGNORE INTO tests (name, price, category, description) VALUES (?,?,?,?)", test)

            # Default Medicines
            default_medicines = [
                ('Panadol', 'Pain Relief', 'GSK', 500, 20, 15, '2026-12-31', 'B1234', 'A1', 20, datetime.now().isoformat(), datetime.now().isoformat()),
                ('Augmentin', 'Antibiotic', 'GSK', 200, 150, 100, '2026-10-15', 'B1235', 'A2', 10, datetime.now().isoformat(), datetime.now().isoformat()),
                ('Azithromycin', 'Antibiotic', 'Pfizer', 150, 80, 50, '2026-08-20', 'B1236', 'A3', 10, datetime.now().isoformat(), datetime.now().isoformat()),
                ('Omeprazole', 'Antacid', 'Abbott', 300, 30, 20, '2026-11-01', 'B1237', 'B1', 15, datetime.now().isoformat(), datetime.now().isoformat()),
                ('Losartan', 'Blood Pressure', 'Novartis', 250, 100, 70, '2026-09-15', 'B1238', 'B2', 10, datetime.now().isoformat(), datetime.now().isoformat()),
                ('Metformin', 'Diabetes', 'Novartis', 400, 50, 35, '2026-10-30', 'B1239', 'B3', 15, datetime.now().isoformat(), datetime.now().isoformat()),
            ]

            for med in default_medicines:
                self.execute("""INSERT OR IGNORE INTO medicines 
                              (name, category, company, qty, price, purchase_price, expiry, batch_no, location, min_qty, created_at, updated_at) 
                              VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""", med)

            # App Settings
            settings = [
                ('hospital_name', HOSPITAL_NAME, 'Hospital Name'),
                ('hospital_address', HOSPITAL_ADDRESS, 'Hospital Address'),
                ('hospital_phone', HOSPITAL_PHONE, 'Hospital Phone'),
                ('hospital_email', HOSPITAL_EMAIL, 'Hospital Email'),
                ('time_slot_duration', '15', 'Appointment Duration in Minutes'),
            ]

            for setting in settings:
                self.execute("INSERT OR IGNORE INTO app_settings (setting_key, setting_value, description, updated_at) VALUES (?,?,?,?)",
                           (setting[0], setting[1], setting[2], datetime.now().isoformat()))

            self.commit()
        except sqlite3.Error as e:
            print(f"Error inserting default data: {e}")

# ------------------ CUSTOM WIDGETS ------------------
class ModernButton(tk.Button):
    def __init__(self, master, **kwargs):
        self.default_bg = kwargs.pop('bg', '#1a237e')
        self.hover_bg = kwargs.pop('hover_bg', '#283593')
        self.default_fg = kwargs.pop('fg', 'white')
        self.hover_fg = kwargs.pop('hover_fg', 'white')

        super().__init__(master, **kwargs)
        self.configure(
            font=('Segoe UI', 10, 'bold'),
            relief=tk.RAISED,
            bd=2,
            cursor='hand2',
            bg=self.default_bg,
            fg=self.default_fg,
            padx=20,
            pady=10
        )
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)

    def on_enter(self, e):
        self.configure(bg=self.hover_bg, fg=self.hover_fg)

    def on_leave(self, e):
        self.configure(bg=self.default_bg, fg=self.default_fg)

class ScrollableNotebook(ttk.Notebook):
    """Notebook with scroll support for tabs"""
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.bind('<<NotebookTabChanged>>', self._on_tab_changed)

    def _on_tab_changed(self, event):
        # Force refresh of tab content
        for tab in self.tabs():
            for child in self.nametowidget(tab).winfo_children():
                if hasattr(child, 'update_idletasks'):
                    child.update_idletasks()

# ------------------ LOGIN WINDOW ------------------
class LoginWindow:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title(f"{APP_NAME} - Login")
        self.window.geometry("550x600")
        self.window.configure(bg='#0a0e27')
        self.window.resizable(False, False)
        self.window.eval('tk::PlaceWindow . center')

        self.db = Database()
        self.main_app = None
        self.login_attempts = 0
        self.locked_until = None

        self.setup_ui()

    def setup_ui(self):
        main_frame = tk.Frame(self.window, bg='white', padx=40, pady=40)
        main_frame.place(relx=0.5, rely=0.5, anchor='center', width=450, height=480)

        header_frame = tk.Frame(main_frame, bg='#1a237e', padx=20, pady=20)
        header_frame.pack(fill=tk.X, pady=(0, 25), side=tk.TOP)

        tk.Label(header_frame, text="🏥", font=('Segoe UI', 48),
                bg='#1a237e', fg='white').pack()
        tk.Label(header_frame, text="AMAAN", font=('Segoe UI', 24, 'bold'),
                fg='white', bg='#1a237e').pack()
        tk.Label(header_frame, text="Medical Complex", font=('Segoe UI', 12),
                fg='#ffd54f', bg='#1a237e').pack()

        form_frame = tk.Frame(main_frame, bg='white')
        form_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        tk.Label(form_frame, text="👤 Username", font=('Segoe UI', 11, 'bold'),
                bg='white', fg='#333').pack(anchor='w', pady=(0, 5))
        self.username_entry = tk.Entry(form_frame, font=('Segoe UI', 12),
                                       relief=tk.SUNKEN, bd=2, bg='white')
        self.username_entry.pack(fill=tk.X, pady=(0, 15))
        self.username_entry.insert(0, 'admin')
        self.username_entry.focus()

        tk.Label(form_frame, text="🔒 Password", font=('Segoe UI', 11, 'bold'),
                bg='white', fg='#333').pack(anchor='w', pady=(0, 5))
        self.password_entry = tk.Entry(form_frame, font=('Segoe UI', 12),
                                       relief=tk.SUNKEN, bd=2, bg='white', show='●')
        self.password_entry.pack(fill=tk.X, pady=(0, 20))
        self.password_entry.insert(0, 'admin123')

        login_btn = tk.Button(form_frame, text="🔐 LOGIN",
                             command=self.login,
                             bg='#1a237e', fg='white', font=('Segoe UI', 12, 'bold'),
                             relief=tk.RAISED, bd=2, cursor='hand2',
                             padx=20, pady=10)
        login_btn.pack(fill=tk.X, pady=10)

        self.error_label = tk.Label(form_frame, text="", font=('Segoe UI', 9),
                                   fg='red', bg='white')
        self.error_label.pack(pady=5)

        info_frame = tk.Frame(form_frame, bg='#f5f5f5', padx=15, pady=12)
        info_frame.pack(fill=tk.X, pady=10)

        tk.Label(info_frame, text="🔑 Default Login Credentials",
                font=('Segoe UI', 9, 'bold'), bg='#f5f5f5', fg='#333').pack(anchor='w')

        for cred in ['Admin: admin / admin123', 'Reception: reception / rec123',
                     'Doctor: dr_haleem / doc123', 'Pharmacist: pharma / phar123']:
            tk.Label(info_frame, text=cred, font=('Segoe UI', 8),
                    bg='#f5f5f5', fg='#555').pack(anchor='w')

        tk.Label(main_frame, text=f"Version {APP_VERSION}",
                font=('Segoe UI', 8), bg='white', fg='#999').pack(side=tk.BOTTOM, pady=5)

        self.window.bind('<Return>', lambda e: self.login())

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if self.locked_until and datetime.now() < self.locked_until:
            remaining = (self.locked_until - datetime.now()).seconds // 60
            self.error_label.config(text=f"⛔ Locked! Try again in {remaining} min", fg='red')
            return

        if not username or not password:
            self.error_label.config(text="✗ Please enter username and password!", fg='red')
            return

        hashed_password = hashlib.md5(password.encode()).hexdigest()
        self.db.execute("SELECT * FROM users WHERE username=? AND password=? AND is_active=1",
                       (username, hashed_password))
        user = self.db.fetchone()

        if user:
            self.error_label.config(text="✓ Login Successful!", fg='green')
            self.login_attempts = 0
            self.window.after(500, lambda: self.open_main_app(user))
        else:
            self.login_attempts += 1
            if self.login_attempts >= 3:
                self.locked_until = datetime.now() + timedelta(minutes=5)
                self.error_label.config(text="⛔ Too many failed attempts! Locked for 5 minutes", fg='red')
            else:
                self.error_label.config(text=f"✗ Invalid credentials! ({3 - self.login_attempts} attempts left)", fg='red')
            self.password_entry.delete(0, tk.END)
            self.password_entry.focus()

    def open_main_app(self, user):
        try:
            self.window.destroy()
            root = tk.Tk()
            self.main_app = HospitalApp(root, user)
            root.mainloop()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open application: {str(e)}")

# ------------------ MAIN HOSPITAL APP ------------------
class HospitalApp:
    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.user_id, self.username, self.password, self.role, self.full_name = user[:5]

        # Flags to track which tabs are created
        self.has_pharmacy_tab = False
        self.has_reports_tab = False
        self.has_prescription_tab = False

        self.root.title(f"{APP_NAME} - {self.role}: {self.full_name}")
        self.root.geometry("1400x800")
        self.root.configure(bg='#f0f4f8')
        self.root.minsize(1200, 700)

        # Full screen maximize
        try:
            self.root.state('zoomed')
        except:
            self.root.attributes('-zoomed', True)

        self.db = Database()
        self.current_patient_id = None
        self.current_appointment_id = None

        # Store after IDs for cleanup
        self.after_ids = []

        self.get_settings()
        self.setup_ui()
        self.refresh_all()
        self.start_auto_refresh()

        # Cleanup on window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def on_closing(self):
        """Clean up after callbacks on window close"""
        for after_id in self.after_ids:
            try:
                self.root.after_cancel(after_id)
            except:
                pass
        self.root.destroy()

    def get_settings(self):
        self.db.execute("SELECT setting_key, setting_value FROM app_settings")
        settings = self.db.fetchall()
        self.settings = {row[0]: row[1] for row in settings}

    def setup_ui(self):
        # Header
        self.setup_header()

        # Main content area - FIXED: Full notebook with scroll
        self.setup_main_content()

        # Status bar
        self.setup_status_bar()

    def setup_header(self):
        header = tk.Frame(self.root, bg='#1a237e', height=80)
        header.pack(fill=tk.X, side=tk.TOP)
        header.pack_propagate(False)

        left_frame = tk.Frame(header, bg='#1a237e')
        left_frame.pack(side=tk.LEFT, padx=20)

        tk.Label(left_frame, text="🏥 AMAAN", font=('Segoe UI', 24, 'bold'),
                fg='white', bg='#1a237e').pack(side=tk.LEFT)
        tk.Label(left_frame, text="Medical Complex", font=('Segoe UI', 12),
                fg='#ffd54f', bg='#1a237e').pack(side=tk.LEFT, padx=10)

        self.time_label = tk.Label(header, font=('Segoe UI', 12),
                                  fg='white', bg='#1a237e')
        self.time_label.pack(side=tk.LEFT, padx=50)
        self.update_time()

        right_frame = tk.Frame(header, bg='#1a237e')
        right_frame.pack(side=tk.RIGHT, padx=20)

        tk.Label(right_frame, text=f"👤 {self.full_name}", font=('Segoe UI', 12, 'bold'),
                fg='#ffd54f', bg='#1a237e').pack(side=tk.LEFT, padx=10)
        tk.Label(right_frame, text=f"({self.role})", font=('Segoe UI', 10),
                fg='white', bg='#1a237e').pack(side=tk.LEFT, padx=5)

        btn_refresh = tk.Button(right_frame, text="🔄 Refresh",
                               command=self.refresh_all,
                               bg='#4CAF50', fg='white', font=('Segoe UI', 10, 'bold'),
                               relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5)
        btn_refresh.pack(side=tk.LEFT, padx=5)

        btn_logout = tk.Button(right_frame, text="🚪 Logout",
                              command=self.logout,
                              bg='#f44336', fg='white', font=('Segoe UI', 10, 'bold'),
                              relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5)
        btn_logout.pack(side=tk.LEFT, padx=5)

    def setup_main_content(self):
        """Main content with proper scroll support"""
        # Container for notebook and scrollbars
        main_container = tk.Frame(self.root, bg='#f0f4f8')
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Create canvas and scrollbars - RIGHT and BOTTOM
        canvas = tk.Canvas(main_container, highlightthickness=0, bg='#f0f4f8')
        v_scrollbar = tk.Scrollbar(main_container, orient=tk.VERTICAL, command=canvas.yview)
        h_scrollbar = tk.Scrollbar(main_container, orient=tk.HORIZONTAL, command=canvas.xview)

        canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        # Pack scrollbars - RIGHT side and BOTTOM
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Create frame inside canvas
        scrollable_frame = tk.Frame(canvas, bg='#f0f4f8')
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

        # Mouse wheel binding for vertical scroll
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")

        def _on_shift_mousewheel(event):
            canvas.xview_scroll(int(-1*(event.delta/120)), "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Shift-MouseWheel>", _on_shift_mousewheel)

        # Create notebook inside scrollable frame - FULL WIDTH
        self.notebook = ttk.Notebook(scrollable_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Create all tabs
        self.create_dashboard_tab()
        self.create_patient_tab()
        self.create_appointment_tab()

        if self.role in ['Doctor', 'Admin']:
            self.has_prescription_tab = True
            self.create_prescription_tab()

        if self.role in ['Pharmacist', 'Admin']:
            self.has_pharmacy_tab = True
            self.create_pharmacy_tab()

        if self.role == 'Admin':
            self.has_reports_tab = True
            self.create_reports_tab()
            self.create_user_management_tab()
            self.create_settings_tab()

    def setup_status_bar(self):
        status = tk.Frame(self.root, bg='#e0e0e0', height=30)
        status.pack(side=tk.BOTTOM, fill=tk.X)
        status.pack_propagate(False)

        self.status_label = tk.Label(status, text="✅ System Ready",
                                    font=('Segoe UI', 9), bg='#e0e0e0', anchor='w')
        self.status_label.pack(side=tk.LEFT, padx=10)

        self.stats_label = tk.Label(status, text="", font=('Segoe UI', 9),
                                   bg='#e0e0e0', anchor='e')
        self.stats_label.pack(side=tk.RIGHT, padx=10)
        self.update_status_stats()

    def update_time(self):
        try:
            now = datetime.now().strftime("%A, %d-%b-%Y %I:%M:%S %p")
            if hasattr(self, 'time_label'):
                self.time_label.config(text=now)
            after_id = self.root.after(1000, self.update_time)
            self.after_ids.append(after_id)
        except:
            pass

    def update_status_stats(self):
        try:
            if not hasattr(self, 'stats_label') or not self.stats_label.winfo_exists():
                return
            today = datetime.now().strftime("%Y-%m-%d")
            self.db.execute("SELECT COUNT(*) FROM appointments WHERE date=?", (today,))
            total = self.db.fetchone()[0] or 0
            self.db.execute("SELECT COUNT(*) FROM appointments WHERE date=? AND status='Pending'", (today,))
            pending = self.db.fetchone()[0] or 0
            self.stats_label.config(text=f"📊 Today: {total} patients | Pending: {pending}")
            after_id = self.root.after(30000, self.update_status_stats)
            self.after_ids.append(after_id)
        except:
            pass

    def start_auto_refresh(self):
        try:
            self.refresh_all()
            after_id = self.root.after(60000, self.start_auto_refresh)
            self.after_ids.append(after_id)
        except:
            pass

    # ------------------ DASHBOARD TAB ------------------
    def create_dashboard_tab(self):
        tab = tk.Frame(self.notebook, bg='#f0f4f8')
        self.notebook.add(tab, text="📊 Dashboard")

        # Scrollable frame inside tab
        tab_canvas = tk.Canvas(tab, highlightthickness=0, bg='#f0f4f8')
        tab_v_scroll = tk.Scrollbar(tab, orient=tk.VERTICAL, command=tab_canvas.yview)
        tab_h_scroll = tk.Scrollbar(tab, orient=tk.HORIZONTAL, command=tab_canvas.xview)

        tab_canvas.configure(yscrollcommand=tab_v_scroll.set, xscrollcommand=tab_h_scroll.set)

        tab_v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        tab_h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        tab_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        content = tk.Frame(tab_canvas, bg='#f0f4f8')
        content.bind("<Configure>", lambda e: tab_canvas.configure(scrollregion=tab_canvas.bbox("all")))
        tab_canvas.create_window((0, 0), window=content, anchor="nw")

        # Statistics Cards
        self.create_stats_cards(content)
        self.create_charts_area(content)

    def create_stats_cards(self, parent):
        cards_frame = tk.Frame(parent, bg='#f0f4f8')
        cards_frame.pack(fill=tk.X, padx=20, pady=20)

        today = datetime.now().strftime("%Y-%m-%d")

        self.db.execute("SELECT COUNT(*) FROM appointments WHERE date=?", (today,))
        today_patients = self.db.fetchone()[0] or 0

        self.db.execute("SELECT COUNT(*) FROM patients")
        total_patients = self.db.fetchone()[0] or 0

        self.db.execute("SELECT SUM(fee) FROM appointments WHERE date=?", (today,))
        today_fee = self.db.fetchone()[0] or 0

        self.db.execute("SELECT SUM(total_price) FROM pharmacy_bills WHERE date LIKE ?", (today+'%',))
        today_pharma = self.db.fetchone()[0] or 0

        stats = [
            ('👥 Today\'s Patients', str(today_patients), '#2196F3'),
            ('📋 Total Patients', str(total_patients), '#4CAF50'),
            ('💰 Today\'s Revenue', f'Rs. {today_fee + today_pharma:,}', '#FF9800'),
            ('💊 Pharmacy Sales', f'Rs. {today_pharma:,}', '#9C27B0'),
        ]

        for i, (title, value, color) in enumerate(stats):
            card = tk.Frame(cards_frame, bg=color, padx=30, pady=25, relief=tk.RAISED, bd=2)
            card.grid(row=0, column=i, padx=10, sticky='ew')

            tk.Label(card, text=title, font=('Segoe UI', 12),
                    fg='white', bg=color).pack(anchor='w')
            tk.Label(card, text=value, font=('Segoe UI', 32, 'bold'),
                    fg='white', bg=color).pack(anchor='w')

        for i in range(len(stats)):
            cards_frame.grid_columnconfigure(i, weight=1)

    def create_charts_area(self, parent):
        chart_frame = tk.Frame(parent, bg='#f0f4f8')
        chart_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Left
        left_frame = tk.LabelFrame(chart_frame, text="📈 Weekly Statistics",
                                  font=('Segoe UI', 12, 'bold'),
                                  bg='#f0f4f8', padx=15, pady=15)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        week_stats = scrolledtext.ScrolledText(left_frame, font=('Courier New', 10),
                                               height=10, bg='white')
        week_stats.pack(fill=tk.BOTH, expand=True)

        today = datetime.now()
        for i in range(7):
            date = today - timedelta(days=6-i)
            date_str = date.strftime("%Y-%m-%d")
            self.db.execute("SELECT COUNT(*) FROM appointments WHERE date=?", (date_str,))
            count = self.db.fetchone()[0] or 0
            bar = "█" * min(count, 20)
            week_stats.insert(tk.END, f"{date.strftime('%a %d'):<10} {bar} {count}\n")
        week_stats.config(state='disabled')

        # Right
        right_frame = tk.LabelFrame(chart_frame, text="🔄 Recent Activity",
                                   font=('Segoe UI', 12, 'bold'),
                                   bg='#f0f4f8', padx=15, pady=15)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        activity_text = scrolledtext.ScrolledText(right_frame, font=('Segoe UI', 10),
                                                  height=10, bg='white')
        activity_text.pack(fill=tk.BOTH, expand=True)

        self.db.execute("""
            SELECT p.name, a.doctor, a.time_slot, a.status 
            FROM appointments a 
            JOIN patients p ON a.patient_id = p.id 
            WHERE a.date = ?
            ORDER BY a.id DESC LIMIT 20
        """, (datetime.now().strftime("%Y-%m-%d"),))

        for row in self.db.fetchall():
            icon = "✅" if row[3] == 'Completed' else "⏳" if row[3] == 'Pending' else "✔️"
            activity_text.insert(tk.END, f"{icon} {row[0]} → {row[1]} at {row[2]}\n")
        activity_text.config(state='disabled')

    # ------------------ PATIENT TAB ------------------
    def create_patient_tab(self):
        tab = tk.Frame(self.notebook, bg='#f0f4f8')
        self.notebook.add(tab, text="📋 Patients")

        # Main container with scroll
        main_frame = tk.Frame(tab, bg='#f0f4f8')
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Left: Registration form
        left_frame = tk.LabelFrame(main_frame, text="Patient Registration",
                                  font=('Segoe UI', 12, 'bold'),
                                  bg='#f0f4f8', padx=20, pady=20)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        # Form fields
        fields = [
            ('Full Name *', 'name_entry'),
            ('Phone *', 'phone_entry'),
            ('Age', 'age_entry'),
            ('Gender', 'gender_combo'),
            ('Blood Group', 'blood_combo'),
            ('Address', 'address_entry'),
            ('City', 'city_entry'),
        ]

        self.patient_entries = {}
        row = 0
        for label, key in fields:
            tk.Label(left_frame, text=label, font=('Segoe UI', 10, 'bold'),
                    bg='#f0f4f8').grid(row=row, column=0, sticky='w', pady=5)

            if 'Gender' in label:
                self.patient_entries[key] = ttk.Combobox(left_frame,
                                                         values=['Male', 'Female', 'Other'],
                                                         font=('Segoe UI', 10), width=25)
                self.patient_entries[key].grid(row=row, column=1, pady=5, padx=5)
            elif 'Blood' in label:
                self.patient_entries[key] = ttk.Combobox(left_frame,
                                                         values=['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'],
                                                         font=('Segoe UI', 10), width=25)
                self.patient_entries[key].grid(row=row, column=1, pady=5, padx=5)
            else:
                self.patient_entries[key] = tk.Entry(left_frame, font=('Segoe UI', 10),
                                                      relief=tk.SUNKEN, bd=2, width=27)
                self.patient_entries[key].grid(row=row, column=1, pady=5, padx=5)
            row += 1

        # Buttons
        btn_frame = tk.Frame(left_frame, bg='#f0f4f8')
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)

        tk.Button(btn_frame, text="➕ Register", command=self.register_patient,
                 bg='#4CAF50', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5).pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="🔍 Search", command=self.search_patient,
                 bg='#2196F3', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5).pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="🔄 Clear", command=self.clear_patient_form,
                 bg='#FF9800', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5).pack(side=tk.LEFT, padx=5)

        # Right: Patient list with scroll
        right_frame = tk.LabelFrame(main_frame, text="Patient Records",
                                   font=('Segoe UI', 12, 'bold'),
                                   bg='#f0f4f8', padx=10, pady=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Search bar
        search_frame = tk.Frame(right_frame, bg='#f0f4f8')
        search_frame.pack(fill=tk.X, pady=5)

        tk.Label(search_frame, text="🔍 Search:", font=('Segoe UI', 10),
                bg='#f0f4f8').pack(side=tk.LEFT, padx=5)
        self.search_entry = tk.Entry(search_frame, font=('Segoe UI', 10),
                                     relief=tk.SUNKEN, bd=2)
        self.search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.search_entry.bind('<KeyRelease>', lambda e: self.filter_patients())

        # Treeview with scrollbars
        tree_container = tk.Frame(right_frame, bg='#f0f4f8')
        tree_container.pack(fill=tk.BOTH, expand=True)

        columns = ('ID', 'Name', 'Phone', 'Age', 'Gender', 'Blood Group', 'Reg Date')
        self.patient_tree = ttk.Treeview(tree_container, columns=columns, show='headings', height=15)

        for col in columns:
            self.patient_tree.heading(col, text=col)
            self.patient_tree.column(col, width=110)

        # Scrollbars
        v_scroll = ttk.Scrollbar(tree_container, orient='vertical', command=self.patient_tree.yview)
        h_scroll = ttk.Scrollbar(tree_container, orient='horizontal', command=self.patient_tree.xview)
        self.patient_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.patient_tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')

        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)

        self.patient_tree.bind('<<TreeviewSelect>>', self.on_patient_select)

    # ------------------ APPOINTMENT TAB ------------------
    def create_appointment_tab(self):
        tab = tk.Frame(self.notebook, bg='#f0f4f8')
        self.notebook.add(tab, text="📅 Appointments")

        # Main container
        main_frame = tk.Frame(tab, bg='#f0f4f8')
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Left: Appointment form
        left_frame = tk.LabelFrame(main_frame, text="Schedule Appointment",
                                  font=('Segoe UI', 12, 'bold'),
                                  bg='#f0f4f8', padx=20, pady=20)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        tk.Label(left_frame, text="Patient *", font=('Segoe UI', 10, 'bold'),
                bg='#f0f4f8').grid(row=0, column=0, sticky='w', pady=5)
        self.app_patient_combo = ttk.Combobox(left_frame, font=('Segoe UI', 10), width=27)
        self.app_patient_combo.grid(row=0, column=1, pady=5)
        self.load_patient_combo()

        tk.Label(left_frame, text="Doctor *", font=('Segoe UI', 10, 'bold'),
                bg='#f0f4f8').grid(row=1, column=0, sticky='w', pady=5)
        self.app_doctor_combo = ttk.Combobox(left_frame, values=list(DOCTORS.keys()), font=('Segoe UI', 10), width=27)
        self.app_doctor_combo.grid(row=1, column=1, pady=5)
        self.app_doctor_combo.bind('<<ComboboxSelected>>', self.update_fee)

        tk.Label(left_frame, text="Fee (Rs)", font=('Segoe UI', 10, 'bold'),
                bg='#f0f4f8').grid(row=2, column=0, sticky='w', pady=5)
        self.fee_label = tk.Label(left_frame, text="0", font=('Segoe UI', 14, 'bold'),
                                 fg='#1a237e', bg='#f0f4f8')
        self.fee_label.grid(row=2, column=1, sticky='w', pady=5)

        tk.Label(left_frame, text="Time Slot *", font=('Segoe UI', 10, 'bold'),
                bg='#f0f4f8').grid(row=3, column=0, sticky='w', pady=5)
        self.app_time_combo = ttk.Combobox(left_frame, values=TIME_SLOTS, font=('Segoe UI', 10), width=27)
        self.app_time_combo.grid(row=3, column=1, pady=5)

        tk.Label(left_frame, text="Status", font=('Segoe UI', 10, 'bold'),
                bg='#f0f4f8').grid(row=4, column=0, sticky='w', pady=5)
        self.app_status_combo = ttk.Combobox(left_frame,
                                              values=['Pending', 'Checked-In', 'Completed', 'Cancelled'],
                                              font=('Segoe UI', 10), width=27)
        self.app_status_combo.grid(row=4, column=1, pady=5)
        self.app_status_combo.set('Pending')

        tk.Label(left_frame, text="Notes", font=('Segoe UI', 10, 'bold'),
                bg='#f0f4f8').grid(row=5, column=0, sticky='w', pady=5)
        self.app_notes = tk.Entry(left_frame, font=('Segoe UI', 10),
                                  relief=tk.SUNKEN, bd=2, width=27)
        self.app_notes.grid(row=5, column=1, pady=5)

        # Buttons
        btn_frame = tk.Frame(left_frame, bg='#f0f4f8')
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)

        tk.Button(btn_frame, text="📌 Create", command=self.create_appointment,
                 bg='#4CAF50', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=12, pady=5).pack(side=tk.LEFT, padx=3)

        tk.Button(btn_frame, text="✅ Check-In", command=self.check_in_patient,
                 bg='#2196F3', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=12, pady=5).pack(side=tk.LEFT, padx=3)

        tk.Button(btn_frame, text="🖨️ Print", command=self.print_slip,
                 bg='#FF9800', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=12, pady=5).pack(side=tk.LEFT, padx=3)

        tk.Button(btn_frame, text="🗑️ Cancel", command=self.cancel_appointment,
                 bg='#f44336', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=12, pady=5).pack(side=tk.LEFT, padx=3)

        # Right: Appointment list with scroll
        right_frame = tk.LabelFrame(main_frame, text="Today's Appointments",
                                   font=('Segoe UI', 12, 'bold'),
                                   bg='#f0f4f8', padx=10, pady=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        tree_container = tk.Frame(right_frame, bg='#f0f4f8')
        tree_container.pack(fill=tk.BOTH, expand=True)

        columns = ('ID', 'Patient', 'Doctor', 'Token', 'Time', 'Status')
        self.appointment_tree = ttk.Treeview(tree_container, columns=columns, show='headings', height=15)

        for col in columns:
            self.appointment_tree.heading(col, text=col)
            self.appointment_tree.column(col, width=120)

        v_scroll = ttk.Scrollbar(tree_container, orient='vertical', command=self.appointment_tree.yview)
        h_scroll = ttk.Scrollbar(tree_container, orient='horizontal', command=self.appointment_tree.xview)
        self.appointment_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.appointment_tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')

        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)

        self.appointment_tree.bind('<<TreeviewSelect>>', self.on_appointment_select)

    # ------------------ PRESCRIPTION TAB ------------------
    def create_prescription_tab(self):
        tab = tk.Frame(self.notebook, bg='#f0f4f8')
        self.notebook.add(tab, text="💊 Prescription")

        main_frame = tk.Frame(tab, bg='#f0f4f8', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Top: Patient selection
        top_frame = tk.LabelFrame(main_frame, text="Select Patient",
                                 font=('Segoe UI', 11, 'bold'),
                                 bg='#f0f4f8', padx=10, pady=10)
        top_frame.pack(fill=tk.X, pady=5)

        tk.Label(top_frame, text="Patient:", font=('Segoe UI', 10),
                bg='#f0f4f8').pack(side=tk.LEFT, padx=5)
        self.pres_patient_combo = ttk.Combobox(top_frame, font=('Segoe UI', 10), width=40)
        self.pres_patient_combo.pack(side=tk.LEFT, padx=5)
        self.load_patient_combo(self.pres_patient_combo)

        tk.Button(top_frame, text="📋 Load Details", command=self.load_prescription_patient,
                 bg='#2196F3', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5).pack(side=tk.LEFT, padx=10)

        # Middle: Prescription form
        mid_frame = tk.LabelFrame(main_frame, text="Doctor's Prescription",
                                 font=('Segoe UI', 11, 'bold'),
                                 bg='#f0f4f8', padx=10, pady=10)
        mid_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.pres_info_label = tk.Label(mid_frame, text="Patient: -- | Age: -- | Gender: -- | Doctor: --",
                                       font=('Segoe UI', 10, 'bold'), fg='#1a237e', bg='#f0f4f8')
        self.pres_info_label.pack(anchor='w', pady=5)

        tk.Label(mid_frame, text="📋 Diagnosis:", font=('Segoe UI', 10),
                bg='#f0f4f8').pack(anchor='w')
        self.diagnosis_entry = tk.Text(mid_frame, height=3, font=('Segoe UI', 10),
                                      width=80, relief=tk.SUNKEN, bd=2)
        self.diagnosis_entry.pack(fill=tk.X, pady=5)

        tk.Label(mid_frame, text="💊 Medicines (comma separated):", font=('Segoe UI', 10),
                bg='#f0f4f8').pack(anchor='w')
        self.medicines_entry = tk.Text(mid_frame, height=3, font=('Segoe UI', 10),
                                      width=80, relief=tk.SUNKEN, bd=2)
        self.medicines_entry.pack(fill=tk.X, pady=5)

        tk.Label(mid_frame, text="🔬 Tests (comma separated):", font=('Segoe UI', 10),
                bg='#f0f4f8').pack(anchor='w')
        self.tests_entry = tk.Text(mid_frame, height=3, font=('Segoe UI', 10),
                                  width=80, relief=tk.SUNKEN, bd=2)
        self.tests_entry.pack(fill=tk.X, pady=5)

        tk.Label(mid_frame, text="📝 Advice:", font=('Segoe UI', 10),
                bg='#f0f4f8').pack(anchor='w')
        self.advice_entry = tk.Text(mid_frame, height=3, font=('Segoe UI', 10),
                                   width=80, relief=tk.SUNKEN, bd=2)
        self.advice_entry.pack(fill=tk.X, pady=5)

        # Buttons
        btn_frame = tk.Frame(mid_frame, bg='#f0f4f8')
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="💾 Save Prescription", command=self.save_prescription,
                 bg='#4CAF50', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5).pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="🖨️ Print Prescription", command=self.print_prescription,
                 bg='#FF9800', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5).pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="📋 View History", command=self.view_prescription_history,
                 bg='#9C27B0', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5).pack(side=tk.LEFT, padx=5)

    # ------------------ PHARMACY TAB ------------------
    def create_pharmacy_tab(self):
        tab = tk.Frame(self.notebook, bg='#f0f4f8')
        self.notebook.add(tab, text="💊 Pharmacy")

        main_frame = tk.Frame(tab, bg='#f0f4f8', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Top: Add Medicine
        top_frame = tk.LabelFrame(main_frame, text="Add Medicine",
                                 font=('Segoe UI', 12, 'bold'),
                                 bg='#f0f4f8', padx=20, pady=20)
        top_frame.pack(fill=tk.X, pady=5)

        fields = [
            ('Medicine Name *', 'med_name'),
            ('Category', 'med_category'),
            ('Company', 'med_company'),
            ('Quantity *', 'med_qty'),
            ('Price *', 'med_price'),
            ('Expiry', 'med_expiry'),
        ]

        self.med_entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(top_frame, text=label, font=('Segoe UI', 10, 'bold'),
                    bg='#f0f4f8').grid(row=0, column=i*2, sticky='w', pady=5, padx=5)
            self.med_entries[key] = tk.Entry(top_frame, font=('Segoe UI', 10),
                                             relief=tk.SUNKEN, bd=2, width=15)
            self.med_entries[key].grid(row=0, column=i*2+1, pady=5, padx=5)

        tk.Button(top_frame, text="➕ Add Medicine", command=self.add_medicine,
                 bg='#4CAF50', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5).grid(row=1, column=0, columnspan=12, pady=10)

        # Middle: Medicine List
        mid_frame = tk.LabelFrame(main_frame, text="Inventory",
                                 font=('Segoe UI', 12, 'bold'),
                                 bg='#f0f4f8', padx=10, pady=10)
        mid_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        tree_container = tk.Frame(mid_frame, bg='#f0f4f8')
        tree_container.pack(fill=tk.BOTH, expand=True)

        columns = ('ID', 'Name', 'Company', 'Qty', 'Price', 'Expiry')
        self.med_tree = ttk.Treeview(tree_container, columns=columns, show='headings', height=8)

        for col in columns:
            self.med_tree.heading(col, text=col)
            self.med_tree.column(col, width=120)

        v_scroll = ttk.Scrollbar(tree_container, orient='vertical', command=self.med_tree.yview)
        h_scroll = ttk.Scrollbar(tree_container, orient='horizontal', command=self.med_tree.xview)
        self.med_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.med_tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')

        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)

        # Bottom: Sell Medicine
        bottom_frame = tk.LabelFrame(main_frame, text="Sell Medicine",
                                    font=('Segoe UI', 12, 'bold'),
                                    bg='#f0f4f8', padx=20, pady=20)
        bottom_frame.pack(fill=tk.X, pady=5)

        tk.Label(bottom_frame, text="Patient ID:", font=('Segoe UI', 10, 'bold'),
                bg='#f0f4f8').grid(row=0, column=0, padx=5, pady=5)
        self.sell_patient_id = tk.Entry(bottom_frame, font=('Segoe UI', 10),
                                        relief=tk.SUNKEN, bd=2, width=15)
        self.sell_patient_id.grid(row=0, column=1, padx=5)

        tk.Label(bottom_frame, text="Medicine ID:", font=('Segoe UI', 10, 'bold'),
                bg='#f0f4f8').grid(row=0, column=2, padx=5, pady=5)
        self.sell_med_id = tk.Entry(bottom_frame, font=('Segoe UI', 10),
                                    relief=tk.SUNKEN, bd=2, width=15)
        self.sell_med_id.grid(row=0, column=3, padx=5)

        tk.Label(bottom_frame, text="Quantity:", font=('Segoe UI', 10, 'bold'),
                bg='#f0f4f8').grid(row=0, column=4, padx=5, pady=5)
        self.sell_qty = tk.Entry(bottom_frame, font=('Segoe UI', 10),
                                 relief=tk.SUNKEN, bd=2, width=10)
        self.sell_qty.grid(row=0, column=5, padx=5)
        self.sell_qty.insert(0, '1')

        tk.Button(bottom_frame, text="💲 Sell & Generate Bill", command=self.sell_medicine,
                 bg='#FF9800', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5).grid(row=1, column=0, columnspan=6, pady=10)

    # ------------------ REPORTS TAB ------------------
    def create_reports_tab(self):
        tab = tk.Frame(self.notebook, bg='#f0f4f8')
        self.notebook.add(tab, text="📊 Reports")

        main_frame = tk.Frame(tab, bg='#f0f4f8', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Button bar
        btn_frame = tk.Frame(main_frame, bg='#f0f4f8')
        btn_frame.pack(fill=tk.X, pady=10)

        buttons = [
            ('🔄 Daily Report', self.update_daily_report, '#9C27B0'),
            ('📅 Date Wise', self.date_wise_report, '#2196F3'),
            ('📈 Doctor Performance', self.doctor_performance, '#4CAF50'),
            ('💊 Pharmacy Report', self.pharmacy_report, '#FF9800'),
            ('📋 Patient History', self.patient_history_report, '#E91E63'),
            ('💰 Financial Report', self.financial_report, '#00BCD4'),
            ('📊 Export Report', self.export_report, '#795548'),
        ]

        for text, command, color in buttons:
            tk.Button(btn_frame, text=text, command=command,
                     bg=color, fg='white', font=('Segoe UI', 10, 'bold'),
                     relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5).pack(side=tk.LEFT, padx=5)

        # Report display with scroll
        self.report_text = scrolledtext.ScrolledText(main_frame,
                                                    font=('Courier New', 10),
                                                    height=25, bg='white')
        self.report_text.pack(fill=tk.BOTH, expand=True, pady=10)

        self.update_daily_report()

    # ------------------ SETTINGS TAB ------------------
    def create_settings_tab(self):
        tab = tk.Frame(self.notebook, bg='#f0f4f8')
        self.notebook.add(tab, text="⚙️ Settings")

        main_frame = tk.Frame(tab, bg='#f0f4f8', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        sys_frame = tk.LabelFrame(main_frame, text="System Settings",
                                 font=('Segoe UI', 12, 'bold'),
                                 bg='#f0f4f8', padx=20, pady=20)
        sys_frame.pack(fill=tk.X, pady=10)

        settings = [
            ('Hospital Name', 'hospital_name', HOSPITAL_NAME),
            ('Hospital Address', 'hospital_address', HOSPITAL_ADDRESS),
            ('Hospital Phone', 'hospital_phone', HOSPITAL_PHONE),
            ('Hospital Email', 'hospital_email', HOSPITAL_EMAIL),
            ('Appointment Duration (min)', 'time_slot_duration', '15'),
        ]

        self.setting_entries = {}
        for i, (label, key, default) in enumerate(settings):
            tk.Label(sys_frame, text=label, font=('Segoe UI', 10),
                    bg='#f0f4f8').grid(row=i, column=0, sticky='w', pady=5, padx=10)

            entry = tk.Entry(sys_frame, font=('Segoe UI', 10),
                             relief=tk.SUNKEN, bd=2, width=40)
            entry.grid(row=i, column=1, pady=5, padx=10, sticky='ew')

            value = self.settings.get(key, default)
            entry.delete(0, tk.END)
            entry.insert(0, value)
            self.setting_entries[key] = entry

        tk.Button(sys_frame, text="💾 Save Settings", command=self.save_settings,
                 bg='#4CAF50', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5).grid(row=len(settings), column=0, columnspan=2, pady=20)

        sys_frame.grid_columnconfigure(1, weight=1)

    # ------------------ USER MANAGEMENT TAB ------------------
    def create_user_management_tab(self):
        tab = tk.Frame(self.notebook, bg='#f0f4f8')
        self.notebook.add(tab, text="👥 Users")

        main_frame = tk.Frame(tab, bg='#f0f4f8', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Add user form
        form_frame = tk.LabelFrame(main_frame, text="Add User",
                                  font=('Segoe UI', 11, 'bold'),
                                  bg='#f0f4f8', padx=20, pady=20)
        form_frame.pack(fill=tk.X, pady=10)

        fields = [
            ('Full Name *', 'user_name'),
            ('Username *', 'user_username'),
            ('Password *', 'user_password'),
            ('Role *', 'user_role'),
            ('Email', 'user_email'),
            ('Phone', 'user_phone'),
        ]

        self.user_entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(form_frame, text=label, font=('Segoe UI', 10),
                    bg='#f0f4f8').grid(row=i//3, column=(i%3)*2, sticky='w', pady=5, padx=10)

            if 'Role' in label:
                entry = ttk.Combobox(form_frame, values=['Admin', 'Receptionist', 'Doctor', 'Pharmacist'],
                                     font=('Segoe UI', 10), width=20)
                entry.grid(row=i//3, column=(i%3)*2+1, pady=5, padx=10, sticky='ew')
            elif 'Password' in label:
                entry = tk.Entry(form_frame, font=('Segoe UI', 10),
                                 relief=tk.SUNKEN, bd=2, width=20, show='●')
                entry.grid(row=i//3, column=(i%3)*2+1, pady=5, padx=10, sticky='ew')
            else:
                entry = tk.Entry(form_frame, font=('Segoe UI', 10),
                                 relief=tk.SUNKEN, bd=2, width=20)
                entry.grid(row=i//3, column=(i%3)*2+1, pady=5, padx=10, sticky='ew')

            self.user_entries[key] = entry

        tk.Button(form_frame, text="➕ Add User", command=self.add_user,
                 bg='#4CAF50', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.RAISED, bd=2, cursor='hand2', padx=15, pady=5).grid(row=2, column=0, columnspan=6, pady=15)

        # User list
        list_frame = tk.LabelFrame(main_frame, text="User List",
                                  font=('Segoe UI', 11, 'bold'),
                                  bg='#f0f4f8', padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        tree_container = tk.Frame(list_frame, bg='#f0f4f8')
        tree_container.pack(fill=tk.BOTH, expand=True)

        columns = ('ID', 'Full Name', 'Username', 'Role', 'Email', 'Phone', 'Status')
        self.user_tree = ttk.Treeview(tree_container, columns=columns, show='headings', height=8)

        for col in columns:
            self.user_tree.heading(col, text=col)
            self.user_tree.column(col, width=140)

        v_scroll = ttk.Scrollbar(tree_container, orient='vertical', command=self.user_tree.yview)
        h_scroll = ttk.Scrollbar(tree_container, orient='horizontal', command=self.user_tree.xview)
        self.user_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.user_tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')

        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)

        self.refresh_users()

    # ------------------ CORE FUNCTIONS ------------------

    def register_patient(self):
        name = self.patient_entries['name_entry'].get().strip()
        phone = self.patient_entries['phone_entry'].get().strip()
        age = self.patient_entries['age_entry'].get().strip()
        gender = self.patient_entries['gender_combo'].get()
        blood = self.patient_entries['blood_combo'].get()
        address = self.patient_entries['address_entry'].get().strip()
        city = self.patient_entries['city_entry'].get().strip()

        if not name or not phone:
            messagebox.showerror("Error", "Name and Phone are required!")
            return

        try:
            age = int(age) if age else 0
        except ValueError:
            age = 0

        now = datetime.now().isoformat()
        self.db.execute("""
            INSERT INTO patients 
            (name, phone, age, gender, address, city, blood_group, reg_date, updated_at) 
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (name, phone, age, gender, address, city, blood, now, now))
        self.db.commit()

        patient_id = self.db.lastrowid()
        messagebox.showinfo("Success", f"✅ Patient Registered!\nID: {patient_id}\nName: {name}")

        self.clear_patient_form()
        self.refresh_all()
        self.status_label.config(text=f"✅ Patient {name} registered (ID: {patient_id})")

    def search_patient(self):
        search_term = self.patient_entries['phone_entry'].get().strip()
        if not search_term:
            messagebox.showerror("Error", "Enter phone number or name to search")
            return

        self.db.execute("""
            SELECT * FROM patients 
            WHERE phone LIKE ? OR name LIKE ? 
            ORDER BY id DESC
        """, (f'%{search_term}%', f'%{search_term}%'))
        results = self.db.fetchall()

        if results:
            for item in self.patient_tree.get_children():
                self.patient_tree.delete(item)
            for row in results:
                self.patient_tree.insert('', tk.END, values=(row['id'], row['name'], row['phone'],
                                                            row['age'], row['gender'], row['blood_group'], row['reg_date']))
            messagebox.showinfo("Search Results", f"Found {len(results)} patient(s)")
        else:
            messagebox.showinfo("Not Found", "No patient found")

    def clear_patient_form(self):
        for key in self.patient_entries:
            if 'combo' in key:
                self.patient_entries[key].set('')
            else:
                self.patient_entries[key].delete(0, tk.END)

    def refresh_patients(self):
        for item in self.patient_tree.get_children():
            self.patient_tree.delete(item)

        self.db.execute("SELECT id, name, phone, age, gender, blood_group, reg_date FROM patients ORDER BY id DESC LIMIT 100")
        for row in self.db.fetchall():
            self.patient_tree.insert('', tk.END, values=(row['id'], row['name'], row['phone'],
                                                        row['age'], row['gender'], row['blood_group'], row['reg_date']))

    def filter_patients(self):
        search = self.search_entry.get().lower()
        self.refresh_patients()
        if search:
            for item in self.patient_tree.get_children():
                values = self.patient_tree.item(item)['values']
                if not any(search in str(v).lower() for v in values):
                    self.patient_tree.delete(item)

    def on_patient_select(self, event):
        selection = self.patient_tree.selection()
        if selection:
            values = self.patient_tree.item(selection[0])['values']
            if values:
                self.current_patient_id = values[0]
                self.patient_entries['name_entry'].delete(0, tk.END)
                self.patient_entries['name_entry'].insert(0, values[1] if len(values) > 1 else '')
                self.patient_entries['phone_entry'].delete(0, tk.END)
                self.patient_entries['phone_entry'].insert(0, values[2] if len(values) > 2 else '')
                self.patient_entries['age_entry'].delete(0, tk.END)
                self.patient_entries['age_entry'].insert(0, values[3] if len(values) > 3 else '')
                self.patient_entries['gender_combo'].set(values[4] if len(values) > 4 else '')
                self.patient_entries['blood_combo'].set(values[5] if len(values) > 5 else '')
                self.patient_entries['address_entry'].delete(0, tk.END)
                self.patient_entries['address_entry'].insert(0, values[6] if len(values) > 6 else '')

    def load_patient_combo(self, combo=None):
        if combo is None:
            combo = getattr(self, 'app_patient_combo', None)
        if combo:
            self.db.execute("SELECT id, name, phone FROM patients ORDER BY id DESC LIMIT 100")
            patients = self.db.fetchall()
            combo['values'] = [f"{p['id']} - {p['name']} ({p['phone']})" for p in patients]

    def update_fee(self, event=None):
        doctor = self.app_doctor_combo.get()
        if doctor in DOCTORS:
            self.fee_label.config(text=f"Rs. {DOCTORS[doctor]['fee']}")

    def create_appointment(self):
        patient_str = self.app_patient_combo.get()
        doctor = self.app_doctor_combo.get()
        time_slot = self.app_time_combo.get()
        status = self.app_status_combo.get()
        notes = self.app_notes.get()

        if not patient_str or not doctor or not time_slot:
            messagebox.showerror("Error", "Please fill all required fields!")
            return

        try:
            patient_id = int(patient_str.split(' - ')[0])
        except ValueError:
            messagebox.showerror("Error", "Invalid patient selection!")
            return

        today = datetime.now().strftime("%Y-%m-%d")

        self.db.execute("SELECT MAX(token_no) FROM appointments WHERE date=?", (today,))
        last_token = self.db.fetchone()[0]
        token = (last_token + 1) if last_token else 1

        fee = DOCTORS.get(doctor, {}).get('fee', 0)

        self.db.execute("""
            INSERT INTO appointments 
            (patient_id, doctor, fee, token_no, date, time_slot, status, notes) 
            VALUES (?,?,?,?,?,?,?,?)
        """, (patient_id, doctor, fee, token, today, time_slot, status, notes))
        self.db.commit()

        appointment_id = self.db.lastrowid()
        self.current_appointment_id = appointment_id

        messagebox.showinfo("Success", f"✅ Appointment Created!\nToken: {token}\nDoctor: {doctor}\nTime: {time_slot}")
        self.refresh_all()
        self.status_label.config(text=f"✅ Appointment created - Token #{token}")
        self.print_slip()

    def check_in_patient(self):
        selection = self.appointment_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Select an appointment!")
            return

        values = self.appointment_tree.item(selection[0])['values']
        appointment_id = values[0]

        current_time = datetime.now().strftime("%H:%M")
        self.db.execute("UPDATE appointments SET status='Checked-In', check_in=? WHERE id=?",
                       (current_time, appointment_id))
        self.db.commit()

        messagebox.showinfo("Success", f"✅ Patient Checked-In at {current_time}")
        self.refresh_all()
        self.status_label.config(text=f"✅ Checked-in at {current_time}")

    def cancel_appointment(self):
        selection = self.appointment_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Select an appointment!")
            return

        if not messagebox.askyesno("Confirm", "Are you sure you want to cancel this appointment?"):
            return

        values = self.appointment_tree.item(selection[0])['values']
        appointment_id = values[0]

        self.db.execute("UPDATE appointments SET status='Cancelled' WHERE id=?", (appointment_id,))
        self.db.commit()

        messagebox.showinfo("Success", "✅ Appointment cancelled")
        self.refresh_all()

    def print_slip(self):
        if not self.current_appointment_id:
            self.db.execute("SELECT id FROM appointments ORDER BY id DESC LIMIT 1")
            result = self.db.fetchone()
            if result:
                self.current_appointment_id = result[0]
            else:
                messagebox.showerror("Error", "No appointment to print!")
                return

        self.db.execute("""
            SELECT a.id, p.name, p.phone, p.age, p.gender, a.doctor, a.token_no, a.fee, a.time_slot, a.date, a.notes 
            FROM appointments a 
            JOIN patients p ON a.patient_id = p.id 
            WHERE a.id=?
        """, (self.current_appointment_id,))

        data = self.db.fetchone()
        if data:
            slip = f"""
╔══════════════════════════════════════════════════════════════╗
║                  🏥 {HOSPITAL_NAME}                        ║
║                  📋 APPOINTMENT SLIP                       ║
╠══════════════════════════════════════════════════════════════╣
║  Token #: {data['token_no']}                Date: {data['date']}        ║
║  Time: {data['time_slot']}                                          ║
║                                                            ║
║  👤 Patient: {data['name']}                                    ║
║  📱 Phone: {data['phone']}              Age: {data['age']}          ║
║  Gender: {data['gender']}                                        ║
║                                                            ║
║  👨‍⚕️ Doctor: {data['doctor']}                                    ║
║  💰 Fee: Rs. {data['fee']}                                    ║
║                                                            ║
║  📝 Notes: {data['notes'] if data['notes'] else 'None'}             ║
║                                                            ║
║  📌 Please arrive 15 minutes before appointment.           ║
╠══════════════════════════════════════════════════════════════╣
║              Thank you for choosing AMAAN!                  ║
╚══════════════════════════════════════════════════════════════╝
            """

            messagebox.showinfo("Appointment Slip", slip)

            try:
                temp_file = os.path.join(tempfile.gettempdir(), f"slip_{data['id']}.txt")
                with open(temp_file, 'w', encoding='utf-8') as f:
                    f.write(slip)

                if os.name == 'nt':
                    subprocess.run(['notepad', '/p', temp_file], shell=True, capture_output=True)
                self.status_label.config(text="✅ Slip sent to printer")
            except:
                self.status_label.config(text="ℹ️ Slip shown on screen")

    def refresh_appointments(self):
        for item in self.appointment_tree.get_children():
            self.appointment_tree.delete(item)

        today = datetime.now().strftime("%Y-%m-%d")
        self.db.execute("""
            SELECT a.id, p.name, a.doctor, a.token_no, a.time_slot, a.status 
            FROM appointments a 
            JOIN patients p ON a.patient_id = p.id 
            WHERE a.date = ?
            ORDER BY a.token_no
        """, (today,))

        for row in self.db.fetchall():
            tags = ()
            if row['status'] == 'Checked-In':
                tags = ('checked_in',)
            elif row['status'] == 'Completed':
                tags = ('completed',)
            elif row['status'] == 'Cancelled':
                tags = ('cancelled',)

            self.appointment_tree.insert('', tk.END, values=(row['id'], row['name'], row['doctor'],
                                                            row['token_no'], row['time_slot'], row['status']), tags=tags)

        self.appointment_tree.tag_configure('checked_in', background='#c8e6c9')
        self.appointment_tree.tag_configure('completed', background='#b3e5fc')
        self.appointment_tree.tag_configure('cancelled', background='#ffcdd2')

    def on_appointment_select(self, event):
        selection = self.appointment_tree.selection()
        if selection:
            values = self.appointment_tree.item(selection[0])['values']
            if values:
                self.current_appointment_id = values[0]
                self.app_status_combo.set(values[5])

    # ---------- PRESCRIPTION FUNCTIONS ----------
    def load_prescription_patient(self):
        patient_str = self.pres_patient_combo.get()
        if not patient_str:
            messagebox.showerror("Error", "Select a patient!")
            return

        try:
            patient_id = int(patient_str.split(' - ')[0])
        except ValueError:
            messagebox.showerror("Error", "Invalid patient selection!")
            return

        self.db.execute("SELECT name, age, gender FROM patients WHERE id=?", (patient_id,))
        patient = self.db.fetchone()

        self.db.execute("""
            SELECT id, doctor FROM appointments 
            WHERE patient_id=? AND date=? 
            ORDER BY id DESC LIMIT 1
        """, (patient_id, datetime.now().strftime("%Y-%m-%d")))
        app = self.db.fetchone()

        if patient and app:
            self.current_patient_id = patient_id
            self.current_appointment_id = app['id']
            self.pres_info_label.config(text=f"Patient: {patient['name']} | Age: {patient['age']} | Gender: {patient['gender']} | Doctor: {app['doctor']}")
            self.status_label.config(text=f"✅ Loaded patient: {patient['name']}")
        else:
            messagebox.showerror("Error", "No appointment found for today!")

    def save_prescription(self):
        if not self.current_patient_id or not self.current_appointment_id:
            messagebox.showerror("Error", "Please load a patient first!")
            return

        diagnosis = self.diagnosis_entry.get("1.0", tk.END).strip()
        medicines = self.medicines_entry.get("1.0", tk.END).strip()
        tests = self.tests_entry.get("1.0", tk.END).strip()
        advice = self.advice_entry.get("1.0", tk.END).strip()

        if not medicines and not tests and not diagnosis:
            messagebox.showerror("Error", "Add at least diagnosis, medicine or test!")
            return

        self.db.execute("SELECT doctor FROM appointments WHERE id=?", (self.current_appointment_id,))
        doctor = self.db.fetchone()
        if not doctor:
            messagebox.showerror("Error", "Appointment not found!")
            return

        self.db.execute("""
            INSERT INTO prescriptions 
            (appointment_id, patient_id, doctor, diagnosis, medicines, tests, advice, date) 
            VALUES (?,?,?,?,?,?,?,?)
        """, (self.current_appointment_id, self.current_patient_id, doctor['doctor'],
              diagnosis, medicines, tests, advice, datetime.now().isoformat()))
        self.db.commit()

        self.db.execute("UPDATE appointments SET status='Completed' WHERE id=?", (self.current_appointment_id,))
        self.db.commit()

        messagebox.showinfo("Success", "✅ Prescription saved! Patient can go to pharmacy.")
        self.status_label.config(text="✅ Prescription saved")
        self.refresh_all()

        self.diagnosis_entry.delete("1.0", tk.END)
        self.medicines_entry.delete("1.0", tk.END)
        self.tests_entry.delete("1.0", tk.END)
        self.advice_entry.delete("1.0", tk.END)

    def print_prescription(self):
        if not self.current_appointment_id:
            messagebox.showerror("Error", "No prescription to print!")
            return

        self.db.execute("""
            SELECT pr.*, p.name, p.age, p.gender, p.phone 
            FROM prescriptions pr 
            JOIN patients p ON pr.patient_id = p.id 
            WHERE pr.appointment_id=?
            ORDER BY pr.id DESC LIMIT 1
        """, (self.current_appointment_id,))

        data = self.db.fetchone()
        if not data:
            messagebox.showerror("Error", "No prescription found!")
            return

        prescription = f"""
╔══════════════════════════════════════════════════════════════╗
║                  🏥 {HOSPITAL_NAME}                        ║
║                  📋 PRESCRIPTION                           ║
╠══════════════════════════════════════════════════════════════╣
║  👤 Patient: {data['name']:<30} Age: {data['age']}               ║
║  📱 Phone: {data['phone']:<30} Gender: {data['gender']}            ║
║                                                            ║
║  👨‍⚕️ Doctor: {data['doctor']}                                    ║
║  📅 Date: {data['date']}                                       ║
║                                                            ║
║  📋 Diagnosis:                                             ║
║  {data['diagnosis'] if data['diagnosis'] else '  None'}                       ║
║                                                            ║
║  💊 Medicines:                                              ║
║  {data['medicines'] if data['medicines'] else '  None'}                       ║
║                                                            ║
║  🔬 Tests:                                                 ║
║  {data['tests'] if data['tests'] else '  None'}                       ║
║                                                            ║
║  📝 Advice:                                                ║
║  {data['advice'] if data['advice'] else '  None'}                       ║
╠══════════════════════════════════════════════════════════════╣
║                      Get well soon!                         ║
╚══════════════════════════════════════════════════════════════╝
        """

        messagebox.showinfo("Prescription", prescription)

        try:
            temp_file = os.path.join(tempfile.gettempdir(), f"prescription_{data['id']}.txt")
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(prescription)

            if os.name == 'nt':
                subprocess.run(['notepad', '/p', temp_file], shell=True, capture_output=True)
            self.status_label.config(text="✅ Prescription sent to printer")
        except:
            self.status_label.config(text="ℹ️ Prescription shown on screen")

    def view_prescription_history(self):
        if not self.current_patient_id:
            messagebox.showerror("Error", "Please load a patient first!")
            return

        self.db.execute("""
            SELECT date, doctor, diagnosis, medicines, tests, advice 
            FROM prescriptions 
            WHERE patient_id=? 
            ORDER BY date DESC
        """, (self.current_patient_id,))

        records = self.db.fetchall()

        if not records:
            messagebox.showinfo("History", "No prescription history found.")
            return

        history = "📋 PRESCRIPTION HISTORY\n" + "="*50 + "\n\n"
        for i, record in enumerate(records, 1):
            history += f"Visit #{i} - {record['date']}\n"
            history += f"Doctor: {record['doctor']}\n"
            if record['diagnosis']:
                history += f"Diagnosis: {record['diagnosis']}\n"
            if record['medicines']:
                history += f"Medicines: {record['medicines']}\n"
            if record['tests']:
                history += f"Tests: {record['tests']}\n"
            if record['advice']:
                history += f"Advice: {record['advice']}\n"
            history += "-"*40 + "\n\n"

        messagebox.showinfo("Prescription History", history)

    # ---------- PHARMACY FUNCTIONS ----------
    def add_medicine(self):
        name = self.med_entries['med_name'].get().strip()
        category = self.med_entries['med_category'].get().strip()
        company = self.med_entries['med_company'].get().strip()
        qty = self.med_entries['med_qty'].get().strip()
        price = self.med_entries['med_price'].get().strip()
        expiry = self.med_entries['med_expiry'].get().strip()

        if not name or not qty or not price:
            messagebox.showerror("Error", "Name, Quantity and Price are required!")
            return

        try:
            qty = int(qty)
            price = int(price)
        except ValueError:
            messagebox.showerror("Error", "Quantity and Price must be numbers!")
            return

        now = datetime.now().isoformat()
        self.db.execute("""
            INSERT INTO medicines 
            (name, category, company, qty, price, expiry, created_at, updated_at) 
            VALUES (?,?,?,?,?,?,?,?)
        """, (name, category, company, qty, price, expiry, now, now))
        self.db.commit()

        messagebox.showinfo("Success", f"✅ Medicine '{name}' added!")

        for key in self.med_entries:
            self.med_entries[key].delete(0, tk.END)

        self.refresh_all()
        self.status_label.config(text=f"✅ Added medicine: {name}")

    def refresh_medicines(self):
        # Check if pharmacy tab exists
        if not hasattr(self, 'med_tree'):
            return
        try:
            for item in self.med_tree.get_children():
                self.med_tree.delete(item)

            self.db.execute("SELECT id, name, company, qty, price, expiry FROM medicines ORDER BY name")
            for row in self.db.fetchall():
                self.med_tree.insert('', tk.END, values=(row['id'], row['name'], row['company'],
                                                        row['qty'], row['price'], row['expiry']))
        except:
            pass

    def sell_medicine(self):
        patient_id = self.sell_patient_id.get().strip()
        med_id = self.sell_med_id.get().strip()
        qty_str = self.sell_qty.get().strip()

        if not patient_id or not med_id:
            messagebox.showerror("Error", "Enter Patient ID and Medicine ID!")
            return

        try:
            patient_id = int(patient_id)
            med_id = int(med_id)
            qty = int(qty_str) if qty_str else 1
        except ValueError:
            messagebox.showerror("Error", "Invalid input!")
            return

        self.db.execute("SELECT name, qty, price FROM medicines WHERE id=?", (med_id,))
        med = self.db.fetchone()
        if not med:
            messagebox.showerror("Error", "Medicine not found!")
            return

        if med['qty'] < qty:
            messagebox.showerror("Error", f"Not enough stock! Available: {med['qty']}")
            return

        new_qty = med['qty'] - qty
        self.db.execute("UPDATE medicines SET qty=?, updated_at=? WHERE id=?",
                       (new_qty, datetime.now().isoformat(), med_id))

        bill_no = f"PH{datetime.now().strftime('%Y%m%d%H%M%S')}"
        total = med['price'] * qty

        self.db.execute("""
            INSERT INTO pharmacy_bills 
            (patient_id, bill_no, med_name, qty, price, total_price, date) 
            VALUES (?,?,?,?,?,?,?)
        """, (patient_id, bill_no, med['name'], qty, med['price'], total, datetime.now().isoformat()))
        self.db.commit()

        bill = f"""
╔══════════════════════════════════════════════════════════════╗
║              💊 {HOSPITAL_NAME} - PHARMACY BILL            ║
╠══════════════════════════════════════════════════════════════╣
║  Bill #: {bill_no}                                         ║
║  Date: {datetime.now().strftime("%d-%b-%Y %H:%M")}        ║
║  Patient ID: {patient_id}                                  ║
║                                                            ║
║  💊 Medicine: {med['name']}                                     ║
║  📦 Quantity: {qty}                                        ║
║  💰 Price/Unit: Rs. {med['price']}                               ║
║  ──────────────────────────────────────────────────────    ║
║  TOTAL AMOUNT: Rs. {total}                                 ║
╠══════════════════════════════════════════════════════════════╣
║              Thank you for visiting AMAAN!                  ║
╚══════════════════════════════════════════════════════════════╝
        """

        messagebox.showinfo("Pharmacy Bill", bill)
        self.refresh_all()
        self.status_label.config(text=f"✅ Sold {qty} {med['name']} for Rs. {total}")

        self.sell_patient_id.delete(0, tk.END)
        self.sell_med_id.delete(0, tk.END)
        self.sell_qty.delete(0, tk.END)
        self.sell_qty.insert(0, '1')

    # ---------- REPORT FUNCTIONS ----------
    def update_daily_report(self):
        # Check if reports tab exists
        if not hasattr(self, 'report_text'):
            return
        try:
            self.report_text.delete(1.0, tk.END)
            today = datetime.now().strftime("%Y-%m-%d")

            self.db.execute("SELECT COUNT(*) FROM appointments WHERE date=?", (today,))
            total_patients = self.db.fetchone()[0] or 0

            self.db.execute("""
                SELECT doctor, COUNT(*), SUM(fee) 
                FROM appointments 
                WHERE date=? 
                GROUP BY doctor
            """, (today,))
            doc_stats = self.db.fetchall()

            self.db.execute("SELECT COUNT(*), SUM(total_price) FROM pharmacy_bills WHERE date LIKE ?", (today+'%',))
            pharma = self.db.fetchone()
            total_medicines = pharma[0] if pharma and pharma[0] else 0
            total_sales = pharma[1] if pharma and pharma[1] else 0

            self.db.execute("SELECT SUM(fee) FROM appointments WHERE date=?", (today,))
            total_fee = self.db.fetchone()[0] or 0

            report = f"""
╔══════════════════════════════════════════════════════════════╗
║              📊 {HOSPITAL_NAME} - DAILY REPORT             ║
╠══════════════════════════════════════════════════════════════╣
║  Date: {datetime.now().strftime("%A, %d-%b-%Y")}           ║
║  Time: {datetime.now().strftime("%H:%M")}                 ║
║                                                            ║
║  👥 PATIENTS:                                              ║
║  Total Today: {total_patients}                             ║
║                                                            ║
║  👨‍⚕️ DOCTOR PERFORMANCE:                                  ║
"""

            for doc in doc_stats:
                report += f"  • {doc['doctor']}: {doc['COUNT(*)']} patients | Collection: Rs. {doc['SUM(fee)'] if doc['SUM(fee)'] else 0}\n"

            report += f"""
║                                                            ║
║  💊 PHARMACY:                                              ║
║  Medicines Sold: {total_medicines} items                   ║
║  Revenue: Rs. {total_sales}                                ║
║                                                            ║
║  💰 TOTAL REVENUE: Rs. {total_fee + total_sales}           ║
╠══════════════════════════════════════════════════════════════╣
║              ✅ Report Generated Successfully               ║
╚══════════════════════════════════════════════════════════════╝
            """

            self.report_text.insert(tk.END, report)
        except:
            pass

    def date_wise_report(self):
        if not hasattr(self, 'report_text'):
            return
        date = simpledialog.askstring("Date Report", "Enter date (YYYY-MM-DD):")
        if not date:
            return

        self.report_text.delete(1.0, tk.END)

        self.db.execute("""
            SELECT a.id, p.name, a.doctor, a.token_no, a.time_slot, a.status, a.fee 
            FROM appointments a 
            JOIN patients p ON a.patient_id = p.id 
            WHERE a.date=?
            ORDER BY a.token_no
        """, (date,))

        records = self.db.fetchall()

        if not records:
            self.report_text.insert(tk.END, f"❌ No records found for {date}")
            return

        report = f"""
╔══════════════════════════════════════════════════════════════╗
║              📋 REPORT FOR {date}                           ║
╠══════════════════════════════════════════════════════════════╣
║                                                            ║
"""
        total_fee = 0

        for rec in records:
            report += f"  Token: {rec['token_no']} | Patient: {rec['name']}\n"
            report += f"  Doctor: {rec['doctor']} | Time: {rec['time_slot']}\n"
            report += f"  Status: {rec['status']} | Fee: Rs. {rec['fee']}\n"
            report += "  " + "-"*44 + "\n"
            total_fee += rec['fee'] if rec['fee'] else 0

        report += f"""
║                                                            ║
║  Total Collection: Rs. {total_fee}                         ║
╚══════════════════════════════════════════════════════════════╝
"""
        self.report_text.insert(tk.END, report)

    def doctor_performance(self):
        if not hasattr(self, 'report_text'):
            return
        self.report_text.delete(1.0, tk.END)

        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)

        self.db.execute("""
            SELECT doctor, COUNT(*), SUM(fee), 
                   SUM(CASE WHEN status='Completed' THEN 1 ELSE 0 END) as completed
            FROM appointments 
            WHERE date BETWEEN ? AND ?
            GROUP BY doctor
        """, (start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")))

        records = self.db.fetchall()

        report = f"""
╔══════════════════════════════════════════════════════════════╗
║        📈 DOCTOR PERFORMANCE (Last 30 Days)                 ║
╠══════════════════════════════════════════════════════════════╣
║                                                            ║
"""

        for rec in records:
            completion_rate = (rec['completed'] / rec['COUNT(*)'] * 100) if rec['COUNT(*)'] > 0 else 0
            report += f"  👨‍⚕️ {rec['doctor']}\n"
            report += f"     Patients: {rec['COUNT(*)']}\n"
            report += f"     Completed: {rec['completed']}\n"
            report += f"     Rate: {completion_rate:.1f}%\n"
            report += f"     Collection: Rs. {rec['SUM(fee)'] if rec['SUM(fee)'] else 0}\n"
            report += "  " + "-"*44 + "\n"

        self.report_text.insert(tk.END, report)

    def pharmacy_report(self):
        if not hasattr(self, 'report_text'):
            return
        self.report_text.delete(1.0, tk.END)

        self.db.execute("SELECT name, qty FROM medicines WHERE qty < 10 ORDER BY qty")
        low_stock = self.db.fetchall()

        report = f"""
╔══════════════════════════════════════════════════════════════╗
║              💊 PHARMACY STOCK REPORT                       ║
╠══════════════════════════════════════════════════════════════╣
║                                                            ║
║  ⚠️ LOW STOCK ALERT:                                       ║
"""
        if low_stock:
            for med in low_stock:
                report += f"  • {med['name']}: {med['qty']} units left\n"
        else:
            report += "  ✅ All medicines are well stocked.\n"

        report += f"""
║                                                            ║
║  🏆 TOP SELLING MEDICINES:                                 ║
"""
        self.db.execute("""
            SELECT med_name, SUM(qty) as total_qty, SUM(total_price) as total_revenue
            FROM pharmacy_bills 
            WHERE date LIKE ?
            GROUP BY med_name 
            ORDER BY total_qty DESC 
            LIMIT 5
        """, (datetime.now().strftime("%Y-%m") + '%',))

        top_meds = self.db.fetchall()
        if top_meds:
            for med in top_meds:
                report += f"  • {med['med_name']}: {med['total_qty']} units | Revenue: Rs. {med['total_revenue']}\n"
        else:
            report += "  No sales data available.\n"

        report += """
╚══════════════════════════════════════════════════════════════╝
"""
        self.report_text.insert(tk.END, report)

    def patient_history_report(self):
        if not hasattr(self, 'report_text'):
            return
        self.report_text.delete(1.0, tk.END)

        patient_id = simpledialog.askstring("Patient History", "Enter Patient ID:")
        if not patient_id:
            return

        try:
            patient_id = int(patient_id)
        except ValueError:
            messagebox.showerror("Error", "Invalid Patient ID!")
            return

        self.db.execute("SELECT name, phone, age, gender, address, city FROM patients WHERE id=?", (patient_id,))
        patient = self.db.fetchone()

        if not patient:
            self.report_text.insert(tk.END, f"❌ Patient ID {patient_id} not found!")
            return

        report = f"""
╔══════════════════════════════════════════════════════════════╗
║           📋 PATIENT HISTORY REPORT                        ║
╠══════════════════════════════════════════════════════════════╣
║  👤 Patient: {patient['name']}                                  ║
║  📱 Phone: {patient['phone']}                                    ║
║  Age: {patient['age']} | Gender: {patient['gender']}                 ║
║  Address: {patient['address'] if patient['address'] else 'N/A'}           ║
║  City: {patient['city'] if patient['city'] else 'N/A'}             ║
║                                                            ║
║  📋 APPOINTMENT HISTORY:                                   ║
"""

        self.db.execute("""
            SELECT date, doctor, time_slot, status, fee 
            FROM appointments 
            WHERE patient_id=? 
            ORDER BY date DESC
        """, (patient_id,))

        apps = self.db.fetchall()
        if apps:
            for app in apps:
                report += f"  Date: {app['date']} | Doctor: {app['doctor']}\n"
                report += f"  Time: {app['time_slot']} | Status: {app['status']} | Fee: Rs. {app['fee']}\n"
                report += "  " + "-"*44 + "\n"
        else:
            report += "  No appointments found.\n"

        report += """
╚══════════════════════════════════════════════════════════════╝
"""
        self.report_text.insert(tk.END, report)

    def financial_report(self):
        if not hasattr(self, 'report_text'):
            return
        self.report_text.delete(1.0, tk.END)

        month = simpledialog.askstring("Financial Report", "Enter month (YYYY-MM):")
        if not month:
            month = datetime.now().strftime("%Y-%m")

        report = f"""
╔══════════════════════════════════════════════════════════════╗
║           💰 FINANCIAL REPORT - {month}                     ║
╠══════════════════════════════════════════════════════════════╣
║                                                            ║
║  📊 REVENUE BREAKDOWN:                                     ║
"""

        self.db.execute("SELECT SUM(fee) FROM appointments WHERE date LIKE ?", (month+'%',))
        opd_total = self.db.fetchone()[0] or 0

        self.db.execute("SELECT SUM(total_price) FROM pharmacy_bills WHERE date LIKE ?", (month+'%',))
        pharma_total = self.db.fetchone()[0] or 0

        self.db.execute("""
            SELECT doctor, SUM(fee) as total 
            FROM appointments 
            WHERE date LIKE ?
            GROUP BY doctor
            ORDER BY total DESC
        """, (month+'%',))
        doctor_wise = self.db.fetchall()

        report += f"""
║  OPD Collections: Rs. {opd_total}                         ║
║  Pharmacy Sales: Rs. {pharma_total}                       ║
║  ──────────────────────────────────────────────────────    ║
║  TOTAL REVENUE: Rs. {opd_total + pharma_total}            ║
║                                                            ║
║  👨‍⚕️ DOCTOR WISE:                                         ║
"""

        for doc in doctor_wise:
            report += f"  • {doc['doctor']}: Rs. {doc['total']}\n"

        report += """
╚══════════════════════════════════════════════════════════════╝
"""
        self.report_text.insert(tk.END, report)

    def export_report(self):
        if not hasattr(self, 'report_text'):
            return
        if not self.report_text.get("1.0", tk.END).strip():
            messagebox.showerror("Error", "No report to export!")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )

        if file_path:
            try:
                content = self.report_text.get("1.0", tk.END)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("Success", f"✅ Report exported to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export: {str(e)}")

    # ---------- USER MANAGEMENT ----------
    def add_user(self):
        name = self.user_entries['user_name'].get().strip()
        username = self.user_entries['user_username'].get().strip()
        password = self.user_entries['user_password'].get().strip()
        role = self.user_entries['user_role'].get()
        email = self.user_entries['user_email'].get().strip()
        phone = self.user_entries['user_phone'].get().strip()

        if not all([name, username, password, role]):
            messagebox.showerror("Error", "All required fields must be filled!")
            return

        hashed_password = hashlib.md5(password.encode()).hexdigest()

        try:
            self.db.execute("""
                INSERT INTO users 
                (username, password, role, full_name, email, phone, created_at, is_active) 
                VALUES (?,?,?,?,?,?,?,?)
            """, (username, hashed_password, role, name, email, phone, datetime.now().isoformat(), 1))
            self.db.commit()

            messagebox.showinfo("Success", f"✅ User {name} added as {role}!")
            self.refresh_users()

            for key in self.user_entries:
                if 'combo' in key:
                    self.user_entries[key].set('')
                else:
                    self.user_entries[key].delete(0, tk.END)
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "❌ Username already exists!")

    def refresh_users(self):
        for item in self.user_tree.get_children():
            self.user_tree.delete(item)

        self.db.execute("SELECT id, full_name, username, role, email, phone, is_active FROM users")
        for row in self.db.fetchall():
            status = "Active" if row['is_active'] else "Inactive"
            values = (row['id'], row['full_name'], row['username'], row['role'], row['email'] or '', row['phone'] or '', status)
            self.user_tree.insert('', tk.END, values=values)

    # ---------- SETTINGS ----------
    def save_settings(self):
        try:
            for key, entry in self.setting_entries.items():
                value = entry.get()
                self.db.execute("""
                    UPDATE app_settings 
                    SET setting_value=?, updated_at=? 
                    WHERE setting_key=?
                """, (value, datetime.now().isoformat(), key))

                if self.db.cursor.rowcount == 0:
                    self.db.execute("""
                        INSERT INTO app_settings (setting_key, setting_value, updated_at) 
                        VALUES (?,?,?)
                    """, (key, value, datetime.now().isoformat()))

            self.db.commit()
            self.get_settings()
            messagebox.showinfo("Success", "✅ Settings saved successfully!")
            self.status_label.config(text="✅ Settings saved")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {str(e)}")

    # ---------- UTILITY FUNCTIONS ----------
    def refresh_all(self):
        try:
            self.refresh_patients()
        except:
            pass

        try:
            self.refresh_appointments()
        except:
            pass

        try:
            self.refresh_medicines()  # This now checks if med_tree exists
        except:
            pass

        try:
            self.load_patient_combo()
        except:
            pass

        if hasattr(self, 'pres_patient_combo'):
            try:
                self.load_patient_combo(self.pres_patient_combo)
            except:
                pass

        if hasattr(self, 'report_text'):
            try:
                self.update_daily_report()
            except:
                pass

        try:
            self.update_status_stats()
        except:
            pass

        try:
            self.status_label.config(text="✅ Data refreshed")
        except:
            pass

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.root.destroy()
            LoginWindow()

# ------------------ MAIN ------------------
if __name__ == "__main__":
    # Create database
    db = Database()
    db.conn.close()

    # Start application
    try:
        login = LoginWindow()
        login.window.mainloop()
    except Exception as e:
        print(f"Error starting application: {e}")
        messagebox.showerror("Error", f"Failed to start application:\n{str(e)}")
        sys.exit(1)