"""Build a portable, offline runtime zip from a reviewed set of files."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
NAME = "cn-industry-research"
DISPLAY_NAME = "行研报告撰写-skill"
VERSION = "0.3.1"
SOURCE = ROOT / "skills" / NAME
# Re-approve the blank template after a deliberate design change.
FORM_DIGEST = "8991f4dd9fa9036082affbf3a16ae3bba3ee612762a5405cdb56d54dcea21c53"
# Only the reviewed fictional example belongs in the published archive.
EXAMPLE_DIGEST = "70bb33d9f62656d3ac47df0f172c463a1e9994d895b61d2b9f995f05de306499"
FILES = (
    "SKILL.md",
    "agents/openai.yaml",
    "assets/data-request.xlsx",
    "assets/numbers-example.json",
    "assets/request.md",
    "assets/working-papers.md",
    "references/analysis.md",
    "references/announcement-example.md",
    "references/collaboration.md",
    "references/company-note.md",
    "references/corporate-checks.md",
    "references/editorial.md",
    "references/event-example.md",
    "references/event.md",
    "references/ib-example.md",
    "references/ib.md",
    "references/intake.md",
    "references/numbers.md",
    "references/quarter-example.md",
    "references/report.md",
    "references/review.md",
    "references/sources.md",
    "references/strategy-example.md",
    "references/strategy.md",
    "references/valuation.md",
    "scripts/check_numbers.py",
    "scripts/review_copy.py",
)


def check_form(raw):
    """Keep users' working copies out of releases."""
    if sha256(raw).hexdigest() != FORM_DIGEST:
        raise ValueError("资料模板与已审阅的空白版本不同，请检查是否混入客户资料")
    with ZipFile(BytesIO(raw)) as book:
        xml = ET.fromstring(book.read("xl/workbook.xml"))
        if [s.get("name") for s in xml.findall(".//{*}sheet")] != ["资料需求", "查询约定", "来源记录"]:
            raise ValueError("资料模板工作表不符")
        for item in book.namelist():
            if item.endswith(".rels"):
                if any(r.get("TargetMode") == "External" for r in ET.fromstring(book.read(item))):
                    raise ValueError("资料模板不应含外部连接")
            if item.endswith(".bin") or item.startswith(("xl/comments", "xl/externalLinks/")):
                raise ValueError("资料模板含附件、批注或外部链接")
        for i in (1, 2, 3):
            sheet = ET.fromstring(book.read(f"xl/worksheets/sheet{i}.xml"))
            for cell in sheet.findall(".//{*}c"):
                loc = cell.get("r")
                if cell.find("{*}f") is not None or cell.get("t") == "e":
                    raise ValueError("不应有计算公式或错误值")
                if re.fullmatch("[A-I]1", loc) or (i == 1 and re.fullmatch("[A-E]([2-9]|1[0-5])", loc)):
                    continue
                if cell.find("{*}v") is not None or cell.find("{*}is") is not None:
                    raise ValueError(f"资料模板可能填有项目数据，请检查工作表 {i} 的 {loc}")


def collect(source):
    source = source.resolve()
    payload = {}
    links = {}
    for name in FILES:
        path = source / name
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"不接受缺失文件或符号链接 {name}")
        raw = path.read_bytes()
        if not raw:
            raise ValueError(f"空文件 {name}")
        payload[name] = raw
        if name.endswith(".xlsx"):
            check_form(raw)
            continue
        if name == "assets/numbers-example.json" and sha256(raw).hexdigest() != EXAMPLE_DIGEST:
            raise ValueError("数字样例与教学版不同，请检查是否混入项目数据")
        text = raw.decode("utf-8")
        if re.search(r"/Users/|/mnt/data/|/private/tmp/|\[TODO:", text):
            raise ValueError(f"存在本地路径或脚手架占位符 {name}")
        if name.endswith(".md"):
            links[name] = set()
            for dest in re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", text):
                relative = dest.partition("#")[0]
                if not relative:
                    continue
                linked = (path.parent / relative).resolve().relative_to(source).as_posix()
                if linked not in FILES:
                    raise ValueError(f"{name} 引用了未打包的文件 {dest}")
                links[name].add(linked)
    if not payload["SKILL.md"].decode().startswith(f"---\nname: {NAME}\ndescription: "):
        raise ValueError("Skill 元数据或名称不匹配")
    if f"# {DISPLAY_NAME}" not in payload["SKILL.md"].decode().splitlines():
        raise ValueError("Skill 正文标题与发布名称不匹配")
    interface = payload["agents/openai.yaml"].decode().splitlines()
    prompt = next((row for row in interface if row.strip().startswith("default_prompt:")), "")
    tokens = re.findall(r"\$([a-z0-9_-]+)", prompt)
    if f'  display_name: "{DISPLAY_NAME}"' not in interface or NAME not in tokens:
        raise ValueError("界面显示名称或调用标识不匹配")
    pending = ["SKILL.md"]
    seen = {"agents/openai.yaml"}
    while pending:
        page = pending.pop()
        if page not in seen:
            seen.add(page)
            pending.extend(links.get(page, ()))
    if set(FILES) - seen:
        raise ValueError(f"入口无法到达 {sorted(set(FILES)-seen)}")
    return payload


def build(source=SOURCE):
    payload = collect(source)
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        for relative, raw in payload.items():
            info = ZipInfo(f"{NAME}/{relative}", (2020, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, raw, compress_type=ZIP_DEFLATED)
    with ZipFile(stream) as archive:
        if archive.testzip() or len(archive.infolist()) != len(payload):
            raise ValueError("安装包校验失败")
        for name, raw in payload.items():
            if archive.read(f"{NAME}/{name}") != raw:
                raise ValueError(f"内容不一致 {name}")
    return stream.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    data = build()
    dest = args.out_dir / f"{DISPLAY_NAME}-v{VERSION}.zip"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_symlink() or (dest.exists() and dest.read_bytes() != data):
        parser.error("目标已存在且内容不同，请更换输出目录或更新版本号")
    if not dest.exists():
        with dest.open("xb") as handle:
            handle.write(data)
    print(f"{dest} ({len(FILES)} files)")


if __name__ == "__main__":
    main()
