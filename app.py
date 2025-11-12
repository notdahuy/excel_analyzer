import streamlit as st
import pandas as pd
import plotly.express as px

# Main app
st.set_page_config(page_title="Excel Analyzer", layout="wide")

st.title("Excel Analyzer")
# Upload file section
uploaded_file = st.file_uploader("Upload a document (.xlsx, .xls)", type=["xlsx", "xls"])
df = None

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
        st.markdown("---")
        st.dataframe(df.head())
    except Exception as e:
        st.error(f"Error reading the file: {e}")


# Chart display section
st.markdown("---")
st.subheader("Create a chart")

all_columns = df.columns.tolist()
numeric_columns = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
categorical_columns = df.select_dtypes(include=['object', 'category']).columns.tolist()

st.write("### Barchart")

if len(categorical_columns) > 0 and len(numeric_columns) > 0:
    x_axis = st.selectbox("Select the X-axis (Categories)", options=categorical_columns)
    y_axis = st.selectbox("Select the Y-axis (Values)", options=numeric_columns)
    fig = px.bar(df, x=x_axis, y=y_axis, title=f"Bar Chart of {y_axis} by {x_axis}")
    # Display chart
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("Please select at least one column")