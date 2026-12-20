from pathlib import Path

path = Path("app.py")
code = path.read_text(encoding="utf-8")

# Add imports
imports = """
import pdfplumber
from docx import Document
from openpyxl import Workbook
from pptx import Presentation
from pptx.util import Inches, Pt
"""

if "import pdfplumber" not in code:
    code = code.replace("import streamlit as st",
                        "import streamlit as st\n" + imports)

# Add converter to navigation
if '"PDF Converter"' not in code:
    code = code.replace(
        '"PDF Details", "Page Manager"',
        '"PDF Details", "Page Manager", "PDF Converter"'
    )

converter = r'''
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

'''

# Insert converter before the final footer
if 'elif page == "PDF Converter":' not in code:

    marker = '\nst.divider()\nst.caption("Pro PDF Studio'

    if marker not in code:
        raise RuntimeError(
            "Could not locate application footer. "
            "Restore app_v4_backup.py before retrying."
        )

    code = code.replace(
        marker,
        "\n" + converter + "\n" + marker,
        1
    )

path.write_text(code, encoding="utf-8")

print("PDF Converter successfully integrated.")

