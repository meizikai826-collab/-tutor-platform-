// backend/services/business-service/src/models/Teacher.js
const { pool } = require('../config/database');

class Teacher {
  /**
   * 获取所有老师列表（分页）
   */
  static async findAll(page = 1, limit = 20, filters = {}) {
    const { subject, location, level, min_rating = 0 } = filters;

    let query = `
      SELECT u.id, u.username, u.email,
             r.name, r.title, r.rating, r.rating_text,
             r.location, r.slogan, r.experience, r.students
      FROM users u
      LEFT JOIN resumes r ON u.id = r.user_id
      WHERE u.user_type = 'teacher' AND r.is_active = true
    `;

    const params = [];
    let paramIndex = 1;

    if (subject) {
      query += ` AND r.id IN (
        SELECT resume_id FROM subjects WHERE name LIKE $${paramIndex++}
      )`;
      params.push(`%${subject}%`);
    }

    if (location) {
      query += ` AND r.location LIKE $${paramIndex++}`;
      params.push(`%${location}%`);
    }

    if (level) {
      query += ` AND r.id IN (
        SELECT resume_id FROM subjects WHERE level LIKE $${paramIndex++}
      )`;
      params.push(`%${level}%`);
    }

    query += ` AND CAST(r.rating AS FLOAT) >= $${paramIndex++}`;
    params.push(min_rating);

    // 获取总数
    const countQuery = query.replace(
      'SELECT u.id, u.username, u.email, r.name, r.title, r.rating, r.rating_text, r.location, r.slogan, r.experience, r.students',
      'SELECT COUNT(DISTINCT u.id) AS count'
    );

    const countResult = await pool.query(countQuery, params);
    const total = parseInt(countResult.rows[0]?.count || '0');

    // 添加排序和分页
    query += ` ORDER BY r.rating DESC, u.created_at DESC`;
    query += ` LIMIT $${paramIndex++} OFFSET $${paramIndex++}`;
    params.push(limit, (page - 1) * limit);

    const result = await pool.query(query, params);

    return {
      teachers: result.rows,
      pagination: {
        page,
        limit,
        total,
        totalPages: Math.ceil(total / limit)
      }
    };
  }

  /**
   * 获取老师详情
   */
  static async findById(teacherId) {
    const result = await pool.query(
      `SELECT u.id, u.username, u.email,
              r.id as resume_id, r.name, r.title, r.rating, r.rating_text,
              r.location, r.slogan, r.experience, r.students,
              r.school, r.major, r.degree, r.is_active
       FROM users u
       LEFT JOIN resumes r ON u.id = r.user_id
       WHERE u.id = $1 AND u.user_type = 'teacher'`,
      [teacherId]
    );

    if (!result.rows.length) {
      return null;
    }

    const teacher = result.rows[0];

    // 获取科目信息（使用 resume_id，不是 users.id）
    if (teacher.resume_id) {
      const subjectsResult = await pool.query(
        'SELECT name, level FROM subjects WHERE resume_id = $1 ORDER BY sort_order',
        [teacher.resume_id]
      );
      teacher.subjects = subjectsResult.rows || [];
    } else {
      teacher.subjects = [];
    }

    return teacher;
  }

