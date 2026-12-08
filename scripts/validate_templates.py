#!/usr/bin/env python3
"""检查社区模板的仓库结构和基础导出格式。"""

import json
import re
import struct
import sys
import zlib
from pathlib import Path
from urllib.parse import unquote, urlsplit

SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
INLINE_LINK = re.compile(
    r'(?<!\\)(?P<image>!)?\[[^\]\n]*\]\((?P<destination><[^>\n]+>|[^\s()<>]+)(?:\s+"[^"]*")?\)'
)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def reject_constant(value):
    raise ValueError(f"JSON 不允许 {value}")


def is_object_list(value):
    return isinstance(value, list) and all(isinstance(item, dict) for item in value)


def check_json(path, report):
    try:
        data = json.loads(path.read_text(encoding="utf-8"), parse_constant=reject_constant)
    except (OSError, ValueError) as exc:
        report(path, f"无效的 JSON：{exc}")
        return

    if not isinstance(data, dict):
        report(path, "JSON 顶层必须是对象")
    elif path.name == "dashboard.json" and path.parent.name != "monitors":
        main = data.get("main")
        if not isinstance(main, dict) or not is_object_list(main.get("charts")):
            report(path, "仪表板需要 main 对象和 main.charts 对象数组")
    else:
        checkers = data.get("checkers")
        if not is_object_list(checkers) or not checkers:
            report(path, "监控器需要非空的 checkers 对象数组")
            return
        for index, checker in enumerate(checkers):
            if not isinstance(checker.get("jsonScript"), dict) or not checker["jsonScript"]:
                report(path, f"/checkers/{index}/jsonScript 必须是非空对象")


def check_readme(path, root, report, require_preview=False):
    if path.is_symlink():
        report(path, "文档须直接存放在仓库中")
        return
    try:
        document = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        report(path, f"无法读取 UTF-8 文档：{exc}")
        return

    if not document.strip():
        report(path, "文档不能为空")
        return

    fence = ""
    has_preview = False
    for number, line in enumerate(document.splitlines(), start=1):
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not line[marker.end():].strip():
                fence = ""
            continue
        if marker:
            fence = marker[1]
            continue
        line = re.sub(r"(`+).*?\1", "", line)
        for match in INLINE_LINK.finditer(line):
            destination = match["destination"].strip("<>")
            # 只核对相对文件目标。URL 和页面锚点由人工核对。
            if destination.startswith(("/", "#", "?")) or re.match(
                r"^[A-Za-z][A-Za-z0-9+.-]*:", destination
            ):
                continue
            relative_path = unquote(urlsplit(destination).path)
            try:
                target = (path.parent / relative_path).resolve()
                if target.is_relative_to(root) and target.exists():
                    if match["image"] and target == path.parent / "preview.png":
                        has_preview = True
                    continue
            except (OSError, RuntimeError, ValueError):
                pass
            report(path, f"本地链接目标无效：{destination}", number)

    if require_preview and not has_preview:
        report(path, "仪表板场景必须嵌入同级预览图（例如 ![仪表板预览](preview.png)）")


def is_png(data):
    """检查 PNG 签名、必需的块和块校验和。"""
    if not data.startswith(PNG_SIGNATURE):
        return False

    offset = len(PNG_SIGNATURE)
    has_image_data = False
    while offset + 12 <= len(data):
        length, chunk = struct.unpack_from(">I4s", data, offset)
        payload = offset + 8
        end = payload + length
        if end + 4 > len(data):
            return False
        (checksum,) = struct.unpack_from(">I", data, end)
        if zlib.crc32(data[offset + 4 : end]) != checksum:
            return False
        if offset == len(PNG_SIGNATURE):
            if chunk != b"IHDR" or length != 13:
                return False
            width, height = struct.unpack_from(">II", data, payload)
            if not width or not height:
                return False
        elif chunk == b"IHDR":
            return False
        elif chunk == b"IDAT" and length:
            has_image_data = True
        elif chunk == b"IEND":
            return length == 0 and has_image_data and end + 4 == len(data)
        offset = end + 4
    return False


def check_scenario(scenario, root, report):
    files = {entry.name: entry for entry in scenario.iterdir()}
    dashboard = files.get("dashboard.json")
    require_preview = dashboard is not None and dashboard.is_file()
    if require_preview and "preview.png" not in files:
        report(scenario / "preview.png", "仪表板场景必须包含同级 preview.png 文件")

    readme = files.get("README.md")
    if readme and not readme.is_symlink() and readme.is_file():
        check_readme(readme, root, report, require_preview=require_preview)
    else:
        report(scenario / "README.md", "场景必须包含 README.md 文件")

    components = []
    for name, entry in sorted(files.items()):
        if entry.is_symlink():
            report(entry, "场景文件和目录须直接存放在仓库中")
        elif name == "README.md":
            continue
        elif name == "dashboard.json" and entry.is_file():
            components.append(entry)
        elif name == "monitors" and entry.is_dir():
            monitors = sorted(entry.iterdir())
            if not monitors:
                report(entry, "monitors 目录必须含有监控器 JSON")
            for monitor in monitors:
                if (
                    monitor.is_symlink()
                    or not monitor.is_file()
                    or monitor.suffix != ".json"
                    or not SLUG.fullmatch(monitor.stem)
                ):
                    report(monitor, "监控器路径应为 monitors/<id>.json")
                else:
                    components.append(monitor)
        elif name == "preview.png" and entry.is_file():
            try:
                if not is_png(entry.read_bytes()):
                    report(entry, "预览文件必须是非空且块结构完整的 PNG")
            except OSError as exc:
                report(entry, f"无法读取预览文件：{exc}")
        else:
            report(entry, "场景中只允许 README.md、dashboard.json、monitors/ 和 preview.png")

    if not components:
        report(scenario, "至少提供仪表板或监控器")
    for component in components:
        check_json(component, report)


def named_directories(parent, label, report):
    for path in sorted(parent.iterdir()):
        if path.is_symlink() or not path.is_dir() or not SLUG.fullmatch(path.name):
            report(path, f"{label}须为使用小写字母、数字和连字符命名的目录")
        else:
            yield path


def main():
    root = Path(__file__).resolve().parent.parent
    errors = []

    def report(path, message, line=None):
        location = path.relative_to(root).as_posix()
        if line is not None:
            location = f"{location}:{line}"
        errors.append(f"{location}: {message}")

    for name in ("README.md", "CONTRIBUTING.md"):
        check_readme(root / name, root, report)

    templates = root / "templates"
    count = 0
    if templates.is_symlink() or not templates.is_dir():
        report(templates, "缺少模板目录")
    else:
        for category in named_directories(templates, "分类", report):
            for scenario in named_directories(category, "场景", report):
                check_scenario(scenario, root, report)
                count += 1
        if not count:
            report(templates, "至少需要一个场景")

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"静态校验通过，共 {count} 个场景")
    return 0


if __name__ == "__main__":
    sys.exit(main())
