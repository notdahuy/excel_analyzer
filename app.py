
import streamlit as st
import pandas as pd
import plotly.express as px
import google.genai as genai
import os
from dotenv import load_dotenv


load_dotenv()

@st.cache_resource
def load_llm_client():
    client = None
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            st.error("GEMINI_API_KEY not found in environment variables.")
        else:
            client = genai.Client(api_key=api_key)
    except Exception as e:
        st.error(f"Error while connecting to Gemini: {e}")

    return client

# Main app
st.set_page_config(page_title="Data Analyzer", layout="wide")

st.title("Data Analyzer 📊")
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
            (
                "None",
                "Drop rows with missing values",
                "Fill missing values with 0",
                "Fill missing values with mean",
                "Fill missing values with median",
                "Fill missing values with mode",
            )
        )

        if missing_value_option == "Drop rows with missing values":
            df_cleaned = df_cleaned.dropna()

        elif missing_value_option == "Fill missing values with 0":
            df_cleaned = df_cleaned.fillna(0)

        elif missing_value_option == "Fill missing values with mean":
            numeric_cols = df_cleaned.select_dtypes(include=['int64', 'float64']).columns
            df_cleaned[numeric_cols] = df_cleaned[numeric_cols].fillna(round(df_cleaned[numeric_cols].mean()))

        elif missing_value_option == "Fill missing values with median":
            numeric_cols = df_cleaned.select_dtypes(include=['int64', 'float64']).columns
            df_cleaned[numeric_cols] = df_cleaned[numeric_cols].fillna(df_cleaned[numeric_cols].median())

        elif missing_value_option == "Fill missing values with mode":
            for column in df_cleaned.columns:
                mode_value = df_cleaned[column].mode()
                if not mode_value.empty:
                    df_cleaned[column] = df_cleaned[column].fillna(mode_value.iloc[0])

        # Preview Cleaned Data
        st.subheader("Data Preview (Cleaned)")
        st.dataframe(df_cleaned.head())
        st.markdown("---")

        llm_client = load_llm_client()

        if llm_client:
            if st.button("✨ Generate AI Data Summary"):
                with st.spinner("Analyzing data"):
                    data_preview = df_cleaned.head(10).to_string()

                    prompt = f""" 
                        Bạn là một chuyên gia phân tích dữ liệu. Tôi đã tải lên một file excel.
                        Đây là 10 dòng đầu tiên của dữ liệu đã được làm sạch: 
                        
                        {data_preview}
                        
                        Dựa trên dữ liệu xem trước này, vui lòng cung cấp:
                    1.  Một bản tóm tắt ngắn gọn về nội dung của dữ liệu này.
                    2.  Nhận định hoặc nêu thông tin chi tiết thú vị mà bạn thấy 
                        (ví dụ: "Sản phẩm X có tồn kho cao nhưng bán chậm", "Sản phẩm Y có chi phí rất cao").
                    """
                    try:
                        response = llm_client.models.generate_content(
                            model='gemini-2.5-flash',
                            contents=prompt
                        )
                        st.markdown(response.text)
                    except Exception as e:
                        st.error("Vui lòng thử lại sau.")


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
                    fig_bar = px.bar(df_cleaned, x=cat_col, y=num_col, title=f"Bar Chart of {num_col} by {cat_col}")
                    st.plotly_chart(fig_bar, use_container_width=True)

                    # Pie Chart
                    st.write("#### Pie Chart (Alternative)")
                    fig_pie = px.pie(df_cleaned, names=cat_col, values=num_col, title=f"Pie Chart of {cat_col}")
                    st.plotly_chart(fig_pie, use_container_width=True)

                # numeric cols
                elif col1 in numeric_columns and col2 in numeric_columns:
                    st.success("Đề xuất: Dùng Scatter Plot cho 2 cột số.")

                    # Scatter Plot
                    st.write("#### Scatter Plot (Recommended)")
                    fig_scatter = px.scatter(df_cleaned, x=col1, y=col2, title=f"Scatter Plot of {col2} vs {col1}")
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
                    fig_hist = px.histogram(df_cleaned, x=col, title=f"Distribution of {col}")
                    st.plotly_chart(fig_hist, use_container_width=True)
                else:
                    st.warning("Vui lòng chọn một cột số để xem phân phối.")

    except Exception as e:
        st.error(f"Error reading the file: {e}")




