import pandas as pd
import os
from datetime import datetime

#### AKIL ####

# ---------- CSV MANAGER ----------
class CSVManager:
    def __init__(self):
        self.files = {
            "users": "users.csv",
            "employees": "employees.csv",
            "projects": "projects.csv",
            "project_requests": "project_requests.csv",
            "sections": "sections.csv",
            "section_files": "section_files.csv",
            "requests": "requests.csv",
            "past_requests": "past_requests.csv",
            "permissions": "permissions.csv",
            "schedules": "schedules.csv",
            "schedule_requests": "schedule_requests.csv",
            "whiteboards": "whiteboards.csv",
            "whiteboard_messages": "whiteboard_messages.csv",
            "logs": "logs.csv"
        }
        self.check_and_create()

    def check_and_create(self):
        if not all(os.path.exists(f) for f in self.files.values()):
            self.create_all()

    def create_all(self):
        users = pd.DataFrame(
            [{"userid": f"A00{i+1}", "password": "adminpass", "role": "admin"} for i in range(5)] +
            [{"userid": f"E10{i+1}", "password": "emp123", "role": "employee"} for i in range(20)]
        )
        employees = pd.DataFrame([
            {"employeeid": f"E10{i+1}", "name": f"Employee{i+1}", "join": "12-03-2023",
             "age": 25 + (i % 5), "gender": "Male" if i % 2 == 0 else "Female", "project": "AI Chatbot"}
            for i in range(20)
        ])
        projects = pd.DataFrame([
            {"projectid": f"P{i+1}", "projectname": name}
            for i, name in enumerate(["AI Chatbot", "Health Tracker", "Smart Traffic", "IoT Dashboard", "E-Commerce Portal"])
        ])
        project_requests = pd.DataFrame(columns=["reqid", "employeeid", "requested_project", "date", "status"])
        sections = pd.DataFrame([
            {"sectionid": f"S0{i+1}", "name": name, "numfiles": 3 + i}
            for i, name in enumerate(["Design", "Reports", "Docs", "Data", "HR"])
        ])
        section_files = pd.DataFrame(columns=["sectionid", "filename", "uploader", "date"])
        requests = pd.DataFrame(columns=["requestid", "employeeid", "sectionid", "date", "status"])
        past_requests = pd.DataFrame(columns=["requestid", "employeeid", "sectionid", "date", "status"])
        permissions = pd.DataFrame(columns=["employeeid", "sectionid"])
        schedules = pd.DataFrame([{"employeeid": "E101", "meeting": "Project Review", "date": "12-11-2025", "time": "10:00"}])
        schedule_requests = pd.DataFrame(columns=["reqid", "employeeid", "meeting", "date", "time", "status"])
        whiteboards = pd.DataFrame([
            {"wbid": "WB01", "name": "Team Board", "creatorid": "A001", "created": datetime.now().strftime("%d-%m-%Y")}
        ])
        whiteboard_messages = pd.DataFrame([
            {"wbid": "WB01", "employeeid": "E101", "msg": "Welcome to the whiteboard!", "time": datetime.now().strftime("%H:%M")}
        ])
        logs = pd.DataFrame(columns=["timestamp", "user", "action", "details"])

        for n, d in {
            "users": users, "employees": employees, "projects": projects,
            "project_requests": project_requests, "sections": sections, "section_files": section_files,
            "requests": requests, "past_requests": past_requests, "permissions": permissions,
            "schedules": schedules, "schedule_requests": schedule_requests,
            "whiteboards": whiteboards, "whiteboard_messages": whiteboard_messages, "logs": logs
        }.items():
            d.to_csv(self.files[n], index=False)

    def load(self, name): return pd.read_csv(self.files[name])
    def save(self, name, df): df.to_csv(self.files[name], index=False)

    def add_log(self, user, action, details):
        logs = self.load("logs") if os.path.exists(self.files["logs"]) else pd.DataFrame(columns=["timestamp", "user", "action", "details"])
        now = datetime.now().strftime("%d-%m-%Y %H:%M")
        new_row = {"timestamp": now, "user": user, "action": action, "details": details}
        logs = pd.concat([logs, pd.DataFrame([new_row])], ignore_index=True)
        self.save("logs", logs)


