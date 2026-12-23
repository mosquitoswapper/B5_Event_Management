import csv
import io
import os
import random
import string
from datetime import datetime
from functools import wraps

from flask import (Flask, Response, flash, redirect, render_template,
                   request, session, url_for)
from werkzeug.utils import secure_filename

from db import execute, next_id, query

app = Flask(__name__)
app.secret_key = os.urandom(24)
POSTER_FOLDER = os.path.join(app.root_path, "static", "posters")


# ========== HELPERS ==========

def current_user():
    if "user_id" not in session:
        return None
    return query(
        """SELECT u.*, s.NIM, s.Major, l.Lecturer_ID, l.Department,
                  x.Organization_name, x.Contact_person
           FROM User u
           LEFT JOIN Student s  ON s.User_ID = u.User_ID
           LEFT JOIN Lecturer l ON l.User_ID = u.User_ID
           LEFT JOIN `External` x ON x.User_ID = u.User_ID
           WHERE u.User_ID = %s""",
        (session["user_id"],), one=True)


@app.context_processor
def inject_user():
    return {"me": current_user(), "now": datetime.now()}


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapper


def account_type_from_email(email):
    email = email.lower()
    if email.endswith("@binus.ac.id"):
        return "Binusian"
    if email.endswith("@binus.edu"):
        return "Lecturer"
    return "External"


def make_attendance_code():
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


def event_status(event):
    if event.get("Event_status") in ("Cancelled", "Completed"):
        return event["Event_status"]
    now = datetime.now()
    if now < event["Start_date"]:
        return "Upcoming"
    if now <= event["End_date"]:
        return "Ongoing"
    return "Finished"


EVENT_SELECT = """
    SELECT e.*, t.Type_name, t.Points_type, t.Role_type, u.Name AS Organizer_name,
           r.Campus_name, r.Building_name, r.Room_name, r.Capacity,
           (SELECT COUNT(*) FROM Registration g
             WHERE g.Event_ID = e.Event_ID
               AND g.Registration_status = 'Registered') AS Registered,
           (SELECT COUNT(*) FROM Attendance a
             JOIN Registration g ON g.Registration_ID = a.Registration_ID
             WHERE g.Event_ID = e.Event_ID) AS Attended
    FROM Event e
    JOIN Event_type t ON t.Type_ID = e.Type_ID
    JOIN User u ON u.User_ID = e.User_ID
    LEFT JOIN Room r ON r.Room_ID = e.Room_ID
"""


def get_event(event_id):
    event = query(EVENT_SELECT + " WHERE e.Event_ID = %s", (event_id,), one=True)
    if event:
        event["Status"] = event_status(event)
    return event


# ========== ACCOUNT ==========

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        f = request.form
        name = f["name"].strip()
        email = f["email"].strip().lower()
        password = f["password"]
        phone = f.get("phone", "").strip()
        account_type = account_type_from_email(email)
        extra = {k: f.get(k, "").strip() for k in
                 ("nim", "major", "lecturer_id", "department",
                  "organization_name", "contact_person", "address", "website")}

        if not phone:
            flash("Phone number is required.", "danger")
        elif query("SELECT 1 FROM User WHERE Email = %s", (email,), one=True):
            flash("This email is already registered.", "danger")
        elif len(password) < 3:
            flash("Password must be at least 3 characters.", "danger")
        elif account_type == "Binusian" and not (extra["nim"] and extra["major"]):
            flash("Binus students must fill in NIM and Major.", "danger")
        elif account_type == "Binusian" and query("SELECT 1 FROM Student WHERE NIM = %s", (extra["nim"],), one=True):
            flash("This NIM is already registered.", "danger")
        elif account_type == "Lecturer" and not (extra["lecturer_id"] and extra["department"]):
            flash("Lecturers must fill in Lecturer ID and Department.", "danger")
        elif account_type == "Lecturer" and query("SELECT 1 FROM Lecturer WHERE Lecturer_ID = %s", (extra["lecturer_id"],), one=True):
            flash("This Lecturer ID is already registered.", "danger")
        elif account_type == "External" and not (extra["organization_name"] and extra["contact_person"] and extra["address"]):
            flash("Please fill in organization name, contact person and address.", "danger")
        else:
            user_id = next_id("User", "User_ID", "U", 3)
            execute("INSERT INTO User VALUES (%s, %s, %s, %s, %s, %s)",
                    (user_id, name, email,
                     password,
                     phone, account_type))
            if account_type == "Binusian":
                execute("INSERT INTO Student VALUES (%s, %s, %s)", (user_id, extra["nim"], extra["major"]))
            elif account_type == "Lecturer":
                execute("INSERT INTO Lecturer VALUES (%s, %s, %s)", (user_id, extra["lecturer_id"], extra["department"]))
            else:
                execute("INSERT INTO `External` VALUES (%s, %s, %s, %s, %s)",
                        (user_id, extra["organization_name"], extra["contact_person"],
                         extra["address"], extra["website"] or None))
            session["user_id"] = user_id
            flash(f"Welcome, {name}! Your account type is {account_type}.", "success")
            return redirect(url_for("catalog"))
    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = query("SELECT * FROM User WHERE Email = %s",
                     (request.form["email"].strip().lower(),), one=True)
        if user and user["Password"] == request.form["password"]:
            session["user_id"] = user["User_ID"]
            flash(f"Welcome back, {user['Name']}!", "success")
            return redirect(request.args.get("next") or url_for("catalog"))
        flash("Wrong email or password.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You are logged out.", "info")
    return redirect(url_for("catalog"))


