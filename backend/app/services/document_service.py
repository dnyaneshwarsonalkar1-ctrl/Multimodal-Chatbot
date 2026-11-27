import io
import zipfile
import csv
import json
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
try:
    import pymupdf  # High-speed PDF text extraction
except Exception:
    pymupdf = None

def extract_pptx_text(content_bytes: bytes) -> str:
    """Extract slide titles and bullet points from PowerPoint (.pptx) file."""
    slides_text = []
    try:
        with zipfile.ZipFile(io.BytesIO(content_bytes)) as z:
            slide_files = sorted([
                f for f in z.namelist() 
                if f.startswith("ppt/slides/slide") and f.endswith(".xml")
            ], key=lambda x: int(''.join(filter(str.isdigit, x)) or 0))

            ns = {
                "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
                "p": "http://schemas.openxmlformats.org/presentationml/2006/main"
            }

            for idx, slide_path in enumerate(slide_files, start=1):
                try:
                    xml_content = z.read(slide_path)
                    root = ET.fromstring(xml_content)
                    slide_lines = []
                    for p in root.findall(".//a:p", ns):
                        line_parts = [t.text for t in p.findall(".//a:t", ns) if t.text]
                        if line_parts:
                            slide_lines.append("".join(line_parts).strip())
                    if slide_lines:
                        slides_text.append(f"### Slide {idx}\n" + "\n".join(f"- {line}" for line in slide_lines))
                except Exception:
                    continue
    except Exception as e:
        return f"Error reading PowerPoint (.pptx): {e}"

    return "\n\n".join(slides_text) if slides_text else "No text found in PowerPoint slides."


def extract_xlsx_text(content_bytes: bytes) -> str:
    """Extract sheets and tabular data from Excel (.xlsx) file using standard zip & XML."""
    sheets_output = []
    try:
        with zipfile.ZipFile(io.BytesIO(content_bytes)) as z:
            # 1. Read shared strings if present
            shared_strings = []
            if "xl/sharedStrings.xml" in z.namelist():
                try:
                    ss_xml = z.read("xl/sharedStrings.xml")
                    ss_root = ET.fromstring(ss_xml)
                    ns_ss = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
                    for si in ss_root.findall(".//x:si", ns_ss):
                        parts = [t.text for t in si.findall(".//x:t", ns_ss) if t.text]
                        shared_strings.append("".join(parts))
                except Exception:
                    shared_strings = []

            # 2. Read workbook to map sheet IDs to sheet names
            sheet_map = {}
            if "xl/workbook.xml" in z.namelist():
                try:
                    wb_xml = z.read("xl/workbook.xml")
                    wb_root = ET.fromstring(wb_xml)
                    ns_wb = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
                    for sheet in wb_root.findall(".//x:sheet", ns_wb):
                        name = sheet.attrib.get("name", "Sheet")
                        s_id = sheet.attrib.get("sheetId", "1")
                        sheet_map[s_id] = name
                except Exception:
                    pass

            # 3. Read worksheets
            sheet_files = sorted([
                f for f in z.namelist() 
                if f.startswith("xl/worksheets/sheet") and f.endswith(".xml")
            ], key=lambda x: int(''.join(filter(str.isdigit, x)) or 0))

            ns_sheet = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

            for s_idx, s_path in enumerate(sheet_files, start=1):
                try:
                    s_xml = z.read(s_path)
                    s_root = ET.fromstring(s_xml)
                    sheet_name = sheet_map.get(str(s_idx), f"Sheet {s_idx}")
                    rows = []
                    for row in s_root.findall(".//x:row", ns_sheet):
                        row_vals = []
                        for c in row.findall(".//x:c", ns_sheet):
                            c_type = c.attrib.get("t", "")
                            v_elem = c.find(".//x:v", ns_sheet)
                            val = ""
                            if v_elem is not None and v_elem.text:
                                raw_v = v_elem.text
                                if c_type == "s" and raw_v.isdigit() and int(raw_v) < len(shared_strings):
                                    val = shared_strings[int(raw_v)]
                                else:
                                    val = raw_v
                            row_vals.append(val.strip())
                        if any(row_vals):
                            rows.append(" | ".join(row_vals))
                        if len(rows) >= 150:
                            rows.append("... [remaining rows truncated for context]")
                            break

                    if rows:
                        sheets_output.append(f"### Worksheet: {sheet_name}\n" + "\n".join(rows))
                except Exception:
                    continue
    except Exception as e:
        return f"Error reading Excel (.xlsx): {e}"

    return "\n\n".join(sheets_output) if sheets_output else "No data extracted from Excel spreadsheet."


