$ErrorActionPreference = "Stop"

$Project = Join-Path (Get-Location) "pro_pdf_toolkit"
New-Item -ItemType Directory -Force -Path $Project | Out-Null
Set-Content -Path (Join-Path $Project "app.py") -Value @'
import io
import re
from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps
from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError

st.set_page_config(page_title="Pro PDF Studio", page_icon="📄", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 2rem; max-width: 1250px;}
.hero {padding: 1.5rem 1.7rem; border-radius: 18px; background: linear-gradient(120deg,#14213d,#263f70); color:white; margin-bottom:1.2rem;}
.hero h1 {color:white; margin:0 0 .3rem 0;}
.hero p {color:#e6edf7; margin:0;}
[data-testid="stMetric"] {border:1px solid rgba(128,128,128,.25); padding:12px; border-radius:12px;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>Pro PDF Studio</h1>
<p>Convert images, organize PDF pages, merge documents and protect your files.</p>
</div>
""", unsafe_allow_html=True)

def read_pdf(upload, password=""):
    data = upload.getvalue()
    reader = PdfReader(io.BytesIO(data), strict=False)
    if reader.is_encrypted:
        if not password:
            raise ValueError("This PDF is password protected. Enter its password.")
        if reader.decrypt(password) == 0:
            raise ValueError("Incorrect PDF password.")
    return reader

def safe_name(name):
    stem = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(name).stem).strip("._")
    return stem or "document"

def image_to_pdf(files, page_size, margin, background):
    if not files:
        raise ValueError("Upload at least one image.")
    pages = []
    for uploaded in files:
        with Image.open(uploaded) as source:
            img = ImageOps.exif_transpose(source).convert("RGB")
            if page_size == "Original image size":
                page = img.copy()
            else:
                sizes = {"A4": (2480, 3508), "Letter": (2550, 3300)}
                canvas_size = sizes[page_size]
                canvas = Image.new("RGB", canvas_size, background)
                max_w = canvas_size[0] - 2 * margin
                max_h = canvas_size[1] - 2 * margin
                img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
                canvas.paste(img, ((canvas_size[0]-img.width)//2, (canvas_size[1]-img.height)//2))
                page = canvas
            pages.append(page)
    output = io.BytesIO()
    pages[0].save(output, format="PDF", save_all=True, append_images=pages[1:], resolution=150)
    output.seek(0)
    return output.getvalue()

def parse_pages(spec, total):
    selected = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            start, end = int(a), int(b)
            if start < 1 or end < start or end > total:
                raise ValueError(f"Invalid page range: {part}")
            selected.extend(range(start - 1, end))
        else:
            page = int(part)
            if page < 1 or page > total:
                raise ValueError(f"Page {page} is outside 1–{total}.")
            selected.append(page - 1)
    if not selected:
        raise ValueError("Enter at least one page.")
    return list(dict.fromkeys(selected))

def make_pdf_bytes(writer):
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()

def download(data, filename, label="Download PDF"):
    st.download_button(label, data=data, file_name=filename, mime="application/pdf", use_container_width=True)

tab_names = ["Image to PDF", "Merge PDFs", "Split / Extract", "Rotate Pages", "Compress PDF", "Protect PDF", "PDF Details"]
tabs = st.tabs(tab_names)

with tabs[0]:
    st.subheader("Convert images into PDF")
    files = st.file_uploader("Choose images", type=["png","jpg","jpeg","webp","bmp","tif","tiff"], accept_multiple_files=True, key="images")
    c1, c2, c3 = st.columns(3)
    page_size = c1.selectbox("PDF page size", ["A4", "Letter", "Original image size"])
    margin = c2.slider("Margin (pixels)", 0, 400, 120, 10)
    background = c3.color_picker("Page background", "#FFFFFF")
    if files:
        st.caption(f"{len(files)} image(s) selected. Upload order determines PDF page order.")
        if st.button("Convert images to PDF", type="primary", key="convert"):
            try:
                pdf = image_to_pdf(files, page_size, margin, background)
                st.success("Images converted successfully.")
                download(pdf, "images_converted.pdf")
            except Exception as e:
                st.error(f"Conversion failed: {e}")

with tabs[1]:
    st.subheader("Merge PDF documents")
    files = st.file_uploader("Upload PDFs in merge order", type=["pdf"], accept_multiple_files=True, key="merge")
    password = st.text_input("Password (only if all uploaded PDFs use the same password)", type="password", key="merge_pw")
    if st.button("Merge PDFs", type="primary", disabled=len(files or []) < 2):
        try:
            writer = PdfWriter()
            for f in files:
                reader = read_pdf(f, password)
                for page in reader.pages:
                    writer.add_page(page)
            st.success(f"Successfully merged {len(files)} PDFs.")
            download(make_pdf_bytes(writer), "merged_document.pdf")
        except Exception as e:
            st.error(f"Merge failed: {e}")

with tabs[2]:
    st.subheader("Split or extract PDF pages")
    file = st.file_uploader("Select a PDF", type=["pdf"], key="split_file")
    pw = st.text_input("PDF password, if required", type="password", key="split_pw")
    if file:
        try:
            reader = read_pdf(file, pw)
            st.info(f"Document contains {len(reader.pages)} page(s).")
            mode = st.radio("Operation", ["Extract selected pages into one PDF", "Create one PDF per page"], horizontal=True)
            if mode == "Extract selected pages into one PDF":
                spec = st.text_input("Pages to extract", value=f"1-{len(reader.pages)}", help="Examples: 1,3,5-8")
                if st.button("Extract pages", type="primary"):
                    indexes = parse_pages(spec, len(reader.pages))
                    writer = PdfWriter()
                    for i in indexes:
                        writer.add_page(reader.pages[i])
                    download(make_pdf_bytes(writer), "extracted_pages.pdf")
            else:
                if st.button("Prepare individual page PDFs", type="primary"):
                    st.success("Individual page files are ready.")
                    for i, page in enumerate(reader.pages):
                        writer = PdfWriter()
                        writer.add_page(page)
                        download(make_pdf_bytes(writer), f"page_{i+1}.pdf", f"Download page {i+1}")
        except Exception as e:
            st.error(f"Unable to read PDF: {e}")

with tabs[3]:
    st.subheader("Rotate PDF pages")
    file = st.file_uploader("Select PDF to rotate", type=["pdf"], key="rotate_file")
    pw = st.text_input("PDF password, if required", type="password", key="rotate_pw")
    if file:
        try:
            reader = read_pdf(file, pw)
            st.info(f"{len(reader.pages)} page(s) found.")
            spec = st.text_input("Pages to rotate (e.g. 1,3-5; blank = all)", value="", key="rotate_pages")
            degrees = st.selectbox("Rotation", [90, 180, 270])
            if st.button("Rotate and export", type="primary"):
                indexes = list(range(len(reader.pages))) if not spec.strip() else parse_pages(spec, len(reader.pages))
                writer = PdfWriter()
                for i, page in enumerate(reader.pages):
                    if i in indexes:
                        page.rotate(degrees)
                    writer.add_page(page)
                download(make_pdf_bytes(writer), "rotated_document.pdf")
        except Exception as e:
            st.error(f"Rotation failed: {e}")

with tabs[4]:
    st.subheader("Optimize PDF file size")
    st.caption("This performs best-effort lossless PDF stream compression. It does not downsample images or guarantee a smaller file.")
    file = st.file_uploader("Select PDF to optimize", type=["pdf"], key="compress_file")
    pw = st.text_input("PDF password, if required", type="password", key="compress_pw")
    if file and st.button("Optimize PDF", type="primary"):
        try:
            reader = read_pdf(file, pw)
            writer = PdfWriter()
            for page in reader.pages:
                page.compress_content_streams()
                writer.add_page(page)
            result = make_pdf_bytes(writer)
            before, after = len(file.getvalue()), len(result)
            a, b, c = st.columns(3)
            a.metric("Original size", f"{before/1024:.1f} KB")
            b.metric("Optimized size", f"{after/1024:.1f} KB")
            c.metric("Change", f"{(after-before)/before*100:+.1f}%")
            download(result, "optimized_document.pdf")
        except Exception as e:
            st.error(f"Optimization failed: {e}")

with tabs[5]:
    st.subheader("Password protect or unlock PDF")
    file = st.file_uploader("Select PDF", type=["pdf"], key="protect_file")
    if file:
        action = st.radio("Action", ["Add password", "Remove password"], horizontal=True)
        current = st.text_input("Current password (for encrypted PDFs)", type="password", key="current_pw")
        new = ""
        if action == "Add password":
            new = st.text_input("New password", type="password", key="new_pw")
            confirm = st.text_input("Confirm new password", type="password", key="confirm_pw")
        else:
            confirm = ""
        if st.button("Process PDF", type="primary"):
            try:
                reader = read_pdf(file, current)
                writer = PdfWriter()
                for page in reader.pages:
                    writer.add_page(page)
                if action == "Add password":
                    if len(new) < 4:
                        raise ValueError("Use a password with at least 4 characters.")
                    if new != confirm:
                        raise ValueError("Password confirmation does not match.")
                    writer.encrypt(new)
                result = make_pdf_bytes(writer)
                st.success("PDF processed.")
                download(result, "protected_document.pdf" if action == "Add password" else "unlocked_document.pdf")
            except Exception as e:
                st.error(f"Processing failed: {e}")

with tabs[6]:
    st.subheader("PDF properties and metadata")
    file = st.file_uploader("Select PDF to inspect", type=["pdf"], key="details_file")
    pw = st.text_input("PDF password, if required", type="password", key="details_pw")
    if file:
        try:
            reader = read_pdf(file, pw)
            a, b = st.columns(2)
            a.metric("Pages", len(reader.pages))
            b.metric("File size", f"{len(file.getvalue())/1024:.1f} KB")
            st.write("**Metadata**")
            metadata = reader.metadata
            if metadata:
                for key, value in metadata.items():
                    st.write(f"**{key}:** {value}")
            else:
                st.caption("No metadata available.")
        except Exception as e:
            st.error(f"Could not inspect PDF: {e}")

st.divider()
st.caption("Pro PDF Studio • Files are processed in the running app session. Avoid uploading confidential documents to servers you do not control.")

'@ -Encoding UTF8

Set-Content -Path (Join-Path $Project "requirements.txt") -Value @'
streamlit>=1.35.0
pypdf>=5.0.0
Pillow>=10.0.0
'@ -Encoding UTF8

Set-Content -Path (Join-Path $Project "README.md") -Value @'
# Pro PDF Studio

## Windows setup
```powershell
cd pro_pdf_toolkit
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```
If script activation is blocked, run:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
'@ -Encoding UTF8

Write-Host "Project created at: $Project" -ForegroundColor Green
Set-Location $Project
py -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install --upgrade pip
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
Write-Host "Starting Pro PDF Studio..." -ForegroundColor Cyan
& ".\.venv\Scripts\python.exe" -m streamlit run app.py
