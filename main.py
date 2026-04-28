
import csv
import os
from datetime import datetime
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# -----------------------------
# MODELS
# -----------------------------

class Patient:
    def _init_(self, pid, name, age, gender):
        self.pid = pid
        self.name = name
        self.age = age
        self.gender = gender
        self.ward = None
        self.admission_date = None
        self.discharge_date = None

    def admit(self, ward):
        self.ward = ward
        self.admission_date = datetime.now()

    def discharge(self):
        self.discharge_date = datetime.now()

    def stay_duration(self):
        if self.discharge_date and self.admission_date:
            return (self.discharge_date - self.admission_date).days
        return 0


class Ward:
    def _init_(self, name, capacity):
        self.name = name
        self.capacity = capacity
        self.patients = []

    def assign_patient(self, patient):
        if len(self.patients) < self.capacity:
            self.patients.append(patient)
            patient.admit(self.name)
            return True
        return False

    def occupancy_rate(self):
        return (len(self.patients) / self.capacity) * 100


class Billing:
    def _init_(self, pid, amount):
        self.pid = pid
        self.amount = amount
        self.date = datetime.now()


# -----------------------------
# STORAGE (CSV)
# -----------------------------

def save_patients(patients):
    os.makedirs("data", exist_ok=True)
    with open("data/patients.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Name", "Age", "Gender", "Ward"])
        for p in patients:
            writer.writerow([p.pid, p.name, p.age, p.gender, p.ward])


def save_billing(records):
    with open("data/billing.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["PatientID", "Amount", "Date"])
        for r in records:
            writer.writerow([r.pid, r.amount, r.date])


# -----------------------------
# VALIDATION
# -----------------------------

def validate_patient(pid, name, age, gender):
    if not pid:
        return False
    if not name.strip():
        return False
    if age <= 0:
        return False
    if gender.lower() not in ["male", "female", "other"]:
        return False
    return True


# -----------------------------
# ANALYTICS (NumPy + Pandas)
# -----------------------------

def average_stay(patients):
    stays = [p.stay_duration() for p in patients if p.discharge_date]
    if not stays:
        return 0
    return np.mean(stays)


def ward_occupancy(wards):
    return {w.name: w.occupancy_rate() for w in wards}


def billing_analysis():
    try:
        df = pd.read_csv("data/billing.csv")
        result = df.groupby("PatientID")["Amount"].sum()
        print("\nBilling Summary:\n", result)
    except:
        print("No billing data available")


# -----------------------------
# VISUALIZATION (Matplotlib)
# -----------------------------

def plot_occupancy(data):
    names = list(data.keys())
    values = list(data.values())

    plt.figure()
    plt.bar(names, values)
    plt.title("Ward Occupancy")
    plt.xlabel("Ward")
    plt.ylabel("Occupancy %")
    plt.savefig("occupancy.png")
    plt.show()


def plot_billing():
    try:
        df = pd.read_csv("data/billing.csv")
        plt.figure()
        df.groupby("PatientID")["Amount"].sum().plot(kind="bar")
        plt.title("Billing Distribution")
        plt.savefig("billing.png")
        plt.show()
    except:
        print("No billing data to plot")


# -----------------------------
# MAIN SYSTEM
# -----------------------------

patients = []
billing_records = []

wards = [
    Ward("General", 5),
    Ward("ICU", 2),
    Ward("Private", 3)
]


def add_patient():
    pid = input("Enter Patient ID: ")
    name = input("Enter Name: ")
    age = int(input("Enter Age: "))
    gender = input("Enter Gender: ")

    if not validate_patient(pid, name, age, gender):
        print("Invalid input!")
        return

    for p in patients:
        if p.pid == pid:
            print("Patient ID already exists!")
            return

    patients.append(Patient(pid, name, age, gender))
    print("Patient added successfully!")


def admit_patient():
    pid = input("Enter Patient ID: ")
    for p in patients:
        if p.pid == pid:
            for w in wards:
                if w.assign_patient(p):
                    print(f"Admitted to {w.name}")
                    return
            print("No beds available!")
            return
    print("Patient not found!")


def discharge_patient():
    pid = input("Enter Patient ID: ")
    for p in patients:
        if p.pid == pid:
            p.discharge()
            amount = int(input("Enter bill amount: "))
            billing_records.append(Billing(pid, amount))
            print("Patient discharged!")
            return
    print("Patient not found!")


def show_patients():
    print("\n--- Patient List ---")
    for p in patients:
        print(p.pid, p.name, p.age, p.gender, p.ward)


def analytics_menu():
    print("\nAverage Stay:", average_stay(patients))
    occ = ward_occupancy(wards)
    print("Ward Occupancy:", occ)
    plot_occupancy(occ)
    billing_analysis()
    plot_billing()


def save_all():
    save_patients(patients)
    save_billing(billing_records)
    print("Data saved successfully!")


def menu():
    while True:
        print("\n===== HOSPITAL SYSTEM =====")
        print("1. Add Patient")
        print("2. Admit Patient")
        print("3. Discharge Patient")
        print("4. Show Patients")
        print("5. Analytics")
        print("6. Save Data")
        print("7. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            add_patient()
        elif choice == "2":
            admit_patient()
        elif choice == "3":
            discharge_patient()
        elif choice == "4":
            show_patients()
        elif choice == "5":
            analytics_menu()
        elif choice == "6":
            save_all()
        elif choice == "7":
            break
        else:
            print("Invalid choice!")


if _name_ == "_main_":
    menu()
