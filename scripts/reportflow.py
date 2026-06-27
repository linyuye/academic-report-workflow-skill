from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import zipfile
from tempfile import TemporaryDirectory
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape


SKILL_DIR = Path(__file__).resolve().parents[1]
MEMORY_DIR = SKILL_DIR / "memory"
PROFILE_PATH = MEMORY_DIR / "profile.json"
TEMPLATE_DIR = SKILL_DIR / "assets" / "templates"
TEMPLATE_INDEX = TEMPLATE_DIR / "index.json"


def ensure_dirs() -> None:
    MEMORY_DIR.mkdir(exist_ok=True)
    TEMPLATE_DIR.mkdir(parents=True, exist_ok=True)


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def mask_value(key: str, value: object) -> str:
    text = str(value)
    sensitive = {"student_id", "name", "class", "email", "phone", "school", "major"}
    if key not in sensitive or len(text) <= 2:
        return text
    if len(text) <= 6:
        return text[0] + "*" * (len(text) - 1)
    return text[:2] + "*" * (len(text) - 4) + text[-2:]


def cmd_memory(args: argparse.Namespace) -> None:
    ensure_dirs()
    profile = load_json(PROFILE_PATH, {})
    if args.memory_cmd == "set":
        for item in args.items:
            if "=" not in item:
                raise SystemExit(f"Expected key=value, got: {item}")
            key, value = item.split("=", 1)
            profile[key.strip()] = value.strip()
        profile["_updated_at"] = datetime.now().isoformat(timespec="seconds")
        save_json(PROFILE_PATH, profile)
        print(f"Saved {len(args.items)} field(s) to {PROFILE_PATH}")
    elif args.memory_cmd == "show":
        shown = profile if args.full else {k: mask_value(k, v) for k, v in profile.items()}
        print(json.dumps(shown, ensure_ascii=False, indent=2))
    elif args.memory_cmd == "get":
        print(profile.get(args.key, ""))


def load_template_index() -> dict:
    return load_json(TEMPLATE_INDEX, {"templates": []})


def save_template_index(index: dict) -> None:
    save_json(TEMPLATE_INDEX, index)


def cmd_template(args: argparse.Namespace) -> None:
    ensure_dirs()
    index = load_template_index()
    if args.template_cmd == "list":
        print(json.dumps(index, ensure_ascii=False, indent=2))
        return
    src = Path(args.path).expanduser().resolve()
    if not src.exists() or src.suffix.lower() != ".docx":
        raise SystemExit(f"Template must be an existing .docx file: {src}")
    safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "-", args.name.strip()).strip("-").lower()
    if not safe_name:
        raise SystemExit("Template name is empty after normalization.")
    dst = TEMPLATE_DIR / f"{safe_name}.docx"
    shutil.copy2(src, dst)
    templates = [t for t in index.get("templates", []) if t.get("name") != safe_name]
    templates.append(
        {
            "name": safe_name,
            "file": str(dst),
            "kind": args.kind,
            "source": str(src),
            "imported_at": datetime.now().isoformat(timespec="seconds"),
        }
    )
    index["templates"] = sorted(templates, key=lambda x: x["name"])
    save_template_index(index)
    print(f"Imported template '{safe_name}' -> {dst}")


def read_requirements(args: argparse.Namespace) -> str:
    if args.text:
        return args.text
    if args.requirements:
        return Path(args.requirements).read_text(encoding="utf-8")
    return sys.stdin.read()


def infer_outline(text: str) -> list[str]:
    sections = ["研究背景与内容", "数据与特征工程", "实验设计", "实验结果与分析"]
    if re.search(r"学习曲线|消融|附加|探索|LSTM|DQN|lag|交叉", text, re.I):
        sections.append("附加探索与学习曲线")
    if re.search(r"总结|思考|改进|建议", text):
        sections.append("总结与思考改进")
    else:
        sections.append("总结与改进")
    if re.search(r"源代码|代码|压缩包|提交|命名|邮箱|附件", text):
        sections.append("附录：源代码与提交说明")
    return sections


