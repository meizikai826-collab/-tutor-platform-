# 数据库表结构参考

## 概述

家教平台使用 PostgreSQL 数据库，包含以下核心表结构。

## 完整表结构

### 1. users 用户表

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,  -- 用户名
    email VARCHAR(100) UNIQUE NOT NULL,     -- 邮箱
    password_hash VARCHAR(255) NOT NULL,    -- 密码哈希
    user_type VARCHAR(20) NOT NULL CHECK (user_type IN ('teacher', 'parent')),  -- 用户类型
    phone VARCHAR(20),                      -- 电话
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2. resumes 简历表

```sql
CREATE TABLE resumes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(100),                      -- 姓名
    title VARCHAR(100),                     -- 职称/头衔
    rating DECIMAL(3,1) DEFAULT 0,         -- 评分
    rating_text TEXT,                       -- 评分说明
    location VARCHAR(100),                  -- 所在地
    slogan TEXT,                            -- 个人标语
    experience TEXT,                        -- 教学经验
    students VARCHAR(50),                   -- 辅导学生数
    school VARCHAR(100),                    -- 毕业院校
    major VARCHAR(100),                    -- 专业
    degree VARCHAR(50),                     -- 学历
    photo VARCHAR(255),                     -- 照片路径
    certificate TEXT,                       -- 证书
    is_active BOOLEAN DEFAULT true,         -- 是否启用
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 3. subjects 授课科目表

```sql
CREATE TABLE subjects (
    id SERIAL PRIMARY KEY,
    resume_id INTEGER REFERENCES resumes(id) ON DELETE CASCADE,
    name VARCHAR(100),                      -- 科目名称
    level VARCHAR(50),                     -- 教学层次（高中/初中/小学等）
    sort_order INTEGER DEFAULT 0           -- 排序
);
```

### 4. teaching_methods 教学方法表

```sql
CREATE TABLE teaching_methods (
    id SERIAL PRIMARY KEY,
    resume_id INTEGER REFERENCES resumes(id) ON DELETE CASCADE,
    content TEXT,                           -- 教学方法描述
    sort_order INTEGER DEFAULT 0
);
```

### 5. advantages 个人优势表

```sql
CREATE TABLE advantages (
    id SERIAL PRIMARY KEY,
    resume_id INTEGER REFERENCES resumes(id) ON DELETE CASCADE,
    content TEXT,                           -- 优势描述
    sort_order INTEGER DEFAULT 0
);
```

### 6. certificates 证书表

```sql
CREATE TABLE certificates (
    id SERIAL PRIMARY KEY,
    resume_id INTEGER REFERENCES resumes(id) ON DELETE CASCADE,
    name VARCHAR(200),                      -- 证书名称
    sort_order INTEGER DEFAULT 0
);
```

### 7. services 课后服务表

```sql
CREATE TABLE services (
    id SERIAL PRIMARY KEY,
    resume_id INTEGER REFERENCES resumes(id) ON DELETE CASCADE,
    name VARCHAR(200),                      -- 服务描述
    sort_order INTEGER DEFAULT 0
);
```

### 8. teaching_cases 教学案例表

```sql
CREATE TABLE teaching_cases (
    id SERIAL PRIMARY KEY,
    resume_id INTEGER REFERENCES resumes(id) ON DELETE CASCADE,
    subject VARCHAR(100),                   -- 科目
    grade VARCHAR(50),                      -- 年级
    duration VARCHAR(50),                   -- 辅导时长
    title VARCHAR(200),                     -- 案例标题
    description TEXT,                       -- 案例描述
    before_score INTEGER DEFAULT 0,         -- 提分前成绩
    after_score INTEGER DEFAULT 0,          -- 提分后成绩
    images JSONB,                           -- 案例图片（JSON数组）
    sort_order INTEGER DEFAULT 0
);
```

### 9. favorites 收藏表

```sql
CREATE TABLE favorites (
    id SERIAL PRIMARY KEY,
    parent_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    teacher_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(parent_id, teacher_id)           -- 防止重复收藏
);
```

### 10. payment_orders 支付订单表

```sql
CREATE TABLE payment_orders (
    id VARCHAR(50) PRIMARY KEY,             -- 订单号
    contact_id INTEGER,                     -- 联系记录ID
    parent_id INTEGER REFERENCES users(id), -- 家长ID
    teacher_id INTEGER REFERENCES users(id), -- 教师ID
    amount DECIMAL(10,2) DEFAULT 0,        -- 金额
    status VARCHAR(20) DEFAULT 'pending',   -- 状态：pending/success/failed
    payment_method VARCHAR(50),            -- 支付方式
    transaction_id VARCHAR(100),            -- 交易流水号
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    paid_at TIMESTAMP                       -- 支付时间
);
```

### 11. reviews 评价表

```sql
CREATE TABLE reviews (
    id SERIAL PRIMARY KEY,
    parent_id INTEGER REFERENCES users(id),
    teacher_id INTEGER REFERENCES users(id),
    overall_rating DECIMAL(3,1),            -- 综合评分
    comment TEXT,                           -- 评价内容
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 12. uploaded_files 上传文件表

```sql
CREATE TABLE uploaded_files (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    resume_id INTEGER REFERENCES resumes(id) ON DELETE SET NULL,
    filename VARCHAR(255) NOT NULL,         -- 存储文件名（UUID）
    original_name VARCHAR(255),             -- 原始文件名
    file_type VARCHAR(50),                  -- 文件类型（image/document等）
    file_size INTEGER,                      -- 文件大小（字节）
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 索引

```sql
CREATE INDEX idx_users_user_type ON users(user_type);
CREATE INDEX idx_resumes_user_id ON resumes(user_id);
CREATE INDEX idx_subjects_resume_id ON subjects(resume_id);
CREATE INDEX idx_favorites_parent_id ON favorites(parent_id);
CREATE INDEX idx_favorites_teacher_id ON favorites(teacher_id);
CREATE INDEX idx_payment_orders_parent_id ON payment_orders(parent_id);
CREATE INDEX idx_payment_orders_teacher_id ON payment_orders(teacher_id);
```

## 表关系图

```
users (1) ─────< (N) resumes
users (1) ─────< (N) favorites
users (1) ─────< (N) payment_orders
users (1) ─────< (N) reviews
users (1) ─────< (N) uploaded_files

resumes (1) ─────< (N) subjects
resumes (1) ─────< (N) teaching_methods
resumes (1) ─────< (N) advantages
resumes (1) ─────< (N) certificates
resumes (1) ─────< (N) services
resumes (1) ─────< (N) teaching_cases
resumes (1) ─────< (N) uploaded_files
```

## 常用查询

### 获取教师完整简历
```sql
SELECT
    u.id, u.username, u.email,
    r.name, r.title, r.rating, r.experience,
    r.location, r.school, r.major, r.degree
FROM users u
LEFT JOIN resumes r ON u.id = r.user_id
WHERE u.user_type = 'teacher' AND r.is_active = true;
```

### 获取教师所有关联数据
```sql
-- 科目
SELECT name, level FROM subjects WHERE resume_id = ?;

-- 教学方法
SELECT content FROM teaching_methods WHERE resume_id = ?;

-- 个人优势
SELECT content FROM advantages WHERE resume_id = ?;

-- 证书
SELECT name FROM certificates WHERE resume_id = ?;

-- 教学案例
SELECT * FROM teaching_cases WHERE resume_id = ?;
```

### 统计教师数量
```sql
SELECT COUNT(*) FROM users WHERE user_type = 'teacher';
```

### 查看家长的收藏和订单
```sql
SELECT f.*, r.name, r.title
FROM favorites f
JOIN resumes r ON f.teacher_id = r.user_id
WHERE f.parent_id = ?;

SELECT * FROM payment_orders WHERE parent_id = ?;
```
