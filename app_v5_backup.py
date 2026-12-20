import io
import streamlit as st

import pdfplumber
from docx import Document
from openpyxl import Workbook
from pptx import Presentation
from pptx.util import Inches, Pt

import fitz
from pathlib import Path
from PIL import Image, ImageOps
from pypdf import PdfReader, PdfWriter

st.set_page_config(
    page_title="Pro PDF Studio",
    page_icon="📄",
    layout="wide"
)

st.markdown("""
<style>
.stApp {background:#f5f7fb;}
[data-testid="stSidebar"] {background:#14213d;}
[data-testid="stSidebar"] * {color:white !important;}
.header {
 background:linear-gradient(120deg,#14213d,#2563eb);
 padding:30px;border-radius:16px;color:white;
 margin-bottom:25px;
}
.header h1 {color:white;}
.card {
 background:white;padding:18px;border-radius:12px;
 border:1px solid #e2e8f0;margin-bottom:12px;
}
</style>
""", unsafe_allow_html=True)

def pdf_reader(file, password=""):
    reader = PdfReader(io.BytesIO(file.getvalue()))
    if reader.is_encrypted:
        if not password or reader.decrypt(password) == 0:
            raise ValueError("Invalid or missing PDF password.")
    return reader

def output_pdf(writer):
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()

def page_indexes(value, total):
    result = []
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a,b = map(int,part.split("-",1))
            if a < 1 or b < a or b > total:
                raise ValueError("Invalid page range.")
            result.extend(range(a-1,b))
        else:
            n = int(part)
            if n < 1 or n > total:
                raise ValueError("Page number outside document.")
            result.append(n-1)
    if not result:
        raise ValueError("Enter page numbers.")
    return list(dict.fromkeys(result))

def download(data, name):
    st.download_button(
        "⬇️ Download PDF",
        data=data,
        file_name=name,
        mime="application/pdf",
        use_container_width=True
    )

st.sidebar.title("📄 Pro PDF Studio")
st.sidebar.caption("Professional Document Workspace")

pages = [
    "Dashboard","Image to PDF","Merge PDF","Split PDF",
    "Rotate PDF","Compress PDF","Protect PDF","PDF Details", "Page Manager", "PDF Converter"
]

page = st.sidebar.radio("NAVIGATION",pages)

st.markdown("""
<div class="header">
<h1>Pro PDF Studio</h1>
<p>Professional document conversion and management platform</p>
</div>
""",unsafe_allow_html=True)

if page == "Dashboard":
    st.subheader("Dashboard Overview")
    a,b,c = st.columns(3)
    a.metric("PDF Tools", "7")
    b.metric("Platform", "Online ready")
    c.metric("Version", "2.0")

    st.subheader("Available Tools")
    for i in range(0, len(pages)-1, 2):
        cols = st.columns(2)
        for col, tool in zip(cols,pages[1:][i:i+2]):
            with col:
                with st.container(border=True):
                    st.subheader(tool)
                    st.write("Open this tool from the sidebar.")

elif page == "Image to PDF":
    st.subheader("Convert Images to PDF")
    files = st.file_uploader(
        "Upload images",
        type=["png","jpg","jpeg","webp","bmp"],
        accept_multiple_files=True
    )
    if files and st.button("Convert to PDF",type="primary"):
        try:
            images = []
            for f in files:
                with Image.open(f) as im:
                    images.append(ImageOps.exif_transpose(im).convert("RGB"))
            out = io.BytesIO()
            images[0].save(
                out,format="PDF",save_all=True,
                append_images=images[1:],resolution=150
            )
            download(out.getvalue(),"converted_images.pdf")
        except Exception as e:
            st.error(str(e))

elif page == "Merge PDF":
    st.subheader("Merge PDF Files")
    files = st.file_uploader("Select PDFs",type=["pdf"],accept_multiple_files=True)
    password = st.text_input("PDF password if required",type="password")
    if st.button("Merge PDFs",type="primary"):
        try:
            if not files or len(files) < 2:
                raise ValueError("Select at least two PDFs.")
            writer = PdfWriter()
            for f in files:
                reader = pdf_reader(f,password)
                for p in reader.pages:
                    writer.add_page(p)
            download(output_pdf(writer),"merged.pdf")
        except Exception as e:
            st.error(str(e))