# ---------- LOGIN SYSTEM ----------
class LoginSystem:
    def __init__(self, csvs):
        self.csvs = csvs
        self.users = csvs.load("users")
        self.current_user = None

    def login(self):
        print("\nLogin to the system")
        print("1. Admin")
        print("2. Employee")
        role_choice = input("Enter choice (1 or 2): ").strip()
        role = "admin" if role_choice == "1" else "employee" if role_choice == "2" else None
        if not role:
            print("\nInvalid choice.\n")
            return None
        uid = input(f"Enter {role.capitalize()} ID: ").strip()
        pw = input("Enter password: ").strip()
        match = self.users[(self.users["userid"] == uid) & (self.users["password"] == pw) & (self.users["role"] == role)]
        if not match.empty:
            self.current_user = {"id": uid, "role": role}
            print(f"\nWelcome, {uid} ({role.capitalize()})!\n")
            return self.current_user
        print("\nInvalid ID or password.\n")
        return None

    def logout(self):
        if self.current_user:
            print(f"\nGoodbye, {self.current_user['id']}!\n")
        self.current_user = None


# ---------- EMPLOYEE INFO MANAGEMENT ----------

class EmployeeInfoManager:
    def __init__(self, csvs):
        self.csvs = csvs

    def view_all_employees(self):
        df = self.csvs.load("employees")
        print("\nAll Employees:\n")
        print(df.to_string(index=False) if not df.empty else "No employees found.")

    def edit_employee(self):
        df = self.csvs.load("employees")
        print(df.to_string(index=False))
        eid = input("Enter Employee ID to edit: ").strip()
        if eid not in list(df["employeeid"]):
            print("\nInvalid ID.\n")
            return
        print("\nEditable Fields: name, age, gender, join, project\n")
        field = input("Enter field to edit: ").strip().lower()
        if field not in ["name", "age", "gender", "join", "project"]:
            print("\nInvalid field.\n")
            return
        val = input("Enter new value: ").strip()
        df.loc[df["employeeid"] == eid, field] = val
        self.csvs.save("employees", df)
        self.csvs.add_log("ADMIN", "Edit Employee", f"{eid} {field} -> {val}")
        print("\nEmployee record updated.\n")

    def process_project_requests(self):
        req = self.csvs.load("project_requests")
        emp = self.csvs.load("employees")
        if req.empty:
            print("\nNo project change requests.\n")
            return
        while True:
            print("\nPending Requests:\n")
            print(req.to_string(index=False))
            rid = input("Enter request ID to process (or 'q' to quit): ").strip()
            if rid.lower() == "q":
                break
            if not rid.isdigit() or int(rid) not in list(req["reqid"].astype(int)):
                print("\nInvalid ID.\n")
                continue
            row = req[req["reqid"] == int(rid)].iloc[0]
            dec = input("Accept or Deny: ").strip().lower()
            if dec == "accept":
                emp.loc[emp["employeeid"] == row["employeeid"], "project"] = row["requested_project"]
                self.csvs.add_log("ADMIN", "Approve Project Change", f"{row['employeeid']} -> {row['requested_project']}")
            else:
                self.csvs.add_log("ADMIN", "Deny Project Change", f"{row['employeeid']}")
            req = req[req["reqid"] != int(rid)]
            self.csvs.save("employees", emp)
            self.csvs.save("project_requests", req)
            print(f"\nRequest {rid} processed as {dec.capitalize()}.\n")
            if req.empty:
                print("\nNo remaining requests.\n")
                break


# ---------- PROJECT REQUEST (EMPLOYEE) ----------

class ProjectRequestManager:
    def __init__(self, csvs):
        self.csvs = csvs

    def request_project_change(self, eid):
        pro = self.csvs.load("projects")
        print("\nAvailable Projects:\n")
        print(pro.to_string(index=False))
        pid = input("Enter project ID to request: ").strip()
        if pid not in list(pro["projectid"]):
            print("\nInvalid project.\n")
            return
        req = self.csvs.load("project_requests")
        rid = len(req) + 1
        now = datetime.now().strftime("%d-%m-%Y")
        project = pro.loc[pro["projectid"] == pid, "projectname"].values[0]
        new_row = {"reqid": rid, "employeeid": eid, "requested_project": project, "date": now, "status": "Pending"}
        req = pd.concat([req, pd.DataFrame([new_row])], ignore_index=True)
        self.csvs.save("project_requests", req)
        self.csvs.add_log(eid, "Request Project Change", project)
        print("\nProject change request submitted.\n")


# ---------- EMPLOYEE INFO MANAGEMENT ----------

