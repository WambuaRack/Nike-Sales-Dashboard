import streamlit as st 
import plotly.express as px
import pandas as pd 


st.set_page_config(page_title="Nike Sales Dashboard",  layout="wide")

@st.cache_data
def load_data(path):
    df =pd.read_csv(path)
    return df


df =load_data("Nike_Sales_Cleaned.csv")

st.title("Nike Sales Dashboard")
st.subheader("An overview of Nike sales data")

st.sidebar.header("Filter Here:")   

gender =["ALL"]+sorted(df['Gender_Category'].dropna().unique().tolist() )
selected_gender =st.sidebar.selectbox("Gender", gender  )
Size =["ALL"]+sorted(df['Size'].unique().tolist() )
selected_Size =st.sidebar.selectbox("Size", Size  )

Region =["ALL"]+sorted(df['Region'].unique().tolist() )
selected_Region=st.sidebar.selectbox("Region", Region  )

Product_Name =["ALL"]+sorted(df['Product_Name'].unique().tolist() )
selected_product=st.sidebar.selectbox("Product Name", Product_Name  )