import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="Pro PDF Studio",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional CSS
st.markdown("""
<style>
.stApp {
    background: #f5f7fb;
}
[data-testid="stSidebar"] {
    background: #101827;
}
[data-testid="stSidebar"] * {
    color: #f8fafc !important;
}
.main-title {
    font-size: 35px;
    font-weight: 800;
    color: #172554;
}
.subtitle {
    color: #64748b;
    font-size: 15px;
}
.hero {
    background: linear-gradient(120deg,#172554,#2563eb);
    padding: 35px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}
.hero h1 {color:white;}
.hero p {color:#e2e8f0;}
.tool-card {
    background: white;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #e2e8f0;
    min-height: 155px;
    margin-bottom: 15px;
}
.tool-card h3 {
    color: #172554;
    font-size: 19px;
}
.tool-card p {
    color: #64748b;
    font-size: 14px;
}
div.stButton > button {
    border-radius: 9px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.markdown("# 📄 Pro PDF Studio")
st.sidebar.caption("Professional Document Workspace")

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Image to PDF",
        "Merge PDF",
        "Split PDF",
        "Rotate PDF",
        "Compress PDF",
        "Protect PDF",
        "PDF Details",
        "Settings"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Version 2.0 | Professional Edition")

# Header
st.markdown(
    '<div class="main-title">Pro PDF Studio</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">Your complete document management workspace</div>',
    unsafe_allow_html=True
)

if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <h1>Manage Your Documents Smarter</h1>
        <p>Convert, organize, optimize and protect your PDF documents.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Workspace Overview")

    c1,c2,c3 = st.columns(3)
    c1.metric("Available Tools", "8", "Professional tools")
    c2.metric("Supported Formats", "8+", "Image and PDF")
    c3.metric("Platform", "Online", "Streamlit")

    st.divider()
    st.subheader("Popular PDF Tools")

    tools = [
        ("🖼️","Image to PDF","Convert multiple images into PDF.","Image to PDF"),
        ("📚","Merge PDF","Combine multiple PDF documents.","Merge PDF"),
        ("✂️","Split PDF","Extract and separate PDF pages.","Split PDF"),
        ("🔄","Rotate PDF","Rotate selected PDF pages.","Rotate PDF"),
        ("📦","Compress PDF","Optimize PDF document streams.","Compress PDF"),
        ("🔐","Protect PDF","Password protect your PDF.","Protect PDF"),
        ("📋","PDF Details","View document properties and metadata.","PDF Details"),
        ("⚙️","Settings","Application configuration.","Settings")
    ]

    for i in range(0,len(tools),2):
        cols = st.columns(2)
        for col,item in zip(cols,tools[i:i+2]):
            emoji,name,description,target = item
            with col:
                st.markdown(f"""
                <div class="tool-card">
                    <h3>{emoji} {name}</h3>
                    <p>{description}</p>
                </div>
                """,unsafe_allow_html=True)
                if st.button("Open "+name,key="open_"+name,use_container_width=True):
                    st.session_state["selected_tool"] = target
                    st.rerun()

    st.info("Select a tool from the sidebar to begin.")

else:
    st.subheader(page)
    st.info(
        "Dashboard navigation is active. "
        "Connect this section to the corresponding PDF processing module."
    )

    if page == "Settings":
        st.write("Application settings")
        st.write("Version: 2.0")
        st.write("Interface: Professional Dashboard")
        st.write("Framework: Streamlit")

st.divider()
st.caption("© 2026 Pro PDF Studio | Professional Document Management")
