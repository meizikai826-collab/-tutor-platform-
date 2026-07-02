// backend/services/business-service/src/models/UploadedFile.js
const { pool } = require('../config/database');

class UploadedFile {
  /**
   * 创建文件记录
   */
  static async create({ userId, filename, originalName, fileType, fileSize, resumeId, teachingCaseId }) {
    const result = await pool.query(
      `INSERT INTO uploaded_files (user_id, filename, original_name, file_type, file_size, resume_id, teaching_case_id)
       VALUES ($1, $2, $3, $4, $5, $6, $7)
       RETURNING *`,
      [userId, filename, originalName, fileType || 'image', fileSize, resumeId, teachingCaseId]
    );
    return result.rows[0];
  }

  /**
   * 根据文件名查询
   */
  static async findByFilename(filename) {
    const result = await pool.query(
      'SELECT * FROM uploaded_files WHERE filename = $1',
      [filename]
    );
    return result.rows[0];
  }

  /**
   * 查询用户的所有文件（分页）
   */
  static async findByUserId(userId, page = 1, limit = 20) {
    const offset = (page - 1) * limit;

    const countResult = await pool.query(
      'SELECT COUNT(*) FROM uploaded_files WHERE user_id = $1',
      [userId]
    );
    const total = parseInt(countResult.rows[0]?.count || '0');

    const result = await pool.query(
      `SELECT id, filename, original_name, file_type, file_size, uploaded_at
       FROM uploaded_files WHERE user_id = $1
       ORDER BY uploaded_at DESC
       LIMIT $2 OFFSET $3`,
      [userId, limit, offset]
    );

    return {
      files: result.rows,
      pagination: {
        page,
        limit,
        total,
        totalPages: Math.ceil(total / limit)
      }
    };
  }

  /**
   * 根据简历ID查询所有文件
   */
  static async findByResumeId(resumeId) {
    const result = await pool.query(
      'SELECT * FROM uploaded_files WHERE resume_id = $1',
      [resumeId]
    );
    return result.rows;
  }

  /**
   * 更新文件的简历关联
   */
  static async updateResumeId(id, resumeId) {
    await pool.query(
      'UPDATE uploaded_files SET resume_id = $1 WHERE id = $2',
      [resumeId, id]
    );
  }

  /**
   * 删除文件记录
   */
  static async delete(id) {
    await pool.query('DELETE FROM uploaded_files WHERE id = $1', [id]);
  }

  /**
   * 根据文件名删除
   */
  static async deleteByFilename(filename) {
    await pool.query('DELETE FROM uploaded_files WHERE filename = $1', [filename]);
  }

  /**
   * 批量删除
   */
  static async deleteMany(ids) {
    if (!ids.length) return;
    await pool.query(
      `DELETE FROM uploaded_files WHERE id = ANY($1)`,
      [ids]
    );
  }
}

module.exports = UploadedFile;
