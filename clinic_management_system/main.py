
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

# Database connection
conn = sqlite3.connect("clinic.db")
cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON")

# Create tables
cursor.execute("""
CREATE TABLE IF NOT EXISTS patients (
    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    gender TEXT,
    phone TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS appointments (
    appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    appointment_date TEXT,
    appointment_time TEXT,
    FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS visits (
    visit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    symptoms TEXT,
    diagnosis TEXT,
    treatment TEXT,
    visit_date TEXT,
    FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
)
""")

conn.commit()


# Main Window
root = tk.Tk()
root.title("Clinic Management System")
root.geometry("1000x650")
root.configure(bg="#f0f4f8")


# Title
title = tk.Label(
    root,
    text="CLINIC MANAGEMENT SYSTEM",
    font=("Arial", 22, "bold"),
    bg="#1976D2",
    fg="white",
    pady=15
)
title.pack(fill="x")


# Notebook Tabs
notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=15, pady=15)

dashboard = tk.Frame(notebook, bg="white")
patients = tk.Frame(notebook, bg="white")
appointments = tk.Frame(notebook, bg="white")
visits = tk.Frame(notebook, bg="white")

notebook.add(dashboard, text="Dashboard")
notebook.add(patients, text="Patients")
notebook.add(appointments, text="Appointments")
notebook.add(visits, text="Visit Records")


# Dashboard
tk.Label(
    dashboard,
    text="Welcome to Clinic Management System",
    font=("Arial", 20, "bold"),
    bg="white"
).pack(pady=30)

patient_count = tk.Label(dashboard, font=("Arial", 16), bg="white")
patient_count.pack(pady=15)

appointment_count = tk.Label(dashboard, font=("Arial", 16), bg="white")
appointment_count.pack(pady=15)

visit_count = tk.Label(dashboard, font=("Arial", 16), bg="white")
visit_count.pack(pady=15)


def update_dashboard():
    cursor.execute("SELECT COUNT(*) FROM patients")
    p = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM appointments")
    a = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM visits")
    v = cursor.fetchone()[0]

    patient_count.config(text=f"Total Patients: {p}")
    appointment_count.config(text=f"Total Appointments: {a}")
    visit_count.config(text=f"Total Visit Records: {v}")


# Patient Section
tk.Label(
    patients, text="Patient Registration",
    font=("Arial", 18, "bold"), bg="white"
).pack(pady=10)

patient_form = tk.Frame(patients, bg="white")
patient_form.pack(pady=10)


def create_entry(parent, label, row):
    tk.Label(
        parent, text=label, bg="white",
        font=("Arial", 11)
    ).grid(row=row, column=0, padx=10, pady=7, sticky="w")

    entry = tk.Entry(parent, width=30, font=("Arial", 11))
    entry.grid(row=row, column=1, padx=10, pady=7)
    return entry


p_name = create_entry(patient_form, "Patient Name:", 0)
p_age = create_entry(patient_form, "Age:", 1)
p_gender = create_entry(patient_form, "Gender:", 2)
p_phone = create_entry(patient_form, "Phone:", 3)


def load_patients():
    for item in patient_table.get_children():
        patient_table.delete(item)

    cursor.execute("SELECT * FROM patients")

    for row in cursor.fetchall():
        patient_table.insert("", "end", values=row)

    load_patient_choices()
    update_dashboard()


def register_patient():
    name = p_name.get().strip()
    age = p_age.get().strip()
    gender = p_gender.get().strip()
    phone = p_phone.get().strip()

    if not name:
        messagebox.showerror("Error", "Enter patient name")
        return

    if age:
        try:
            if int(age) < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Enter a valid age")
            return

    cursor.execute("""
    INSERT INTO patients (name, age, gender, phone)
    VALUES (?, ?, ?, ?)
    """, (name, age or None, gender, phone))

    conn.commit()

    p_name.delete(0, tk.END)
    p_age.delete(0, tk.END)
    p_gender.delete(0, tk.END)
    p_phone.delete(0, tk.END)

    load_patients()
    messagebox.showinfo("Success", "Patient registered successfully!")


tk.Button(
    patient_form, text="Register Patient",
    command=register_patient,
    bg="#1976D2", fg="white",
    font=("Arial", 11, "bold")
).grid(row=4, column=1, pady=10)


# Patient Table
patient_table = ttk.Treeview(
    patients,
    columns=("ID", "Name", "Age", "Gender", "Phone"),
    show="headings",
    height=8
)

for col in ("ID", "Name", "Age", "Gender", "Phone"):
    patient_table.heading(col, text=col)
    patient_table.column(col, width=130)

patient_table.pack(fill="x", padx=15, pady=10)


# Appointment Section
tk.Label(
    appointments, text="Book Appointment",
    font=("Arial", 18, "bold"), bg="white"
).pack(pady=15)

appointment_form = tk.Frame(appointments, bg="white")
appointment_form.pack(pady=10)

tk.Label(
    appointment_form, text="Select Patient:",
    bg="white"
).grid(row=0, column=0, padx=10, pady=10)

patient_choice = ttk.Combobox(
    appointment_form, width=28, state="readonly"
)
patient_choice.grid(row=0, column=1, padx=10)

