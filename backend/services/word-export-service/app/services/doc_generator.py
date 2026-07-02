"""
Word 文档生成服务
使用 docxtpl 填充模板并插入图片
"""
from pathlib import Path
from typing import Dict, List, Any
from docxtpl import DocxTemplate
from docx.shared import Inches
from PIL import Image
import logging
import io
import zipfile

from app.services.image_handler import ImageHandler
from app.models.schemas import ResumeRequest

logger = logging.getLogger(__name__)


class DocumentGenerator:
    """Word 文档生成器"""

    def __init__(self, template_path: Path, uploads_dir: Path):
        """
        初始化文档生成器

        Args:
            template_path: Word 模板文件路径
            uploads_dir: 上传文件目录
        """
        self.template_path = template_path
        self.image_handler = ImageHandler(uploads_dir)

    def generate(self, data: ResumeRequest) -> bytes:
        """
        生成 Word 文档

        Args:
            data: 简历数据

        Returns:
            Word 文档字节流
        """
        logger.info(f"=== 开始生成文档 ===")
        logger.info(f"简历数据 - 姓名: {data.name}, 案例数: {len(data.cases) if data.cases else 0}")

        # 调试：直接打印
        print(f"[DEBUG] 生成文档 - 姓名: {data.name}, 案例数: {len(data.cases) if data.cases else 0}")
        if data.cases:
            for i, case in enumerate(data.cases):
                images_count = len(case.images) if case.images else 0
                print(f"[DEBUG]   案例 {i}: 科目={case.subject}, 图片数={images_count}")

        if not self.template_path.exists():
            raise FileNotFoundError(f"模板文件不存在: {self.template_path}")

        tpl = DocxTemplate(str(self.template_path))

        # 1. 替换教师照片占位符
        src_img_bytes = self._get_template_image_bytes()
        if src_img_bytes and data.photo:
            photo_path = self.image_handler.get_photo_path(data.photo)
            if photo_path and photo_path.exists():
                try:
                    src_io = io.BytesIO(src_img_bytes)
                    tpl.replace_media(src_io, str(photo_path))
                    logger.debug(f"教师照片已替换")
                except Exception as e:
                    logger.warning(f"替换教师照片失败: {e}")

        # 2. 第一次渲染：基本内容（案例图片位置用占位符）
        context = self._build_context(data)
        cases_with_placeholders = self._process_cases_with_placeholders(data.cases or [])
        context['cases'] = cases_with_placeholders
        tpl.render(context)

        # 3. 插入案例图片（使用 python-docx 的 add_picture）
        logger.info(f"准备插入案例图片，案例数量: {len(data.cases or [])}")
        self._insert_case_images_directly(tpl, data.cases or [])

        # 4. 返回字节流
        buffer = io.BytesIO()
        tpl.save(buffer)
        return buffer.getvalue()

    def _get_template_image_bytes(self) -> bytes:
        """获取模板中占位图片的字节数据"""
        try:
            with zipfile.ZipFile(self.template_path, 'r') as z:
                for name in z.namelist():
                    if name.startswith('word/media/'):
                        return z.read(name)
        except Exception as e:
            logger.warning(f"读取模板图片失败: {e}")
        return b''

    def _calculate_image_size(self, img_path: Path, images_in_row: int) -> tuple:
        """
        根据图片方向和行内图片数量计算合适的显示尺寸

        Args:
            img_path: 图片路径
            images_in_row: 当行图片数量

        Returns:
            (width, height): 图片显示尺寸（Inches）
        """
        try:
            with Image.open(img_path) as img:
                img_width, img_height = img.size
                aspect_ratio = img_width / img_height

                logger.debug(f"图片原始尺寸: {img_width}x{img_height}, 宽高比: {aspect_ratio:.2f}")

                # 判断图片方向
                is_portrait = img_height > img_width  # 竖版（如聊天记录）

                if is_portrait:
                    # 竖版图片（聊天记录等）：优先保证高度
                    if images_in_row == 1:
                        # 单张竖版图：高度5英寸（清晰展示聊天记录）
                        target_height = Inches(5.0)
                        width = target_height * aspect_ratio
                        height = target_height
                    elif images_in_row == 2:
                        # 两张竖版图：高度4英寸
                        target_height = Inches(4.0)
                        width = target_height * aspect_ratio
                        height = target_height
                    else:  # 3张
                        # 三张竖版图：高度3.5英寸
                        target_height = Inches(3.5)
                        width = target_height * aspect_ratio
                        height = target_height
                else:
                    # 横版图片：优先保证宽度
                    if images_in_row == 1:
                        width = Inches(5.5)
                        height = width / aspect_ratio
                    elif images_in_row == 2:
                        width = Inches(4.0)
                        height = width / aspect_ratio
                    else:  # 3张
                        width = Inches(2.5)
                        height = width / aspect_ratio

                return (width, height)

        except Exception as e:
            logger.warning(f"读取图片尺寸失败: {e}, 使用默认尺寸")
            # 默认尺寸
            if images_in_row == 1:
                return (Inches(4.5), Inches(3.0))
            elif images_in_row == 2:
                return (Inches(3.0), Inches(2.25))
            else:
                return (Inches(2.0), Inches(1.5))

    def _insert_case_images_directly(self, tpl: DocxTemplate, cases: List) -> None:
        """
        直接在文档中插入案例图片（在每个案例的描述后自动插入）

        Args:
            tpl: DocxTemplate 对象
            cases: 案例列表
        """
        doc = tpl.docx

        logger.debug(f"开始插入案例图片，案例数量: {len(cases)}")

        # 找到每个案例的描述段落，在其后插入图片
        case_index = 0
        for i, para in enumerate(doc.paragraphs):
            text = para.text
            logger.debug(f"检查段落 {i}: {repr(text)}")

            # 查找案例描述段落（案例的最后一个字段）
            if '描述：' in text or '描述:' in text:
                if not (cases and case_index < len(cases)):
                    continue

                case = cases[case_index]
                images = case.images if hasattr(case, 'images') else case.get('images', [])

                logger.debug(f"案例 {case_index} 找到描述段落，图片数: {len(images)}")

                if not images:
                    case_index += 1
                    continue

                # 在描述段落后插入新段落用于图片
                insert_index = i + 1
                if insert_index < len(doc.paragraphs):
                    # 在下一个段落前插入
                    next_para = doc.paragraphs[insert_index]
                    # 检查下一个段落是否是下一个案例的开始
                    if '科目：' in next_para.text or '科目:' in next_para.text:
                        # 这是下一个案例，可以在这里插入图片
                        img_para = next_para.insert_paragraph_before()
                    else:
                        # 在描述后直接添加内容
                        img_para = para
                        # 添加一个换行
                        img_para.add_run('\n')
                else:
                    # 文档末尾，直接在描述后添加
                    img_para = para
                    img_para.add_run('\n')

                # 插入图片（每行1张，垂直排列）
                images_to_insert = images[:9]

                # 垂直插入图片，每行1张
                for img_idx, img_name in enumerate(images_to_insert):
                    img_path = self.image_handler.get_image_path(img_name)
                    if img_path and img_path.exists():
                        try:
                            # 每行1张图片，使用最大尺寸
                            img_width, img_height = self._calculate_image_size(
                                img_path, 1  # 每行1张
                            )

                            # 插入图片
                            run = img_para.add_run()
                            run.add_picture(str(img_path), width=img_width, height=img_height)

                            # 不是最后一张，添加换行
                            if img_idx < len(images_to_insert) - 1:
                                img_para.add_run('\n')

                            logger.debug(f"    ✓ 插入成功 (宽度: {img_width.inches:.2f}\", 高度: {img_height.inches:.2f}\")")
                        except Exception as e:
                            logger.debug(f"    ✗ 插入失败: {e}")
                    else:
                        logger.debug(f"    ✗ 图片不存在: {img_path}")

                case_index += 1
                logger.debug(f"案例 {case_index - 1} 图片插入完成")

                if case_index >= len(cases):
                    break

        logger.debug(f"案例图片插入完成，共处理 {case_index} 个案例")

    def _build_context(self, data: ResumeRequest) -> Dict[str, Any]:
        """构建模板上下文"""
        context: Dict[str, Any] = {}

        context['name'] = data.name or ""
        context['phone'] = data.phone or ""
        context['title'] = data.title or ""
        context['degree'] = data.degree or ""
        context['school'] = data.school or ""
        context['major'] = data.major or ""
        context['certificate'] = data.certificate or ""
        context['experience'] = data.experience or ""
        context['location'] = data.location or ""
        context['students'] = data.students or ""
        context['rating'] = data.rating or ""
        context['slogan'] = data.slogan or ""
        context['subjects'] = self._format_subjects(data.subjects or [])
        context['methods'] = self._format_methods(data.methods or [])
        context['advantages'] = self._format_advantages(data.advantages or [])

        return context

    def _process_cases_with_placeholders(self, cases: List) -> List[Dict]:
        """处理案例（图片位置用占位符）"""
        processed = []
        for case in cases:
            if hasattr(case, 'subject'):
                case_dict = {
                    'subject': case.subject if case.subject else '',
                    'grade': case.grade if case.grade else '',
                    'beforeScore': case.beforeScore if case.beforeScore else '',
                    'afterScore': case.afterScore if case.afterScore else '',
                    'description': case.description if case.description else '',
                }
            else:
                case_dict = {
                    'subject': case.get('subject', ''),
                    'grade': case.get('grade', ''),
                    'beforeScore': case.get('beforeScore', ''),
                    'afterScore': case.get('afterScore', ''),
                    'description': case.get('description', ''),
                }
            processed.append(case_dict)
        return processed

    def _format_subjects(self, subjects: List) -> str:
        """格式化教授科目列表"""
        if not subjects:
            return ""
        formatted = []
        for subject in subjects:
            if hasattr(subject, 'name'):
                name = subject.name
                level = subject.level if subject.level else ''
            else:
                name = subject.get('name', '')
                level = subject.get('level', '')
            if name:
                formatted.append(f"{name}({level})" if level else name)
        return "、".join(formatted)

    def _format_methods(self, methods: List[str]) -> str:
        """格式化教学方法列表"""
        if not methods:
            return ""
        formatted = []
        for i, method in enumerate(methods, 1):
            formatted.append(f"{i}. {method}")
        return "\n".join(formatted)

    def _format_advantages(self, advantages: List[str]) -> str:
        """格式化教学优势列表"""
        if not advantages:
            return ""
        return "；".join(advantages)
