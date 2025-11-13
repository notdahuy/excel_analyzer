import streamlit as st
import pandas as pd
import plotly.express as px

# Main app
st.set_page_config(page_title="Excel Analyzer", layout="wide")

st.title("Excel Analyzer")
# Upload file section
uploaded_file = st.file_uploader("Upload a document (.xlsx, .xls)", type=["xlsx", "xls"])

if uploaded_file:
    try:
        header_row = st.number_input(
            "Which row is your header? (starts at 0)",
            min_value=0,
            value=0,
            step=1
        )
        df = pd.read_excel(uploaded_file, engine="openpyxl", header=header_row)
        df = df.dropna(axis='columns', how='all')
        df_cleaned = df.copy()
        # Preview Original Data
        st.subheader("Data Preview")
        st.dataframe(df.head())
        st.markdown("---")

        st.subheader("Data Preprocessing")
        if st.checkbox("Remove Duplicate Rows"):
            df_cleaned = df_cleaned.drop_duplicates()

        missing_value_option = st.selectbox(
            "How to handle missing values (NaN)?",
            ("None", "Drop rows with missing values", "Fill missing values with 0")
        )

        if missing_value_option == "Drop rows with missing values":
            df_cleaned = df_cleaned.dropna()
        elif missing_value_option == "Fill missing values with 0":
            df_cleaned = df_cleaned.fillna(0)

        # Preview Cleaned Data
        st.subheader("Data Preview (Cleaned)")
        st.dataframe(df_cleaned.head())
        st.markdown("---")

        numeric_columns = df_cleaned.select_dtypes(include=['int64', 'float64']).columns.tolist()
        categorical_columns = df_cleaned.select_dtypes(include=['object', 'category']).columns.tolist()

        if not numeric_columns or not categorical_columns:
            st.warning("Could not find numeric or categorical columns. Is the header row correct?")
        else:
            st.markdown("---")
            st.subheader("Chart Analysis")
            st.write("Select the columns you want to analyze, and the app will suggest the best chart.")

            # Choose cols
            all_columns = numeric_columns + categorical_columns
            selected_columns = st.multiselect("Select columns to analyze (Tối đa 2 cột)", options=all_columns,
                                              max_selections=2)

            # Analyze and recommend chart
            if len(selected_columns) == 2:
                col1 = selected_columns[0]
                col2 = selected_columns[1]

                # --- numeric and category cols
                if (col1 in categorical_columns and col2 in numeric_columns) or (
                        col1 in numeric_columns and col2 in categorical_columns):
                    st.success("Đề xuất: Dùng Bar Chart hoặc Pie Chart cho 1 cột số và 1 cột phân loại.")

                    # Gán đúng trục X, Y
                    cat_col = col1 if col1 in categorical_columns else col2
                    num_col = col1 if col1 in numeric_columns else col2

                    # Bar Chart
                    st.write("#### Bar Chart (Recommended)")
                    fig_bar = px.bar(df, x=cat_col, y=num_col, title=f"Bar Chart of {num_col} by {cat_col}")
                    st.plotly_chart(fig_bar, use_container_width=True)

                    # Pie Chart
                    st.write("#### Pie Chart (Alternative)")
                    fig_pie = px.pie(df, names=cat_col, values=num_col, title=f"Pie Chart of {cat_col}")
                    st.plotly_chart(fig_pie, use_container_width=True)

                # numeric cols
                elif col1 in numeric_columns and col2 in numeric_columns:
                    st.success("Đề xuất: Dùng Scatter Plot cho 2 cột số.")

                    # Scatter Plot
                    st.write("#### Scatter Plot (Recommended)")
                    fig_scatter = px.scatter(df, x=col1, y=col2, title=f"Scatter Plot of {col2} vs {col1}")
                    st.plotly_chart(fig_scatter, use_container_width=True)

                # 2 categorial cols
                else:
                    st.warning("Không thể tạo biểu đồ với 2 cột phân loại. Vui lòng chọn 1 cột số.")

            elif len(selected_columns) == 1:
                col = selected_columns[0]

                # 1 numeric col
                if col in numeric_columns:
                    st.success("Đề xuất: Dùng Histogram để xem phân phối của 1 cột số.")

                    # Histogram
                    st.write("#### Histogram (Recommended)")
                    fig_hist = px.histogram(df, x=col, title=f"Distribution of {col}")
                    st.plotly_chart(fig_hist, use_container_width=True)
                else:
                    st.warning("Vui lòng chọn một cột số để xem phân phối.")

    except Exception as e:
        st.error(f"Error reading the file: {e}")