class EmployeeInfoManager:
    def __init__(self, csvs):
        self.csvs = csvs

    def view_all_employees(self):
        df = self.csvs.load("employees")
        print("\nAll Employees:\n")
        print(df.to_string(index=False) if not df.empty else "No employees found.")

    def edit_employee(self):
        df = self.csvs.load("employees")
        print(df.to_string(index=False))
        eid = input("Enter Employee ID to edit: ").strip()
        if eid not in list(df["employeeid"]):
            print("\nInvalid ID.\n")
            return
        print("\nEditable Fields: name, age, gender, join, project\n")
        field = input("Enter field to edit: ").strip().lower()
        if field not in ["name", "age", "gender", "join", "project"]:
            print("\nInvalid field.\n")
            return
        val = input("Enter new value: ").strip()
        df.loc[df["employeeid"] == eid, field] = val
        self.csvs.save("employees", df)
        self.csvs.add_log("ADMIN", "Edit Employee", f"{eid} {field} -> {val}")
        print("\nEmployee record updated.\n")

    def process_project_requests(self):
        req = self.csvs.load("project_requests")
        emp = self.csvs.load("employees")
        if req.empty:
            print("\nNo project change requests.\n")
            return
        while True:
            print("\nPending Requests:\n")
            print(req.to_string(index=False))
            rid = input("Enter request ID to process (or 'q' to quit): ").strip()
            if rid.lower() == "q":
                break
            if not rid.isdigit() or int(rid) not in list(req["reqid"].astype(int)):
                print("\nInvalid ID.\n")
                continue
            row = req[req["reqid"] == int(rid)].iloc[0]
            dec = input("Accept or Deny: ").strip().lower()
            if dec == "accept":
                emp.loc[emp["employeeid"] == row["employeeid"], "project"] = row["requested_project"]
                self.csvs.add_log("ADMIN", "Approve Project Change", f"{row['employeeid']} -> {row['requested_project']}")
            else:
                self.csvs.add_log("ADMIN", "Deny Project Change", f"{row['employeeid']}")
            req = req[req["reqid"] != int(rid)]
            self.csvs.save("employees", emp)
            self.csvs.save("project_requests", req)
            print(f"\nRequest {rid} processed as {dec.capitalize()}.\n")
            if req.empty:
                print("\nNo remaining requests.\n")
                break

# ---------- PROJECT REQUEST (EMPLOYEE) ----------

class ProjectRequestManager:
    def __init__(self, csvs):
        self.csvs = csvs

    def request_project_change(self, eid):
        pro = self.csvs.load("projects")
        print("\nAvailable Projects:\n")
        print(pro.to_string(index=False))
        pid = input("Enter project ID to request: ").strip()
        if pid not in list(pro["projectid"]):
            print("\nInvalid project.\n")
            return
        req = self.csvs.load("project_requests")
        rid = len(req) + 1
        now = datetime.now().strftime("%d-%m-%Y")
        project = pro.loc[pro["projectid"] == pid, "projectname"].values[0]
        new_row = {"reqid": rid, "employeeid": eid, "requested_project": project, "date": now, "status": "Pending"}
        req = pd.concat([req, pd.DataFrame([new_row])], ignore_index=True)
        self.csvs.save("project_requests", req)
        self.csvs.add_log(eid, "Request Project Change", project)
        print("\nProject change request submitted.\n")



#### AKIL ####   Total lines = 287

# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------#


#### Saivya Kishore #####

# ---------- FILE MANAGEMENT (ADMIN) ----------
class FileManagerAdmin:
    def __init__(self, csvs): self.csvs = csvs

    def create_section(self, aid):
        name = input("Enter new section name: ").strip()
        sections = self.csvs.load("sections")
        sid = f"S{len(sections)+101}"
        new_row = {"sectionid": sid, "name": name, "numfiles": 0}
        sections = pd.concat([sections, pd.DataFrame([new_row])], ignore_index=True)
        self.csvs.save("sections", sections)
        self.csvs.add_log(aid, "Create Section", name)
        print(f"\nSection '{name}' created successfully.\n")

    def view_sections(self):
        df = self.csvs.load("sections")
        print("\nAll Sections:\n")
        print(df.to_string(index=False) if not df.empty else "No sections.")

    def view_section_files(self):
        df = self.csvs.load("section_files")
        print("\nSection Files:\n")
        print(df.to_string(index=False) if not df.empty else "No files uploaded.")

    def process_active_requests(self, aid):
        req = self.csvs.load("requests")
        past = self.csvs.load("past_requests")
        if req.empty:
            print("\nNo active requests.\n")
            return
        while True:
            print("\nActive Requests:\n")
            print(req.to_string(index=False))
            rid = input("Enter request ID to process (or 'q' to quit): ").strip()
            if rid.lower() == "q":
                break
            if not rid.isdigit() or int(rid) not in list(req["requestid"].astype(int)):
                print("\nInvalid ID.\n")
                continue
            decision = input("Accept or Deny: ").strip().lower()
            row = req[req["requestid"] == int(rid)].iloc[0]
            now = datetime.now().strftime("%d-%m-%Y")
            if decision == "accept":
                req.loc[req["requestid"] == int(rid), "status"] = "Approved"
                perm = self.csvs.load("permissions")
                new_perm = {"employeeid": row["employeeid"], "sectionid": row["sectionid"]}
                perm = pd.concat([perm, pd.DataFrame([new_perm])], ignore_index=True)
                self.csvs.save("permissions", perm)
                self.csvs.add_log(aid, "Approved Request", rid)
            else:
                req.loc[req["requestid"] == int(rid), "status"] = "Denied"
                self.csvs.add_log(aid, "Denied Request", rid)
            past = pd.concat([past, pd.DataFrame([row])], ignore_index=True)
            req = req[req["requestid"] != int(rid)]
            self.csvs.save("past_requests", past)
            self.csvs.save("requests", req)
            print(f"\nRequest {rid} processed as {decision.capitalize()}.\n")
            if req.empty:
                print("\nNo more active requests.\n")
                break

    def view_past_requests(self):
        df = self.csvs.load("past_requests")
        print("\nPast Requests:\n")
        print(df.to_string(index=False) if not df.empty else "No past requests.")


