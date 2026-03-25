import streamlit as st

from load import load_data

st.title('TCM and Nutrition Insight Agent')

tcm_df, bloodwork_df = load_data()

st.subheader("TCM Reference Data")

st.dataframe(tcm_df)

st.subheader("Bloodwork Data")
st.dataframe(bloodwork_df)
