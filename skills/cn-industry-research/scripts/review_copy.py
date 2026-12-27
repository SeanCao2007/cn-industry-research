"""只读定位报告里的编辑痕迹。Python 3.9+，仅使用标准库。"""
import argparse
from collections import defaultdict
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

RULES = {
    "工作批注": r"(?:尚待|有待|仍待|待|还需|尚需|仍需|需要|需)(?:进一步)?(?:核查|核实|查证|核对|验证|确认|补充|补齐|补录|更新|完善|调研)|存疑|待定|待填|待补|待查",
    "写作痕迹": r"(?:暂无|尚无|缺乏)(?:可靠|相关|具体|进一步)?(?:数据|资料|材料)(?:予以)?(?:印证|佐证|支持)|作为(?:一个)?(?:AI|人工智能)|(?:未能|暂未|尚未)(?:检索到|查到|查得|获取|找到)|(?:受限于|受制于)(?:公开)?(?:数据|资料|信息)|(?:现有|所给|所获)(?:的)?(?:资料|材料|数据)(?:有限|不足|缺失)|(?:无法|难以)(?:核实|查证|确认)",
    "占位符": r"(?<![A-Za-z])(?:TODO|TBD|FIXME|XXX)(?![A-Za-z])|[×X]{2,}(?:公司|亿元|万元|年|%)|【(?:请填|填写|补充|此处|待|来源[？?]|示例)[^】]*】|\{\{[^}]+\}\}|错误[!！]未找到引用源",
    "边界表达": (
        r"(?:仅凭|单凭|仅根据|仅依靠).{0,28}?(?:仍|尚|还)?(?:不足以|无法|不能|难以)(?:直接)?(?:判断|推断|外推|说明|确认)"
        r"|(?:不能|不宜|无法)(?:直接|简单)?外推(?:到|至)?(?:全国|全行业|整个市场)"
    ),
    "泛化表述": (
        r"以(?:公司|官方|后续|最新|实际|正式|最终|公开|相关|披露|发布|的)*(?:情况|公告|结果|信息|数据|文件)为准"
        r"|仅供参考|(?:建议|后续|仍需|还需|值得)(?:保持|持续|密切|进一步)?关注[。！？，、]?$"
    ),
}
PATTERNS = [(label, re.compile(pattern, re.I)) for label, pattern in RULES.items()]
# Opposite descriptions can refer to different metrics or scenarios. Point to
# both passages for review without choosing which, if either, is incorrect.
TRAJECTORIES = (("前高后低", "前低后高"), ("前强后弱", "前弱后强"),
                ("先升后降", "先降后升"), ("先涨后跌", "先跌后涨"))
PARTS = re.compile(r"word/(?:document|footnotes|endnotes|header\d+|footer\d+|comments)\.xml$")
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MAX_BYTES = 32 * 1024 * 1024


def read_blocks(path):
    if path.suffix.lower() in {".txt", ".md", ".markdown"}:
        if path.stat().st_size > MAX_BYTES:
            raise ValueError("文本超过 32 MiB，请按章节检查")
        for n, row in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            yield f"行 {n}", row, None
        return
    if path.suffix.lower() != ".docx":
        raise ValueError("请提供 UTF-8 文本、Markdown 或 DOCX 文件")
    with ZipFile(path) as archive:
        parts = [p for p in archive.infolist() if PARTS.fullmatch(p.filename)]
        if not any(p.filename == "word/document.xml" for p in parts):
            raise ValueError("未找到 Word 正文")
        if sum(p.file_size for p in parts) > MAX_BYTES:
            raise ValueError("Word 文本部分超过 32 MiB，请按章节检查")
        for part in parts:
            root = ET.fromstring(archive.read(part))
            label = Path(part.filename).stem
            ns = WORD if root.tag.startswith(WORD) else root.tag.rpartition("}")[0] + "}"
            if label == "comments":
                count = len(list(root.iter(ns+"comment")))
                if count:
                    yield label, f"{count} 条批注", "批注"
                continue
            if any(e.tag in {ns+"ins", ns+"del", ns+"moveFrom", ns+"moveTo"} for e in root.iter()):
                yield label, "文档中存在修订记录", "修订"
            for n, para in enumerate(root.iter(ns+"p"), 1):
                line = "".join(node.text or "" for node in para.iter(ns+"t"))
                yield f"{label} 段 {n}", line, None


def review(path):
    tails = defaultdict(list)
    locations = {phrase: [] for pair in TRAJECTORIES for phrase in pair}
    readable = 0
    for loc, text, flag in read_blocks(path):
        if flag:
            yield loc, flag, text
            continue
        line = re.sub(r"[\s\u200b*`_~]", "", text)
        if not line:
            continue
        readable += 1
        for phrase, seen in locations.items():
            if phrase in line and len(seen) < 3:
                seen.append(loc)
        for name, pattern in PATTERNS:
            for match in pattern.finditer(line):
                yield loc, name, match.group()
        tail = re.sub(r"〔[^〕]*〕$", "", line).strip("。！？")
        tail = re.split("[。！？]", tail)[-1]
        if len(tail) >= 7 and re.search(r"关注|跟踪|不确定性|持续观察|仍需", tail):
            tails[tail].append(loc)
    if not readable:
        raise ValueError("没有读到可检查的文字，请检查图片或文件格式")
    for left, right in TRAJECTORIES:
        if locations[left] and locations[right]:
            where = " / ".join("、".join(locations[key]) for key in (left, right))
            yield where, "节奏对照", f"{left} / {right}，核对对象、期间和情景"
    for text, locs in tails.items():
        if len(locs) >= 2:
            yield " / ".join(locs), "重复段尾", text[:40]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="仅检查拟交付的报告文件")
    args = parser.parse_args()
    try:
        findings = list(review(args.path))
    except (OSError, BadZipFile, ET.ParseError, ValueError, RuntimeError) as exc:
        print(f"未完成检查。{exc}", file=sys.stderr)
        return 2
    for loc, label, excerpt in findings:
        print(f"{loc}\t{label}\t{excerpt}")
    print(f"提示 {len(findings)} 处。请结合原文决定取舍，另行核对事实、图表和版面。")
    return int(bool(findings))


if __name__ == "__main__":
    sys.exit(main())