# ---------- FILE MANAGEMENT (EMPLOYEE) ----------
class FileManagerEmployee:
    def __init__(self, csvs): self.csvs = csvs

    def request_section_access(self, eid):
        sections = self.csvs.load("sections")
        print("\nAvailable Sections:\n")
        print(sections.to_string(index=False))
        sid = input("Enter section ID to request access: ").strip()
        if sid not in list(sections["sectionid"]):
            print("\nInvalid section.\n")
            return
        req = self.csvs.load("requests")
        rid = len(req)+1
        now = datetime.now().strftime("%d-%m-%Y")
        new_row = {"requestid": rid, "employeeid": eid, "sectionid": sid, "date": now, "status": "Pending"}
        req = pd.concat([req, pd.DataFrame([new_row])], ignore_index=True)
        self.csvs.save("requests", req)
        self.csvs.add_log(eid, "Requested Section", sid)
        print("\nRequest submitted.\n")

    def add_file(self, eid):
        sections = self.csvs.load("permissions")
        allowed = sections[sections["employeeid"] == eid]
        if allowed.empty:
            print("\nNo authorized sections.\n")
            return
        print("\nAuthorized Sections:\n")
        print(allowed.to_string(index=False))
        sid = input("Enter section ID to upload file to: ").strip()
        if sid not in list(allowed["sectionid"]):
            print("\nNot authorized for this section.\n")
            return
        fname = input("Enter file name: ").strip()
        files = self.csvs.load("section_files")
        new_row = {"sectionid": sid, "filename": fname, "uploader": eid, "date": datetime.now().strftime("%d-%m-%Y")}
        files = pd.concat([files, pd.DataFrame([new_row])], ignore_index=True)
        self.csvs.save("section_files", files)
        sections_df = self.csvs.load("sections")
        sections_df.loc[sections_df["sectionid"] == sid, "numfiles"] += 1
        self.csvs.save("sections", sections_df)
        self.csvs.add_log(eid, "Add File", f"{fname} in {sid}")
        print("\nFile uploaded.\n")

    def view_request_status(self, eid):
        req = self.csvs.load("requests")
        myreq = req[req["employeeid"] == eid]
        print("\nMy Requests:\n")
        print(myreq.to_string(index=False) if not myreq.empty else "No active requests.")

# ---------- EMPLOYEE PANEL ----------
class EmployeePanel:
    def __init__(self, csvs):
        self.csvs = csvs
        self.fileman = FileManagerEmployee(csvs)
        self.sched = EmployeeScheduler(csvs)
        self.board = WhiteboardManager(csvs)
        self.projreq = ProjectRequestManager(csvs)

    def file_management(self, eid):
        while True:
            print("\n--- FILE MANAGEMENT ---")
            print("1. View Request Status")
            print("2. Request Section Access")
            print("3. Add File to Section")
            print("4. Back")
            ch = input("\nEnter choice: ").strip()
            if ch == "1":
                self.fileman.view_request_status(eid)
            elif ch == "2":
                self.fileman.request_section_access(eid)
            elif ch == "3":
                self.fileman.add_file(eid)
            elif ch == "4":
                break
            else:
                print("\nInvalid option.\n")

    def schedule(self, eid):
        while True:
            print("\n--- SCHEDULE ---")
            print("1. View My Schedule")
            print("2. Request Meeting")
            print("3. Back")
            ch = input("\nEnter choice: ").strip()
            if ch == "1":
                self.sched.view_schedule(eid)
            elif ch == "2":
                self.sched.request_meeting(eid)
            elif ch == "3":
                break
            else:
                print("\nInvalid option.\n")

    def whiteboard(self, eid):
        while True:
            print("\n--- WHITEBOARD ---")
            print("1. Create Whiteboard")
            print("2. View Whiteboard")
            print("3. Post Message")
            print("4. Back")
            ch = input("\nEnter choice: ").strip()
            if ch == "1":
                self.board.create_board(eid)
            elif ch == "2":
                self.board.view_board()
            elif ch == "3":
                self.board.post_message(eid)
            elif ch == "4":
                break
            else:
                print("\nInvalid option.\n")

    def info(self, eid):
        emp = self.csvs.load("employees")
        row = emp[emp["employeeid"] == eid]
        print("\nMy Info:\n")
        print(row.to_string(index=False) if not row.empty else "Not found.")
        if input("\nRequest Project Change? (y/n): ").lower() == "y":
            self.projreq.request_project_change(eid)

    def menu(self, eid):
        while True:
            print("\n========== EMPLOYEE MENU ==========")
            print("1. File Management")
            print("2. Schedule")
            print("3. Whiteboard")
            print("4. Info")
            print("5. Logout")
            ch = input("\nEnter choice: ").strip()
            if ch == "1":
                self.file_management(eid)
            elif ch == "2":
                self.schedule(eid)
            elif ch == "3":
                self.whiteboard(eid)
            elif ch == "4":
                self.info(eid)
            elif ch == "5":
                break
            else:
                print("\nInvalid option.\n")