# ========== EVENT ==========

@app.route("/")
def catalog():
    type_id = request.args.get("type", "")
    points = request.args.get("points", "")
    place = request.args.get("place", "")
    search = request.args.get("q", "").strip()
    show_past = request.args.get("past") == "1"

    sql = EVENT_SELECT + " WHERE 1 = 1"
    params = []
    if type_id:
        sql += " AND e.Type_ID = %s"
        params.append(type_id)
    if points:
        sql += " AND t.Points_type = %s"
        params.append(points)
    if place == "binus":
        sql += " AND e.Room_ID IS NOT NULL"
    elif place == "outside":
        sql += " AND e.Location IS NOT NULL"
    elif place == "online":
        sql += " AND e.Meeting_URL IS NOT NULL"
    if search:
        sql += " AND (e.Title LIKE %s OR e.Event_description LIKE %s)"
        params += [f"%{search}%", f"%{search}%"]
    if not show_past:
        sql += " AND e.End_date >= NOW() AND e.Event_status = 'Open'"
    sql += " ORDER BY e.Start_date"

    events = query(sql, tuple(params))
    for e in events:
        e["Status"] = event_status(e)
    types = query("SELECT * FROM Event_type ORDER BY Type_name")
    return render_template("catalog.html", events=events, types=types,
                           f={"type": type_id, "points": points, "place": place,
                              "q": search, "past": show_past})


@app.route("/event/<event_id>")
def event_detail(event_id):
    event = get_event(event_id)
    if not event:
        flash("Event not found.", "danger")
        return redirect(url_for("catalog"))

    my_registration = my_attendance = None
    if "user_id" in session:
        my_registration = query(
            """SELECT * FROM Registration WHERE Event_ID = %s AND User_ID = %s
               AND Registration_status = 'Registered'""",
            (event_id, session["user_id"]), one=True)
        if my_registration:
            my_attendance = query(
                "SELECT * FROM Attendance WHERE Registration_ID = %s",
                (my_registration["Registration_ID"],), one=True)
    return render_template("event_detail.html", e=event,
                           reg=my_registration, att=my_attendance)


# ========== STUDENT ==========

@app.route("/event/<event_id>/register", methods=["POST"])
@login_required
def register(event_id):
    me = current_user()
    event = get_event(event_id)
    role = event["Role_type"]
    old = query("SELECT * FROM Registration WHERE Event_ID = %s AND User_ID = %s",
                (event_id, me["User_ID"]), one=True)

    if not me["NIM"]:
        flash("Only Binus students can register for events.", "danger")
    elif event["User_ID"] == me["User_ID"]:
        flash("You are the organizer of this event.", "warning")
    elif event["Status"] in ("Cancelled", "Completed", "Finished"):
        flash(f"This event is {event['Status'].lower()}.", "danger")
    elif datetime.now() > event["Registration_deadline"]:
        flash("Registration for this event is closed.", "danger")
    elif old and old["Registration_status"] == "Registered":
        flash("You already registered for this event.", "warning")
    elif event["Registered"] >= event["Quota"]:
        flash("Sorry, the quota is full.", "danger")
    elif old:
        execute("""UPDATE Registration SET Registration_time = %s,
                   Registration_status = 'Registered' WHERE Registration_ID = %s""",
                (datetime.now(), old["Registration_ID"]))
        flash(f"You are registered again as {role}!", "success")
    else:
        execute("INSERT INTO Registration VALUES (%s, %s, %s, %s, 'Registered')",
                (next_id("Registration", "Registration_ID", "REG", 3),
                event_id, me["User_ID"], datetime.now()))
        flash(f"You are registered as {role}!", "success")
    return redirect(url_for("event_detail", event_id=event_id))


