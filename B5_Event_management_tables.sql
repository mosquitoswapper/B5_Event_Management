CREATE TABLE USER (
User_ID varchar(10) primary key,
name varchar(100) NOT NULL,
Email varchar(100) NOT NULL,
Passsword varchar(255) NOT NULL,
Account_type enum ('Binusian','Lecturer','External','SSO','Campus_service') NOT NULL);

