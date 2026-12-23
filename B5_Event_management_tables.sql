DROP DATABASE IF EXISTS B5_Event_Management_System;
CREATE DATABASE B5_Event_Management_System;
USE B5_Event_Management_System;

-- User
CREATE TABLE User (
    User_ID       VARCHAR(10)  PRIMARY KEY,
    Name          VARCHAR(100) NOT NULL,
    Email         VARCHAR(100) NOT NULL UNIQUE,
    Password      VARCHAR(100) NOT NULL,
    Phone_number  VARCHAR(20)  NOT NULL,
    Account_type  ENUM('Binusian','Lecturer','External') NOT NULL
);

-- Student
CREATE TABLE Student (
    User_ID  VARCHAR(10)  PRIMARY KEY,
    NIM      VARCHAR(10)  NOT NULL UNIQUE,
    Major    VARCHAR(100) NOT NULL,
    FOREIGN KEY (User_ID) REFERENCES User(User_ID)
);

-- Lecturer
CREATE TABLE Lecturer (
    User_ID      VARCHAR(10)  PRIMARY KEY,
    Lecturer_ID  VARCHAR(10)  NOT NULL UNIQUE,
    Department   VARCHAR(100) NOT NULL,
    FOREIGN KEY (User_ID) REFERENCES User(User_ID)
);

-- External
CREATE TABLE `External` (
    User_ID            VARCHAR(10)  PRIMARY KEY,
    Organization_name  VARCHAR(100) NOT NULL,
    Contact_person     VARCHAR(100) NOT NULL,
    Address            VARCHAR(255) NOT NULL,
    Website            VARCHAR(100) NULL,
    FOREIGN KEY (User_ID) REFERENCES User(User_ID)
);

-- Event_type
CREATE TABLE Event_type (
    Type_ID      VARCHAR(10) PRIMARY KEY,
    Type_name    VARCHAR(50) NOT NULL UNIQUE,
    Points_type  ENUM('SAT','ComServe','None') NOT NULL DEFAULT 'None',
    Role_type    ENUM('Participant','Volunteer') NOT NULL
);

-- Room
CREATE TABLE Room (
    Room_ID        VARCHAR(10) PRIMARY KEY,
    Campus_name    VARCHAR(50) NOT NULL,
    Building_name  VARCHAR(50) NOT NULL,
    Room_name      VARCHAR(50) NOT NULL,
    Capacity       INT NOT NULL
);

-- Event
CREATE TABLE Event (
    Event_ID               VARCHAR(10)  PRIMARY KEY,
    User_ID                VARCHAR(10)  NOT NULL,
    Type_ID                VARCHAR(10)  NOT NULL,
    Room_ID                VARCHAR(10)  NULL,
    Title                  VARCHAR(150) NOT NULL,
    Event_description      TEXT,
    Poster                 VARCHAR(255) NULL,
    Start_date             DATETIME     NOT NULL,
    End_date               DATETIME     NOT NULL,
    Registration_deadline  DATETIME     NOT NULL,
    Location               VARCHAR(255) NULL,
    Meeting_URL            VARCHAR(255) NULL,
    Price                  INT NOT NULL DEFAULT 0,
    Quota                  INT          NOT NULL,
    Attendance_code        VARCHAR(10)  NULL,
    Event_status           ENUM('Open','Cancelled','Completed') NOT NULL DEFAULT 'Open',
    FOREIGN KEY (User_ID) REFERENCES User(User_ID),
    FOREIGN KEY (Type_ID) REFERENCES Event_type(Type_ID),
    FOREIGN KEY (Room_ID) REFERENCES Room(Room_ID)
);

-- Registration
CREATE TABLE Registration (
    Registration_ID      VARCHAR(10) PRIMARY KEY,
    Event_ID             VARCHAR(10) NOT NULL,
    User_ID              VARCHAR(10) NOT NULL,
    Registration_time    DATETIME NOT NULL,
    Registration_status  ENUM('Registered','Cancelled') NOT NULL DEFAULT 'Registered',
    UNIQUE (Event_ID, User_ID),
    FOREIGN KEY (Event_ID) REFERENCES Event(Event_ID),
    FOREIGN KEY (User_ID) REFERENCES Student(User_ID)
);

-- Attendance
CREATE TABLE Attendance (
    Attendance_ID    VARCHAR(10) PRIMARY KEY,
    Registration_ID  VARCHAR(10) NOT NULL UNIQUE,
    Check_in_time    DATETIME NOT NULL,
    FOREIGN KEY (Registration_ID) REFERENCES Registration(Registration_ID)
);