@app.route("/event/<event_id>/cancel", methods=["POST"])
@login_required
def cancel(event_id):
    event = get_event(event_id)
    if event["Status"] != "Upcoming":
        flash("You can only cancel before the event starts.", "danger")
    else:
        execute("""UPDATE Registration SET Registration_status = 'Cancelled'
                WHERE Event_ID = %s AND User_ID = %s""", (event_id, session["user_id"]))
        flash("Your registration is cancelled.", "info")
    return redirect(url_for("event_detail", event_id=event_id))


@app.route("/event/<event_id>/checkin", methods=["POST"])
@login_required
def checkin(event_id):
    event = get_event(event_id)
    code = request.form.get("code", "").strip().upper()
    reg = query("""SELECT * FROM Registration WHERE Event_ID = %s AND User_ID = %s
                AND Registration_status = 'Registered'""",
                (event_id, session["user_id"]), one=True)

    if not event["Attendance_code"]:
        flash("This event does not record attendance.", "warning")
    elif not reg:
        flash("You must register for this event first.", "danger")
    elif event["Status"] != "Ongoing":
        flash("Check-in is only open between the start and end time of the event.", "danger")
    elif query("SELECT 1 FROM Attendance WHERE Registration_ID = %s", (reg["Registration_ID"],), one=True):
        flash("You already checked in.", "info")
    elif code != event["Attendance_code"].upper():
        flash("Wrong attendance code.", "danger")
    else:
        execute("INSERT INTO Attendance VALUES (%s, %s, %s)",
                (next_id("Attendance", "Attendance_ID", "ATT", 3),
                reg["Registration_ID"], datetime.now()))
        flash("Check-in successful. Enjoy the event!", "success")
    return redirect(url_for("event_detail", event_id=event_id))


@app.route("/my-registrations")
@login_required
def my_registrations():
    rows = query(
        """SELECT g.*, e.Title, e.Start_date, e.End_date, t.Points_type, t.Role_type AS Role, e.Event_status,
                    a.Check_in_time
            FROM Registration g
            JOIN Event e ON e.Event_ID = g.Event_ID
            JOIN Event_type t ON t.Type_ID = e.Type_ID
            LEFT JOIN Attendance a ON a.Registration_ID = g.Registration_ID
            WHERE g.User_ID = %s
            ORDER BY e.Start_date DESC""",
        (session["user_id"],))
    for r in rows:
        r["Status"] = event_status(r)
    return render_template("my_registrations.html", rows=rows)


# ========== ORGANIZER ==========

def read_event_form(ignore=None):
    f = request.form
    data = {
        "Registration_deadline": f["registration_deadline"],
        "Type_ID": f["type_id"],
        "Room_ID": f.get("room_id") or None,
        "Title": f["title"].strip(),
        "Event_description": f.get("description", "").strip(),
        "Start_date": f["start_time"],
        "End_date": f["end_time"],
        "Location": f.get("location", "").strip() or None,
        "Meeting_URL": f.get("meeting_url", "").strip() or None,
        "Price": int(f.get("price") or 0),
        "Quota": int(f.get("quota") or 0),
        "Record_attendance": f.get("record_attendance") == "on",
    }
    start = datetime.fromisoformat(data["Start_date"])
    end = datetime.fromisoformat(data["End_date"])

    if not data["Title"]:
        return data, "Title is required."
    deadline = datetime.fromisoformat(data["Registration_deadline"])
    if end <= start:
        return data, "End time must be after start time."
    if deadline > start:
        return data, "Registration deadline must be before the event starts."
    if not (data["Room_ID"] or data["Location"] or data["Meeting_URL"]):
        return data, "Choose a Binus room, an outside location, or a meeting link."
    if data["Price"] < 0:
        return data, "Price cannot be negative."
    if data["Quota"] <= 0:
        return data, "Quota must be more than 0."
    if room_is_busy(data["Room_ID"], data["Start_date"], data["End_date"], ignore):
        return data, "This room is already used by another event at that time."
    if data["Room_ID"] and not data["Meeting_URL"]:
        room = query("SELECT Capacity FROM Room WHERE Room_ID = %s", (data["Room_ID"],), one=True)
        if data["Quota"] > room["Capacity"]:
            return data, f"Quota is more than the room capacity ({room['Capacity']})."
    points = query("SELECT Points_type FROM Event_type WHERE Type_ID = %s", (data["Type_ID"],), one=True)
    if points and points["Points_type"] != "None":
        data["Record_attendance"] = True
    return data, None