a_date = create_entry(appointment_form, "Appointment Date:", 1)
a_time = create_entry(appointment_form, "Appointment Time:", 2)


def load_patient_choices():
    cursor.execute("SELECT patient_id, name FROM patients")
    choices = [
        f"{row[0]} - {row[1]}"
        for row in cursor.fetchall()
    ]
    patient_choice["values"] = choices


def book_appointment():
    selected = patient_choice.get()

    if not selected or not a_date.get().strip() or not a_time.get().strip():
        messagebox.showerror("Error", "Complete all appointment fields")
        return

    patient_id = selected.split(" - ", 1)[0]

    cursor.execute("""
    INSERT INTO appointments
    (patient_id, appointment_date, appointment_time)
    VALUES (?, ?, ?)
    """, (patient_id, a_date.get(), a_time.get()))

    conn.commit()

    a_date.delete(0, tk.END)
    a_time.delete(0, tk.END)

    load_appointments()
    messagebox.showinfo("Success", "Appointment booked!")


tk.Button(
    appointment_form, text="Book Appointment",
    command=book_appointment,
    bg="#1976D2", fg="white"
).grid(row=3, column=1, pady=10)


appointment_table = ttk.Treeview(
    appointments,
    columns=("ID", "Patient", "Date", "Time"),
    show="headings",
    height=12
)

for col in ("ID", "Patient", "Date", "Time"):
    appointment_table.heading(col, text=col)
    appointment_table.column(col, width=180)

appointment_table.pack(fill="x", padx=15, pady=15)


def load_appointments():
    for item in appointment_table.get_children():
        appointment_table.delete(item)

    cursor.execute("""
    SELECT appointments.appointment_id,
           patients.name,
           appointments.appointment_date,
           appointments.appointment_time
    FROM appointments
    JOIN patients
    ON appointments.patient_id = patients.patient_id
    """)

    for row in cursor.fetchall():
        appointment_table.insert("", "end", values=row)

    update_dashboard()


# Visit Records Section
tk.Label(
    visits, text="Patient Visit Records",
    font=("Arial", 18, "bold"), bg="white"
).pack(pady=15)

visit_form = tk.Frame(visits, bg="white")
visit_form.pack(pady=10)

tk.Label(
    visit_form, text="Select Patient:",
    bg="white"
).grid(row=0, column=0, padx=10, pady=7)

visit_patient = ttk.Combobox(
    visit_form, width=28, state="readonly"
)
visit_patient.grid(row=0, column=1, padx=10, pady=7)


def update_visit_choices():
    cursor.execute("SELECT patient_id, name FROM patients")
    choices = [
        f"{row[0]} - {row[1]}"
        for row in cursor.fetchall()
    ]
    visit_patient["values"] = choices


v_symptoms = create_entry(visit_form, "Symptoms:", 1)
v_diagnosis = create_entry(visit_form, "Diagnosis:", 2)
v_treatment = create_entry(visit_form, "Treatment:", 3)
v_date = create_entry(visit_form, "Visit Date:", 4)


def add_visit():
    selected = visit_patient.get()

    if not selected:
        messagebox.showerror("Error", "Select a patient")
        return

    if not all([
        v_symptoms.get().strip(),
        v_diagnosis.get().strip(),
        v_treatment.get().strip(),
        v_date.get().strip()
    ]):
        messagebox.showerror("Error", "Complete all visit fields")
        return

    patient_id = selected.split(" - ", 1)[0]

    cursor.execute("""
    INSERT INTO visits
    (patient_id, symptoms, diagnosis, treatment, visit_date)
    VALUES (?, ?, ?, ?, ?)
    """, (
        patient_id,
        v_symptoms.get(),
        v_diagnosis.get(),
        v_treatment.get(),
        v_date.get()
    ))

    conn.commit()

    for entry in [
        v_symptoms, v_diagnosis, v_treatment, v_date
    ]:
        entry.delete(0, tk.END)

    load_visits()
    messagebox.showinfo("Success", "Visit record added!")


tk.Button(
    visit_form, text="Save Visit Record",
    command=add_visit,
    bg="#1976D2", fg="white"
).grid(row=5, column=1, pady=10)


visit_table = ttk.Treeview(
    visits,
    columns=("ID", "Patient", "Symptoms", "Diagnosis", "Treatment", "Date"),
    show="headings",
    height=10
)

for col in ("ID", "Patient", "Symptoms", "Diagnosis", "Treatment", "Date"):
    visit_table.heading(col, text=col)
    visit_table.column(col, width=120)

visit_table.pack(fill="both", expand=True, padx=10, pady=10)


def load_visits():
    for item in visit_table.get_children():
        visit_table.delete(item)

    cursor.execute("""
    SELECT visits.visit_id, patients.name,
           visits.symptoms, visits.diagnosis,
           visits.treatment, visits.visit_date
    FROM visits
    JOIN patients
    ON visits.patient_id = patients.patient_id
    """)

    for row in cursor.fetchall():
        visit_table.insert("", "end", values=row)

    update_dashboard()


# Initial Data Loading
load_patients()
load_appointments()
load_visits()
update_visit_choices()

# Close database properly
def close_app():
    conn.close()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", close_app)

root.mainloop()
