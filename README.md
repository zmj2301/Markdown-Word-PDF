# Markdown → Word / PDF 转换器

将 Markdown 文档转换为可编辑的 Word (.docx) 和 PDF 文件，支持 LaTeX 数学公式、Mermaid 流程图、表格等。

## 功能特性

- **LaTeX 公式**：行内公式 `$x^2$` 和块公式 `$$\frac{a}{b}$$`，Word 中可编辑
- **格式支持**：粗体、斜体、标题、列表、引用、代码块
- **Mermaid 图表**：流程图、时序图、甘特图等自动渲染为图片
- **实时预览**：编辑器右侧即时显示 Markdown 渲染效果
- **导出格式**：Word (.docx) 和 PDF

## 在线体验

[访问在线 Demo](https://your-app.onrender.com)（部署后替换为实际地址）

## 本地运行

```bash
# 克隆项目
git clone https://github.com/yourname/markdown-to-pdf.git
cd markdown-to-pdf

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 启动
python app.py
```

打开浏览器访问 `http://localhost:5000`

## 部署到 Render

1. 将代码推送到 GitHub
2. 登录 [render.com](https://render.com)，用 GitHub 账号
3. 点击 **New Web Service** → 选择你的仓库
4. 设置：
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:10000`
5. 点击 **Create Web Service**，等待部署完成

## 技术栈

- **后端**：Flask, python-docx, latex2mathml
- **前端**：Marked.js, KaTeX
- **PDF**：LibreOffice
- **图表**：Mermaid.ink API

## 项目结构

```
├── app.py              # Flask 入口
├── config.py           # 配置
├── converter/
│   ├── md_parser.py    # Markdown 解析
│   ├── docx_builder.py # Word 文档生成
│   ├── math_converter.py # LaTeX → OMML
│   └── pipeline.py     # 转换流程
├── pdf/
│   └── libreoffice.py  # PDF 转换
├── static/             # 前端资源
├── templates/          # HTML 模板
├── Dockerfile          # Docker 部署配置
└── requirements.txt    # Python 依赖
```

## License

MIT
