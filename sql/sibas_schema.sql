-- ============================================================
-- SIBAS DATABASE INITIALIZATION & DATA SEEDING SCRIPT
-- PAN-ATLANTIC UNIVERSITY - SCHOOL OF SCIENCE AND TECHNOLOGY
-- ============================================================

-- ALL PASSWORDS ARE BCRYPT HASHES OF "password123" FOR DEMO PURPOSES.


-- Drop existing tables to allow a clean reset
DROP TABLE IF EXISTS AuditLog CASCADE;
DROP TABLE IF EXISTS AttendanceRecord CASCADE;
DROP TABLE IF EXISTS AttendanceSession CASCADE;
DROP TABLE IF EXISTS Teach CASCADE;
DROP TABLE IF EXISTS Enroll CASCADE;
DROP TABLE IF EXISTS UserAccount CASCADE;
DROP TABLE IF EXISTS Lecturer CASCADE;
DROP TABLE IF EXISTS Student CASCADE;
DROP TABLE IF EXISTS Course CASCADE;
DROP TABLE IF EXISTS Programme CASCADE;
DROP TABLE IF EXISTS Department CASCADE;

-- ============================================================
-- 1. DEPARTMENTS 
-- ============================================================
CREATE TABLE Department (
    DepartmentName VARCHAR(100) PRIMARY KEY
);

INSERT INTO Department (DepartmentName) VALUES
('SCHOOL OF SCIENCE AND TECHNOLOGY'),
('SCHOOL OF MEDIA AND COMMUNICATION'),
('SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES');

-- ============================================================
-- 2. PROGRAMMES
-- ============================================================
CREATE TABLE Programme (
    ProgrammeName VARCHAR(100) PRIMARY KEY,
    DepartmentName VARCHAR(100) REFERENCES Department(DepartmentName) ON DELETE CASCADE
);

