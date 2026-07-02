"""
数据库管理工具 - PostgreSQL
用于家教平台项目的数据库操作

使用方法:
    python db_manager.py <command> [options]

命令:
    init        - 初始化数据库表结构
    seed        - 填充测试数据
    reset       - 重置数据库（删除所有表后重新创建）
    backup      - 备份数据库
    restore     - 恢复数据库
    status      - 查看数据库状态
    query       - 执行 SQL 查询
"""

import os
import sys
import json
import argparse
from datetime import datetime
from typing import Optional

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
except ImportError:
    print("请安装 psycopg2: pip install psycopg2-binary")
    sys.exit(1)


# 数据库配置
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'database': os.getenv('DB_NAME', 'tutor_db'),
    'user': os.getenv('DB_USER', 'tutor_user'),
    'password': os.getenv('DB_PASSWORD', 'your_secure_password_here')
}


def get_connection():
    """获取数据库连接"""
    return psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)


def init_tables():
    """初始化数据库表结构"""
    print("📦 初始化数据库表结构...")

    schema_sql = """
    -- 用户表
    CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        email VARCHAR(100) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        user_type VARCHAR(20) NOT NULL CHECK (user_type IN ('teacher', 'parent')),
        phone VARCHAR(20),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- 简历表
    CREATE TABLE IF NOT EXISTS resumes (
        id SERIAL PRIMARY KEY,
        user_id INTEGER UNIQUE REFERENCES users(id) ON DELETE CASCADE,
        name VARCHAR(100),
        title VARCHAR(100),
        rating DECIMAL(3,1) DEFAULT 0,
        rating_text TEXT,
        location VARCHAR(100),
        slogan TEXT,
        experience TEXT,
        students VARCHAR(50),
        school VARCHAR(100),
        major VARCHAR(100),
        degree VARCHAR(50),
        photo VARCHAR(255),
        certificate TEXT,
        is_active BOOLEAN DEFAULT true,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- 授课科目表
    CREATE TABLE IF NOT EXISTS subjects (
        id SERIAL PRIMARY KEY,
        resume_id INTEGER REFERENCES resumes(id) ON DELETE CASCADE,
        name VARCHAR(100),
        level VARCHAR(50),
        sort_order INTEGER DEFAULT 0
    );

    -- 教学方法表
    CREATE TABLE IF NOT EXISTS teaching_methods (
        id SERIAL PRIMARY KEY,
        resume_id INTEGER REFERENCES resumes(id) ON DELETE CASCADE,
        content TEXT,
        sort_order INTEGER DEFAULT 0
    );

    -- 个人优势表
    CREATE TABLE IF NOT EXISTS advantages (
        id SERIAL PRIMARY KEY,
        resume_id INTEGER REFERENCES resumes(id) ON DELETE CASCADE,
        content TEXT,
        sort_order INTEGER DEFAULT 0
    );

    -- 证书表
    CREATE TABLE IF NOT EXISTS certificates (
        id SERIAL PRIMARY KEY,
        resume_id INTEGER REFERENCES resumes(id) ON DELETE CASCADE,
        name VARCHAR(200),
        sort_order INTEGER DEFAULT 0
    );

    -- 课后服务表
    CREATE TABLE IF NOT EXISTS services (
        id SERIAL PRIMARY KEY,
        resume_id INTEGER REFERENCES resumes(id) ON DELETE CASCADE,
        name VARCHAR(200),
        sort_order INTEGER DEFAULT 0
    );

    -- 教学案例表
    CREATE TABLE IF NOT EXISTS teaching_cases (
        id SERIAL PRIMARY KEY,
        resume_id INTEGER REFERENCES resumes(id) ON DELETE CASCADE,
        subject VARCHAR(100),
        grade VARCHAR(50),
        duration VARCHAR(50),
        title VARCHAR(200),
        description TEXT,
        before_score INTEGER DEFAULT 0,
        after_score INTEGER DEFAULT 0,
        images JSONB,
        sort_order INTEGER DEFAULT 0
    );

    -- 收藏表
    CREATE TABLE IF NOT EXISTS favorites (
        id SERIAL PRIMARY KEY,
        parent_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
        teacher_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(parent_id, teacher_id)
    );

    -- 支付订单表
    CREATE TABLE IF NOT EXISTS payment_orders (
        id VARCHAR(50) PRIMARY KEY,
        contact_id INTEGER,
        parent_id INTEGER REFERENCES users(id),
        teacher_id INTEGER REFERENCES users(id),
        amount DECIMAL(10,2) DEFAULT 0,
        status VARCHAR(20) DEFAULT 'pending',
        payment_method VARCHAR(50),
        transaction_id VARCHAR(100),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        paid_at TIMESTAMP
    );

    -- 评价表
    CREATE TABLE IF NOT EXISTS reviews (
        id SERIAL PRIMARY KEY,
        parent_id INTEGER REFERENCES users(id),
        teacher_id INTEGER REFERENCES users(id),
        overall_rating DECIMAL(3,1),
        comment TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- 上传文件表
    CREATE TABLE IF NOT EXISTS uploaded_files (
        id SERIAL PRIMARY KEY,
        user_id INTEGER REFERENCES users(id),
        resume_id INTEGER REFERENCES resumes(id) ON DELETE SET NULL,
        filename VARCHAR(255) NOT NULL,
        original_name VARCHAR(255),
        file_type VARCHAR(50),
        file_size INTEGER,
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- 创建索引
    CREATE INDEX IF NOT EXISTS idx_users_user_type ON users(user_type);
    CREATE INDEX IF NOT EXISTS idx_resumes_user_id ON resumes(user_id);
    CREATE INDEX IF NOT EXISTS idx_subjects_resume_id ON subjects(resume_id);
    CREATE INDEX IF NOT EXISTS idx_favorites_parent_id ON favorites(parent_id);
    CREATE INDEX IF NOT EXISTS idx_favorites_teacher_id ON favorites(teacher_id);
    CREATE INDEX IF NOT EXISTS idx_payment_orders_parent_id ON payment_orders(parent_id);
    CREATE INDEX IF NOT EXISTS idx_payment_orders_teacher_id ON payment_orders(teacher_id);
    """

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute(schema_sql)
        conn.commit()
        print("✅ 表结构初始化成功！")

        # 显示创建的所有表
        cur.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        tables = cur.fetchall()
        print(f"\n📋 已创建的表 ({len(tables)} 个):")
        for t in tables:
            print(f"   - {t['table_name']}")

    except Exception as e:
        conn.rollback()
        print(f"❌ 初始化失败: {e}")
        raise
    finally:
        cur.close()
        conn.close()