def room_is_busy(room_id, start, end, ignore_event_id=None):
    if not room_id:
        return False
    return query(
        """SELECT 1 FROM Event WHERE Room_ID = %s AND Event_status <> 'Cancelled'
        AND Event_ID <> %s AND Start_date < %s AND End_date > %s""",
        (room_id, ignore_event_id or "", end, start), one=True) is not None


def save_poster(event_id):
    file = request.files.get("poster")
    if not file or not file.filename:
        return None
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in (".png", ".jpg", ".jpeg", ".webp"):
        flash("Poster must be a PNG, JPG or WEBP image, so it was not saved.", "warning")
        return None
    name = secure_filename(f"{event_id}{ext}")
    os.makedirs(POSTER_FOLDER, exist_ok=True)
    file.save(os.path.join(POSTER_FOLDER, name))
    return name


@app.route("/my-events")
@login_required
def my_events():
    events = query(EVENT_SELECT + " WHERE e.User_ID = %s ORDER BY e.Start_date DESC",
                (session["user_id"],))
    for e in events:
        e["Status"] = event_status(e)
    return render_template("my_events.html", events=events)


@app.route("/my-events/new", methods=["GET", "POST"])
@login_required
def create_event():
    if request.method == "POST":
        data, error = read_event_form()
        if error:
            flash(error, "danger")
        else:
            event_id = next_id("Event", "Event_ID", "E", 3)
            code = make_attendance_code() if data["Record_attendance"] else None
            poster = save_poster(event_id)
            execute(
                """INSERT INTO Event (Event_ID, User_ID, Type_ID, Room_ID, Title,
                        Event_description, Poster, Start_date, End_date,
                        Registration_deadline, Location, Meeting_URL, Price,
                        Quota, Attendance_code, Event_status)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'Open')""",
                    (event_id, session["user_id"], data["Type_ID"], data["Room_ID"], data["Title"],
                    data["Event_description"], poster, data["Start_date"], data["End_date"],
                    data["Registration_deadline"],
                    data["Location"], data["Meeting_URL"], data["Price"],
                    data["Quota"], code))
            flash("Event published!" + (f" Attendance code: {code}" if code else ""), "success")
            return redirect(url_for("attendees", event_id=event_id))
    return render_template("event_form.html", e=None, form=request.form,
                           types=query("SELECT * FROM Event_type ORDER BY Type_name"),
                           rooms=query("SELECT * FROM Room ORDER BY Campus_name, Room_ID"))


def own_event_or_none(event_id):
    event = get_event(event_id)
    if not event or event["User_ID"] != session["user_id"]:
        flash("You can only manage your own events.", "danger")
        return None
    return event


@app.route("/my-events/<event_id>/edit", methods=["GET", "POST"])
@login_required
def edit_event(event_id):
    event = own_event_or_none(event_id)
    if not event:
        return redirect(url_for("my_events"))
    if request.method == "POST":
        data, error = read_event_form(ignore=event_id)
        if not error and data["Quota"] < event["Registered"]:
            error = f"Quota cannot be lower than current registrations ({event['Registered']})."
        if error:
            flash(error, "danger")
        else:
            code = event["Attendance_code"]
            if data["Record_attendance"] and not code:
                code = make_attendance_code()
            elif not data["Record_attendance"]:
                code = None
            poster = save_poster(event_id) or event["Poster"]
            execute(
                """UPDATE Event SET Type_ID=%s, Room_ID=%s, Title=%s, Event_description=%s,
                    Poster=%s, Start_date=%s, End_date=%s, Registration_deadline=%s,
                    Location=%s, Meeting_URL=%s, Price=%s,
                    Quota=%s, Attendance_code=%s
                    WHERE Event_ID=%s""",
                (data["Type_ID"], data["Room_ID"], data["Title"], data["Event_description"],
                    poster, data["Start_date"], data["End_date"], data["Registration_deadline"],
                    data["Location"], data["Meeting_URL"],
                    data["Price"], data["Quota"],
                    code, event_id))
            flash("Event updated.", "success")
            return redirect(url_for("attendees", event_id=event_id))
    return render_template("event_form.html", e=event, form=request.form,
                           types=query("SELECT * FROM Event_type ORDER BY Type_name"),
                           rooms=query("SELECT * FROM Room ORDER BY Campus_name, Room_ID"))


