from pathlib import Path

path = Path("app.py")
code = path.read_text(encoding="utf-8")

# Add PyMuPDF import
if "import fitz" not in code:
    code = code.replace(
        "import streamlit as st",
        "import streamlit as st\nimport fitz"
    )

# Add Page Manager to navigation
if '"Page Manager"' not in code:
    code = code.replace(
        '"PDF Details"\n]',
        '"PDF Details", "Page Manager"\n]'
    )

manager = r'''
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
'''

# Prevent duplicate insertion
if "elif page == \"Page Manager\":" not in code:
    marker = '\nst.divider()\nst.caption("Pro PDF Studio'
    if marker not in code:
        raise RuntimeError(
            "Could not locate application insertion point. "
            "Restore app_v3_backup.py."
        )

    code = code.replace(marker, "\n" + manager + "\n" + marker, 1)

path.write_text(code, encoding="utf-8")
print("Page Manager successfully integrated.")

