from __future__ import annotations

from pathlib import Path
import re
import textwrap


BASE_DIR = Path(__file__).resolve().parent
SOURCE_PATH = BASE_DIR / "PROJECT_REPORT.md"
OUTPUT_PATH = BASE_DIR / "PROJECT_REPORT.pdf"

PAGE_WIDTH = 595
PAGE_HEIGHT = 842
LEFT_MARGIN = 50
TOP_MARGIN = 60
BOTTOM_MARGIN = 60
LINE_HEIGHT = 16
FONT_SIZE = 11
MAX_CHARS = 88


def sanitize_text(text: str) -> str:
    replacements = {
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "-",
        "\u00a0": " ",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text.encode("latin-1", "replace").decode("latin-1")


def markdown_to_lines(markdown: str) -> list[str]:
    markdown = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", markdown)
    markdown = markdown.replace("```sql", "").replace("```bash", "").replace("```env", "").replace("```", "")

    lines: list[str] = []
    for raw_line in markdown.splitlines():
        line = raw_line.strip()

        if not line:
            lines.append("")
            continue

        if line.startswith("#"):
            heading = line.lstrip("#").strip().upper()
            lines.append(heading)
            lines.append("")
            continue

        if line.startswith("- "):
            wrapped = textwrap.wrap(line[2:].strip(), width=MAX_CHARS - 2) or [""]
            for index, part in enumerate(wrapped):
                prefix = "- " if index == 0 else "  "
                lines.append(prefix + part)
            continue

        if re.match(r"^\d+\.\s", line):
            wrapped = textwrap.wrap(line, width=MAX_CHARS) or [""]
            lines.extend(wrapped)
            continue

        wrapped = textwrap.wrap(line, width=MAX_CHARS) or [""]
        lines.extend(wrapped)

    cleaned: list[str] = []
    previous_blank = False
    for line in lines:
        is_blank = line == ""
        if is_blank and previous_blank:
            continue
        cleaned.append(line)
        previous_blank = is_blank
    return [sanitize_text(line) for line in cleaned]


def paginate(lines: list[str]) -> list[list[str]]:
    usable_height = PAGE_HEIGHT - TOP_MARGIN - BOTTOM_MARGIN
    lines_per_page = usable_height // LINE_HEIGHT
    return [
        lines[index:index + lines_per_page]
        for index in range(0, len(lines), lines_per_page)
    ]


def pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_content_stream(page_lines: list[str], page_number: int, total_pages: int) -> bytes:
    commands = ["BT", f"/F1 {FONT_SIZE} Tf", f"1 0 0 1 {LEFT_MARGIN} {PAGE_HEIGHT - TOP_MARGIN} Tm"]

    for line in page_lines:
        commands.append(f"({pdf_escape(line)}) Tj")
        commands.append(f"0 -{LINE_HEIGHT} Td")

    footer_y = 30
    commands.extend(
        [
            "ET",
            "BT",
            "/F1 10 Tf",
            f"1 0 0 1 {LEFT_MARGIN} {footer_y} Tm",
            f"(Page {page_number} of {total_pages}) Tj",
            "ET",
        ]
    )
    return "\n".join(commands).encode("latin-1")


def write_pdf(lines: list[str]) -> None:
    pages = paginate(lines)

    objects: list[bytes] = []

    def add_object(data: bytes) -> int:
        objects.append(data)
        return len(objects)

    font_id = add_object(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    page_ids: list[int] = []
    content_ids: list[int] = []

    total_pages = len(pages)
    for page_number, page_lines in enumerate(pages, start=1):
        content_stream = build_content_stream(page_lines, page_number, total_pages)
        content_id = add_object(
            f"<< /Length {len(content_stream)} >>\nstream\n".encode("latin-1")
            + content_stream
            + b"\nendstream"
        )
        content_ids.append(content_id)
        page_ids.append(0)

    pages_kids = " ".join(f"{obj_id} 0 R" for obj_id in page_ids)
    pages_id = add_object(
        f"<< /Type /Pages /Count {len(page_ids)} /Kids [{pages_kids}] >>".encode("latin-1")
    )

    for index, content_id in enumerate(content_ids):
        page_obj = (
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {PAGE_WIDTH} {PAGE_HEIGHT}] "
            f"/Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {content_id} 0 R >>"
        ).encode("latin-1")
        page_ids[index] = add_object(page_obj)

    pages_kids = " ".join(f"{obj_id} 0 R" for obj_id in page_ids)
    objects[pages_id - 1] = (
        f"<< /Type /Pages /Count {len(page_ids)} /Kids [{pages_kids}] >>".encode("latin-1")
    )

    catalog_id = add_object(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("latin-1"))

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]

    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n".encode("latin-1"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")

    xref_start = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("latin-1"))

    pdf.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n"
            f"startxref\n{xref_start}\n%%EOF\n"
        ).encode("latin-1")
    )

    OUTPUT_PATH.write_bytes(pdf)


def main() -> None:
    markdown = SOURCE_PATH.read_text(encoding="utf-8")
    lines = markdown_to_lines(markdown)
    write_pdf(lines)
    print(OUTPUT_PATH)


if __name__ == "__main__":
    main()
