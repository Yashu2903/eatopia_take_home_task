import streamlit as st
from PIL import Image
from helper import load_data, classify_from_filename, get_tcm_data, extract_related_markers, get_bloodwork_data, build_insight_report

st.title('TCM and Nutrition Insight Agent')

tcm_df, bloodwork_df = load_data()

uploaded_file = st.file_uploader(
    "Upload a toungue or meal image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    image = Image.open(uploaded_file)

    st.subheader("Uploaded Image")
    st.image(image, caption=uploaded_file.name, use_container_width=True)

    signal_word = classify_from_filename(uploaded_file.name)
    st.write(f"**Detected signal:** {signal_word}")

    tcm_row = get_tcm_data(signal_word, tcm_df)

    if tcm_row is None:
        st.error("No matching TCM reference entry found for this signal.")
    else:
        related_markers = extract_related_markers(tcm_row)
        bloodwork_data = get_bloodwork_data(related_markers, bloodwork_df)
        summary = build_insight_report(signal_word, tcm_row, bloodwork_data)

        st.subheader("Combined Insight")
        st.markdown(summary)

        st.subheader("TCM Pattern")
        st.write(tcm_row["tcm_pattern"])

        st.subheader("Nutrition Insight")
        st.write(tcm_row["nutrition_insight"])

        st.subheader("Relevant Bloodwork Results")
        if bloodwork_data is None or bloodwork_data.empty:
            st.warning("No matching bloodwork markers found.")
        else:
            st.dataframe(
                bloodwork_data[
                    ["marker", "value", "unit", "normal_low", "normal_high", "flag"]
                ],
                use_container_width=True
            )

        st.subheader("Dietary Recommendations")
        st.write(tcm_row["dietary_recommendations"])