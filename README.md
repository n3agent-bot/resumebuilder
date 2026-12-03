# Markdown-to-HTML Resume Builder
#### Video Demo:  <URL HERE>
#### Description:

**Markdown-to-HTML Resume Builder** is a Python command-line application built as my final project for CS50’s Introduction to Programming with Python (CS50P). It converts a structured Markdown resume file into a self-contained, print-ready HTML5 document.

Formatting resumes in traditional word processors often leads to alignment issues, inconsistent spacing, and poor version control. By writing resume content in plain Markdown, users can easily track edits with Git and generate clean HTML resumes from the terminal—ready to preview in any browser or save as a single-page PDF via the browser's print dialog (`Ctrl+P` / `Cmd+P`).

---

### Features

- **Structured Markdown Parsing:** Extracts the candidate's name (`# Name`), contact bar, and ordered sections (`## Summary`, `## Experience`, `## Projects`, `## Education`, `## Skills`), supporting inline bold text (`**text**`), Markdown links (`[label](https://...)`), and nested bullet lists.
- **Contact Information Validation:** Uses regular expressions (`re`) to extract and verify email addresses, phone numbers, and profile URLs, raising descriptive `ValueError` exceptions when required contact details are missing or invalid.
- **Selectable Print-Ready Themes:** Includes built-in `classic` and `modern` stylesheets with `@media print` rules so generated resumes export cleanly to PDF without awkward page breaks.
- **Safe HTML Escaping:** Escapes raw text characters prior to rendering to prevent broken markup or unintended HTML injection.

---

### Project Structure

```text
resume_builder/
+-- project.py          # Entry point (main) and core parsing, validation, and rendering functions
+-- test_project.py     # Pytest unit test suite covering core top-level functions
+-- requirements.txt    # External pip-installable dependencies (none required beyond standard library)
+-- sample_resume.md    # Example Markdown resume for testing and demonstration
+-- README.md           # Project documentation