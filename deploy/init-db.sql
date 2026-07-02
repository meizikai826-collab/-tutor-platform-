-- 上传文件记录表
CREATE TABLE IF NOT EXISTS uploaded_files (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    filename VARCHAR(255) NOT NULL,
    original_name VARCHAR(255),
    file_type VARCHAR(50) DEFAULT 'image',
    file_size INT,
    resume_id INT,
    teaching_case_id INT,
    uploaded_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_uploaded_files_user_id ON uploaded_files(user_id);
CREATE INDEX IF NOT EXISTS idx_uploaded_files_resume_id ON uploaded_files(resume_id);
CREATE INDEX IF NOT EXISTS idx_uploaded_files_filename ON uploaded_files(filename);