#### Saivya Kishore #####    Total lines = 213

# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------#

#### Tanzeel ####

# ---------- SCHEDULER ----------
class SchedulerManager:
    def __init__(self, csvs):
        self.csvs = csvs

    def view_employee_schedule(self):
        sch = self.csvs.load("schedules")
        eid = input("Enter Employee ID: ").strip()
        df = sch[sch["employeeid"] == eid]
        print("\nSchedule:\n")
        print(df.to_string(index=False) if not df.empty else "No meetings found.")

    def add_meeting(self):
        sch = self.csvs.load("schedules")
        eid = input("Employee ID: ").strip()
        topic = input("Meeting topic: ").strip()
        date = input("Date (dd-mm-yyyy): ").strip()
        time = input("Time (hh:mm): ").strip()
        new_row = {"employeeid": eid, "meeting": topic, "date": date, "time": time}
        sch = pd.concat([sch, pd.DataFrame([new_row])], ignore_index=True)
        self.csvs.save("schedules", sch)
        self.csvs.add_log("ADMIN", "Add Meeting", f"{eid} - {topic}")
        print("\nMeeting added.\n")

    def remove_meeting(self):
        sch = self.csvs.load("schedules")
        eid = input("Employee ID: ").strip()
        df = sch[sch["employeeid"] == eid]
        print(df.to_string(index=False))
        topic = input("Enter meeting topic to remove: ").strip()
        sch = sch[~((sch["employeeid"] == eid) & (sch["meeting"] == topic))]
        self.csvs.save("schedules", sch)
        self.csvs.add_log("ADMIN", "Remove Meeting", f"{eid} - {topic}")
        print("\nMeeting removed.\n")

    def process_meeting_requests(self):
        sr = self.csvs.load("schedule_requests")
        if sr.empty:
            print("\nNo meeting requests.\n")
            return
        while True:
            print("\nMeeting Requests:\n")
            print(sr.to_string(index=False))
            rid = input("Enter request ID to process (or 'q' to quit): ").strip()
            if rid.lower() == "q":
                break
            if not rid.isdigit() or int(rid) not in list(sr["reqid"].astype(int)):
                print("\nInvalid ID.\n")
                continue
            row = sr[sr["reqid"] == int(rid)].iloc[0]
            d = input("Accept or Deny: ").strip().lower()
            if d == "accept":
                sch = self.csvs.load("schedules")
                new_row = {"employeeid": row["employeeid"], "meeting": row["meeting"],
                           "date": row["date"], "time": row["time"]}
                sch = pd.concat([sch, pd.DataFrame([new_row])], ignore_index=True)
                self.csvs.save("schedules", sch)
                sr.loc[sr["reqid"] == int(rid), "status"] = "Approved"
                self.csvs.add_log("ADMIN", "Approve Meeting", f"{row['employeeid']} - {row['meeting']}")
            else:
                sr.loc[sr["reqid"] == int(rid), "status"] = "Denied"
                self.csvs.add_log("ADMIN", "Deny Meeting", f"{row['employeeid']}")
            self.csvs.save("schedule_requests", sr)
            print(f"\nRequest {rid} {d.capitalize()}.\n")
            if sr.empty:
                print("\nNo more requests.\n")
                break


