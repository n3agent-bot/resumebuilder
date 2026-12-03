import argparse
import html
import re
from pathlib import Path

THEMES = {
    "classic": {
        "bg": "#ffffff",
        "text": "#1f2937",
        "accent": "#111827",
        "muted": "#4b5563",
        "border": "#d1d5db",
        "font": "Georgia, 'Times New Roman', serif",
    },
    "modern": {
        "bg": "#ffffff",
        "text": "#0f172a",
        "accent": "#0f766e",
        "muted": "#475569",
        "border": "#cbd5e1",
        "font": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
    },
}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert a structured Markdown resume into a print-ready HTML file."
    )
    parser.add_argument("input_md", help="Path to the input Markdown resume file")
    parser.add_argument("output_html", help="Path for the generated HTML file")
    parser.add_argument(
        "--theme",
        choices=sorted(THEMES.keys()),
        default="classic",
        help="Visual theme to apply (default: classic)",
    )
    args = parser.parse_args()

    input_path = Path(args.input_md)
    if not input_path.is_file():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    raw_markdown = input_path.read_text(encoding="utf-8")
    sections = parse_markdown_sections(raw_markdown)
    contact_info = validate_contact_info(sections.get("contact", ""))
    html_output = render_html_resume(sections, contact_info, theme=args.theme)

    output_path = Path(args.output_html)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_output, encoding="utf-8")


def parse_markdown_sections(md_text: str) -> dict:
    """Parse Markdown resume text into name, contact line, and ordered sections."""
    if not isinstance(md_text, str) or not md_text.strip():
        raise ValueError("Markdown content cannot be empty.")

    lines = md_text.splitlines()
    name = ""
    contact = ""
    sections: dict[str, list[str]] = {}
    current_section: str | None = None

    for raw_line in lines:
        line = raw_line.strip()
        if line.startswith("# ") and not line.startswith("## "):
            name = line[2:].strip()
            current_section = None
        elif line.startswith("## "):
            current_section = line[3:].strip()
            sections.setdefault(current_section, [])
        elif current_section is None and not name and line:
            name = line
        elif current_section is None and name and not contact and line:
            contact = line
        elif current_section is not None:
            sections[current_section].append(raw_line.rstrip())

    if not name:
        raise ValueError("Resume must include a top-level name heading (# Name).")

    cleaned_sections = {
        heading: "\n".join(content).strip()
        for heading, content in sections.items()
    }
    return {
        "name": name,
        "contact": contact,
        "sections": cleaned_sections,
    }


def validate_contact_info(header_text: str) -> dict:
    """Extract and validate email, phone number, and profile URLs from header text."""
    if not isinstance(header_text, str) or not header_text.strip():
        raise ValueError("Contact information is required.")

    email_match = re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", header_text
    )
    if not email_match:
        raise ValueError("Valid email address is required in contact info.")
    email = email_match.group(0)

    phone_match = re.search(
        r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)?\d{3,4}[\s.-]?\d{3,4}",
        header_text,
    )
    phone = phone_match.group(0).strip() if phone_match else ""

    urls = re.findall(r"https?://[^\s|]+", header_text)

    return {
        "email": email,
        "phone": phone,
        "urls": urls,
    }


def _format_inline_markdown(text: str) -> str:
    """Escape HTML, format inline **bold**, and convert [label](https://...) links."""
    escaped = html.escape(text)
    link_pattern = re.compile(r"\[([^\]]+)\]\((https?://[^\s)]+)\)")

    def replace_link(match: re.Match) -> str:
        label = match.group(1)
        url = html.unescape(match.group(2))
        safe_url = html.escape(url, quote=True)
        return f'<a href="{safe_url}" target="_blank" rel="noopener">{label}</a>'

    with_links = link_pattern.sub(replace_link, escaped)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", with_links)