  /**
   * 获取老师完整简历
   */
  static async getFullResume(teacherId) {
    const teacher = await this.findById(teacherId);
    if (!teacher) {
      return null;
    }

    // 如果没有简历，返回基本用户信息
    if (!teacher.resume_id) {
      return {
        id: teacher.id,
        username: teacher.username,
        email: teacher.email,
        subjects: [],
        methods: [],
        advantages: [],
        certificates: [],
        services: [],
        cases: []
      };
    }

    const resumeId = teacher.resume_id;

    // 获取科目信息
    const subjectsResult = await pool.query(
      'SELECT name, level FROM subjects WHERE resume_id = $1 ORDER BY sort_order',
      [resumeId]
    );
    teacher.subjects = subjectsResult.rows || [];

    // 获取教学方法
    const methodsResult = await pool.query(
      'SELECT content FROM teaching_methods WHERE resume_id = $1 ORDER BY sort_order',
      [resumeId]
    );
    teacher.methods = methodsResult.rows.map(r => r.content) || [];

    // 获取个人优势
    const advantagesResult = await pool.query(
      'SELECT content FROM advantages WHERE resume_id = $1 ORDER BY sort_order',
      [resumeId]
    );
    teacher.advantages = advantagesResult.rows.map(r => r.content) || [];

    // 获取证书
    const certsResult = await pool.query(
      'SELECT name FROM certificates WHERE resume_id = $1 ORDER BY sort_order',
      [resumeId]
    );
    teacher.certificates = certsResult.rows.map(r => r.name) || [];

    // 获取课后服务
    const servicesResult = await pool.query(
      'SELECT name FROM services WHERE resume_id = $1 ORDER BY sort_order',
      [resumeId]
    );
    teacher.services = servicesResult.rows.map(r => r.name) || [];

    // 获取提分案例
    const casesResult = await pool.query(
      `SELECT id, subject, grade, duration, title, description, before_score, after_score, images
       FROM teaching_cases WHERE resume_id = $1 ORDER BY sort_order`,
      [resumeId]
    );
    teacher.cases = casesResult.rows.map(r => ({
      id: r.id,
      subject: r.subject,
      grade: r.grade,
      duration: r.duration,
      title: r.title,
      description: r.description,
      beforeScore: r.before_score,
      afterScore: r.after_score,
      images: (() => {
        if (!r.images) return [];
        if (Array.isArray(r.images)) return r.images;
        if (typeof r.images === 'string' && r.images.trim()) {
          try { return JSON.parse(r.images); } catch { return []; }
        }
        return [];
      })()
    })) || [];

    return teacher;
  }

  /**
   * 更新老师简历
   */
  static async updateProfile(teacherId, profileData) {
    const client = await pool.connect();
    try {
      await client.query('BEGIN');

      // 更新或创建 resumes 记录
      const resumeResult = await client.query(
        `INSERT INTO resumes (user_id, name, title, location, slogan, school, major, degree, experience, students, is_active)
         VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, true)
         ON CONFLICT (user_id) DO UPDATE SET
           name = EXCLUDED.name,
           title = EXCLUDED.title,
           location = EXCLUDED.location,
           slogan = EXCLUDED.slogan,
           school = EXCLUDED.school,
           major = EXCLUDED.major,
           degree = EXCLUDED.degree,
           experience = EXCLUDED.experience,
           students = EXCLUDED.students,
           updated_at = NOW()
         RETURNING id`,
        [
          teacherId,
          profileData.name || '',
          profileData.title || '',
          profileData.location || '',
          profileData.slogan || '',
          profileData.school || '',
          profileData.major || '',
          profileData.degree || '',
          profileData.experience || '',
          profileData.students || ''
        ]
      );

      const resumeId = resumeResult.rows[0].id;

      // 更新科目
      if (profileData.subjects) {
        await client.query('DELETE FROM subjects WHERE resume_id = $1', [resumeId]);
        for (let i = 0; i < profileData.subjects.length; i++) {
          const s = profileData.subjects[i];
          if (s.name) {
            await client.query(
              'INSERT INTO subjects (resume_id, name, level, sort_order) VALUES ($1, $2, $3, $4)',
              [resumeId, s.name, s.level || '', i]
            );
          }
        }
      }

      // 更新教学方法
      if (profileData.methods) {
        await client.query('DELETE FROM teaching_methods WHERE resume_id = $1', [resumeId]);
        for (let i = 0; i < profileData.methods.length; i++) {
          if (profileData.methods[i]) {
            await client.query(
              'INSERT INTO teaching_methods (resume_id, content, sort_order) VALUES ($1, $2, $3)',
              [resumeId, profileData.methods[i], i]
            );
          }
        }
      }

      // 更新个人优势
      if (profileData.advantages) {
        await client.query('DELETE FROM advantages WHERE resume_id = $1', [resumeId]);
        for (let i = 0; i < profileData.advantages.length; i++) {
          if (profileData.advantages[i]) {
            await client.query(
              'INSERT INTO advantages (resume_id, content, sort_order) VALUES ($1, $2, $3)',
              [resumeId, profileData.advantages[i], i]
            );
          }
        }
      }

      // 更新提分案例
      if (profileData.cases) {
        await client.query('DELETE FROM teaching_cases WHERE resume_id = $1', [resumeId]);
        for (let i = 0; i < profileData.cases.length; i++) {
          const c = profileData.cases[i];
          if (c.title || c.subject) {
            await client.query(
              `INSERT INTO teaching_cases (resume_id, subject, grade, duration, title, description, before_score, after_score, images, sort_order)
               VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)`,
              [
                resumeId,
                c.subject || '',
                c.grade || '',
                c.duration || '',
                c.title || '',
                c.description || '',
                c.beforeScore || 0,
                c.afterScore || 0,
                JSON.stringify(c.images || []),
                i
              ]
            );
          }
        }
      }

      await client.query('COMMIT');
      return true;
    } catch (error) {
      await client.query('ROLLBACK');
      throw error;
    } finally {
      client.release();
    }
  }

