import csv
import sqlite3
import os

# ==========================================
# DATABASE CONNECTION
# ==========================================

os.makedirs("data", exist_ok=True)

DATABASE_FILE = "data/biomedical_equipment.db"


def connect_database():
    connection = sqlite3.connect(DATABASE_FILE)
    return connection


# ==========================================
# CREATE TABLES
# ==========================================

def create_tables(connection):

    cursor = connection.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS equipment (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        manufacturer TEXT,
        model TEXT,
        serial_number TEXT UNIQUE,
        department TEXT,
        status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS fault_reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        equipment_serial TEXT,
        problem TEXT NOT NULL,
        reported_by TEXT,
        FOREIGN KEY (equipment_serial)
        REFERENCES equipment(serial_number)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS maintenance_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        equipment_serial TEXT,
        maintenance_date TEXT,
        performed_by TEXT,
        description TEXT,
        FOREIGN KEY (equipment_serial)
        REFERENCES equipment(serial_number)
    )
    """)

    connection.commit()
    print("Database tables created successfully!")


# ==========================================
# ADD EQUIPMENT
# ==========================================

def add_equipment(connection, name, manufacturer, model,
                  serial_number, department, status):

    cursor = connection.cursor()

    try:
        cursor.execute("""
        INSERT INTO equipment
        (name, manufacturer, model, serial_number, department, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            name,
            manufacturer,
            model,
            serial_number,
            department,
            status
        ))

        connection.commit()
        print("Equipment registered successfully!")

    except sqlite3.IntegrityError:
        print("Error: This serial number already exists!")


# ==========================================
# VIEW ALL EQUIPMENT
# ==========================================

def get_all_equipment(connection):

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM equipment")

    records = cursor.fetchall()

    return records


# ==========================================
# SEARCH EQUIPMENT
# ==========================================

def search_equipment(connection, serial_number):

    cursor = connection.cursor()

    cursor.execute("""
    SELECT * FROM equipment
    WHERE serial_number = ?
    """, (serial_number,))

    record = cursor.fetchone()

    return record


# ==========================================
# UPDATE EQUIPMENT STATUS
# ==========================================

def update_equipment_status(connection, serial_number, new_status):

    cursor = connection.cursor()

    cursor.execute("""
    UPDATE equipment
    SET status = ?
    WHERE serial_number = ?
    """, (new_status, serial_number))

    connection.commit()

    if cursor.rowcount > 0:
        print("Equipment status updated successfully!")
    else:
        print("Equipment not found!")


# ==========================================
# DELETE EQUIPMENT
# ==========================================

def delete_equipment(connection, serial_number):

    cursor = connection.cursor()

    cursor.execute("""
    DELETE FROM equipment
    WHERE serial_number = ?
    """, (serial_number,))

    connection.commit()

    if cursor.rowcount > 0:
        print("Equipment deleted successfully!")
    else:
        print("Equipment not found!")


# ==========================================
# ADD FAULT REPORT
# ==========================================

def add_fault_report(connection, equipment_serial, problem, reported_by):

    cursor = connection.cursor()

    cursor.execute("""
    INSERT INTO fault_reports
    (equipment_serial, problem, reported_by)
    VALUES (?, ?, ?)
    """, (equipment_serial, problem, reported_by))

    connection.commit()

    print("Fault report added successfully!")


# ==========================================
# VIEW ALL FAULT REPORTS
# ==========================================

def get_all_fault_reports(connection):

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM fault_reports")

    records = cursor.fetchall()

    return records


# ==========================================
# VIEW FAULTS BY EQUIPMENT
# ==========================================

def get_faults_by_equipment(connection, equipment_serial):

    cursor = connection.cursor()

    cursor.execute("""
    SELECT * FROM fault_reports
    WHERE equipment_serial = ?
    """, (equipment_serial,))

    records = cursor.fetchall()

    return records

# ==========================================
# ADD MAINTENANCE RECORD
# ==========================================

def add_maintenance_record(
    connection,
    equipment_serial,
    maintenance_date,
    performed_by,
    description
):

    cursor = connection.cursor()

    cursor.execute("""
    INSERT INTO maintenance_records
    (equipment_serial, maintenance_date, performed_by, description)
    VALUES (?, ?, ?, ?)
    """, (
        equipment_serial,
        maintenance_date,
        performed_by,
        description
    ))

    connection.commit()

    print("Maintenance record added successfully!")


