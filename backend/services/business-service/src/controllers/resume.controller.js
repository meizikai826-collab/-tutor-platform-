// backend/services/business-service/src/controllers/resume.controller.js
const path = require('path');
const fs = require('fs');
const fsPromises = require('fs').promises;
const PizZip = require('pizzip');
const Docxtemplater = require('docxtemplater');
const ImageModule = require('docxtemplater-image-module');
const { pool } = require('../config/database');

const TEMPLATES_DIR = path.join(__dirname, '../../templates');
const UPLOADS_DIR = path.join(__dirname, '../../uploads');

function readImageFile(imagePath) {
  if (!imagePath) return null;

  // 移除开头的 /uploads/ 或 uploads/
  let filename = imagePath;
  if (imagePath.includes('/uploads/')) {
    filename = imagePath.split('/uploads/').pop();
  } else if (imagePath.startsWith('uploads/')) {
    filename = imagePath.substring(8);
  }

  // 先尝试直接用文件名（uploads 目录下）
  const directPath = path.join(UPLOADS_DIR, filename);
  if (fs.existsSync(directPath)) return fs.readFileSync(directPath);

  // 尝试完整路径
  if (fs.existsSync(imagePath)) return fs.readFileSync(imagePath);

  // 尝试加上 uploads 前缀
  const fullPath = path.join(UPLOADS_DIR, imagePath);
  if (fs.existsSync(fullPath)) return fs.readFileSync(fullPath);

  return null;
}

