# B5 Event Management System

Final project for Database Technology (COMP6799001), Group B5, class L3BC.

A website for Binus students to find seminars, workshops and community service events in one place. Organizers post their events, students register as a Participant or Volunteer, and on the event day students check in with an attendance code.

## Team Members

- Dea Angeline Tirta Wijaya
- Jefferson Koo Kurniadi
- Gilbert Orlando

## Features

- Sign up and log in. The account type (Binusian, Lecturer or External) is set from the email address.
- Event catalog with search and a filter for SAT or ComServe points.
- Event details with the number of seats left.
- Register for an event and cancel a registration.
- Check in on the event day with the attendance code.
- My Registrations page for students.
- My Events page for organizers: create, edit, cancel, complete or delete an event.
- Attendance list for each event, which can be downloaded as a CSV file.
- The website checks the quota, the registration deadline, room clashes and room capacity.

## Tech Stack

- Back end: Python Flask
- Database: MySQL (MySQL Workbench)
- Front end: HTML, CSS and JavaScript
- Connector: mysql-connector-python

## Database

The database has 9 tables in 3NF: User, Student, Lecturer, External, Event_type, Room, Event, Registration and Attendance.

- `B5_Event_management_tables.sql`: creates the database and the tables, and inserts the sample data.
- `B5_Event_management_queries.sql`: the queries used by the website.

## How to Run

1. Open MySQL Workbench and run `B5_Event_management_tables.sql`.
2. Copy `config.example.py` and rename the copy to `config.py`. Fill in your own MySQL password.
3. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
4. Run the website:
   ```
   python app.py
   ```
5. Open http://localhost:5050 in your browser.

## Sample Accounts

All sample accounts use the password `123`.

| Email | Account type |
|---|---|
| budi.hartono@binus.edu | Lecturer (organizer) |
| events@technusa.id | External (organizer) |
| rafael.gunawan@binus.ac.id | Binusian |
| andi.pratama@binus.ac.id | Binusian |
| clara.wijaya@binus.ac.id | Binusian |

## Folder Structure

```
B5_Event_Management/
├── app.py                 # Flask routes
├── db.py                  # MySQL connection
├── config.example.py      # copy to config.py
├── requirements.txt
├── B5_Event_management_tables.sql
├── B5_Event_management_queries.sql
├── templates/             # HTML pages
└── static/                # CSS, JavaScript, logo and posters
```

`config.py` is not uploaded because it contains the database password.