def cmd_intent(args: argparse.Namespace) -> None:
    text = read_requirements(args)
    outline = infer_outline(text)
    result = {
        "outline": outline,
        "formatting_mentions": re.findall(r"[^。；;]*?(?:字体|字号|封面|命名|截止|邮箱|压缩包)[^。；;]*", text),
        "method_mentions": re.findall(r"[^。；;]*?(?:模型|聚类|预处理|特征|学习曲线|源代码)[^。；;]*", text),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


def cmd_draft(args: argparse.Namespace) -> None:
    text = read_requirements(args)
    profile = load_json(PROFILE_PATH, {})
    title = args.title or "课程报告"
    outline = infer_outline(text)
    lines = [
        f"# {title}",
        "",
        "> 本草稿由 academic-report-workflow 根据教师要求生成。请先检查事实、指标、姓名学号与图表路径，再转换为 DOCX。",
        "",
        "## 基本信息",
        "",
        f"- 姓名：{profile.get('name', '____')}",
        f"- 学号：{profile.get('student_id', '____')}",
        f"- 班级：{profile.get('class', '____')}",
        f"- 课程：{profile.get('course', '____')}",
        "",
        "## 教师要求摘要",
        "",
        text.strip(),
        "",
    ]
    for section in outline:
        lines.extend([f"## {section}", "", "TODO：补充本节内容、关键指标、图表和分析。", ""])
    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote Markdown draft: {out}")


def find_template(name: str | None) -> Path | None:
    if not name:
        return None
    index = load_template_index()
    for item in index.get("templates", []):
        if item.get("name") == name:
            return Path(item["file"])
    path = Path(name)
    return path if path.exists() else None


def add_run(paragraph, text: str, bold: bool = False, size: int = 12):
    from docx.shared import Pt
    from docx.oxml.ns import qn

    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    run.font.size = Pt(size)
    return run


def set_paragraph_format(paragraph, *, first_line_cm: float = 0.0, line_spacing: float = 1.5, before_pt: float = 0.0, after_pt: float = 0.0, align=None):
    from docx.shared import Cm, Pt

    fmt = paragraph.paragraph_format
    fmt.first_line_indent = Cm(first_line_cm) if first_line_cm else None
    fmt.line_spacing = line_spacing
    fmt.space_before = Pt(before_pt)
    fmt.space_after = Pt(after_pt)
    if align is not None:
        paragraph.alignment = align


def style_name(font_size: int) -> str:
    return {22: "Heading 1", 16: "Heading 2", 14: "Heading 3"}.get(font_size, "Normal")


def add_chinese_paragraph(doc, text: str, *, kind: str = "body", align=None):
    size_map = {"body": 12, "h1": 22, "h2": 16, "h3": 14, "table": 10.5, "figure": 10.5}
    bold_map = {"body": False, "h1": True, "h2": True, "h3": True, "table": False, "figure": False}
    size = size_map[kind]
    p = doc.add_paragraph()
    if kind == "body":
        set_paragraph_format(p, first_line_cm=0.74, line_spacing=1.5, before_pt=0, after_pt=0, align=align)
    elif kind in {"h1", "h2", "h3"}:
        set_paragraph_format(p, first_line_cm=0.0, line_spacing=2.0, before_pt=0, after_pt=0, align=align)
    elif kind == "table":
        set_paragraph_format(p, first_line_cm=0.0, line_spacing=1.0, before_pt=0, after_pt=0, align=align)
    elif kind == "figure":
        set_paragraph_format(p, first_line_cm=0.0, line_spacing=1.0, before_pt=0, after_pt=0, align=align)
    add_run(p, text, bold=bold_map[kind], size=size)
    return p


def markdown_to_docx(md_path: Path, out_path: Path, template: Path | None = None) -> None:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt
    from docx.oxml.ns import qn

    doc = Document(str(template)) if template else Document()
    styles = doc.styles
    styles["Normal"].font.name = "宋体"
    styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    styles["Normal"].font.size = Pt(12)
    styles["Normal"].paragraph_format.line_spacing = 1.5
    styles["Normal"].paragraph_format.first_line_indent = Cm(0.74)

    for style_title, size in [("Heading 1", 22), ("Heading 2", 16), ("Heading 3", 14)]:
        if style_title in styles:
            st = styles[style_title]
            st.font.name = "宋体"
            st._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
            st.font.size = Pt(size)
            st.font.bold = True
            st.paragraph_format.line_spacing = 2.0
            st.paragraph_format.first_line_indent = Cm(0)

    image_re = re.compile(r"!\[(.*?)\]\((.*?)\)")
    for line in md_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped:
            doc.add_paragraph()
            continue
        img = image_re.fullmatch(stripped)
        if img:
            caption, path_text = img.groups()
            image_path = Path(path_text.strip('"')).expanduser()
            if image_path.exists():
                pic = doc.add_paragraph()
                pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pic.add_run().add_picture(str(image_path), width=Cm(14))
            if caption:
                add_chinese_paragraph(doc, caption, kind="figure", align=WD_ALIGN_PARAGRAPH.CENTER)
            continue
        if stripped.startswith("表题：") or stripped.startswith("表注："):
            add_chinese_paragraph(doc, stripped, kind="table")
            continue
        if stripped.startswith("# "):
            add_chinese_paragraph(doc, stripped[2:], kind="h1", align=WD_ALIGN_PARAGRAPH.CENTER)
        elif stripped.startswith("## "):
            add_chinese_paragraph(doc, stripped[3:], kind="h2")
        elif stripped.startswith("### "):
            add_chinese_paragraph(doc, stripped[4:], kind="h3")
        elif stripped.startswith("- "):
            p = doc.add_paragraph(style=None)
            set_paragraph_format(p, first_line_cm=0.0, line_spacing=1.5, before_pt=0, after_pt=0)
            add_run(p, "• " + stripped[2:], size=12)
        else:
            add_chinese_paragraph(doc, stripped, kind="body")
    doc.save(out_path)


def cmd_docx(args: argparse.Namespace) -> None:
    template = find_template(args.template)
    draft = Path(args.draft).resolve()
    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    markdown_to_docx(draft, out, template)
    print(f"Wrote DOCX: {out}")


def patch_docx_core_props(docx_path: Path, author: str | None, title: str | None, editing_minutes: int | None) -> None:
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    tmp = docx_path.with_suffix(".metadata.tmp.docx")
    with zipfile.ZipFile(docx_path, "r") as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                xml = data.decode("utf-8")
                if author:
                    safe_author = escape(author)
                    xml = re.sub(r"<dc:creator>.*?</dc:creator>", f"<dc:creator>{safe_author}</dc:creator>", xml)
                    xml = re.sub(r"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>", f"<cp:lastModifiedBy>{safe_author}</cp:lastModifiedBy>", xml)
                if title:
                    safe_title = escape(title)
                    if "<dc:title>" in xml:
                        xml = re.sub(r"<dc:title>.*?</dc:title>", f"<dc:title>{safe_title}</dc:title>", xml)
                    else:
                        xml = xml.replace("</cp:coreProperties>", f"<dc:title>{safe_title}</dc:title></cp:coreProperties>")
                xml = re.sub(r"<dcterms:created[^>]*>.*?</dcterms:created>", f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>', xml)
                xml = re.sub(r"<dcterms:modified[^>]*>.*?</dcterms:modified>", f'<dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>', xml)
                data = xml.encode("utf-8")
            elif item.filename == "docProps/app.xml" and editing_minutes is not None:
                xml = data.decode("utf-8")
                if "<TotalTime>" in xml:
                    xml = re.sub(r"<TotalTime>.*?</TotalTime>", f"<TotalTime>{editing_minutes}</TotalTime>", xml)
                else:
                    xml = xml.replace("</Properties>", f"<TotalTime>{editing_minutes}</TotalTime></Properties>")
                data = xml.encode("utf-8")
            zout.writestr(item, data)
    shutil.move(tmp, docx_path)


def cmd_metadata(args: argparse.Namespace) -> None:
    docx = Path(args.docx).resolve()
    if not docx.exists():
        raise SystemExit(f"Missing DOCX: {docx}")
    if args.random_edit_time:
        raise SystemExit("Refusing to fabricate random edit time. Use --editing-minutes only for a truthful value.")
    patch_docx_core_props(docx, args.author, args.title, args.editing_minutes)
    print(f"Updated privacy-safe metadata: {docx}")


def render_latex_formula(latex_text: str, out_path: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    text = latex_text.strip()
    if text.startswith("$$") and text.endswith("$$"):
        text = text[2:-2].strip()
    elif text.startswith("$") and text.endswith("$"):
        text = text[1:-1].strip()
    if not text:
        raise SystemExit("Empty formula.")

    font_candidates = [
        Path(r"C:\Windows\Fonts\simsun.ttc"),
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
    ]
    font_path = next((p for p in font_candidates if p.exists()), None)
    if font_path is None:
        raise SystemExit("No usable Chinese font found for formula rendering.")

    try:
        font = ImageFont.truetype(str(font_path), 32)
    except Exception as exc:
        raise SystemExit(f"Failed to load formula font: {exc}") from exc

    preview = f"${text}$"
    dummy = Image.new("RGBA", (10, 10), (255, 255, 255, 0))
    draw = ImageDraw.Draw(dummy)
    bbox = draw.textbbox((0, 0), preview, font=font, spacing=8, align="center")
    pad_x, pad_y = 24, 18
    width = max(64, bbox[2] - bbox[0] + pad_x * 2)
    height = max(48, bbox[3] - bbox[1] + pad_y * 2)
    img = Image.new("RGBA", (width, height), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    draw.text((pad_x, pad_y), preview, fill=(0, 0, 0, 255), font=font, spacing=8, align="center")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


def cmd_math(args: argparse.Namespace) -> None:
    out = Path(args.out).resolve()
    render_latex_formula(args.formula, out)
    print(f"Wrote formula image: {out}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="reportflow")
    sub = parser.add_subparsers(dest="cmd", required=True)

    mem = sub.add_parser("memory")
    mem_sub = mem.add_subparsers(dest="memory_cmd", required=True)
    mem_set = mem_sub.add_parser("set")
    mem_set.add_argument("items", nargs="+")
    mem_show = mem_sub.add_parser("show")
    mem_show.add_argument("--full", action="store_true")
    mem_get = mem_sub.add_parser("get")
    mem_get.add_argument("key")
    mem.set_defaults(func=cmd_memory)

    tpl = sub.add_parser("template")
    tpl_sub = tpl.add_subparsers(dest="template_cmd", required=True)
    tpl_sub.add_parser("list")
    tpl_import = tpl_sub.add_parser("import")
    tpl_import.add_argument("path")
    tpl_import.add_argument("--name", required=True)
    tpl_import.add_argument("--kind", default="private")
    tpl.set_defaults(func=cmd_template)

    intent = sub.add_parser("intent")
    intent.add_argument("--requirements")
    intent.add_argument("--text")
    intent.set_defaults(func=cmd_intent)

    draft = sub.add_parser("draft")
    draft.add_argument("--requirements")
    draft.add_argument("--text")
    draft.add_argument("--out", required=True)
    draft.add_argument("--title")
    draft.set_defaults(func=cmd_draft)

    docx = sub.add_parser("docx")
    docx.add_argument("--draft", required=True)
    docx.add_argument("--out", required=True)
    docx.add_argument("--template")
    docx.set_defaults(func=cmd_docx)

    meta = sub.add_parser("metadata")
    meta.add_argument("--docx", required=True)
    meta.add_argument("--author")
    meta.add_argument("--title")
    meta.add_argument("--editing-minutes", type=int)
    meta.add_argument("--random-edit-time", action="store_true")
    meta.set_defaults(func=cmd_metadata)

    math_cmd = sub.add_parser("math")
    math_cmd.add_argument("--formula", required=True)
    math_cmd.add_argument("--out", required=True)
    math_cmd.set_defaults(func=cmd_math)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
