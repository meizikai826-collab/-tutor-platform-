# Word Export Service

## 概述

Word 简历导出微服务，使用 FastAPI + docxtpl 生成包含图片的 Word 文档。

## 启动

```bash
cd backend/services/word-export-service
python -m uvicorn app.main:app --host 0.0.0.0 --port 3005
```

## API

| 方法 | 端点 | 说明 |
|------|------|------|
| POST | /api/v1/export-resume | 生成 Word 简历 |
| GET | /health | 健康检查 |

## 请求示例

```json
{
  "name": "张三",
  "phone": "13800138000",
  "title": "数学教师",
  "school": "清华大学",
  "major": "数学",
  "degree": "硕士",
  "photo": "xxx.png",
  "cases": [
    {
      "subject": "数学",
      "grade": "高三",
      "beforeScore": 60,
      "afterScore": 95,
      "description": "学生从60分提升到95分",
      "images": ["xxx.png"]
    }
  ]
}
```

## 技术要点

1. **模板**：`templates/template_final.docx` 使用 Jinja2 语法
2. **图片插入**：先渲染文本，再通过 `python-docx` 的 `add_picture()` 插入案例图片
3. **教师照片**：通过 `docxtpl.replace_media()` 替换模板占位符

## 项目结构

```
word-export-service/
├── app/
│   ├── main.py           # FastAPI 应用
│   ├── api/routes.py     # API 路由
│   ├── services/
│   │   ├── doc_generator.py    # 文档生成
│   │   └── image_handler.py   # 图片处理
│   ├── models/schemas.py      # 数据模型
│   └── utils/
│       ├── config.py          # 配置
│       └── file_utils.py      # 文件工具
├── templates/
│   └── template_final.docx    # Word 模板
└── requirements.txt
```

## 状态

✅ 功能完成，可正常使用