class EmployeeScheduler:
    def __init__(self, csvs):
        self.csvs = csvs

    def view_schedule(self, eid):
        sch = self.csvs.load("schedules")
        df = sch[sch["employeeid"] == eid]
        print("\nMy Schedule:\n")
        print(df.to_string(index=False) if not df.empty else "No meetings.")

    def request_meeting(self, eid):
        topic = input("Meeting topic: ").strip()
        date = input("Date (dd-mm-yyyy): ").strip()
        time = input("Time (hh:mm): ").strip()
        sr = self.csvs.load("schedule_requests")
        rid = len(sr) + 1
        new_row = {"reqid": rid, "employeeid": eid, "meeting": topic,
                   "date": date, "time": time, "status": "Pending"}
        sr = pd.concat([sr, pd.DataFrame([new_row])], ignore_index=True)
        self.csvs.save("schedule_requests", sr)
        self.csvs.add_log(eid, "Request Meeting", topic)
        print("\nMeeting request sent.\n")


# ---------- SCHEDULER ----------
class SchedulerManager:
    def __init__(self, csvs):
        self.csvs = csvs

    def view_employee_schedule(self):
        sch = self.csvs.load("schedules")
        eid = input("Enter Employee ID: ").strip()
        df = sch[sch["employeeid"] == eid]
        print("\nSchedule:\n")
        print(df.to_string(index=False) if not df.empty else "No meetings found.")

    def add_meeting(self):
        sch = self.csvs.load("schedules")
        eid = input("Employee ID: ").strip()
        topic = input("Meeting topic: ").strip()
        date = input("Date (dd-mm-yyyy): ").strip()
        time = input("Time (hh:mm): ").strip()
        new_row = {"employeeid": eid, "meeting": topic, "date": date, "time": time}
        sch = pd.concat([sch, pd.DataFrame([new_row])], ignore_index=True)
        self.csvs.save("schedules", sch)
        self.csvs.add_log("ADMIN", "Add Meeting", f"{eid} - {topic}")
        print("\nMeeting added.\n")

    def remove_meeting(self):
        sch = self.csvs.load("schedules")
        eid = input("Employee ID: ").strip()
        df = sch[sch["employeeid"] == eid]
        print(df.to_string(index=False))
        topic = input("Enter meeting topic to remove: ").strip()
        sch = sch[~((sch["employeeid"] == eid) & (sch["meeting"] == topic))]
        self.csvs.save("schedules", sch)
        self.csvs.add_log("ADMIN", "Remove Meeting", f"{eid} - {topic}")
        print("\nMeeting removed.\n")

    def process_meeting_requests(self):
        sr = self.csvs.load("schedule_requests")
        if sr.empty:
            print("\nNo meeting requests.\n")
            return
        while True:
            print("\nMeeting Requests:\n")
            print(sr.to_string(index=False))
            rid = input("Enter request ID to process (or 'q' to quit): ").strip()
            if rid.lower() == "q":
                break
            if not rid.isdigit() or int(rid) not in list(sr["reqid"].astype(int)):
                print("\nInvalid ID.\n")
                continue
            row = sr[sr["reqid"] == int(rid)].iloc[0]
            d = input("Accept or Deny: ").strip().lower()
            if d == "accept":
                sch = self.csvs.load("schedules")
                new_row = {"employeeid": row["employeeid"], "meeting": row["meeting"],
                           "date": row["date"], "time": row["time"]}
                sch = pd.concat([sch, pd.DataFrame([new_row])], ignore_index=True)
                self.csvs.save("schedules", sch)
                sr.loc[sr["reqid"] == int(rid), "status"] = "Approved"
                self.csvs.add_log("ADMIN", "Approve Meeting", f"{row['employeeid']} - {row['meeting']}")
            else:
                sr.loc[sr["reqid"] == int(rid), "status"] = "Denied"
                self.csvs.add_log("ADMIN", "Deny Meeting", f"{row['employeeid']}")
            self.csvs.save("schedule_requests", sr)
            print(f"\nRequest {rid} {d.capitalize()}.\n")
            if sr.empty:
                print("\nNo more requests.\n")
                break


class EmployeeScheduler:
    def __init__(self, csvs):
        self.csvs = csvs

    def view_schedule(self, eid):
        sch = self.csvs.load("schedules")
        df = sch[sch["employeeid"] == eid]
        print("\nMy Schedule:\n")
        print(df.to_string(index=False) if not df.empty else "No meetings.")

    def request_meeting(self, eid):
        topic = input("Meeting topic: ").strip()
        date = input("Date (dd-mm-yyyy): ").strip()
        time = input("Time (hh:mm): ").strip()
        sr = self.csvs.load("schedule_requests")
        rid = len(sr) + 1
        new_row = {"reqid": rid, "employeeid": eid, "meeting": topic,
                   "date": date, "time": time, "status": "Pending"}
        sr = pd.concat([sr, pd.DataFrame([new_row])], ignore_index=True)
        self.csvs.save("schedule_requests", sr)
        self.csvs.add_log(eid, "Request Meeting", topic)
        print("\nMeeting request sent.\n")