elif page == "Split PDF":
    st.subheader("Extract PDF Pages")
    f = st.file_uploader("Select PDF",type=["pdf"])
    password = st.text_input("PDF password",type="password")
    if f:
        try:
            reader = pdf_reader(f,password)
            st.info(f"Total pages: {len(reader.pages)}")
            spec = st.text_input("Pages (example: 1,3,5-8)")
            if st.button("Extract Pages",type="primary"):
                indexes = page_indexes(spec,len(reader.pages))
                writer = PdfWriter()
                for i in indexes:
                    writer.add_page(reader.pages[i])
                download(output_pdf(writer),"extracted_pages.pdf")
        except Exception as e:
            st.error(str(e))

elif page == "Rotate PDF":
    st.subheader("Rotate PDF Pages")
    f = st.file_uploader("Select PDF",type=["pdf"])
    password = st.text_input("PDF password",type="password")
    if f:
        try:
            reader = pdf_reader(f,password)
            st.info(f"Total pages: {len(reader.pages)}")
            spec = st.text_input("Pages to rotate (blank = all)")
            degree = st.selectbox("Rotation angle",[90,180,270])
            if st.button("Rotate PDF",type="primary"):
                indexes = (
                    list(range(len(reader.pages)))
                    if not spec.strip()
                    else page_indexes(spec,len(reader.pages))
                )
                writer = PdfWriter()
                for i,p in enumerate(reader.pages):
                    if i in indexes:
                        p.rotate(degree)
                    writer.add_page(p)
                download(output_pdf(writer),"rotated.pdf")
        except Exception as e:
            st.error(str(e))

elif page == "Compress PDF":
    st.subheader("Optimize PDF")
    st.caption("Best-effort lossless stream compression. Image quality is not reduced.")
    f = st.file_uploader("Select PDF",type=["pdf"])
    password = st.text_input("PDF password",type="password")
    if f and st.button("Optimize PDF",type="primary"):
        try:
            reader = pdf_reader(f,password)
            writer = PdfWriter()
            for p in reader.pages:
                p.compress_content_streams()
                writer.add_page(p)
            data = output_pdf(writer)
            st.metric("Original size",f"{len(f.getvalue())/1024:.1f} KB")
            st.metric("Output size",f"{len(data)/1024:.1f} KB")
            download(data,"optimized.pdf")
        except Exception as e:
            st.error(str(e))

elif page == "Protect PDF":
    st.subheader("PDF Password Protection")
    f = st.file_uploader("Select PDF",type=["pdf"])
    mode = st.radio("Operation",["Protect PDF","Unlock PDF"])
    current = st.text_input("Existing password if required",type="password")
    new = ""
    confirm = ""
    if mode == "Protect PDF":
        new = st.text_input("New password",type="password")
        confirm = st.text_input("Confirm password",type="password")
    if f and st.button("Process PDF",type="primary"):
        try:
            reader = pdf_reader(f,current)
            writer = PdfWriter()
            for p in reader.pages:
                writer.add_page(p)
            if mode == "Protect PDF":
                if len(new) < 4 or new != confirm:
                    raise ValueError("Passwords must match and contain at least 4 characters.")
                writer.encrypt(new)
            download(
                output_pdf(writer),
                "protected.pdf" if mode == "Protect PDF" else "unlocked.pdf"
            )
        except Exception as e:
            st.error(str(e))

elif page == "PDF Details":
    st.subheader("PDF Information")
    f = st.file_uploader("Select PDF",type=["pdf"])
    password = st.text_input("PDF password",type="password")
    if f:
        try:
            reader = pdf_reader(f,password)
            a,b = st.columns(2)
            a.metric("Total Pages",len(reader.pages))
            b.metric("File Size",f"{len(f.getvalue())/1024:.1f} KB")
            st.write("Document Metadata")
            st.json({
                str(k):str(v)
                for k,v in (reader.metadata or {}).items()
            })
        except Exception as e:
            st.error(str(e))


