
import os
import csv
from datetime import datetime

equipment_list = []
fault_reports = []
maintenance_records = []

# ==========================================
# FILE SETUP
# ==========================================

os.makedirs("data", exist_ok=True)

equipment_file = "data/equipment.csv"
faults_file = "data/faults.csv"
maintenance_file = "data/maintenance.csv"

if not os.path.exists(equipment_file):
    with open(equipment_file, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "name", "manufacturer", "model",
            "serial_number", "department", "status"
        ])

for filename in [faults_file, maintenance_file]:
    if not os.path.exists(filename):
        open(filename, "w").close()


# ==========================================
# SAVE FUNCTIONS
# ==========================================

def save_equipment():
    with open(equipment_file, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "name", "manufacturer", "model",
            "serial_number", "department", "status"
        ])

        for equipment in equipment_list:
            writer.writerow([
                equipment["name"],
                equipment["manufacturer"],
                equipment["model"],
                equipment["serial_number"],
                equipment["department"],
                equipment["status"]
            ])


def save_faults():
    with open(faults_file, "w", newline="") as file:
        writer = csv.writer(file)

        for fault in fault_reports:
            writer.writerow([
                fault["equipment_name"],
                fault.get("serial_number", ""),
                fault["description"],
                fault["reported_by"]
            ])


def save_maintenance():
    with open(maintenance_file, "w", newline="") as file:
        writer = csv.writer(file)

        for record in maintenance_records:
            writer.writerow([
                record["equipment_name"],
                record.get("serial_number", ""),
                record["date"],
                record["performed_by"],
                record["details"]
            ])


# ==========================================
# LOAD EQUIPMENT
# ==========================================

try:
    with open(equipment_file, "r", newline="") as file:
        reader = csv.reader(file)
        next(reader, None)

        for row in reader:
            if len(row) == 5:
                status = "Available"
            elif len(row) == 6:
                status = row[5]
            else:
                continue

            equipment_list.append({
                "name": row[0],
                "manufacturer": row[1],
                "model": row[2],
                "serial_number": row[3],
                "department": row[4],
                "status": status
            })

except FileNotFoundError:
    print("Equipment file not found.")


# Load Fault Reports
try:
    with open("data/faults.csv", "r", newline="") as file:
        reader = csv.reader(file)

        for row in reader:

            if len(row) == 3:
                fault = {
                    "equipment_name": row[0],
                    "serial_number": "",
                    "description": row[1],
                    "reported_by": row[2]
                }

            elif len(row) == 4:
                fault = {
                    "equipment_name": row[0],
                    "serial_number": row[1],
                    "description": row[2],
                    "reported_by": row[3]
                }

            else:
                continue

            fault_reports.append(fault)

except FileNotFoundError:
    print("Fault records file not found. Starting with empty records.")


# ==========================================
# LOAD MAINTENANCE RECORDS
# ==========================================

try:
    with open(maintenance_file, "r", newline="") as file:
        reader = csv.reader(file)

        for row in reader:
            if len(row) == 4:
                maintenance = {
                    "equipment_name": row[0],
                    "serial_number": "",
                    "date": row[1],
                    "performed_by": row[2],
                    "details": row[3]
                }

            elif len(row) == 5:
                maintenance = {
                    "equipment_name": row[0],
                    "serial_number": row[1],
                    "date": row[2],
                    "performed_by": row[3],
                    "details": row[4]
                }

            else:
                continue

            maintenance_records.append(maintenance)

except FileNotFoundError:
    print("Maintenance file not found.")


# ==========================================
# MIGRATE OLD RECORDS
# ==========================================
print("DEBUG: MIGRATION SECTION REACHED")
print("DEBUG: MIGRATION SECTION REACHED")
print("DEBUG EQUIPMENT:", equipment_list)
print("DEBUG FAULTS:", fault_reports)
migration_needed = False

for fault in fault_reports:
    if not fault["serial_number"]:
        matches = [
            e for e in equipment_list
            if e["name"].strip().lower()
            == fault["equipment_name"].strip().lower()
        ]

        if len(matches) == 1:
            fault["serial_number"] = matches[0]["serial_number"]
            migration_needed = True