INSERT INTO Programme (ProgrammeName, DepartmentName) VALUES
('BSc. Computer Science', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('BSc. Software Engineering', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('BSc. Information Science and Media Studies', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('BSc. Mass Communication', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('BSc. Accounting', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('BSc. Economics', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES');

-- ============================================================
-- 3. COURSES 
-- ============================================================
CREATE TABLE Course (
    CourseCode VARCHAR(20) PRIMARY KEY,
    CourseTitle VARCHAR(150) NOT NULL,
    AttendanceThreshold DECIMAL(5,2) DEFAULT 80.00,
    DepartmentName VARCHAR(100) REFERENCES Department(DepartmentName) ON DELETE CASCADE
);

INSERT INTO Course (CourseCode, CourseTitle, AttendanceThreshold, DepartmentName) VALUES
('COS101', 'Introduction to Computing', 80.00, 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('COS211', 'Object Oriented Programming', 80.00, 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('COS312', 'Database Management Systems', 80.00, 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('COS401', 'Artificial Intelligence', 80.00, 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('SEN101', 'Introduction to Software Engineering', 80.00, 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('SEN201', 'Software Requirements Engineering', 80.00, 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('SEN311', 'Software Architecture & Design', 80.00, 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('SEN401', 'Software Quality Assurance', 80.00, 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('ISM101', 'Foundations of Information Systems', 80.00, 'SCHOOL OF MEDIA AND COMMUNICATION'),
('ISM211', 'Digital Media Production', 80.00, 'SCHOOL OF MEDIA AND COMMUNICATION'),
('ISM312', 'Human-Computer Interaction', 80.00, 'SCHOOL OF MEDIA AND COMMUNICATION'),
('ISM401', 'Information Systems Strategy', 80.00, 'SCHOOL OF MEDIA AND COMMUNICATION'),
('COM101', 'Introduction to Mass Communication', 80.00, 'SCHOOL OF MEDIA AND COMMUNICATION'),
('COM201', 'Media Writing and Reporting', 80.00, 'SCHOOL OF MEDIA AND COMMUNICATION'),
('COM311', 'Broadcast Journalism', 80.00, 'SCHOOL OF MEDIA AND COMMUNICATION'),
('COM412', 'Media Law and Ethics', 80.00, 'SCHOOL OF MEDIA AND COMMUNICATION'),
('ACC101', 'Introduction to Financial Accounting', 80.00, 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('ACC211', 'Management Accounting', 80.00, 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('ACC312', 'Corporate Financial Reporting', 80.00, 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('ACC401', 'Auditing and Investigation', 80.00, 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('ECO101', 'Principles of Microeconomics', 80.00, 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('ECO201', 'Principles of Macroeconomics', 80.00, 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('ECO311', 'Introductory Econometrics', 80.00, 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('ECO412', 'Advanced Economic Analysis', 80.00, 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES');

-- ============================================================
-- 4. STUDENTS
-- ============================================================
CREATE TABLE Student (
    MatricNumber VARCHAR(20) PRIMARY KEY,
    FullName VARCHAR(150) NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    Level VARCHAR(10) NOT NULL,
    ProgrammeName VARCHAR(100) REFERENCES Programme(ProgrammeName) ON DELETE SET NULL,
    DepartmentName VARCHAR(100) REFERENCES Department(DepartmentName) ON DELETE SET NULL
);

INSERT INTO Student (MatricNumber, FullName, Email, Level, ProgrammeName, DepartmentName) VALUES
('25120111001', 'Benedict Ojeah', 'benedict.ojeah@pau.edu.ng', '100', 'BSc. Computer Science', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('25120111002', 'Amara Okafor', 'amara.ojeah@pau.edu.ng', '100', 'BSc. Computer Science', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('24120111001', 'Chidi Benson', 'chidi.benson@pau.edu.ng', '200', 'BSc. Computer Science', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('24120111002', 'Tunde Bakare', 'tunde.bakare@pau.edu.ng', '200', 'BSc. Computer Science', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('23120111001', 'Zainab Musa', 'zainab.musa@pau.edu.ng', '300', 'BSc. Computer Science', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('23120111002', 'David Adeleke', 'david.adeleke@pau.edu.ng', '300', 'BSc. Computer Science', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('22120111001', 'Efe Johnson', 'efe.johnson@pau.edu.ng', '400', 'BSc. Computer Science', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('22120111002', 'Blessing Silas', 'blessing.silas@pau.edu.ng', '400', 'BSc. Computer Science', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('25120112001', 'George Nwachukwu', 'george.nwachukwu@pau.edu.ng', '100', 'BSc. Software Engineering', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('25120112002', 'Fatima Bello', 'fatima.bello@pau.edu.ng', '100', 'BSc. Software Engineering', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('24120112001', 'Ibrahim Musa', 'ibrahim.musa@pau.edu.ng', '200', 'BSc. Software Engineering', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('24120112002', 'Grace Effiong', 'grace.effiong@pau.edu.ng', '200', 'BSc. Software Engineering', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('23120112001', 'Kevin Alabi', 'kevin.alabi@pau.edu.ng', '300', 'BSc. Software Engineering', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('23120112002', 'Mary Ezewu', 'mary.ezewu@pau.edu.ng', '300', 'BSc. Software Engineering', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('22120112001', 'Samuel Peters', 'samuel.peters@pau.edu.ng', '400', 'BSc. Software Engineering', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('22120112002', 'Joy Chinedu', 'joy.chinedu@pau.edu.ng', '400', 'BSc. Software Engineering', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('25100211001', 'Victor Umeh', 'victor.umeh@pau.edu.ng', '100', 'BSc. Information Science and Media Studies', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('25100211002', 'Aisha Umar', 'aisha.umar@pau.edu.ng', '100', 'BSc. Information Science and Media Studies', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('24100211001', 'Damilola Shonukan', 'damilola.shonukan@pau.edu.ng', '200', 'BSc. Information Science and Media Studies', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('24100211002', 'Nonso Amadi', 'nonso.amadi@pau.edu.ng', '200', 'BSc. Information Science and Media Studies', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('23100211001', 'Rachel Green', 'rachel.green@pau.edu.ng', '300', 'BSc. Information Science and Media Studies', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('23100211002', 'Michael Scott', 'michael.scott@pau.edu.ng', '300', 'BSc. Information Science and Media Studies', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('22100211001', 'Pam Beesly', 'pam.beesly@pau.edu.ng', '400', 'BSc. Information Science and Media Studies', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('22100211002', 'Jim Halpert', 'jim.halpert@pau.edu.ng', '400', 'BSc. Information Science and Media Studies', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('25100112001', 'Daniel Craig', 'daniel.craig@pau.edu.ng', '100', 'BSc. Mass Communication', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('25100112002', 'Sarah Connor', 'sarah.connor@pau.edu.ng', '100', 'BSc. Mass Communication', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('24100112001', 'John Doe', 'john.doe@pau.edu.ng', '200', 'BSc. Mass Communication', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('24100112002', 'Jane Smith', 'jane.smith@pau.edu.ng', '200', 'BSc. Mass Communication', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('23100112001', 'Bruce Wayne', 'bruce.wayne@pau.edu.ng', '300', 'BSc. Mass Communication', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('23100112002', 'Clark Kent', 'clark.kent@pau.edu.ng', '300', 'BSc. Mass Communication', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('22100112001', 'Peter Parker', 'peter.parker@pau.edu.ng', '400', 'BSc. Mass Communication', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('22100112002', 'Tony Stark', 'tony.stark@pau.edu.ng', '400', 'BSc. Mass Communication', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('25110111001', 'Wale Tinubu', 'wale.tinubu@pau.edu.ng', '100', 'BSc. Accounting', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('25110111002', 'Yemi Alade', 'yemi.alade@pau.edu.ng', '100', 'BSc. Accounting', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('24110111001', 'Fola Adeola', 'fola.adeola@pau.edu.ng', '200', 'BSc. Accounting', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('24110111002', 'Atedo Peterside', 'atedo.peterside@pau.edu.ng', '200', 'BSc. Accounting', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('23110111001', 'Aliko Dangote', 'aliko.dangote@pau.edu.ng', '300', 'BSc. Accounting', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('23110111002', 'Tony Elumelu', 'tony.elumelu@pau.edu.ng', '300', 'BSc. Accounting', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('22110111001', 'Herbert Wigwe', 'herbert.wigwe@pau.edu.ng', '400', 'BSc. Accounting', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('22110111002', 'Aigboje Aig-Imoukhuede', 'aigboje.aig@pau.edu.ng', '400', 'BSc. Accounting', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('25110311001', 'Ngozi Okonjo', 'ngozi.okonjo@pau.edu.ng', '100', 'BSc. Economics', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('25110311002', 'Charles Soludo', 'charles.soludo@pau.edu.ng', '100', 'BSc. Economics', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('24110311001', 'Sanusi Lamido', 'sanusi.lamido@pau.edu.ng', '200', 'BSc. Economics', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('24110311002', 'Bismarck Rewane', 'bismarck.rewane@pau.edu.ng', '200', 'BSc. Economics', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('23110311001', 'Godwin Emefiele', 'godwin.emefiele@pau.edu.ng', '300', 'BSc. Economics', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('23110311002', 'Oliver Twist', 'oliver.twist@pau.edu.ng', '300', 'BSc. Economics', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('22110311001', 'Adam Smith', 'adam.smith@pau.edu.ng', '400', 'BSc. Economics', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('22110311002', 'John Keynes', 'john.keynes@pau.edu.ng', '400', 'BSc. Economics', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES');

-- ============================================================
-- 5. LECTURERS
-- ============================================================
CREATE TABLE Lecturer (
    LecturerID VARCHAR(20) PRIMARY KEY,
    FullName VARCHAR(150) NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    DepartmentName VARCHAR(100) REFERENCES Department(DepartmentName) ON DELETE SET NULL
);

INSERT INTO Lecturer (LecturerID, FullName, Email, DepartmentName) VALUES
('LEC001', 'Dr. Olumide Adewale', 'oadewale@pau.edu.ng', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('LEC002', 'Dr. Stephen Adubi', 'sadubi@pau.edu.ng', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('LEC003', 'Engr. Festus Asiri', 'fasiri@pau.edu.ng', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('LEC004', 'Dr. Chika Yinka', 'cyinka@pau.edu.ng', 'SCHOOL OF SCIENCE AND TECHNOLOGY'),
('LEC005', 'Prof. Ikechukwu Obi', 'iobi@pau.edu.ng', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('LEC006', 'Dr. Beatrice Bassey', 'bbassey@pau.edu.ng', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('LEC007', 'Dr. Maryam Musa', 'mmusa@pau.edu.ng', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('LEC008', 'Mr. Tobi Adeyemi', 'tadeyemi@pau.edu.ng', 'SCHOOL OF MEDIA AND COMMUNICATION'),
('LEC009', 'Dr. Emmanuel Okoye', 'eokoye@pau.edu.ng', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('LEC010', 'Mrs. Funmi Alao', 'falao@pau.edu.ng', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('LEC011', 'Prof. Ken Ife', 'kife@pau.edu.ng', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES'),
('LEC012', 'Dr. Janet Nnaji', 'jnnaji@pau.edu.ng', 'SCHOOL OF MANAGEMENT AND SOCIAL SCIENCES');

-- ============================================================
-- 6. USER ACCOUNTS
-- ============================================================
CREATE TABLE UserAccount (
    Username VARCHAR(50) PRIMARY KEY,
    password VARCHAR(255) NOT NULL,
    Role VARCHAR(20) NOT NULL CHECK (Role IN ('Admin', 'Lecturer', 'Student')),
    MatricNumber VARCHAR(20) UNIQUE REFERENCES Student(MatricNumber) ON DELETE CASCADE,
    LecturerID VARCHAR(20) UNIQUE REFERENCES Lecturer(LecturerID) ON DELETE CASCADE,
    CONSTRAINT chk_user_role CHECK (
        (Role = 'Admin' AND MatricNumber IS NULL AND LecturerID IS NULL) OR
        (Role = 'Student' AND MatricNumber IS NOT NULL AND LecturerID IS NULL) OR
        (Role = 'Lecturer' AND LecturerID IS NOT NULL AND MatricNumber IS NULL)
    )
);

INSERT INTO UserAccount (Username, password, Role, MatricNumber, LecturerID) VALUES
('admin_pau', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Admin', NULL, NULL),
('o.adewale', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Lecturer', NULL, 'LEC001'),
('s.adubi', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Lecturer', NULL, 'LEC002'),
('f.asiri', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Lecturer', NULL, 'LEC003'),
('c.yinka', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Lecturer', NULL, 'LEC004'),
('i.obi', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Lecturer', NULL, 'LEC005'),
('b.bassey', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Lecturer', NULL, 'LEC006'),
('m.musa', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Lecturer', NULL, 'LEC007'),
('t.adeyemi', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Lecturer', NULL, 'LEC008'),
('e.okoye', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Lecturer', NULL, 'LEC009'),
('f.alao', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Lecturer', NULL, 'LEC010'),
('k.ife', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Lecturer', NULL, 'LEC011'),
('j.nnaji', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Lecturer', NULL, 'LEC012'),
('b.ojeah', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Student', '25120111001', NULL),
('i.musa', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Student', '24120112001', NULL),
('r.green', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Student', '23100211001', NULL),
('p.parker', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Student', '22100112001', NULL),
('w.tinubu', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Student', '25110111001', NULL),
('s.lamido', '$2b$12$kKy9WFUVPypfzlX1NLa9XO8OZA0p3.IUJcisz6Crwcgp2UG0eVyfe', 'Student', '24110311001', NULL);

-- ============================================================
-- 7. ENROLLMENTS
-- ============================================================
CREATE TABLE Enroll (
    CourseCode VARCHAR(20) REFERENCES Course(CourseCode) ON DELETE CASCADE,
    MatricNumber VARCHAR(20) REFERENCES Student(MatricNumber) ON DELETE CASCADE,
    EligibilityOverride BOOLEAN DEFAULT FALSE,
    PRIMARY KEY (CourseCode, MatricNumber)
);

INSERT INTO Enroll (CourseCode, MatricNumber, EligibilityOverride) VALUES
('COS101', '25120111001', FALSE), ('COS101', '25120111002', FALSE),
('COS211', '24120111001', FALSE), ('COS211', '24120111002', FALSE),
('COS312', '23120111001', FALSE), ('COS312', '23120111002', FALSE),
('COS401', '22120111001', FALSE), ('COS401', '22120111002', FALSE),
('SEN101', '25120112001', FALSE), ('SEN101', '25120112002', FALSE),
('SEN201', '24120112001', FALSE), ('SEN201', '24120112002', FALSE),
('SEN311', '23120112001', FALSE), ('SEN311', '23120112002', FALSE),
('SEN401', '22120112001', FALSE), ('SEN401', '22120112002', FALSE),
('ISM101', '25100211001', FALSE), ('ISM101', '25100211002', FALSE),
('ISM211', '24100211001', FALSE), ('ISM211', '24100211002', FALSE),
('ISM312', '23100211001', FALSE), ('ISM312', '23100211002', FALSE),
('ISM401', '22100211001', FALSE), ('ISM401', '22100211002', FALSE),
('COM101', '25100112001', FALSE), ('COM101', '25100112002', FALSE),
('COM201', '24100112001', FALSE), ('COM201', '24100112002', FALSE),
('COM311', '23100112001', FALSE), ('COM311', '23100112002', FALSE),
('COM412', '22100112001', FALSE), ('COM412', '22100112002', FALSE),
('ACC101', '25110111001', FALSE), ('ACC101', '25110111002', FALSE),
('ACC211', '24110111001', FALSE), ('ACC211', '24110111002', FALSE),
('ACC312', '23110111001', FALSE), ('ACC312', '23110111002', FALSE),
('ACC401', '22110111001', FALSE), ('ACC401', '22110111002', FALSE),
('ECO101', '25110311001', FALSE), ('ECO101', '25110311002', FALSE),
('ECO201', '24110311001', FALSE), ('ECO201', '24110311002', FALSE),
('ECO311', '23110311001', FALSE), ('ECO311', '23110311002', FALSE),
('ECO412', '22110311001', FALSE), ('ECO412', '22110311002', FALSE);

-- ============================================================
-- 8. TEACH
-- ============================================================
CREATE TABLE Teach (
    CourseCode VARCHAR(20) REFERENCES Course(CourseCode) ON DELETE CASCADE,
    LecturerID VARCHAR(20) REFERENCES Lecturer(LecturerID) ON DELETE CASCADE,
    PRIMARY KEY (CourseCode, LecturerID)
);

INSERT INTO Teach (CourseCode, LecturerID) VALUES
('COS101', 'LEC001'), ('COS211', 'LEC001'),
('COS312', 'LEC002'), ('COS401', 'LEC002'),
('SEN101', 'LEC003'), ('SEN201', 'LEC003'),
('SEN311', 'LEC004'), ('SEN401', 'LEC004'),
('ISM101', 'LEC005'), ('ISM211', 'LEC005'),
('ISM312', 'LEC006'), ('ISM401', 'LEC006'),
('COM101', 'LEC007'), ('COM201', 'LEC007'),
('COM311', 'LEC008'), ('COM412', 'LEC008'),
('ACC101', 'LEC009'), ('ACC211', 'LEC009'),
('ACC312', 'LEC010'), ('ACC401', 'LEC010'),
('ECO101', 'LEC011'), ('ECO201', 'LEC011'),
('ECO311', 'LEC012'), ('ECO412', 'LEC012');

-- ============================================================
-- 9. ATTENDANCE SESSIONS
-- ============================================================
CREATE TABLE AttendanceSession (
    CourseCode VARCHAR(20) REFERENCES Course(CourseCode) ON DELETE CASCADE,
    SessionDate DATE NOT NULL,
    Period INTEGER NOT NULL CHECK (Period BETWEEN 1 AND 3),
    StartTime TIME NOT NULL,
    LecturerID VARCHAR(20) REFERENCES Lecturer(LecturerID) ON DELETE SET NULL,
    PRIMARY KEY (CourseCode, SessionDate, Period)
);

INSERT INTO AttendanceSession (CourseCode, SessionDate, Period, StartTime, LecturerID) VALUES
('COS312', '2026-06-01', 1, '09:00:00', 'LEC002'),
('COS312', '2026-06-03', 1, '09:00:00', 'LEC002'),
('ECO412', '2026-06-02', 2, '14:00:00', 'LEC012');

-- ============================================================
-- 10. ATTENDANCE RECORDS
-- ============================================================
CREATE TABLE AttendanceRecord (
    CourseCode VARCHAR(20),
    SessionDate DATE,
    Period INTEGER CHECK (Period BETWEEN 1 AND 3),
    MatricNumber VARCHAR(20) REFERENCES Student(MatricNumber) ON DELETE CASCADE,
    AttendanceStatus VARCHAR(10) DEFAULT 'Absent' CHECK (AttendanceStatus IN ('Present', 'Absent')),
    PRIMARY KEY (CourseCode, SessionDate, Period, MatricNumber),
    FOREIGN KEY (CourseCode, SessionDate, Period) REFERENCES AttendanceSession(CourseCode, SessionDate, Period) ON DELETE CASCADE
);

INSERT INTO AttendanceRecord (CourseCode, SessionDate, Period, MatricNumber, AttendanceStatus) VALUES
('COS312', '2026-06-01', 1, '23120111001', 'Present'),
('COS312', '2026-06-01', 1, '23120111002', 'Absent'),
('COS312', '2026-06-03', 1, '23120111001', 'Present'),
('COS312', '2026-06-03', 1, '23120111002', 'Present'),
('ECO412', '2026-06-02', 2, '22110311001', 'Absent'),
('ECO412', '2026-06-02', 2, '22110311002', 'Present');

-- ============================================================
-- 11. AUDIT LOGS
-- ============================================================
CREATE TABLE AuditLog (
    AuditID SERIAL PRIMARY KEY,
    PreviousStatus VARCHAR(10),
    NewStatus VARCHAR(10),
    ModificationDate DATE NOT NULL,
    ModificationTime TIME NOT NULL,
    CourseCode VARCHAR(20),
    SessionDate DATE,
    Period INTEGER CHECK (Period BETWEEN 1 AND 3),
    MatricNumber VARCHAR(20),
    LecturerID VARCHAR(20) REFERENCES Lecturer(LecturerID) ON DELETE SET NULL,
    FOREIGN KEY (CourseCode, SessionDate, Period, MatricNumber) REFERENCES AttendanceRecord(CourseCode, SessionDate, Period, MatricNumber) ON DELETE CASCADE
);

INSERT INTO AuditLog (PreviousStatus, NewStatus, ModificationDate, ModificationTime, CourseCode, SessionDate, Period, MatricNumber, LecturerID) VALUES
('Absent', 'Present', '2026-06-03', '11:15:00', 'COS312', '2026-06-03', 1, '23120111002', 'LEC002');