function escapeXml(str) {
  if (!str) return '';
  return str.toString().replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function createImageXml(rId, width, height) {
  const w = Math.round(width * 9525);
  const h = Math.round(height * 9525);
  return `<w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="${w}" cy="${h}"/><wp:docPr id="${rId}" name="图片${rId}"/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="${rId}" name="图片${rId}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rId${rId}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="${w}" cy="${h}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing>`;
}

function createTextP(text) {
  return `<w:p><w:r><w:t xml:space="preserve">${escapeXml(text)}</w:t></w:r></w:p>`;
}

class ResumeController {
  /**
   * 获取我的简历
   */
  async getMyResume(req, res) {
    try {
      const userId = req.user?.user_id || req.user?.id;
      if (!userId) {
        return res.status(401).json({
          success: false,
          error: { code: 'UNAUTHORIZED', message: '请先登录' }
        });
      }

      const result = await pool.query(
        `SELECT r.*,
                u.username, u.email
         FROM resumes r
         JOIN users u ON r.user_id = u.id
         WHERE r.user_id = $1`,
        [userId]
      );

      if (!result.rows.length) {
        return res.json({
          success: true,
          data: null,
          message: '暂无简历'
        });
      }

      const resume = result.rows[0];

      // 获取关联数据
      const [subjects, methods, advantages, certificates, services, cases] = await Promise.all([
        pool.query('SELECT name, level FROM subjects WHERE resume_id = $1', [resume.id]),
        pool.query('SELECT content FROM teaching_methods WHERE resume_id = $1', [resume.id]),
        pool.query('SELECT content FROM advantages WHERE resume_id = $1', [resume.id]),
        pool.query('SELECT name FROM certificates WHERE resume_id = $1', [resume.id]),
        pool.query('SELECT name FROM services WHERE resume_id = $1', [resume.id]),
        pool.query('SELECT * FROM teaching_cases WHERE resume_id = $1', [resume.id])
      ]);

      res.json({
        success: true,
        data: {
          ...resume,
          subjects: subjects.rows,
          methods: methods.rows.map(r => r.content),
          advantages: advantages.rows.map(r => r.content),
          certificates: certificates.rows.map(r => r.name),
          services: services.rows.map(r => r.name),
          cases: cases.rows
        }
      });
    } catch (error) {
      console.error('获取简历失败:', error);
      res.status(500).json({
        success: false,
        error: { code: 'GET_RESUME_FAILED', message: error.message || '获取简历失败' }
      });
    }
  }

  /**
   * 创建简历
   */
  async createResume(req, res) {
    try {
      const userId = req.user?.user_id || req.user?.id;
      if (!userId) {
        return res.status(401).json({
          success: false,
          error: { code: 'UNAUTHORIZED', message: '请先登录' }
        });
      }

      // 检查是否已有简历
      const existing = await pool.query('SELECT id FROM resumes WHERE user_id = $1', [userId]);
      if (existing.rows.length > 0) {
        return res.status(400).json({
          success: false,
          error: { code: 'RESUME_EXISTS', message: '简历已存在，请使用更新接口' }
        });
      }

      const {
        name, title, location, slogan, school, major, degree,
        experience, students, rating, subjects, methods,
        advantages, certificates, services, cases
      } = req.body;

      const client = await pool.connect();
      try {
        await client.query('BEGIN');

        // 创建简历主记录
        const resumeResult = await client.query(
          `INSERT INTO resumes (user_id, name, title, location, slogan, school, major, degree, experience, students, rating, is_active)
           VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, true) RETURNING id`,
          [userId, name || '', title || '', location || '', slogan || '', school || '', major || '', degree || '', experience || '', students || '', rating || '0']
        );
        const resumeId = resumeResult.rows[0].id;

        // 批量插入关联数据
        if (subjects?.length) {
          for (let i = 0; i < subjects.length; i++) {
            if (subjects[i].name) {
              await client.query(
                'INSERT INTO subjects (resume_id, name, level, sort_order) VALUES ($1, $2, $3, $4)',
                [resumeId, subjects[i].name, subjects[i].level || '', i]
              );
            }
          }
        }
        if (methods?.length) {
          for (let i = 0; i < methods.length; i++) {
            if (methods[i]) {
              await client.query(
                'INSERT INTO teaching_methods (resume_id, content, sort_order) VALUES ($1, $2, $3)',
                [resumeId, methods[i], i]
              );
            }
          }
        }
        if (advantages?.length) {
          for (let i = 0; i < advantages.length; i++) {
            if (advantages[i]) {
              await client.query(
                'INSERT INTO advantages (resume_id, content, sort_order) VALUES ($1, $2, $3)',
                [resumeId, advantages[i], i]
              );
            }
          }
        }
        if (certificates?.length) {
          for (let i = 0; i < certificates.length; i++) {
            if (certificates[i]) {
              await client.query(
                'INSERT INTO certificates (resume_id, name, sort_order) VALUES ($1, $2, $3)',
                [resumeId, certificates[i], i]
              );
            }
          }
        }
        if (services?.length) {
          for (let i = 0; i < services.length; i++) {
            if (services[i]) {
              await client.query(
                'INSERT INTO services (resume_id, name, sort_order) VALUES ($1, $2, $3)',
                [resumeId, services[i], i]
              );
            }
          }
        }
        if (cases?.length) {
          for (let i = 0; i < cases.length; i++) {
            const c = cases[i];
            if (c.subject || c.title) {
              await client.query(
                `INSERT INTO teaching_cases (resume_id, subject, grade, duration, title, description, before_score, after_score, images, sort_order)
                 VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)`,
                [resumeId, c.subject || '', c.grade || '', c.duration || '', c.title || '', c.description || '', c.beforeScore || 0, c.afterScore || 0, JSON.stringify(c.images || []), i]
              );
            }
          }
        }

        await client.query('COMMIT');
        res.status(201).json({
          success: true,
          message: '简历创建成功',
          data: { resumeId }
        });
      } catch (error) {
        await client.query('ROLLBACK');
        throw error;
      } finally {
        client.release();
      }
    } catch (error) {
      console.error('创建简历失败:', error);
      res.status(500).json({
        success: false,
        error: { code: 'CREATE_RESUME_FAILED', message: error.message || '创建简历失败' }
      });
    }
  }

  /**
   * 更新简历
   */
  async updateResume(req, res) {
    try {
      const userId = req.user?.user_id || req.user?.id;
      if (!userId) {
        return res.status(401).json({
          success: false,
          error: { code: 'UNAUTHORIZED', message: '请先登录' }
        });
      }

      const { id } = req.params;

      // 验证简历所有权
      const existing = await pool.query('SELECT user_id FROM resumes WHERE id = $1', [id]);
      if (!existing.rows.length) {
        return res.status(404).json({
          success: false,
          error: { code: 'RESUME_NOT_FOUND', message: '简历不存在' }
        });
      }
      if (existing.rows[0].user_id !== userId) {
        return res.status(403).json({
          success: false,
          error: { code: 'FORBIDDEN', message: '无权修改此简历' }
        });
      }

      const {
        name, title, location, slogan, school, major, degree,
        experience, students, rating, subjects, methods,
        advantages, certificates, services, cases
      } = req.body;

      const client = await pool.connect();
      try {
        await client.query('BEGIN');

        // 更新简历主记录
        await client.query(
          `UPDATE resumes SET
            name = COALESCE($1, name),
            title = COALESCE($2, title),
            location = COALESCE($3, location),
            slogan = COALESCE($4, slogan),
            school = COALESCE($5, school),
            major = COALESCE($6, major),
            degree = COALESCE($7, degree),
            experience = COALESCE($8, experience),
            students = COALESCE($9, students),
            rating = COALESCE($10, rating),
            updated_at = NOW()
           WHERE id = $11`,
          [name, title, location, slogan, school, major, degree, experience, students, rating, id]
        );

        // 更新关联数据
        if (subjects !== undefined) {
          await client.query('DELETE FROM subjects WHERE resume_id = $1', [id]);
          for (let i = 0; i < (subjects || []).length; i++) {
            if (subjects[i].name) {
              await client.query(
                'INSERT INTO subjects (resume_id, name, level, sort_order) VALUES ($1, $2, $3, $4)',
                [id, subjects[i].name, subjects[i].level || '', i]
              );
            }
          }
        }
        if (methods !== undefined) {
          await client.query('DELETE FROM teaching_methods WHERE resume_id = $1', [id]);
          for (let i = 0; i < (methods || []).length; i++) {
            if (methods[i]) {
              await client.query(
                'INSERT INTO teaching_methods (resume_id, content, sort_order) VALUES ($1, $2, $3)',
                [id, methods[i], i]
              );
            }
          }
        }
        if (advantages !== undefined) {
          await client.query('DELETE FROM advantages WHERE resume_id = $1', [id]);
          for (let i = 0; i < (advantages || []).length; i++) {
            if (advantages[i]) {
              await client.query(
                'INSERT INTO advantages (resume_id, content, sort_order) VALUES ($1, $2, $3)',
                [id, advantages[i], i]
              );
            }
          }
        }
        if (certificates !== undefined) {
          await client.query('DELETE FROM certificates WHERE resume_id = $1', [id]);
          for (let i = 0; i < (certificates || []).length; i++) {
            if (certificates[i]) {
              await client.query(
                'INSERT INTO certificates (resume_id, name, sort_order) VALUES ($1, $2, $3)',
                [id, certificates[i], i]
              );
            }
          }
        }
        if (services !== undefined) {
          await client.query('DELETE FROM services WHERE resume_id = $1', [id]);
          for (let i = 0; i < (services || []).length; i++) {
            if (services[i]) {
              await client.query(
                'INSERT INTO services (resume_id, content, sort_order) VALUES ($1, $2, $3)',
                [id, services[i], i]
              );
            }
          }
        }
        if (cases !== undefined) {
          await client.query('DELETE FROM teaching_cases WHERE resume_id = $1', [id]);
          for (let i = 0; i < (cases || []).length; i++) {
            const c = cases[i];
            if (c.subject || c.title) {
              await client.query(
                `INSERT INTO teaching_cases (resume_id, subject, grade, duration, title, description, before_score, after_score, images, sort_order)
                 VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)`,
                [id, c.subject || '', c.grade || '', c.duration || '', c.title || '', c.description || '', c.beforeScore || 0, c.afterScore || 0, JSON.stringify(c.images || []), i]
              );
            }
          }
        }

        await client.query('COMMIT');
        res.json({
          success: true,
          message: '简历更新成功'
        });
      } catch (error) {
        await client.query('ROLLBACK');
        throw error;
      } finally {
        client.release();
      }
    } catch (error) {
      console.error('更新简历失败:', error);
      res.status(500).json({
        success: false,
        error: { code: 'UPDATE_RESUME_FAILED', message: error.message || '更新简历失败' }
      });
    }
  }

  async deleteResume(req, res) {
    const client = await pool.connect();
    try {
      const { id } = req.params;
      const userId = req.user?.user_id || req.user?.id;
      if (!userId) return res.status(401).json({ success: false, error: { code: 'UNAUTHORIZED', message: '请先登录' } });
      const resumeResult = await client.query('SELECT * FROM resumes WHERE id = $1', [id]);
      if (!resumeResult.rows.length) return res.status(404).json({ success: false, error: { code: 'RESUME_NOT_FOUND', message: '简历不存在' } });
      if (resumeResult.rows[0].user_id !== userId) return res.status(403).json({ success: false, error: { code: 'FORBIDDEN', message: '无权删除此简历' } });
      await client.query('BEGIN');
      const casesResult = await client.query('SELECT id FROM teaching_cases WHERE resume_id = $1', [id]);
      const caseIds = casesResult.rows.map(r => r.id);
      const filesResult = await client.query(`SELECT filename FROM uploaded_files WHERE resume_id = $1 OR teaching_case_id = ANY($2)`, [id, caseIds]);
      for (const file of filesResult.rows) {
        const filepath = path.join(UPLOADS_DIR, file.filename);
        try { await fsPromises.unlink(filepath); } catch (err) { console.error('删除文件失败:', err); }
      }
      await client.query(`DELETE FROM uploaded_files WHERE resume_id = $1 OR teaching_case_id = ANY($2)`, [id, caseIds]);
      await client.query('DELETE FROM teaching_cases WHERE resume_id = $1', [id]);
      await client.query('DELETE FROM subjects WHERE resume_id = $1', [id]);
      await client.query('DELETE FROM teaching_methods WHERE resume_id = $1', [id]);
      await client.query('DELETE FROM advantages WHERE resume_id = $1', [id]);
      await client.query('DELETE FROM certificates WHERE resume_id = $1', [id]);
      await client.query('DELETE FROM services WHERE resume_id = $1', [id]);
      await client.query('DELETE FROM resumes WHERE id = $1', [id]);
      await client.query('COMMIT');
      res.json({ success: true, message: '删除成功' });
    } catch (error) {
      await client.query('ROLLBACK');
      console.error('删除简历失败:', error);
      res.status(500).json({ success: false, error: { code: 'DELETE_RESUME_FAILED', message: error.message } });
    } finally {
      client.release();
    }
  }

  async exportResume(req, res) {
    console.log('========== 导出简历请求 START ==========');
    try {
      const { name, phone, title, photo, location, school, major, degree, certificate, experience, students, slogan, rating, subjects, methods, advantages, cases } = req.body;

      if (!name) return res.status(400).json({ success: false, error: { code: 'MISSING_NAME', message: '请提供姓名' } });

      // 转发到 Python Word 导出服务
      const axios = require('axios');
      const pythonServiceUrl = 'http://localhost:3003/api/v1/export-resume';

      console.log('转发请求到 Python 服务:', pythonServiceUrl);

      const response = await axios.post(pythonServiceUrl, req.body, {
        responseType: 'arraybuffer',
        headers: {
          'Content-Type': 'application/json'
        }
      });

      console.log('Python 服务响应状态:', response.status);

      // 返回文档流
      const filename = encodeURIComponent(name + '_简历.docx');
      res.setHeader('Content-Type', response.headers['content-type']);
      res.setHeader('Content-Disposition', response.headers['content-disposition']);
      res.setHeader('Content-Length', response.data.length);
      res.send(response.data);

      console.log('========== 导出完成 ==========');

    } catch (error) {
      console.error('导出简历失败:', error);

      // 处理 Python 服务错误响应
      if (error.response) {
        const errorData = JSON.parse(error.response.data.toString());
        res.status(error.response.status).json(errorData);
      } else {
        res.status(500).json({ success: false, error: { code: 'EXPORT_FAILED', message: error.message || '导出失败' } });
      }
    }
  }
}

const resumeController = new ResumeController();
module.exports = resumeController;