def seed_data():
    """填充测试数据"""
    print("🌱 填充测试数据...")

    from psycopg2 import sql

    conn = get_connection()
    cur = conn.cursor()

    try:
        # 检查是否已有数据
        cur.execute("SELECT COUNT(*) as count FROM users")
        if cur.fetchone()['count'] > 0:
            print("⚠️  数据库已有数据，跳过填充。可使用 'reset' 命令重置。")
            return

        # 生成密码哈希（简单示例，实际应使用 bcrypt）
        password_hash = "pbkdf2_sha256$600000$test123"

        # 插入测试用户
        users = [
            ("teacher1", "teacher1@example.com", password_hash, "teacher", "13800138001"),
            ("teacher2", "teacher2@example.com", password_hash, "teacher", "13800138002"),
            ("parent1", "parent1@example.com", password_hash, "parent", "13800138003"),
            ("parent2", "parent2@example.com", password_hash, "parent", "13800138004"),
        ]

        teacher_ids = []
        for username, email, pwd, user_type, phone in users:
            cur.execute(
                "INSERT INTO users (username, email, password_hash, user_type, phone) VALUES (%s, %s, %s, %s, %s) RETURNING id",
                (username, email, pwd, user_type, phone)
            )
            if user_type == "teacher":
                teacher_ids.append(cur.fetchone()['id'])

        print(f"✅ 已插入 {len(users)} 个用户")

        # 为教师创建简历
        resumes = [
            (teacher_ids[0], "张老师", "数学特级教师", "4.9", "北京市海淀区", "10年教学经验，擅长高考数学冲刺"),
            (teacher_ids[1], "李老师", "英语高级教师", "4.8", "上海市浦东区", "8年英语教学经验，雅思托福专家"),
        ]

        resume_ids = []
        for user_id, name, title, rating, location, slogan in resumes:
            cur.execute(
                """INSERT INTO resumes (user_id, name, title, rating, location, slogan, experience)
                   VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id""",
                (user_id, name, title, rating, location, slogan, "多年教学经验")
            )
            resume_ids.append(cur.fetchone()['id'])

        print(f"✅ 已插入 {len(resumes)} 份简历")

        # 插入科目
        subjects_data = [
            (resume_ids[0], "数学", "高中", 0),
            (resume_ids[0], "物理", "初中", 1),
            (resume_ids[1], "英语", "雅思", 0),
            (resume_ids[1], "英语", "托福", 1),
        ]

        for resume_id, name, level, order in subjects_data:
            cur.execute(
                "INSERT INTO subjects (resume_id, name, level, sort_order) VALUES (%s, %s, %s, %s)",
                (resume_id, name, level, order)
            )

        # 插入教学方法
        methods_data = [
            (resume_ids[0], "一对一针对性辅导", 0),
            (resume_ids[0], "分层次教学", 1),
            (resume_ids[1], "情景对话练习", 0),
            (resume_ids[1], "阅读写作并重", 1),
        ]

        for resume_id, content, order in methods_data:
            cur.execute(
                "INSERT INTO teaching_methods (resume_id, content, sort_order) VALUES (%s, %s, %s)",
                (resume_id, content, order)
            )

        # 插入个人优势
        advantages_data = [
            (resume_ids[0], "耐心细致，善于启发学生思维", 0),
            (resume_ids[0], "教学经验丰富，掌握考试重点", 1),
            (resume_ids[1], "口语地道，发音标准", 0),
            (resume_ids[1], "因材施教，针对性强", 1),
        ]

        for resume_id, content, order in advantages_data:
            cur.execute(
                "INSERT INTO advantages (resume_id, content, sort_order) VALUES (%s, %s, %s)",
                (resume_id, content, order)
            )

        print("✅ 已插入科目、教学方法和个人优势")

        conn.commit()
        print("\n🎉 测试数据填充完成！")

    except Exception as e:
        conn.rollback()
        print(f"❌ 填充失败: {e}")
        raise
    finally:
        cur.close()
        conn.close()