# ==========================================
# VIEW ALL MAINTENANCE RECORDS
# ==========================================

def get_all_maintenance_records(connection):

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM maintenance_records")

    records = cursor.fetchall()

    return records


# ==========================================
# VIEW MAINTENANCE BY EQUIPMENT
# ==========================================

def get_maintenance_by_equipment(connection, equipment_serial):

    cursor = connection.cursor()

    cursor.execute("""
    SELECT * FROM maintenance_records
    WHERE equipment_serial = ?
    """, (equipment_serial,))

    records = cursor.fetchall()

    return records

# ==========================================
# CSV TO SQLITE MIGRATION
# ==========================================

def migrate_csv_to_sqlite(connection):

    cursor = connection.cursor()

    # 1. Migrate Equipment
    equipment_file = "data/equipment.csv"

    if os.path.exists(equipment_file):

        with open(equipment_file, "r", newline="") as file:

            reader = csv.DictReader(file)

            for row in reader:

                cursor.execute("""
                INSERT INTO equipment
                (name, manufacturer, model, serial_number, department, status)
                VALUES (?, ?, ?, ?, ?, ?)

                ON CONFLICT(serial_number) DO UPDATE SET
                    name = excluded.name,
                    manufacturer = excluded.manufacturer,
                    model = excluded.model,
                    department = excluded.department,
                    status = excluded.status
                """, (
                    row["name"],
                    row["manufacturer"],
                    row["model"],
                    row["serial_number"],
                    row["department"],
                    row["status"]
                ))

    # 2. Migrate Fault Reports
    faults_file = "data/faults.csv"

    if os.path.exists(faults_file):

        with open(faults_file, "r", newline="") as file:

            reader = csv.reader(file)

            for row in reader:

                if len(row) != 4:
                    continue

                equipment_name, serial, problem, reported_by = row

                cursor.execute("""
                SELECT 1 FROM fault_reports
                WHERE equipment_serial = ?
                AND problem = ?
                AND reported_by = ?
                """, (serial, problem, reported_by))

                if cursor.fetchone() is None:

                    cursor.execute("""
                    INSERT INTO fault_reports
                    (equipment_serial, problem, reported_by)
                    VALUES (?, ?, ?)
                    """, (serial, problem, reported_by))

    # 3. Migrate Maintenance Records
    maintenance_file = "data/maintenance.csv"

    if os.path.exists(maintenance_file):

        with open(maintenance_file, "r", newline="") as file:

            reader = csv.reader(file)

            for row in reader:

                if len(row) != 5:
                    continue

                equipment_name, serial, date, performed_by, description = row

                cursor.execute("""
                SELECT 1 FROM maintenance_records
                WHERE equipment_serial = ?
                AND maintenance_date = ?
                AND performed_by = ?
                AND description = ?
                """, (serial, date, performed_by, description))

                if cursor.fetchone() is None:

                    cursor.execute("""
                    INSERT INTO maintenance_records
                    (equipment_serial, maintenance_date, performed_by, description)
                    VALUES (?, ?, ?, ?)
                    """, (serial, date, performed_by, description))

    connection.commit()

    print("CSV data migrated successfully!")

# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    connection = connect_database()

    create_tables(connection)
    migrate_csv_to_sqlite(connection)
    
    print("\n--- EQUIPMENT RECORDS ---")

    records = get_all_equipment(connection)

    for record in records:
        print(record)

    # Add a fault report

    # View all fault reports
    print("\n--- ALL FAULT REPORTS ---")

    faults = get_all_fault_reports(connection)

    for fault in faults:
        print(fault)

    # View faults for a specific equipment
    print("\n--- ECG MACHINE FAULTS ---")

    ecg_faults = get_faults_by_equipment(connection, "ECG001")

    for fault in ecg_faults:
        print(fault)
    # Add maintenance record
    
    # View all maintenance records
    print("\n--- ALL MAINTENANCE RECORDS ---")

    records = get_all_maintenance_records(connection)

    for record in records:
        print(record)

    # View maintenance for specific equipment
    print("\n--- ECG MACHINE MAINTENANCE ---")

    ecg_records = get_maintenance_by_equipment(
        connection,
        "ECG001"
    )

    for record in ecg_records:
        print(record)
    connection.close()

    print("\nDatabase connection closed!")