def _render_section_body(body_text: str) -> str:
    """Convert section lines into HTML paragraphs and nested bullet lists."""
    if not body_text.strip():
        return "<p>No details provided.</p>"

    blocks: list[str] = []
    top_items: list[tuple[str, list[str]]] = []

    def flush_list() -> None:
        nonlocal top_items
        if not top_items:
            return
        parts = ["<ul>"]
        for parent_html, sub_items in top_items:
            if sub_items:
                sub_html = "\n".join(f"      <li>{sub}</li>" for sub in sub_items)
                parts.append(
                    f"  <li>{parent_html}\n    <ul>\n{sub_html}\n    </ul>\n  </li>"
                )
            else:
                parts.append(f"  <li>{parent_html}</li>")
        parts.append("</ul>")
        blocks.append("\n".join(parts))
        top_items = []

    for line in body_text.splitlines():
        stripped = line.lstrip()
        indent = len(line) - len(stripped)

        if not stripped:
            flush_list()
            continue

        if stripped.startswith(("- ", "* ")):
            item_html = _format_inline_markdown(stripped[2:].strip())
            if indent >= 2 and top_items:
                top_items[-1][1].append(item_html)
            else:
                top_items.append((item_html, []))
        else:
            flush_list()
            blocks.append(f"<p>{_format_inline_markdown(stripped)}</p>")

    flush_list()
    return "\n".join(blocks)


def render_html_resume(
    parsed_data: dict, contact_info: dict, theme: str = "classic"
) -> str:
    """Render a complete, print-ready HTML5 resume document."""
    if theme not in THEMES:
        raise ValueError(f"Unsupported theme: {theme}")

    palette = THEMES[theme]
    safe_name = html.escape(parsed_data.get("name", "Resume"))
    safe_email = html.escape(contact_info["email"])

    contact_parts = [f"<span>{safe_email}</span>"]
    if contact_info.get("phone"):
        contact_parts.append(f"<span>{html.escape(contact_info['phone'])}</span>")
    for url in contact_info.get("urls", []):
        safe_url = html.escape(url, quote=True)
        contact_parts.append(
            f'<a href="{safe_url}" target="_blank" rel="noopener">{safe_url}</a>'
        )
    contact_bar_html = " | ".join(contact_parts)

    section_blocks: list[str] = []
    for heading, body in parsed_data.get("sections", {}).items():
        safe_heading = html.escape(heading)
        rendered_body = _render_section_body(body)
        section_blocks.append(
            f"<section>\n  <h2>{safe_heading}</h2>\n  {rendered_body}\n</section>"
        )

    sections_html = "\n".join(section_blocks)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{safe_name} - Resume</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 2rem;
      background: #f3f4f6;
      color: {palette["text"]};
      font-family: {palette["font"]};
      line-height: 1.5;
    }}
    .resume {{
      max-width: 820px;
      margin: 0 auto;
      background: {palette["bg"]};
      padding: 2.5rem;
      border-top: 6px solid {palette["accent"]};
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
    }}
    header h1 {{
      margin: 0 0 0.4rem 0;
      font-size: 2rem;
      color: {palette["accent"]};
    }}
    .contact {{
      font-size: 0.92rem;
      color: {palette["muted"]};
      padding-bottom: 1rem;
      border-bottom: 1px solid {palette["border"]};
      margin-bottom: 1.25rem;
    }}
    .contact a {{
      color: {palette["accent"]};
      text-decoration: none;
    }}
    section {{
      margin-bottom: 1.25rem;
    }}
    section h2 {{
      margin: 0 0 0.5rem 0;
      font-size: 1.15rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: {palette["accent"]};
      border-bottom: 1px solid {palette["border"]};
      padding-bottom: 0.2rem;
    }}
    ul {{
      margin: 0.25rem 0 0.75rem 1.25rem;
      padding: 0;
    }}
    li {{
      margin-bottom: 0.3rem;
    }}
    p {{
      margin: 0.35rem 0;
    }}
    @media print {{
      body {{
        background: #ffffff;
        padding: 0;
      }}
      .resume {{
        box-shadow: none;
        max-width: 100%;
        padding: 0.5rem;
        border-top-width: 4px;
      }}
    }}
  </style>
</head>
<body>
  <main class="resume">
    <header>
      <h1>{safe_name}</h1>
      <div class="contact">{contact_bar_html}</div>
    </header>
    {sections_html}
  </main>
</body>
</html>
"""


if __name__ == "__main__":
    main()