#### Tanzeel ####  Total lines =189

# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------#

#### Rikil ####

# ---------- WHITEBOARD ----------
class WhiteboardManager:
    def __init__(self, csvs):
        self.csvs = csvs

    def create_board(self, uid):
        name = input("Whiteboard name: ").strip()
        wbid = name[:2].upper() + datetime.now().strftime("%d%m%y")
        wb = self.csvs.load("whiteboards")
        new_row = {"wbid": wbid, "name": name, "creatorid": uid, "created": datetime.now().strftime("%d-%m-%Y")}
        wb = pd.concat([wb, pd.DataFrame([new_row])], ignore_index=True)
        self.csvs.save("whiteboards", wb)
        self.csvs.add_log(uid, "Create Whiteboard", name)
        print(f"\nWhiteboard '{name}' created (ID: {wbid}).\n")

    def delete_board(self, aid):
        wb = self.csvs.load("whiteboards")
        print(wb.to_string(index=False))
        wbid = input("Enter whiteboard ID to delete: ").strip()
        if wbid not in list(wb["wbid"]):
            print("\nInvalid ID.\n")
            return
        wb = wb[wb["wbid"] != wbid]
        self.csvs.save("whiteboards", wb)
        self.csvs.add_log(aid, "Delete Whiteboard", wbid)
        print(f"\nWhiteboard {wbid} deleted.\n")

    def post_message(self, uid):
        wbid = input("Enter whiteboard ID: ").strip()
        msg = input("Message: ").strip()
        msgs = self.csvs.load("whiteboard_messages")
        new_row = {"wbid": wbid, "employeeid": uid, "msg": msg, "time": datetime.now().strftime("%H:%M")}
        msgs = pd.concat([msgs, pd.DataFrame([new_row])], ignore_index=True)
        self.csvs.save("whiteboard_messages", msgs)
        self.csvs.add_log(uid, "Post Message", f"{wbid}")
        print("\nMessage posted.\n")

    def view_board(self):
        wbid = input("Enter whiteboard ID: ").strip()
        msgs = self.csvs.load("whiteboard_messages")
        df = msgs[msgs["wbid"] == wbid]
        print("\nMessages:\n")
        print(df.to_string(index=False) if not df.empty else "No messages.")

    def view_all_boards(self):
        wb = self.csvs.load("whiteboards")
        print("\nWhiteboards:\n")
        print(wb.to_string(index=False) if not wb.empty else "No whiteboards available.")

# ---------- WHITEBOARD ----------
class WhiteboardManager:
    def __init__(self, csvs):
        self.csvs = csvs

    def create_board(self, uid):
        name = input("Whiteboard name: ").strip()
        wbid = name[:2].upper() + datetime.now().strftime("%d%m%y")
        wb = self.csvs.load("whiteboards")
        new_row = {"wbid": wbid, "name": name, "creatorid": uid, "created": datetime.now().strftime("%d-%m-%Y")}
        wb = pd.concat([wb, pd.DataFrame([new_row])], ignore_index=True)
        self.csvs.save("whiteboards", wb)
        self.csvs.add_log(uid, "Create Whiteboard", name)
        print(f"\nWhiteboard '{name}' created (ID: {wbid}).\n")

    def delete_board(self, aid):
        wb = self.csvs.load("whiteboards")
        print(wb.to_string(index=False))
        wbid = input("Enter whiteboard ID to delete: ").strip()
        if wbid not in list(wb["wbid"]):
            print("\nInvalid ID.\n")
            return
        wb = wb[wb["wbid"] != wbid]
        self.csvs.save("whiteboards", wb)
        self.csvs.add_log(aid, "Delete Whiteboard", wbid)
        print(f"\nWhiteboard {wbid} deleted.\n")

    def post_message(self, uid):
        wbid = input("Enter whiteboard ID: ").strip()
        msg = input("Message: ").strip()
        msgs = self.csvs.load("whiteboard_messages")
        new_row = {"wbid": wbid, "employeeid": uid, "msg": msg, "time": datetime.now().strftime("%H:%M")}
        msgs = pd.concat([msgs, pd.DataFrame([new_row])], ignore_index=True)
        self.csvs.save("whiteboard_messages", msgs)
        self.csvs.add_log(uid, "Post Message", f"{wbid}")
        print("\nMessage posted.\n")

    def view_board(self):
        wbid = input("Enter whiteboard ID: ").strip()
        msgs = self.csvs.load("whiteboard_messages")
        df = msgs[msgs["wbid"] == wbid]
        print("\nMessages:\n")
        print(df.to_string(index=False) if not df.empty else "No messages.")

    def view_all_boards(self):
        wb = self.csvs.load("whiteboards")
        print("\nWhiteboards:\n")
        print(wb.to_string(index=False) if not wb.empty else "No whiteboards available.")

