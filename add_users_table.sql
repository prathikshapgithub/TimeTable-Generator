-- Add users table to college_timetable database
USE college_timetable;

CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL
);

-- Insert sample admin user (password: admin123)
INSERT INTO users (email, password, name, role) VALUES 
('admin@college.edu', 'admin123', 'Administrator', 'admin'),
('teacher@college.edu', 'teacher123', 'Teacher User', 'teacher'),
('student@college.edu', 'student123', 'Student User', 'student');