INSERT INTO User VALUES
('U001','Budi Hartono','budi.hartono@binus.edu','123','081211110001','Lecturer'),
('U002','Rafael Gunawan','rafael.gunawan@binus.ac.id','123','081211110002','Binusian'),
('U003','TechNusa Academy','events@technusa.id','123','0215550123','External'),
('U004','Andi Pratama','andi.pratama@binus.ac.id','123','081211110004','Binusian'),
('U005','Clara Wijaya','clara.wijaya@binus.ac.id','123','081211110005','Binusian'),
('U006','Kevin Santoso','kevin.santoso@binus.ac.id','123','081211110006','Binusian'),
('U007','Nadia Putri','nadia.putri@binus.ac.id','123','081211110007','Binusian');

INSERT INTO Student VALUES
('U002','2702451201','Computer Science'),
('U004','2702451202','Information Systems'),
('U005','2802451203','Accounting'),
('U006','2802451204','Computer Science'),
('U007','2702451205','Management');

INSERT INTO Lecturer VALUES
('U001','D6512','Computer Science');

INSERT INTO `External` VALUES
('U003','TechNusa Academy','Dimas Wirawan','Jl. Jend. Sudirman No. 21, Jakarta','technusa.id');

INSERT INTO Event_type VALUES
('T01','Seminar','SAT','Participant'),
('T02','Teaching','ComServe','Volunteer'),
('T03','Workshop','None','Participant'),
('T04','Hackathon','SAT','Participant'),
('T05','Community Service','ComServe','Volunteer');

INSERT INTO Room VALUES
('R001','Kemanggisan','Anggrek','Auditorium',200),
('R002','Kemanggisan','Syahdan','Room 0701',40),
('R003','Senayan','FX','Auditorium',300);

INSERT INTO Event VALUES
('E001','U001','T01','R001','Career Talk: Building a Career in Tech',
'Industry speakers share how to start a career in software engineering and data.',
'career_talk.png',
'2026-11-14 09:00','2026-11-14 12:00','2026-11-13 23:59',NULL,NULL,0,150,'CT7K2Q','Completed'),
('E002','U002','T02',NULL,'Teaching Kids at Panti Asuhan Kasih Bunda',
'Volunteers teach basic English and math to children at the orphanage.',
'teaching_kids.png',
'2026-11-21 08:00','2026-11-21 14:00','2026-11-18 23:59','Jl. Melati No. 5, Bekasi',NULL,0,20,'PA4M9X','Completed'),
('E003','U003','T03',NULL,'Intro to Cloud Computing Workshop',
'Hands-on online workshop on deploying a simple web app to the cloud.',
'cloud_workshop.png',
'2026-11-25 19:00','2026-11-25 21:00','2026-11-24 23:59',NULL,'https://zoom.us/j/84512367890',50000,100,NULL,'Completed'),
('E004','U001','T03','R002','UI/UX Design Workshop',
'Learn the basics of user research, wireframing and prototyping in Figma.',
'uiux_workshop.png',
'2026-12-15 08:00','2026-12-15 20:00','2026-12-15 08:00',NULL,NULL,0,30,'UX5D8K','Open'),
('E005','U002','T05',NULL,'Beach Cleanup at Ancol',
'Join us to clean the beach and sort plastic waste for recycling.',
'beach_cleanup.png',
'2026-12-20 07:00','2026-12-20 11:00','2026-12-18 23:59','Pantai Ancol, Jakarta Utara',NULL,0,25,'BC3R7W','Open'),
('E006','U003','T01','R003','Data Science in Industry Seminar',
'Hybrid seminar on how companies use data science. Join on site or online.',
'data_science.png',
'2027-01-10 13:00','2027-01-10 16:00','2027-01-08 23:59',NULL,'https://zoom.us/j/99887766550',25000,250,'DS9P4L','Open');

INSERT INTO Registration VALUES
('REG001','E001','U004','2026-11-02 10:15','Registered'),
('REG002','E001','U005','2026-11-03 14:20','Registered'),
('REG003','E001','U002','2026-11-04 08:30','Registered'),
('REG004','E001','U007','2026-11-05 19:40','Cancelled'),
('REG005','E002','U005','2026-11-10 11:00','Registered'),
('REG006','E002','U004','2026-11-11 16:45','Registered'),
('REG007','E002','U006','2026-11-12 09:10','Cancelled'),
('REG008','E003','U006','2026-11-18 20:00','Registered'),
('REG009','E003','U007','2026-11-19 13:30','Registered'),
('REG010','E004','U004','2026-12-08 09:00','Registered'),
('REG011','E004','U006','2026-12-09 15:10','Registered');

INSERT INTO Attendance VALUES
('ATT001','REG001','2026-11-14 09:05'),
('ATT002','REG002','2026-11-14 09:12'),
('ATT003','REG003','2026-11-14 08:58'),
('ATT004','REG005','2026-11-21 08:20'),
('ATT005','REG006','2026-11-21 08:25');
