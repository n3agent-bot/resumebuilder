import sys

import pytest

from project import (
    main,
    parse_markdown_sections,
    render_html_resume,
    validate_contact_info,
)

SAMPLE_MD = """# Jordan Taylor
Email: jordan.taylor@example.com | Phone: +1-555-234-5678 | GitHub: https://github.com/jordantaylor

## Summary
Software developer focused on clean Python architecture & automation.

## Experience
- **Software Intern** — Northwind Labs
  - Automated data pipelines with Python.
  - Check out [Northwind](https://northwind.example.com).

## Education
- **B.S. in Computer Science** — State University

## Skills
Python, SQL, Git, Pytest
"""


def test_parse_markdown_sections():
    parsed = parse_markdown_sections(SAMPLE_MD)
    assert parsed["name"] == "Jordan Taylor"
    assert "jordan.taylor@example.com" in parsed["contact"]
    assert list(parsed["sections"].keys()) == [
        "Summary",
        "Experience",
        "Education",
        "Skills",
    ]
    assert "Automated data pipelines" in parsed["sections"]["Experience"]

    multi_section_md = """# Sam Patel
sam@example.com

## Objective
Build reliable software.

## Certifications

## Volunteering
- **Mentor** — Local Coding Club
"""
    multi_parsed = parse_markdown_sections(multi_section_md)
    assert "Objective" in multi_parsed["sections"]
    assert multi_parsed["sections"]["Certifications"] == ""
    assert "Mentor" in multi_parsed["sections"]["Volunteering"]

    with pytest.raises(ValueError):
        parse_markdown_sections("   ")

    with pytest.raises(ValueError):
        parse_markdown_sections("## Summary\nMissing top-level name.")


def test_validate_contact_info():
    info = validate_contact_info(
        "Email: jordan.taylor@example.com | Phone: +1-555-234-5678 | GitHub: https://github.com/jordantaylor"
    )
    assert info["email"] == "jordan.taylor@example.com"
    assert "+1-555-234-5678" in info["phone"]
    assert info["urls"] == ["https://github.com/jordantaylor"]

    minimal_info = validate_contact_info("sam.patel@example.org")
    assert minimal_info["email"] == "sam.patel@example.org"
    assert minimal_info["urls"] == []

    multi_url_info = validate_contact_info(
        "alex@example.com | https://github.com/alex | https://alex.dev"
    )
    assert multi_url_info["urls"] == [
        "https://github.com/alex",
        "https://alex.dev",
    ]

    with pytest.raises(ValueError):
        validate_contact_info("No email here | 555-0000")

    with pytest.raises(ValueError):
        validate_contact_info("")


def test_render_html_resume():
    parsed = parse_markdown_sections(SAMPLE_MD)
    contact = validate_contact_info(parsed["contact"])
    html_doc = render_html_resume(parsed, contact, theme="modern")

    assert "<!DOCTYPE html>" in html_doc
    assert "<h1>Jordan Taylor</h1>" in html_doc
    assert "<h2>Summary</h2>" in html_doc
    assert "<h2>Experience</h2>" in html_doc
    assert "<h2>Education</h2>" in html_doc
    assert "<h2>Skills</h2>" in html_doc
    assert "<strong>Software Intern</strong>" in html_doc
    assert '<a href="https://northwind.example.com"' in html_doc
    assert "<ul>" in html_doc and "<li>" in html_doc
    assert "#0f766e" in html_doc

    special_data = {
        "name": "A & B <Dev>",
        "contact": "ab@example.com",
        "sections": {
            "Notes & Highlights": "Use <script> tags carefully & compare A > B.",
            "Empty Section": "",
        },
    }
    special_contact = validate_contact_info("ab@example.com")
    special_html = render_html_resume(special_data, special_contact, theme="classic")

    assert "<h1>A &amp; B &lt;Dev&gt;</h1>" in special_html
    assert "<h2>Notes &amp; Highlights</h2>" in special_html
    assert "&lt;script&gt;" in special_html
    assert "A &gt; B" in special_html
    assert "<script> tags" not in special_html
    assert "<p>No details provided.</p>" in special_html

    with pytest.raises(ValueError):
        render_html_resume(parsed, contact, theme="nonexistent_theme")


def test_main_end_to_end(tmp_path, monkeypatch):
    input_file = tmp_path / "resume.md"
    output_file = tmp_path / "out" / "resume.html"
    input_file.write_text(SAMPLE_MD, encoding="utf-8")

    monkeypatch.setattr(
        sys,
        "argv",
        ["project.py", str(input_file), str(output_file), "--theme", "modern"],
    )

    main()

    assert output_file.is_file()
    rendered = output_file.read_text(encoding="utf-8")
    assert "<!DOCTYPE html>" in rendered
    assert "<h1>Jordan Taylor</h1>" in rendered
    assert "#0f766e" in rendered