  /**
   * 获取联系记录
   */
  static async getContacts(teacherId, page = 1, limit = 10) {
    const offset = (page - 1) * limit;

    // 从 payment_orders 表获取联系记录
    const result = await pool.query(
      `SELECT po.id, po.parent_id, u.username as parent_name, po.created_at, po.status as payment_status, po.amount as note
       FROM payment_orders po
       JOIN users u ON po.parent_id = u.id
       WHERE po.teacher_id = $1
       ORDER BY po.created_at DESC
       LIMIT $2 OFFSET $3`,
      [teacherId, limit, offset]
    );

    // 获取总数
    const countResult = await pool.query(
      'SELECT COUNT(*) FROM payment_orders WHERE teacher_id = $1',
      [teacherId]
    );
    const total = parseInt(countResult.rows[0]?.count || '0');

    return {
      contacts: result.rows,
      pagination: {
        page,
        limit,
        total,
        totalPages: Math.ceil(total / limit)
      }
    };
  }

  /**
   * 获取评价
   */
  static async getReviews(teacherId, page = 1, limit = 10) {
    const offset = (page - 1) * limit;

    const result = await pool.query(
      `SELECT r.id, r.parent_id, u.username as parent_name, r.overall_rating as rating, r.comment as content, r.created_at
       FROM reviews r
       JOIN users u ON r.parent_id = u.id
       WHERE r.teacher_id = $1
       ORDER BY r.created_at DESC
       LIMIT $2 OFFSET $3`,
      [teacherId, limit, offset]
    );

    const countResult = await pool.query(
      'SELECT COUNT(*) FROM reviews WHERE teacher_id = $1',
      [teacherId]
    );
    const total = parseInt(countResult.rows[0]?.count || '0');

    return {
      reviews: result.rows,
      pagination: {
        page,
        limit,
        total,
        totalPages: Math.ceil(total / limit)
      }
    };
  }

  /**
   * 获取统计数据
   */
  static async getStats(teacherId) {
    // 获取浏览数（使用 payment_orders 中的记录数作为替代）
    const viewsResult = await pool.query(
      'SELECT COUNT(*) FROM payment_orders WHERE teacher_id = $1',
      [teacherId]
    );
    const views = parseInt(viewsResult.rows[0]?.count || '0');

    // 获取联系数（去重家长数）
    const contactsResult = await pool.query(
      'SELECT COUNT(DISTINCT parent_id) FROM payment_orders WHERE teacher_id = $1',
      [teacherId]
    );
    const contacts = parseInt(contactsResult.rows[0]?.count || '0');

    // 获取平均评分
    const ratingResult = await pool.query(
      'SELECT AVG(overall_rating) as avg_rating FROM reviews WHERE teacher_id = $1',
      [teacherId]
    );
    const rating = parseFloat(ratingResult.rows[0]?.avg_rating || '4.9').toFixed(1);

    // 获取总收入
    const earningsResult = await pool.query(
      `SELECT COALESCE(SUM(amount), 0) as total FROM payment_orders
       WHERE teacher_id = $1 AND status = 'success'`,
      [teacherId]
    );
    const earnings = parseFloat(earningsResult.rows[0]?.total || '0');

    return {
      views,
      contacts,
      rating,
      earnings
    };
  }
}

module.exports = Teacher;
