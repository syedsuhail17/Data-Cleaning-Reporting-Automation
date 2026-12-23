import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from datetime import datetime

# Page Configuration
st.set_page_config(
    page_title="Data Cleaning & Reporting Automation",
    page_icon="🧹",
    layout="wide"
)

# Main Title
st.title("🧹 Data Cleaning & Reporting Automation")

st.write(
    "Automated data preprocessing, cleaning "
    "and reporting dashboard using Python."
)

st.divider()

# File Upload
st.header("1. Upload Dataset")

uploaded_file = st.file_uploader(
    "Upload CSV or Excel File",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    try:
        # Read Dataset
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        st.success("Dataset uploaded successfully!")

        # Dataset Overview
        st.header("2. Dataset Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Rows", df.shape[0])
        col2.metric("Total Columns", df.shape[1])
        col3.metric(
            "Missing Values",
            int(df.isnull().sum().sum())
        )
        col4.metric(
            "Duplicate Rows",
            int(df.duplicated().sum())
        )

        st.subheader("Original Dataset")
        st.dataframe(df, use_container_width=True)

        # Missing Values
        st.header("3. Missing Values Analysis")

        missing = df.isnull().sum()

        missing_df = pd.DataFrame({
            "Column": missing.index,
            "Missing Values": missing.values
        })

        st.dataframe(missing_df, use_container_width=True)

        # Duplicate Records
        st.header("4. Duplicate Records Analysis")

        duplicate_count = int(df.duplicated().sum())

        st.write("Duplicate Records Found:", duplicate_count)

        # Data Cleaning
        st.header("5. Data Cleaning")

        if st.button("Clean Dataset"):

            cleaned_df = df.copy()

            # Standardize text
            for column in cleaned_df.select_dtypes(
                include="object"
            ).columns:

                cleaned_df[column] = (
                    cleaned_df[column]
                    .astype("string")
                    .str.strip()
                    .str.lower()
                )

            # Handle missing values
            for column in cleaned_df.columns:

                if pd.api.types.is_numeric_dtype(
                    cleaned_df[column]
                ):

                    median_value = cleaned_df[column].median()

                    cleaned_df[column] = (
                        cleaned_df[column].fillna(median_value)
                    )

                else:

                    mode_value = cleaned_df[column].mode()

                    fill_value = (
                        mode_value.iloc[0]
                        if not mode_value.empty
                        else "unknown"
                    )

                    cleaned_df[column] = (
                        cleaned_df[column].fillna(fill_value)
                    )

            # Remove duplicate records
            cleaned_df = cleaned_df.drop_duplicates()

            st.session_state["cleaned_df"] = cleaned_df

            st.success("Data cleaned successfully!")

        # Display Cleaned Data
        if "cleaned_df" in st.session_state:

            cleaned_df = st.session_state["cleaned_df"]

            st.header("6. Cleaned Dataset")

            st.dataframe(
                cleaned_df,
                use_container_width=True
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Cleaned Rows", len(cleaned_df))

            col2.metric(
                "Remaining Missing Values",
                int(cleaned_df.isnull().sum().sum())
            )

            col3.metric(
                "Remaining Duplicate Rows",
                int(cleaned_df.duplicated().sum())
            )

            # Visualization
            st.header("7. Data Visualization")

            numeric_columns = cleaned_df.select_dtypes(
                include=np.number
            ).columns.tolist()

            if numeric_columns:

                selected_column = st.selectbox(
                    "Select Numeric Column",
                    numeric_columns
                )

                fig, ax = plt.subplots()

                ax.hist(
                    cleaned_df[selected_column],
                    bins=10
                )

                ax.set_title(
                    f"Distribution of {selected_column}"
                )

                ax.set_xlabel(selected_column)
                ax.set_ylabel("Frequency")

                st.pyplot(fig)

            # Automated Report
            st.header("8. Automated Cleaning Report")

            report = f"""
DATA CLEANING & REPORTING AUTOMATION

Generated Date: {datetime.now()}

ORIGINAL DATASET
----------------
Total Rows: {len(df)}
Total Columns: {len(df.columns)}
Missing Values: {int(df.isnull().sum().sum())}
Duplicate Rows: {duplicate_count}

CLEANED DATASET
---------------
Total Rows: {len(cleaned_df)}
Total Columns: {len(cleaned_df.columns)}
Missing Values: {int(cleaned_df.isnull().sum().sum())}
Duplicate Rows: {int(cleaned_df.duplicated().sum())}

CLEANING SUMMARY
----------------
Removed Duplicate Rows: {len(df) - len(cleaned_df)}
"""

            st.text(report)

            # Download CSV
            st.download_button(
                "Download Cleaned CSV",
                cleaned_df.to_csv(index=False),
                file_name="cleaned_data.csv",
                mime="text/csv"
            )

            # Download Excel
            import io

            excel_buffer = io.BytesIO()

            with pd.ExcelWriter(
                excel_buffer,
                engine="openpyxl"
            ) as writer:

                cleaned_df.to_excel(
                    writer,
                    index=False
                )

            st.download_button(
                "Download Cleaned Excel",
                excel_buffer.getvalue(),
                file_name="cleaned_data.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

            # Download Report
            st.download_button(
                "Download Cleaning Report",
                report,
                file_name="cleaning_report.txt",
                mime="text/plain"
            )

    except Exception as e:

        st.error(f"An error occurred: {e}")

else:

    st.info("Please upload a CSV or Excel dataset to start.")