# ---------- ADMIN PANEL ----------
class AdminPanel:
    def __init__(self, csvs):
        self.csvs = csvs
        self.fileman = FileManagerAdmin(csvs)
        self.info = EmployeeInfoManager(csvs)
        self.sched = SchedulerManager(csvs)
        self.board = WhiteboardManager(csvs)

    def file_management(self, aid):
        while True:
            print("\n--- FILE MANAGEMENT ---")
            print("1. Create Section")
            print("2. View Sections and Files")
            print("3. View Active Requests")
            print("4. View Past Requests")
            print("5. Back")
            ch = input("\nEnter choice: ").strip()
            if ch == "1":
                self.fileman.create_section(aid)
            elif ch == "2":
                self.fileman.view_sections()
                if input("\nView files? (y/n): ").lower() == "y":
                    self.fileman.view_section_files()
            elif ch == "3":
                self.fileman.process_active_requests(aid)
            elif ch == "4":
                self.fileman.view_past_requests()
            elif ch == "5":
                break
            else:
                print("\nInvalid option.\n")

    def employee_info(self):
        while True:
            print("\n--- EMPLOYEE INFO ---")
            print("1. View Employees")
            print("2. Modify Employees")
            print("3. Back")
            ch = input("\nEnter choice: ").strip()
            if ch == "1":
                self.info.view_all_employees()
            elif ch == "2":
                while True:
                    print("\n1. View Project Requests")
                    print("2. Edit Employee Info")
                    print("3. Back")
                    s = input("\nEnter choice: ").strip()
                    if s == "1":
                        self.info.process_project_requests()
                    elif s == "2":
                        self.info.edit_employee()
                    elif s == "3":
                        break
            elif ch == "3":
                break
            else:
                print("\nInvalid option.\n")

    def whiteboard(self, aid):
        while True:
            print("\n--- WHITEBOARD ---")
            print("1. Create Whiteboard")
            print("2. View All Whiteboards")
            print("3. View Whiteboard Messages")
            print("4. Post Message")
            print("5. Delete Whiteboard")
            print("6. Back")
            ch = input("\nEnter choice: ").strip()
            if ch == "1":
                self.board.create_board(aid)
            elif ch == "2":
                self.board.view_all_boards()
            elif ch == "3":
                self.board.view_board()
            elif ch == "4":
                self.board.post_message(aid)
            elif ch == "5":
                self.board.delete_board(aid)
            elif ch == "6":
                break
            else:
                print("\nInvalid option.\n")

    def schedule(self):
        while True:
            print("\n--- SCHEDULE ---")
            print("1. View Employee Schedule")
            print("2. Add Meeting")
            print("3. Remove Meeting")
            print("4. Process Meeting Requests")
            print("5. Back")
            ch = input("\nEnter choice: ").strip()
            if ch == "1":
                self.sched.view_employee_schedule()
            elif ch == "2":
                self.sched.add_meeting()
            elif ch == "3":
                self.sched.remove_meeting()
            elif ch == "4":
                self.sched.process_meeting_requests()
            elif ch == "5":
                break
            else:
                print("\nInvalid option.\n")

    def menu(self, aid):
        while True:
            print("\n========== ADMIN MENU ==========")
            print("1. File Management")
            print("2. View/Modify Employee Info")
            print("3. Whiteboard")
            print("4. Schedule")
            print("5. Logout")
            ch = input("\nEnter choice: ").strip()
            if ch == "1":
                self.file_management(aid)
            elif ch == "2":
                self.employee_info()
            elif ch == "3":
                self.whiteboard(aid)
            elif ch == "4":
                self.schedule()
            elif ch == "5":
                break
            else:
                print("\nInvalid option.\n")        


### Rikil ####  Total lines = 229

# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------#

# ---------- MAIN SYSTEM ----------
class MainSystem:
    def __init__(self):
        self.csvs = CSVManager()
        self.login = LoginSystem(self.csvs)
        self.admin_panel = AdminPanel(self.csvs)
        self.emp_panel = EmployeePanel(self.csvs)

    def run(self):
        while True:
            user = self.login.login()
            if not user:
                continue
            if user["role"] == "admin":
                self.admin_panel.menu(user["id"])
            else:
                self.emp_panel.menu(user["id"])
            self.login.logout()


if __name__ == "__main__":
    MainSystem().run()