elif page == "Page Manager":

    st.subheader("Advanced PDF Page Manager")
    st.write("Preview, reorder, extract and delete PDF pages.")

    uploaded = st.file_uploader(
        "Upload PDF document",
        type=["pdf"],
        key="page_manager_upload"
    )

    password = st.text_input(
        "PDF password, if required",
        type="password",
        key="page_manager_password"
    )

    if uploaded:
        try:
            reader = pdf_reader(uploaded, password)
            total = len(reader.pages)

            st.info(f"Document contains {total} pages.")

            # PDF visual preview
            st.markdown("### Visual page preview")

            preview_count = min(total, 20)
            cols = st.columns(4)

            pdf_doc = fitz.open(
                stream=uploaded.getvalue(),
                filetype="pdf"
            )

            if pdf_doc.needs_pass:
                if not pdf_doc.authenticate(password):
                    raise ValueError("Incorrect PDF password.")

            for i in range(preview_count):
                page_obj = pdf_doc.load_page(i)
                pix = page_obj.get_pixmap(
                    matrix=fitz.Matrix(0.65, 0.65),
                    alpha=False
                )

                with cols[i % 4]:
                    st.image(
                        pix.tobytes("png"),
                        caption=f"Page {i+1}",
                        use_container_width=True
                    )

            if total > 20:
                st.caption(
                    f"Showing first 20 of {total} pages. "
                    "All pages are available for editing below."
                )

            pdf_doc.close()

            st.divider()

            # Reorder pages
            st.markdown("### Reorder PDF pages")

            default_order = ",".join(
                str(i) for i in range(1, total + 1)
            )

            order = st.text_input(
                "Enter the new page order",
                value=default_order,
                help="Example: 3,1,2,4. Include every page exactly once."
            )

            if st.button("Export reordered PDF", type="primary"):
                indexes = page_indexes(order, total)

                if len(indexes) != total or set(indexes) != set(range(total)):
                    raise ValueError(
                        "Include every original page exactly once."
                    )

                writer = PdfWriter()

                for index in indexes:
                    writer.add_page(reader.pages[index])

                download(
                    output_pdf(writer),
                    "reordered_document.pdf"
                )

            st.divider()

            # Delete pages
            st.markdown("### Delete selected pages")

            delete_pages = st.multiselect(
                "Select pages to delete",
                options=list(range(1, total + 1))
            )

            if st.button("Delete pages and export", type="primary"):
                if not delete_pages:
                    st.warning("Select at least one page.")
                elif len(delete_pages) >= total:
                    st.error("At least one page must remain.")
                else:
                    writer = PdfWriter()

                    for i, p in enumerate(reader.pages, start=1):
                        if i not in delete_pages:
                            writer.add_page(p)

                    download(
                        output_pdf(writer),
                        "pages_removed.pdf"
                    )

            st.divider()

            # Extract individual page
            st.markdown("### Download individual page")

            selected = st.number_input(
                "Page number",
                min_value=1,
                max_value=total,
                value=1,
                step=1
            )

            if st.button("Extract individual page"):
                writer = PdfWriter()
                writer.add_page(reader.pages[selected - 1])

                download(
                    output_pdf(writer),
                    f"page_{selected}.pdf"
                )

            # Extract selected pages into one PDF
            st.divider()
            st.markdown("### Extract multiple pages")

            extract_spec = st.text_input(
                "Page numbers (example: 1,3,5-7)",
                key="manager_extract_spec"
            )

            if st.button("Export selected pages"):
                indexes = page_indexes(extract_spec, total)
                writer = PdfWriter()

                for index in indexes:
                    writer.add_page(reader.pages[index])

                download(
                    output_pdf(writer),
                    "selected_pages.pdf"
                )

        except Exception as e:
            st.error(f"PDF page manager error: {e}")