@app.route("/my-events/<event_id>/status", methods=["POST"])
@login_required
def change_event_status(event_id):
    event = own_event_or_none(event_id)
    if not event:
        return redirect(url_for("my_events"))
    new_status = request.form.get("status")
    if event["Event_status"] != "Open":
        flash(f"This event is already {event['Event_status'].lower()}.", "warning")
    elif new_status == "Cancelled":
        execute("UPDATE Event SET Event_status = 'Cancelled' WHERE Event_ID = %s", (event_id,))
        flash("Event cancelled. Registered students will see it as cancelled.", "info")
    elif new_status == "Completed" and datetime.now() >= event["Start_date"]:
        execute("UPDATE Event SET Event_status = 'Completed' WHERE Event_ID = %s", (event_id,))
        flash("Event marked as completed. Check-in is now closed.", "success")
    else:
        flash("An event can only be completed after it has started.", "danger")
    return redirect(url_for("attendees", event_id=event_id))


@app.route("/my-events/<event_id>/delete", methods=["POST"])
@login_required
def delete_event(event_id):
    event = own_event_or_none(event_id)
    if event:
        if query("SELECT 1 FROM Registration WHERE Event_ID = %s", (event_id,), one=True):
            flash("This event already has registrations, so it cannot be deleted.", "danger")
            return redirect(url_for("attendees", event_id=event_id))
        execute("DELETE FROM Event WHERE Event_ID = %s", (event_id,))
        flash("Event deleted.", "info")
    return redirect(url_for("my_events"))


ATTENDEE_SQL = """
    SELECT g.Registration_ID, u.Name, s.NIM, s.Major, u.Email, u.Phone_number, t.Role_type AS Role,
        g.Registration_time, g.Registration_status, a.Check_in_time
    FROM Registration g
    JOIN Event e ON e.Event_ID = g.Event_ID
    JOIN Event_type t ON t.Type_ID = e.Type_ID
    JOIN User u ON u.User_ID = g.User_ID
    JOIN Student s ON s.User_ID = g.User_ID
    LEFT JOIN Attendance a ON a.Registration_ID = g.Registration_ID
    WHERE g.Event_ID = %s
    ORDER BY g.Registration_status, u.Name
"""


@app.route("/my-events/<event_id>")
@login_required
def attendees(event_id):
    event = own_event_or_none(event_id)
    if not event:
        return redirect(url_for("my_events"))
    return render_template("attendees.html", e=event, rows=query(ATTENDEE_SQL, (event_id,)))


@app.route("/my-events/<event_id>/attendance.csv")
@login_required
def download_attendance(event_id):
    event = own_event_or_none(event_id)
    if not event:
        return redirect(url_for("my_events"))
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["Event", event["Title"]])
    writer.writerow(["Points type", event["Points_type"]])
    writer.writerow([])
    writer.writerow(["Name", "NIM", "Major", "Email", "Phone", "Role", "Registration time",
                    "Status", "Check-in time", "Attended"])
    for r in query(ATTENDEE_SQL, (event_id,)):
        if r["Registration_status"] == "Cancelled":
            continue
        writer.writerow([r["Name"], r["NIM"], r["Major"], r["Email"], r["Phone_number"], r["Role"],
                        r["Registration_time"], r["Registration_status"], r["Check_in_time"] or "",
                        "Yes" if r["Check_in_time"] else "No"])
    return Response(out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=attendance_{event_id}.csv"})


if __name__ == "__main__":
    app.run(debug=True, port=5050)