for record in maintenance_records:
    if not record["serial_number"]:
        matches = [
            e for e in equipment_list
            if e["name"].strip().lower()
            == record["equipment_name"].strip().lower()
        ]

        if len(matches) == 1:
            record["serial_number"] = matches[0]["serial_number"]
            migration_needed = True


if migration_needed:
    save_faults()
    save_maintenance()

# ==========================================
# MAIN MENU
# ==========================================

while True:

    print("\n================================")
    print(" BIOMEDICAL EQUIPMENT SYSTEM")
    print("================================")

    print("\n--- SYSTEM DASHBOARD ---")
    print("Total Equipment:", len(equipment_list))
    print("Available Equipment:", sum(
        1 for e in equipment_list if e["status"] == "Available"
    ))
    print("Under Maintenance:", sum(
        1 for e in equipment_list if e["status"] == "Under Maintenance"
    ))
    print("Out of Service:", sum(
        1 for e in equipment_list if e["status"] == "Out of Service"
    ))
    print("Total Fault Reports:", len(fault_reports))
    print("Total Maintenance Records:", len(maintenance_records))

    print("\n1. Register Equipment")
    print("2. View Equipment")
    print("3. Search Equipment")
    print("4. View Fault Reports")
    print("5. Report a Fault")
    print("6. Add Maintenance Record")
    print("7. View Maintenance Records")
    print("8. Update Equipment Status")
    print("9. Delete Equipment")
    print("10. Export Equipment Report")
    print("11. View Equipment Summary")
    print("12. Exit")

    choice = input("\nEnter your choice (1-12): ").strip()


    # ======================================
    # 1. REGISTER EQUIPMENT
    # ======================================

    if choice == "1":

        print("\n--- Register New Equipment ---")

        equipment_name = input("Enter equipment name: ").strip()
        manufacturer = input("Enter manufacturer: ").strip()
        model = input("Enter model: ").strip()
        serial_number = input("Enter serial number: ").strip()
        department = input("Enter department: ").strip()

        if not all([
            equipment_name, manufacturer, model,
            serial_number, department
        ]):
            print("\nError: All fields are required!")
            continue

        duplicate = any(
            e["serial_number"].strip().lower() == serial_number.lower()
            for e in equipment_list
        )

        if duplicate:
            print("\nThis serial number is already registered!")
            continue

        equipment = {
            "name": equipment_name,
            "manufacturer": manufacturer,
            "model": model,
            "serial_number": serial_number,
            "department": department,
            "status": "Available"
        }

        equipment_list.append(equipment)
        save_equipment()

        print("\nEquipment Registered Successfully!")


    # ======================================
    # 2. VIEW EQUIPMENT
    # ======================================

    elif choice == "2":

        print("\n--- View Equipment ---")
        print("1. All Equipment")
        print("2. Available Equipment")
        print("3. Under Maintenance")
        print("4. Out of Service")

        filter_choice = input("\nSelect option (1-4): ").strip()

        status_options = {
            "1": "All",
            "2": "Available",
            "3": "Under Maintenance",
            "4": "Out of Service"
        }

        if filter_choice not in status_options:
            print("\nInvalid selection!")
            continue

        selected_status = status_options[filter_choice]
        found = False

        for equipment in equipment_list:
            if (
                selected_status == "All"
                or equipment["status"] == selected_status
            ):
                found = True
                print("\nEquipment Name:", equipment["name"])
                print("Manufacturer:", equipment["manufacturer"])
                print("Model:", equipment["model"])
                print("Serial Number:", equipment["serial_number"])
                print("Department:", equipment["department"])
                print("Status:", equipment["status"])

        if not found:
            print("\nNo equipment found for this status!")


    # ======================================
    # 3. SEARCH EQUIPMENT
    # ======================================

    elif choice == "3":

        print("\n--- Search Equipment ---")
        print("1. Search by Serial Number")
        print("2. Search by Equipment Name")

        search_choice = input("\nSelect search option: ").strip()

        if search_choice not in ["1", "2"]:
            print("\nInvalid search option!")
            continue

        if search_choice == "1":
            search_value = input("Enter serial number: ").strip()
        else:
            search_value = input("Enter equipment name: ").strip()

        if not search_value:
            print("\nSearch value cannot be empty!")
            continue

        found = False

        for equipment in equipment_list:

            if search_choice == "1":
                match = (
                    equipment["serial_number"].strip().lower()
                    == search_value.lower()
                )
            else:
                match = (
                    search_value.lower() in equipment["name"].lower()
                )

            if match:
                found = True
                print("\nEquipment Found!")
                print("Name:", equipment["name"])
                print("Manufacturer:", equipment["manufacturer"])
                print("Model:", equipment["model"])
                print("Serial Number:", equipment["serial_number"])
                print("Department:", equipment["department"])
                print("Status:", equipment["status"])

        if not found:
            print("\nEquipment not found!")


    # ======================================
    # 4. VIEW FAULT REPORTS
    # ======================================

    elif choice == "4":

        print("\n--- Fault Reports ---")

        if not fault_reports:
            print("No fault reports available.")

        else:
            for fault in fault_reports:
                print("\nEquipment:", fault["equipment_name"])
                print("Serial Number:", fault.get("serial_number", "Not Linked"))
                print("Problem:", fault["description"])
                print("Reported By:", fault["reported_by"])


    # ======================================
    # 5. REPORT A FAULT
    # ======================================

    elif choice == "5":

        print("\n--- Report Equipment Fault ---")

        serial_number = input("Enter equipment serial number: ").strip()

        if not serial_number:
            print("\nSerial number cannot be empty!")
            continue

        equipment = next(
            (
                e for e in equipment_list
                if e["serial_number"].strip().lower()
                == serial_number.lower()
            ),
            None
        )

        if equipment is None:
            print("\nEquipment not found! Please register equipment first.")
            continue

        print("\nEquipment Found:", equipment["name"])

        fault_description = input("Describe the fault: ").strip()
        reported_by = input("Reported by: ").strip()

        if not fault_description or not reported_by:
            print("\nError: All fields are required!")
            continue

        duplicate = any(
            f.get("serial_number", "").strip().lower()
            == serial_number.lower()
            and f["description"].strip().lower()
            == fault_description.lower()
            for f in fault_reports
        )

        if duplicate:
            print("\nThis fault has already been reported!")
            continue

        fault = {
            "equipment_name": equipment["name"],
            "serial_number": equipment["serial_number"],
            "description": fault_description,
            "reported_by": reported_by
        }

        fault_reports.append(fault)
        save_faults()

        print("\nFault Report Submitted Successfully!")


    # ======================================
    # 6. ADD MAINTENANCE RECORD
    # ======================================

    elif choice == "6":

        print("\n--- Add Maintenance Record ---")

        serial_number = input("Enter equipment serial number: ").strip()

        if not serial_number:
            print("\nSerial number cannot be empty!")
            continue

        equipment = next(
            (
                e for e in equipment_list
                if e["serial_number"].strip().lower()
                == serial_number.lower()
            ),
            None
        )

        if equipment is None:
            print("\nEquipment not found! Please register equipment first.")
            continue

        print("\nEquipment Found:", equipment["name"])

        maintenance_date = input(
            "Enter maintenance date (YYYY-MM-DD): "
        ).strip()

        try:
            parsed_date = datetime.strptime(
                maintenance_date, "%Y-%m-%d"
            ).date()
        except ValueError:
            print("\nInvalid date! Please use YYYY-MM-DD format.")
            continue

        if parsed_date > datetime.today().date():
            print("\nError: Maintenance date cannot be in the future!")
            continue

        performed_by = input("Performed by: ").strip()
        details = input("Enter maintenance details: ").strip()

        if not performed_by or not details:
            print("\nError: All fields are required!")
            continue

        maintenance = {
            "equipment_name": equipment["name"],
            "serial_number": equipment["serial_number"],
            "date": maintenance_date,
            "performed_by": performed_by,
            "details": details
        }

        maintenance_records.append(maintenance)
        save_maintenance()

        print("\nMaintenance Record Added Successfully!")


    # ======================================
    # 7. VIEW MAINTENANCE RECORDS
    # ======================================

    elif choice == "7":

        print("\n--- Maintenance Records ---")

        if not maintenance_records:
            print("No maintenance records found.")

        else:
            for maintenance in maintenance_records:
                print("\nEquipment:", maintenance["equipment_name"])
                print("Serial Number:", maintenance.get("serial_number", ""))
                print("Date:", maintenance["date"])
                print("Performed By:", maintenance["performed_by"])
                print("Details:", maintenance["details"])


    # ======================================
    # 8. UPDATE EQUIPMENT STATUS
    # ======================================

    elif choice == "8":

        print("\n--- Update Equipment Status ---")

        serial_number = input("Enter equipment serial number: ").strip()

        if not serial_number:
            print("\nSerial number cannot be empty!")
            continue

        equipment = next(
            (
                e for e in equipment_list
                if e["serial_number"].strip().lower()
                == serial_number.lower()
            ),
            None
        )

        if equipment is None:
            print("\nEquipment not found!")
            continue

        print("\nEquipment:", equipment["name"])
        print("Current Status:", equipment["status"])

        print("\nAvailable Status Options:")
        print("1. Available")
        print("2. Under Maintenance")
        print("3. Out of Service")

        status_choice = input("\nSelect new status (1-3): ").strip()

        status_options = {
            "1": "Available",
            "2": "Under Maintenance",
            "3": "Out of Service"
        }

        if status_choice not in status_options:
            print("\nInvalid status selection!")
            continue

        equipment["status"] = status_options[status_choice]
        save_equipment()

        print("\nEquipment Status Updated Successfully!")


    # ======================================
    # 9. DELETE EQUIPMENT
    # ======================================

    elif choice == "9":

        print("\n--- Delete Equipment ---")

        serial_number = input("Enter equipment serial number: ").strip()

        if not serial_number:
            print("\nError: Serial number cannot be empty!")
            continue

        equipment = next(
            (
                e for e in equipment_list
                if e["serial_number"].strip().lower()
                == serial_number.lower()
            ),
            None
        )

        if equipment is None:
            print("\nEquipment not found!")
            continue

        print("\nEquipment Found:")
        print(equipment)

        confirm = input(
            "\nAre you sure you want to delete this equipment? (yes/no): "
        ).strip().lower()

        if confirm == "yes":

            equipment_serial = equipment["serial_number"].strip().lower()

            equipment_list.remove(equipment)

            fault_reports[:] = [
                fault for fault in fault_reports
                if fault.get("serial_number", "").strip().lower()
                != equipment_serial
            ]

            maintenance_records[:] = [
                record for record in maintenance_records
                if record.get("serial_number", "").strip().lower()
                != equipment_serial
            ]

            save_equipment()
            save_faults()
            save_maintenance()

            print(
                "\nEquipment and its related records "
                "deleted successfully!"
            )

        else:
            print("\nDeletion cancelled.")


    # ======================================
    # 10. EXPORT EQUIPMENT REPORT
    # ======================================

    elif choice == "10":

        print("\n--- Export Equipment Report ---")

        if not equipment_list:
            print("No equipment records available to export.")

        else:
            with open(
                "data/equipment_report.csv", "w", newline=""
            ) as file:

                writer = csv.DictWriter(
                    file,
                    fieldnames=[
                        "name", "manufacturer", "model",
                        "serial_number", "department", "status"
                    ]
                )

                writer.writeheader()
                writer.writerows(equipment_list)

            print("\nEquipment report exported successfully!")
            print("File saved at: data/equipment_report.csv")


    # ======================================
    # 11. EQUIPMENT SUMMARY
    # ======================================

    elif choice == "11":

        print("\n--- Equipment Summary ---")

        if not equipment_list:
            print("No equipment records available.")

        else:
            department_summary = {}

            for equipment in equipment_list:
                department = equipment["department"]

                if department not in department_summary:
                    department_summary[department] = 0

                department_summary[department] += 1

            for department, count in department_summary.items():
                print(f"{department}: {count} equipment(s)")

            print("\nTotal Departments:", len(department_summary))
            print("Total Equipment:", len(equipment_list))


    # ======================================
    # 12. EXIT
    # ======================================

    elif choice == "12":

        print("\nExiting Biomedical Equipment System...")
        break


    else:
        print("\nInvalid choice! Please select 1-12.")