def extract_text_from_file(filename: str, content_bytes: bytes) -> str:
    """
    Extract plain text from uploaded files:
    PDF, DOCX, DOC, PPTX, PPT, XLSX, XLS, CSV, TXT, MD, JSON, XML, HTML, and Source Code.
    """
    lower = filename.lower()
    text = ""

    # 1. PDF
    if lower.endswith(".pdf"):
        if not pymupdf:
            return "PDF processing unavailable: PyMuPDF could not be loaded."
        try:
            doc = pymupdf.open(stream=content_bytes, filetype="pdf")
            extracted = []
            for i, page in enumerate(doc, start=1):
                page_text = page.get_text("text").strip()
                if page_text:
                    extracted.append(f"--- [Page {i}] ---\n{page_text}")
            text = "\n\n".join(extracted).strip()
            if not text:
                text = f"[PDF: {filename} was loaded, but contains scanned images with no embedded text layer.]"
        except Exception as e:
            text = f"Error reading PDF: {e}"

    # 2. PowerPoint (.pptx)
    elif lower.endswith(".pptx"):
        text = extract_pptx_text(content_bytes)

    # 3. Excel (.xlsx)
    elif lower.endswith(".xlsx"):
        text = extract_xlsx_text(content_bytes)

    # 4. DOCX (Microsoft Word)
    elif lower.endswith(".docx"):
        try:
            with zipfile.ZipFile(io.BytesIO(content_bytes)) as z:
                xml_content = z.read("word/document.xml")
                root = ET.fromstring(xml_content)
                ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
                paragraphs = []
                for p in root.findall(".//w:p", ns):
                    texts = [node.text for node in p.findall(".//w:t", ns) if node.text]
                    if texts:
                        paragraphs.append("".join(texts))
                text = "\n\n".join(paragraphs).strip()
        except Exception as e:
            text = f"Error reading DOCX: {e}"

    # 5. CSV (Comma-Separated Values)
    elif lower.endswith(".csv"):
        try:
            decoded = content_bytes.decode("utf-8", errors="replace")
            reader = csv.reader(io.StringIO(decoded))
            rows = []
            for i, row in enumerate(reader):
                if i < 300:
                    rows.append(" | ".join(row))
                else:
                    rows.append(f"... and {i} more rows")
                    break
            text = "\n".join(rows)
        except Exception as e:
            text = f"Error reading CSV: {e}"

    # 6. JSON
    elif lower.endswith(".json"):
        try:
            parsed = json.loads(content_bytes.decode("utf-8", errors="replace"))
            text = json.dumps(parsed, indent=2)
        except Exception:
            text = content_bytes.decode("utf-8", errors="replace").strip()

    # 7. Standard text and code formats
    elif lower.endswith((
        ".txt", ".md", ".py", ".js", ".jsx", ".ts", ".tsx",
        ".html", ".css", ".java", ".c", ".cpp", ".h", ".hpp",
        ".cs", ".go", ".rs", ".sql", ".sh", ".bash", ".ps1",
        ".bat", ".xml", ".yaml", ".yml", ".ini", ".cfg", ".log"
    )):
        try:
            text = content_bytes.decode("utf-8", errors="replace").strip()
        except Exception:
            text = content_bytes.decode("latin-1", errors="replace").strip()

    # 8. Generic fallback
    else:
        try:
            text = content_bytes.decode("utf-8", errors="ignore").strip()
        except Exception:
            text = ""

    return text


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> List[str]:
    """Split long text into overlapping chunks for TF-IDF indexing and RAG."""
    if not text:
        return []

    words = text.split()
    if not words:
        return []

    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk.strip():
            chunks.append(chunk.strip())
        i += (chunk_size - overlap)
        if i >= len(words) and not chunks:
            chunks.append(" ".join(words))
            break

    return chunks
