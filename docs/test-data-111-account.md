# 111 账号简历测试数据

## 用户信息

| 字段 | 值 |
|------|-----|
| 用户 ID | 2 |
| 用户名 | 111 |
| 用户类型 | teacher |

## 简历主表 (resumes)

```json
{
  "id": 6,
  "user_id": 2,
  "name": "张哲",
  "title": "高级教师",
  "location": "北京市海淀区",
  "slogan": "专业老师，专业服务",
  "school": "北京师范大学",
  "major": "学科教育（地理）",
  "degree": "硕士",
  "experience": "5年",
  "students": "400/+",
  "is_active": true
}
```

## 科目 (subjects)

```json
[
  {
    "id": 10,
    "resume_id": 6,
    "name": "地理",
    "level": "高中",
    "sort_order": 0
  }
]
```

## 教学方法 (teaching_methods)

```json
[
  {
    "id": 3,
    "resume_id": 6,
    "content": "一、分层递进教学法 课前分层备课：依据学生基础划分基础层、提升层、拓展层，设计梯度学习目标、课堂任务与课后习题，基础生夯实概念，中等生强化运用，优等生拓展拔高。 课中分层互动：基础问题提问薄弱学生，综合性题目交由中等学生，探究难题交给优等生，鼓励不同层级学生互相补充作答。 分层作业布置：基础题全员必做，提升题选做，拓展思考题自愿挑战，兼顾减负与因材施教。",
    "sort_order": 0
  }
]
```

## 个人优势 (advantages)

```json
[
  {
    "id": 3,
    "resume_id": 6,
    "content": "把知识点与日常场景结合，降低理解难度： 知识生活化举例，用生活现象解释抽象理论； 设置实操任务，如实验、计算实操、情景模拟、案例分析； 引导学生主动用课堂知识解决真实生活问题，实现学以致用。",
    "sort_order": 0
  }
]
```

## 证书 (certificates)

暂无数据

## 服务 (services)

暂无数据

## 提分案例 (teaching_cases)

```json
[
  {
    "id": 1,
    "resume_id": 6,
    "subject": "地理",
    "grade": "高三",
    "duration": "3个月",
    "title": "3个月地理提分50分",
    "description": "凝凝三个月地理提分50分，测试数据",
    "before_score": 30,
    "after_score": 80,
    "images": "[\"/uploads/17e0d67a-0c2c-424a-a30f-03eee909e3f8.png\",\"/uploads/26cb278f-c46a-4fb2-aa12-cb46413388a5.png\",\"/uploads/215aaf65-3b07-4d75-bca3-2952cb1e6c70.png\",\"/uploads/e469cede-662e-4c2b-8714-bccf1679872d.png\"]",
    "sort_order": 0
  }
]
```

## 前端请求 JSON 格式 (POST /api/v1/teacher/profile)

```json
{
  "id": 2,
  "username": "111",
  "email": "111@qq.com",
  "subjects": [
    {
      "name": "地理",
      "level": "高中"
    }
  ],
  "methods": [
    "一、分层递进教学法 课前分层备课：依据学生基础划分基础层、提升层、拓展层，设计梯度学习目标、课堂任务与课后习题，基础生夯实概念，中等生强化运用，优等生拓展拔高。 课中分层互动：基础问题提问薄弱学生，综合性题目交由中等学生，探究难题交给优等生，鼓励不同层级学生互相补充作答。 分层作业布置：基础题全员必做，提升题选做，拓展思考题自愿挑战，兼顾减负与因材施教。"
  ],
  "advantages": [
    "把知识点与日常场景结合，降低理解难度： 知识生活化举例，用生活现象解释抽象理论； 设置实操任务，如实验、计算实操、情景模拟、案例分析； 引导学生主动用课堂知识解决真实生活问题，实现学以致用。"
  ],
  "certificates": [],
  "services": [],
  "cases": [
    {
      "subject": "地理",
      "grade": "高三",
      "duration": "3个月",
      "title": "3个月地理提分50分",
      "description": "凝凝三个月地理提分50分，测试数据",
      "beforeScore": 30,
      "afterScore": 80,
      "images": [
        "/uploads/17e0d67a-0c2c-424a-a30f-03eee909e3f8.png",
        "/uploads/26cb278f-c46a-4fb2-aa12-cb46413388a5.png",
        "/uploads/215aaf65-3b07-4d75-bca3-2952cb1e6c70.png",
        "/uploads/e469cede-662e-4c2b-8714-bccf1679872d.png"
      ]
    }
  ],
  "name": "张哲",
  "title": "高级教师",
  "location": "北京市海淀区",
  "slogan": "专业老师，专业服务",
  "school": "北京师范大学",
  "major": "学科教育（地理）",
  "degree": "硕士",
  "certificate": "高中地理教师资格证",
  "experience": "5年",
  "students": "400/+"
}
```

## API 测试命令

```bash
# 登录获取 token（密码需要测试确认）
curl -X POST http://localhost:5173/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"111","password":"<password>"}'

# 保存简历
curl -X POST http://localhost:5173/api/v1/teacher/profile \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{
    "name": "张哲",
    "title": "高级教师",
    "location": "北京市海淀区",
    "slogan": "专业老师，专业服务",
    "school": "北京师范大学",
    "major": "学科教育（地理）",
    "degree": "硕士",
    "experience": "5年",
    "students": "400/+",
    "subjects": [{"name": "地理", "level": "高中"}],
    "methods": ["分层递进教学法..."],
    "advantages": ["把知识点与日常场景结合..."],
    "cases": [{
      "subject": "地理",
      "grade": "高三",
      "duration": "3个月",
      "title": "3个月地理提分50分",
      "description": "测试数据",
      "beforeScore": 30,
      "afterScore": 80,
      "images": []
    }]
  }'
```

## 注意事项

1. **数据库字段长度限制已修复**：以下字段已从 `varchar(100)` 改为 `TEXT`：
   - `advantages.content`
   - `teaching_methods.content`
   - `certificates.name`
   - `services.name`
   - `resumes.degree`
   - `resumes.name`

2. **JWT Secret 问题已排查**：
   - auth-service 和 business-service 的 JWT_SECRET 已统一
   - 登录时使用 `your_jwt_secret_key_here_123456`

3. **测试账号**：
   - 用户名：111
   - 用户ID：2
   - 用户类型：teacher
