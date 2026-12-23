USE B5_Event_Management_System;

-- Event Catalog
SELECT e.Event_ID, e.Title, t.Type_name, t.Points_type, u.Name AS Organizer_name, r.Room_name, e.Location, e.Start_date
FROM Event e
JOIN Event_type t ON t.Type_ID = e.Type_ID
JOIN User u ON u.User_ID = e.User_ID
LEFT JOIN Room r ON r.Room_ID = e.Room_ID
WHERE e.End_date >= NOW() AND e.Event_status = 'Open'
ORDER BY e.Start_date;

-- Search Events
SELECT Event_ID, Title, Start_date
FROM Event
WHERE Title LIKE '%workshop%' OR Event_description LIKE '%workshop%'
ORDER BY Start_date;

-- Filtering
SELECT e.Event_ID, e.Title, t.Type_name, t.Points_type
FROM Event e
JOIN Event_type t ON t.Type_ID = e.Type_ID
WHERE t.Points_type = 'SAT'
ORDER BY e.Start_date;

-- Event Detail
SELECT e.*, t.Type_name, t.Points_type, u.Name AS Organizer_name, r.Building_name, r.Room_name
FROM Event e
JOIN Event_type t ON t.Type_ID = e.Type_ID
JOIN User u ON u.User_ID = e.User_ID
LEFT JOIN Room r ON r.Room_ID = e.Room_ID
WHERE e.Event_ID = 'E004';

-- My Registrations
SELECT e.Title, e.Start_date, t.Points_type, t.Role_type, g.Registration_status, a.Check_in_time
FROM Registration g
JOIN Event e ON e.Event_ID = g.Event_ID
JOIN Event_type t ON t.Type_ID = e.Type_ID
LEFT JOIN Attendance a ON a.Registration_ID = g.Registration_ID
WHERE g.User_ID = 'U004'
ORDER BY e.Start_date DESC;

-- My Events
SELECT e.Event_ID, e.Title, e.Event_status, t.Role_type, e.Quota,
      (SELECT COUNT(*) FROM Registration g
        WHERE g.Event_ID = e.Event_ID
          AND g.Registration_status = 'Registered') AS Registered,
      (SELECT COUNT(*) FROM Attendance a
        JOIN Registration g ON g.Registration_ID = a.Registration_ID
        WHERE g.Event_ID = e.Event_ID) AS Attended
FROM Event e
JOIN Event_type t ON t.Type_ID = e.Type_ID
WHERE e.User_ID = 'U001'
ORDER BY e.Start_date DESC;

-- Attendees
SELECT g.Registration_ID, u.Name, s.NIM, s.Major, u.Email, u.Phone_number, t.Role_type,
      g.Registration_time, g.Registration_status, a.Check_in_time
FROM Registration g
JOIN Event e ON e.Event_ID = g.Event_ID
JOIN Event_type t ON t.Type_ID = e.Type_ID
JOIN User u ON u.User_ID = g.User_ID
JOIN Student s ON s.User_ID = g.User_ID
LEFT JOIN Attendance a ON a.Registration_ID = g.Registration_ID
WHERE g.Event_ID = 'E001'
ORDER BY g.Registration_status, u.Name;

-- Check Room
SELECT Event_ID, Title, Start_date, End_date
FROM Event
WHERE Room_ID = 'R002' AND Event_status <> 'Cancelled'
  AND Start_date < '2026-12-15 12:00' AND End_date > '2026-12-15 10:00';

START TRANSACTION;

-- Create Event
INSERT INTO Event (Event_ID, User_ID, Type_ID, Room_ID, Title, Event_description, Poster, Start_date, End_date,
                  Registration_deadline, Location, Meeting_URL, Price, Quota,
                  Attendance_code, Event_status)
VALUES ('E901', 'U001', 'T03', 'R002', 'Database Workshop', 'Learn SQL with MySQL.', NULL, '2026-12-22 10:00', '2026-12-22 12:00',
        '2026-12-21 23:59', NULL, NULL, 0, 20, 'DBS901', 'Open');

-- Update Event
UPDATE Event SET Title = 'Database Workshop for Beginners', Quota = 30
WHERE Event_ID = 'E901';

-- Delete Event
DELETE FROM Event WHERE Event_ID = 'E901';

-- Register
INSERT INTO Registration VALUES ('REG901', 'E006', 'U005', NOW(), 'Registered');

-- Cancel Registration
UPDATE Registration SET Registration_status = 'Cancelled'
WHERE Event_ID = 'E006' AND User_ID = 'U005';

-- Check In
INSERT INTO Attendance VALUES ('ATT901', 'REG011', NOW());

ROLLBACK;
