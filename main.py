
import os
import csv
import sqlite3
from datetime import datetime
import database


# ==========================================
# DATABASE CONNECTION
# ==========================================

os.makedirs("data", exist_ok=True)

connection = database.connect_database()
database.create_tables(connection)


# ==========================================
# HELPER FUNCTION: LOAD DATABASE RECORDS
# ==========================================

def load_equipment():

    records = database.get_all_equipment(connection)

    equipment_list = []

    for item in records:
        equipment_list.append({
            "name": item[1],
            "manufacturer": item[2],
            "model": item[3],
            "serial_number": item[4],
            "department": item[5],
            "status": item[6]
        })

    return equipment_list


def load_faults(equipment_list):

    equipment_names = {
        e["serial_number"]: e["name"]
        for e in equipment_list
    }

    records = database.get_all_fault_reports(connection)

    fault_reports = []

    for item in records:
        fault_reports.append({
            "equipment_name": equipment_names.get(
                item[1], "Unknown Equipment"
            ),
            "serial_number": item[1],
            "description": item[2],
            "reported_by": item[3]
        })

    return fault_reports


def load_maintenance(equipment_list):

    equipment_names = {
        e["serial_number"]: e["name"]
        for e in equipment_list
    }

    records = database.get_all_maintenance_records(connection)

    maintenance_records = []

    for item in records:
        maintenance_records.append({
            "equipment_name": equipment_names.get(
                item[1], "Unknown Equipment"
            ),
            "serial_number": item[1],
            "date": item[2],
            "performed_by": item[3],
            "details": item[4]
        })

    return maintenance_records


# ==========================================
# MAIN MENU
# ==========================================

try:

    while True:

        # Refresh records from SQLite

        equipment_list = load_equipment()
        fault_reports = load_faults(equipment_list)
        maintenance_records = load_maintenance(equipment_list)

        print("\n================================")
        print(" BIOMEDICAL EQUIPMENT SYSTEM")
        print("================================")

        print("\n--- SYSTEM DASHBOARD ---")

        print("Total Equipment:", len(equipment_list))

        print("Available Equipment:", sum(
            1 for e in equipment_list
            if e["status"] == "Available"
        ))

        print("Under Maintenance:", sum(
            1 for e in equipment_list
            if e["status"] == "Under Maintenance"
        ))

        print("Out of Service:", sum(
            1 for e in equipment_list
            if e["status"] == "Out of Service"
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
                equipment_name,
                manufacturer,
                model,
                serial_number,
                department
            ]):
                print("\nError: All fields are required!")
                continue

            duplicate = any(
                e["serial_number"].strip().lower()
                == serial_number.lower()
                for e in equipment_list
            )

            if duplicate:
                print("\nThis serial number is already registered!")
                continue

            try:

                database.add_equipment(
                    connection,
                    equipment_name,
                    manufacturer,
                    model,
                    serial_number,
                    department,
                    "Available"
                )

                print("\nEquipment Registered Successfully!")

            except sqlite3.IntegrityError:
                print("\nThis serial number already exists!")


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
                        search_value.lower()
                        in equipment["name"].lower()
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
                    print("Serial Number:", fault["serial_number"])
                    print("Problem:", fault["description"])
                    print("Reported By:", fault["reported_by"])


        # ======================================
        # 5. REPORT A FAULT
        # ======================================

        elif choice == "5":

            print("\n--- Report Equipment Fault ---")

            serial_number = input(
                "Enter equipment serial number: "
            ).strip()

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
                f["serial_number"].strip().lower()
                == serial_number.lower()
                and f["description"].strip().lower()
                == fault_description.lower()
                for f in fault_reports
            )

            if duplicate:
                print("\nThis fault has already been reported!")
                continue

            database.add_fault_report(
                connection,
                equipment["serial_number"],
                fault_description,
                reported_by
            )

            print("\nFault Report Submitted Successfully!")


        # ======================================
        # 6. ADD MAINTENANCE RECORD
        # ======================================

        elif choice == "6":

            print("\n--- Add Maintenance Record ---")

            serial_number = input(
                "Enter equipment serial number: "
            ).strip()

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

            database.add_maintenance_record(
                connection,
                equipment["serial_number"],
                maintenance_date,
                performed_by,
                details
            )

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
                    print("Serial Number:", maintenance["serial_number"])
                    print("Date:", maintenance["date"])
                    print("Performed By:", maintenance["performed_by"])
                    print("Details:", maintenance["details"])


        # ======================================
        # 8. UPDATE EQUIPMENT STATUS
        # ======================================

        elif choice == "8":

            print("\n--- Update Equipment Status ---")

            serial_number = input(
                "Enter equipment serial number: "
            ).strip()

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

            status_choice = input(
                "\nSelect new status (1-3): "
            ).strip()

            status_options = {
                "1": "Available",
                "2": "Under Maintenance",
                "3": "Out of Service"
            }

            if status_choice not in status_options:
                print("\nInvalid status selection!")
                continue

            database.update_equipment_status(
                connection,
                equipment["serial_number"],
                status_options[status_choice]
            )

            print("\nEquipment Status Updated Successfully!")


        # ======================================
        # 9. DELETE EQUIPMENT
        # ======================================

        elif choice == "9":

            print("\n--- Delete Equipment ---")

            serial_number = input(
                "Enter equipment serial number: "
            ).strip()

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

                try:

                    cursor = connection.cursor()

                    equipment_serial = equipment["serial_number"]

                    cursor.execute(
                        "DELETE FROM fault_reports WHERE equipment_serial = ?",
                        (equipment_serial,)
                    )

                    cursor.execute(
                        "DELETE FROM maintenance_records WHERE equipment_serial = ?",
                        (equipment_serial,)
                    )

                    cursor.execute(
                        "DELETE FROM equipment WHERE serial_number = ?",
                        (equipment_serial,)
                    )

                    connection.commit()

                    print(
                        "\nEquipment and its related records "
                        "deleted successfully!"
                    )

                except sqlite3.Error as error:

                    connection.rollback()
                    print("\nDeletion failed:", error)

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
                    "data/equipment_report.csv",
                    "w",
                    newline=""
                ) as file:

                    writer = csv.DictWriter(
                        file,
                        fieldnames=[
                            "name",
                            "manufacturer",
                            "model",
                            "serial_number",
                            "department",
                            "status"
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

                    print(
                        f"{department}: {count} equipment(s)"
                    )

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


finally:

    connection.close()
    print("\nDatabase connection closed!")