def reset_database():
    """重置数据库"""
    print("⚠️  即将重置数据库，这会删除所有数据！")
    confirm = input("确认继续? (yes/no): ")

    if confirm.lower() != 'yes':
        print("已取消")
        return

    print("🗑️  重置数据库...")

    conn = get_connection()
    cur = conn.cursor()

    try:
        # 删除所有表
        cur.execute("""
            DROP TABLE IF EXISTS uploaded_files CASCADE;
            DROP TABLE IF EXISTS reviews CASCADE;
            DROP TABLE IF EXISTS payment_orders CASCADE;
            DROP TABLE IF EXISTS favorites CASCADE;
            DROP TABLE IF EXISTS teaching_cases CASCADE;
            DROP TABLE IF EXISTS services CASCADE;
            DROP TABLE IF EXISTS certificates CASCADE;
            DROP TABLE IF EXISTS advantages CASCADE;
            DROP TABLE IF EXISTS teaching_methods CASCADE;
            DROP TABLE IF EXISTS subjects CASCADE;
            DROP TABLE IF EXISTS resumes CASCADE;
            DROP TABLE IF EXISTS users CASCADE;
        """)
        conn.commit()
        print("✅ 所有表已删除")

        # 重新初始化
        init_tables()
        seed_data()

    except Exception as e:
        conn.rollback()
        print(f"❌ 重置失败: {e}")
        raise
    finally:
        cur.close()
        conn.close()


def show_status():
    """显示数据库状态"""
    print("📊 数据库状态\n")
    print(f"数据库: {DB_CONFIG['database']}")
    print(f"主机: {DB_CONFIG['host']}:{DB_CONFIG['port']}\n")

    conn = get_connection()
    cur = conn.cursor()

    try:
        # 统计各表数据
        tables = ['users', 'resumes', 'subjects', 'teaching_methods',
                  'advantages', 'certificates', 'services', 'teaching_cases',
                  'favorites', 'payment_orders', 'reviews', 'uploaded_files']

        print("表数据统计:")
        print("-" * 40)

        for table in tables:
            cur.execute(f"SELECT COUNT(*) as count FROM {table}")
            count = cur.fetchone()['count']
            print(f"  {table:20s}: {count:>5} 条")

        # 用户类型统计
        print("\n用户类型统计:")
        print("-" * 40)
        cur.execute("""
            SELECT user_type, COUNT(*) as count
            FROM users
            GROUP BY user_type
        """)
        for row in cur.fetchall():
            print(f"  {row['user_type']:15s}: {row['count']:>5} 人")

        # 简历评分统计
        print("\n简历评分统计:")
        print("-" * 40)
        cur.execute("""
            SELECT
                COUNT(*) as total,
                AVG(rating::DECIMAL) as avg_rating,
                MAX(rating::DECIMAL) as max_rating,
                MIN(rating::DECIMAL) as min_rating
            FROM resumes
        """)
        stats = cur.fetchone()
        print(f"  简历总数: {stats['total']}")
        print(f"  平均评分: {stats['avg_rating']:.1f}" if stats['avg_rating'] else "  平均评分: N/A")
        print(f"  最高评分: {stats['max_rating']}" if stats['max_rating'] else "  最高评分: N/A")
        print(f"  最低评分: {stats['min_rating']}" if stats['min_rating'] else "  最低评分: N/A")

    except Exception as e:
        print(f"❌ 获取状态失败: {e}")
    finally:
        cur.close()
        conn.close()


