#!/usr/bin/env python3
import json
import sys
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def add_heading(doc, text, level=1, color=None):
    h = doc.add_heading(text, level=level)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if color:
        for run in h.runs:
            run.font.color.rgb = RGBColor(*color)
    return h

def add_table_row(table, cells, bold_first=False):
    row = table.add_row()
    for i, (cell, text) in enumerate(zip(row.cells, cells)):
        cell.text = text
        if bold_first and i == 0:
            cell.paragraphs[0].runs[0].bold = True
    return row

def shade_row(row, hex_color="D9E1F2"):
    for cell in row.cells:
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), hex_color)
        tcPr.append(shd)

def generate(data_path, output_path):
    with open(data_path) as f:
        data = json.load(f)

    doc = Document()

    # Title
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(f"Datman Engineering — Daily Release & Task Summary")
    run.bold = True
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.add_run(f"Date: {data['date']}  |  Generated: {data['generated_at']}").italic = True

    doc.add_paragraph()

    # ── RELEASE SUMMARY ──────────────────────────────────────────────
    add_heading(doc, "1. Release Summary", level=1, color=(0x1F, 0x49, 0x7D))

    releases = data.get("releases", [])
    if not releases:
        doc.add_paragraph("No releases today.")
    else:
        for rel in releases:
            add_heading(doc, rel["title"], level=2, color=(0x2E, 0x75, 0xB6))

            tbl = doc.add_table(rows=1, cols=2)
            tbl.style = "Table Grid"
            hdr = tbl.rows[0]
            hdr.cells[0].text = "Field"
            hdr.cells[1].text = "Value"
            shade_row(hdr, "2E75B6")
            for cell in hdr.cells:
                for run in cell.paragraphs[0].runs:
                    run.bold = True
                    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

            fields = [
                ("Type", rel.get("type", "")),
                ("Lead Developer", rel.get("dev", "")),
                ("QA", rel.get("qa", "")),
                ("Jira Ticket", rel.get("jira_ticket", "")),
                ("Jira Status", rel.get("jira_status", "")),
                ("Story Points", str(rel.get("story_points", "N/A"))),
                ("Applications", rel.get("applications", "")),
                ("Deployment Order", " → ".join(rel.get("deployment_order", []))),
            ]
            for i, (k, v) in enumerate(fields):
                row = tbl.add_row()
                row.cells[0].text = k
                row.cells[1].text = v
                row.cells[0].paragraphs[0].runs[0].bold = True
                if i % 2 == 0:
                    shade_row(row, "EEF3FA")

            doc.add_paragraph()
            p = doc.add_paragraph()
            p.add_run("Summary: ").bold = True
            p.add_run(rel.get("summary", ""))
            p = doc.add_paragraph()
            p.add_run("Confluence: ").bold = True
            p.add_run(rel.get("confluence_url", ""))
            doc.add_paragraph()

    # ── JIRA TASK UPDATES ─────────────────────────────────────────────
    add_heading(doc, "2. Jira Task Updates", level=1, color=(0x1F, 0x49, 0x7D))

    tasks = data.get("jira_tasks", {})

    sections = [
        ("Done / Complete", tasks.get("done", []), "70AD47"),
        ("In Progress / Review", tasks.get("in_progress", []), "FFB830"),
        ("PR Reviews", tasks.get("pr_reviews", []), "5B9BD5"),
        ("New Bugs", tasks.get("new_bugs", []), "FF0000"),
        ("To Do", tasks.get("todo", []), "A6A6A6"),
    ]

    for section_title, items, header_hex in sections:
        if not items:
            continue
        add_heading(doc, section_title, level=2, color=(0x2E, 0x75, 0xB6))
        tbl = doc.add_table(rows=1, cols=4)
        tbl.style = "Table Grid"
        hdr = tbl.rows[0]
        headers = ["Key", "Summary", "Assignee", "Updated"]
        for i, h in enumerate(headers):
            hdr.cells[i].text = h
        shade_row(hdr, header_hex)
        for cell in hdr.cells:
            for run in cell.paragraphs[0].runs:
                run.bold = True
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

        for i, item in enumerate(items):
            row = tbl.add_row()
            priority = f" [{item.get('priority','')}]" if item.get("priority") else ""
            row.cells[0].text = item.get("key", "")
            row.cells[1].text = item.get("summary", "") + priority
            row.cells[2].text = item.get("assignee", "Unassigned")
            row.cells[3].text = item.get("updated", "")
            if i % 2 == 0:
                shade_row(row, "F2F2F2")

        doc.add_paragraph()

    doc.save(output_path)
    print(f"Saved: {output_path}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: generate_release_docx.py <data.json> <output.docx>")
        sys.exit(1)
    generate(sys.argv[1], sys.argv[2])
