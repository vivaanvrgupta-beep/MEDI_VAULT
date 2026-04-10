import csv
import json
import random
import uuid
from datetime import datetime, timedelta

# Configuration
NUM_PATIENTS = 500
CSV_FILE = "patient_data_500.csv"
FHIR_FILE = "sample_patient_fhir.json"

def generate_patient_record():
    """Generates a consistent patient profile using hardcoded lists."""
    first_names = ["Arjun", "Deepak", "Sneha", "Anjali", "Vikram", "Priya", "Rohan", "Siddharth", "Neha", "Rahul"]
    last_names = ["Sharma", "Verma", "Gupta", "Malhotra", "Kapoor", "Singh", "Joshi", "Mehta"]
    domains = ["gmail.com", "outlook.com", "yahoo.in"]
    cities = ["Chandigarh", "Delhi", "Mumbai", "Bangalore", "Pune"]
    
    gender = random.choice(["male", "female"])
    first = random.choice(first_names)
    last = random.choice(last_names)
    # Generate DOB between 1960 and 2010
    days_old = random.randint(5475, 23725) 
    dob = datetime(2026, 1, 1) - timedelta(days=days_old)
    
    return {
        "id": str(uuid.uuid4()),
        "first_name": first,
        "last_name": last,
        "gender": gender,
        "dob": dob.strftime("%Y-%m-%d"),
        "email": f"{first.lower()}.{last.lower()}{random.randint(10,99)}@{random.choice(domains)}",
        "phone": f"+91-{random.randint(7000, 9999)}-{random.randint(10000, 99999)}",
        "address": f"Flat {random.randint(101, 999)}, Sector {random.randint(1, 50)}",
        "city": random.choice(cities),
        "state": "CH",
        "zipcode": str(random.randint(160001, 160050)),
        "blood_type": random.choice(["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]),
        "last_visit": (datetime.now() - timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d")
    }

def create_csv(data):
    keys = data[0].keys()
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(data)
    print(f"Successfully generated: {CSV_FILE}")

def create_fhir_json(patient):
    fhir_patient = {
        "resourceType": "Patient",
        "id": patient["id"],
        "active": True,
        "name": [{"use": "official", "family": patient["last_name"], "given": [patient["first_name"]]}],
        "gender": patient["gender"],
        "birthDate": patient["dob"],
        "telecom": [
            {"system": "phone", "value": patient["phone"], "use": "home"},
            {"system": "email", "value": patient["email"]}
        ],
        "address": [{
            "use": "home",
            "line": [patient["address"]],
            "city": patient["city"],
            "state": patient["state"],
            "postalCode": patient["zipcode"]
        }]
    }
    with open(FHIR_FILE, "w", encoding="utf-8") as f:
        json.dump(fhir_patient, f, indent=4)
    print(f"Successfully generated sample FHIR: {FHIR_FILE}")

if __name__ == "__main__":
    all_patients = [generate_patient_record() for _ in range(NUM_PATIENTS)]
    create_csv(all_patients)
    create_fhir_json(all_patients[0])