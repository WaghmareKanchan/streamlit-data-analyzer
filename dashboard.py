import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet


# -------------------- PAGE 1: DATA UPLOAD & ANALYSIS -------------------- #
def data_page():
    st.title("📊 Data Acquisition & Analysis Dashboard")

    uploaded_file = st.file_uploader("📂 Upload your Excel file", type=['xlsx'])

    if uploaded_file:
        df = pd.read_excel(uploaded_file)
        st.success("✅ File Uploaded Successfully")

        # --- Raw Data Preview ---
        st.subheader("🔍 Raw Data Preview")
        st.dataframe(df.head())

        # --- Data Cleaning ---
        st.subheader("🧹 Data Cleaning")
        df_clean = df.dropna()
        st.write(f"Removed **{len(df) - len(df_clean)} rows** with missing values.")
        st.dataframe(df_clean.head())

        # --- Data Analysis ---
        st.subheader("📈 Data Analysis Summary")
        st.write(df_clean.describe())

        # --- Visualization ---
        st.subheader("📊 Visualization")

        # Let user choose column for visualization
        col_choice = st.selectbox("Select a column to visualize:", df_clean.columns)

        # Create bar chart
        fig, ax = plt.subplots(figsize=(8, 4))
        df_clean[col_choice].value_counts().head(10).plot(
            kind='bar', ax=ax, color='skyblue', edgecolor='black'
        )

        ax.set_title(f"Top Categories in '{col_choice}'", fontsize=14, fontweight='bold')
        ax.set_xlabel(col_choice, fontsize=12)
        ax.set_ylabel("Count", fontsize=12)
        plt.xticks(rotation=45, ha='right')
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        plt.tight_layout()

        st.pyplot(fig)

        # Save cleaned data and figure to session state for report page
        st.session_state["clean_data"] = df_clean
        img_buf = BytesIO()
        fig.savefig(img_buf, format='png')
        img_buf.seek(0)
        st.session_state["chart_image"] = img_buf


# -------------------- PAGE 2: REPORT GENERATION -------------------- #
def report_page():
    st.title("📑 Generate Report")

    if "clean_data" not in st.session_state:
        st.warning("⚠️ Please upload and process data first on the Data Page.")
        return

    df = st.session_state["clean_data"]

    # --- Data Preview ---
    st.write("### Report Preview")
    st.dataframe(df.head())

    # --- Download as HTML ---
    html_report = df.to_html()
    st.download_button(
        label="⬇️ Download HTML Report",
        data=html_report,
        file_name="report.html",
        mime="text/html"
    )

    # --- Download as PDF ---
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()

    elements = [
        Paragraph("Data Analysis Report", styles['Heading1']),
        Spacer(1, 12),
        Paragraph("Summary Statistics", styles['Heading2']),
        Paragraph(df.describe().to_html(), styles['Normal']),
        Spacer(1, 12)
    ]

    # Add chart image if available
    if "chart_image" in st.session_state:
        img_buf = st.session_state["chart_image"]
        elements.append(Paragraph("Visualization", styles['Heading2']))
        elements.append(Spacer(1, 12))
        elements.append(Image(img_buf, width=400, height=200))

    doc.build(elements)

    st.download_button(
        label="⬇️ Download PDF Report",
        data=buffer.getvalue(),
        file_name="report.pdf",
        mime="application/pdf"
    )


# -------------------- MAIN NAVIGATION -------------------- #
PAGES = {
    "Data Upload & Analysis": data_page,
    "Report": report_page
}

st.sidebar.title("🧭 Navigation")
selection = st.sidebar.radio("Go to", list(PAGES.keys()))
page = PAGES[selection]
page()