elif page == "PDF Converter":

    st.subheader("Professional PDF Converter")

    st.write(
        "Convert PDF documents into editable Word, Excel "
        "and PowerPoint files."
    )

    uploaded = st.file_uploader(
        "Upload PDF document",
        type=["pdf"],
        key="converter_upload"
    )

    password = st.text_input(
        "PDF password, if required",
        type="password",
        key="converter_password"
    )

    conversion = st.selectbox(
        "Choose conversion format",
        [
            "PDF to Word (DOCX)",
            "PDF to Excel (XLSX)",
            "PDF to PowerPoint (PPTX)",
            "PDF to Text (TXT)"
        ]
    )

    if uploaded and st.button(
        "Convert Document",
        type="primary",
        use_container_width=True
    ):

        try:
            uploaded.seek(0)

            with pdfplumber.open(
                uploaded,
                password=password or ""
            ) as pdf:

                pages = pdf.pages

                if not pages:
                    raise ValueError("PDF contains no pages.")

                # PDF TO WORD
                if conversion == "PDF to Word (DOCX)":

                    doc = Document()

                    doc.add_heading(
                        "Converted PDF Document",
                        level=1
                    )

                    for index, page in enumerate(pages):
                        text = page.extract_text() or ""

                        if text.strip():
                            doc.add_paragraph(text)
                        else:
                            doc.add_paragraph(
                                "[No extractable text on this page]"
                            )

                        if index < len(pages) - 1:
                            doc.add_page_break()

                    output = io.BytesIO()
                    doc.save(output)

                    st.success("Word conversion completed.")

                    st.download_button(
                        "Download Word Document",
                        output.getvalue(),
                        "converted_document.docx",
                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )

                # PDF TO EXCEL
                elif conversion == "PDF to Excel (XLSX)":

                    workbook = Workbook()
                    default_sheet = workbook.active
                    workbook.remove(default_sheet)

                    for index, page in enumerate(pages):
                        sheet = workbook.create_sheet(
                            title=f"Page_{index+1}"
                        )

                        tables = page.extract_tables()

                        if tables:
                            row_number = 1

                            for table_number, table in enumerate(tables, 1):
                                sheet.cell(
                                    row=row_number,
                                    column=1,
                                    value=f"Table {table_number}"
                                )

                                row_number += 1

                                for row in table:
                                    for col, value in enumerate(
                                        row, start=1
                                    ):
                                        sheet.cell(
                                            row=row_number,
                                            column=col,
                                            value=value
                                        )
                                    row_number += 1

                                row_number += 1

                        else:
                            text = page.extract_text() or ""
                            sheet.cell(
                                row=1,
                                column=1,
                                value="Extracted Page Text"
                            )
                            sheet.cell(
                                row=2,
                                column=1,
                                value=text
                            )

                    output = io.BytesIO()
                    workbook.save(output)

                    st.success("Excel conversion completed.")

                    st.download_button(
                        "Download Excel Workbook",
                        output.getvalue(),
                        "converted_document.xlsx",
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )

                # PDF TO POWERPOINT
                elif conversion == "PDF to PowerPoint (PPTX)":

                    presentation = Presentation()

                    presentation.slide_width = Inches(13.333)
                    presentation.slide_height = Inches(7.5)

                    for index, page in enumerate(pages):

                        slide = presentation.slides.add_slide(
                            presentation.slide_layouts[6]
                        )

                        title_box = slide.shapes.add_textbox(
                            Inches(0.5),
                            Inches(0.25),
                            Inches(12.3),
                            Inches(0.5)
                        )

                        title_box.text_frame.text = (
                            f"PDF Page {index+1}"
                        )

                        text = page.extract_text() or (
                            "No extractable text found."
                        )

                        text_box = slide.shapes.add_textbox(
                            Inches(0.6),
                            Inches(1),
                            Inches(12),
                            Inches(5.9)
                        )

                        frame = text_box.text_frame
                        frame.word_wrap = True
                        frame.text = text

                        for paragraph in frame.paragraphs:
                            for run in paragraph.runs:
                                run.font.size = Pt(15)

                    output = io.BytesIO()
                    presentation.save(output)

                    st.success("PowerPoint conversion completed.")

                    st.download_button(
                        "Download PowerPoint",
                        output.getvalue(),
                        "converted_document.pptx",
                        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
                        use_container_width=True
                    )

                # PDF TO TEXT
                elif conversion == "PDF to Text (TXT)":

                    text_content = []

                    for index, page in enumerate(pages):
                        text_content.append(
                            f"PAGE {index+1}\n"
                        )
                        text_content.append(
                            page.extract_text() or ""
                        )
                        text_content.append("\n\n")

                    output = "".join(text_content)

                    st.success("Text extraction completed.")

                    st.download_button(
                        "Download Text File",
                        output.encode("utf-8"),
                        "converted_document.txt",
                        "text/plain",
                        use_container_width=True
                    )

                st.caption(
                    f"Processed {len(pages)} PDF pages."
                )

        except Exception as e:
            st.error(f"Conversion failed: {e}")



st.divider()
st.caption("Pro PDF Studio | Professional Document Management")