def execute_query(query: str, single: bool = False):
    """执行 SQL 查询"""
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute(query)

        if query.strip().upper().startswith('SELECT'):
            results = cur.fetchone() if single else cur.fetchall()

            if not results:
                print("查询结果为空")
                return

            if single:
                print(json.dumps(dict(results), indent=2, ensure_ascii=False))
            else:
                for i, row in enumerate(results, 1):
                    print(f"\n--- 记录 {i} ---")
                    print(json.dumps(dict(row), indent=2, ensure_ascii=False))
        else:
            conn.commit()
            print(f"✅ 执行成功，影响 {cur.rowcount} 行")

    except Exception as e:
        print(f"❌ 查询失败: {e}")
    finally:
        cur.close()
        conn.close()


def backup_database(output_file: Optional[str] = None):
    """备份数据库"""
    if not output_file:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"backup_{DB_CONFIG['database']}_{timestamp}.sql"

    print(f"💾 正在备份数据库到 {output_file}...")

    conn = get_connection()
    cur = conn.cursor()

    try:
        # 获取表结构
        cur.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
        """)
        tables = [row['table_name'] for row in cur.fetchall()]

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"-- 数据库备份: {DB_CONFIG['database']}\n")
            f.write(f"-- 时间: {datetime.now().isoformat()}\n\n")

            for table in tables:
                # 导出表数据
                cur.execute(f"SELECT * FROM {table}")
                columns = [desc[0] for desc in cur.description]

                if columns:
                    rows = cur.fetchall()
                    if rows:
                        f.write(f"\n-- 表: {table} ({len(rows)} 行)\n")
                        for row in rows:
                            values = []
                            for val in row:
                                if val is None:
                                    values.append('NULL')
                                elif isinstance(val, (int, float)):
                                    values.append(str(val))
                                elif isinstance(val, datetime):
                                    values.append(f"'{val.isoformat()}'")
                                elif isinstance(val, dict):
                                    values.append(f"'{json.dumps(val, ensure_ascii=False)}'::jsonb")
                                else:
                                    values.append(f"'{str(val).replace('\'', '\'\'')}'")

                            f.write(f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join(values)});\n")

        print(f"✅ 备份完成: {output_file}")
        print(f"   文件大小: {os.path.getsize(output_file):,} 字节")

    except Exception as e:
        print(f"❌ 备份失败: {e}")
    finally:
        cur.close()
        conn.close()


def main():
    parser = argparse.ArgumentParser(
        description="数据库管理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python db_manager.py status           # 查看数据库状态
  python db_manager.py init             # 初始化表结构
  python db_manager.py seed             # 填充测试数据
  python db_manager.py reset            # 重置数据库
  python db_manager.py backup          # 备份数据库
  python db_manager.py query "SELECT * FROM users LIMIT 5"
        """
    )

    parser.add_argument('command', choices=['init', 'seed', 'reset', 'backup', 'status', 'query'],
                        help='要执行的命令')
    parser.add_argument('sql', nargs='?', help='SQL 查询语句（用于 query 命令）')
    parser.add_argument('--output', '-o', help='备份文件输出路径')
    parser.add_argument('--single', '-s', action='store_true', help='只返回第一条记录')

    args = parser.parse_args()

    # 设置环境变量（如果有 .env 文件）
    # 优先从 backend 目录查找 .env
    backend_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'backend')
    env_file = os.path.join(backend_dir, '.env')
    if os.path.exists(env_file):
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ.setdefault(key.strip(), value.strip())

    # 执行命令
    if args.command == 'init':
        init_tables()
    elif args.command == 'seed':
        seed_data()
    elif args.command == 'reset':
        reset_database()
    elif args.command == 'backup':
        backup_database(args.output)
    elif args.command == 'status':
        show_status()
    elif args.command == 'query':
        if not args.sql:
            print("❌ 请提供 SQL 查询语句")
            parser.print_help()
            sys.exit(1)
        execute_query(args.sql, args.single)


if __name__ == '__main__':
    main()
