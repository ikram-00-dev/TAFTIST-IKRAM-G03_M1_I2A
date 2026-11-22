-- 1. Add the Faculty table
CREATE TABLE faculty (
    faculty_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT
);

-- 2. Update Department table to link to Faculty
ALTER TABLE department ADD COLUMN faculty_id INTEGER REFERENCES faculty(faculty_id) ON DELETE CASCADE;

-- 3. Add the image_url column to Announcement
ALTER TABLE announcement ADD COLUMN image_url VARCHAR(255);

-- 4. Insert the 3 Faculties you requested
INSERT INTO faculty (name, description) VALUES 
('Faculty of Science', 'Focuses on fundamental sciences, mathematics, and physics.'),
('Faculty of Hydrocarbons and Chemistry', 'Specializes in petroleum engineering and chemical processes.'),
('Faculty of Technology', 'Covers engineering, computer science, and applied technologies.');

-- 5. (Optional) Link existing departments to a faculty (Example)
-- UPDATE department SET faculty_id = 1 WHERE name = 'Computer Science';