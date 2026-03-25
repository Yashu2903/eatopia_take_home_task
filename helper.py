import pandas as pd
import os

def load_data():
    tcm_df = pd.read_csv('data/tcm_reference.csv')
    bloodwork_df = pd.read_csv('data/mock_bloodwork.csv')
    return tcm_df, bloodwork_df


def classify_from_filename(filename: str) -> str:
    """

    We are mocking the actual classification process here.
    using the filename to determine the type of image.
    pale.png -> pale
    """

    base_name = os.path.splitext(filename)[0]

    signal_word = base_name.replace("_", " ").strip().lower()
    return signal_word


def _normalize_signal(s: str) -> str:
    """Lowercase, strip, and treat underscores and spaces the same for CSV vs filename."""
    return str(s).lower().strip().replace("_", " ")


def get_tcm_data(signal_word: str, tcm_df: pd.DataFrame):
    """
    Finding the tcm reference row for the given signal word.
    returns the row if found, otherwise returns None.
    """
    print(f"[get_tcm_data] signal_word={signal_word!r}")

    key = _normalize_signal(signal_word)
    normalized_col = tcm_df["signal_value"].map(_normalize_signal)
    match_row = tcm_df[normalized_col == key]

    if match_row.empty:
        print("[get_tcm_data] no match; tcm_df signal_value column values:", tcm_df["signal_value"].tolist())
        return None

    row = match_row.iloc[0]
    print("[get_tcm_data] match:", row.to_dict())
    return row


def extract_related_markers(tcm_row) -> list[str]:
    """
    Extracts related blood markers from the tcm row.
    """

    related_markers = []
    for marker in tcm_row["related_blood_markers"].split(","):
        related_markers.append(marker.strip())
    return related_markers

def get_bloodwork_data(related_markers: list[str], bloodwork_df: pd.DataFrame) -> pd.DataFrame:

    """
    Finds the bloodwork data for the given related markers.
    returns the bloodwork data if found, otherwise returns None.
    """

    if not related_markers:
        return None
    
    bloodwork_data = bloodwork_df[bloodwork_df["marker"].isin(related_markers)]
    if bloodwork_data.empty:
        return None
    return bloodwork_data


def build_insight_report(signal_word: str, tcm_data: dict, bloodwork_data: pd.DataFrame) -> str:

    """
    Builds an insight report for the given signal word, tcm data, and bloodwork data.
    returns the insight report as a string.
    """
    tcm_pattern = str(tcm_data["tcm_pattern"]).strip()
    nutrition_insight = str(tcm_data["nutrition_insight"]).strip()

    if bloodwork_data.empty:
        return (
            f"The uploaded image was classified as '{signal_word}', which maps to "
            f"the TCM pattern '{tcm_pattern}'. "
            f"Nutrition insight: {nutrition_insight}. "
            f"No related bloodwork markers were found in the uploaded blood panel."
        )

    abnormal = bloodwork_data[
        bloodwork_data["flag"].astype(str).str.upper().isin(["LOW", "HIGH"])
    ]

    if abnormal.empty:
        marker_text = ", ".join(bloodwork_data["marker"].astype(str).tolist())
        return (
            f"The uploaded image was classified as '{signal_word}', which maps to "
            f"the TCM pattern '{tcm_pattern}'. "
            f"Nutrition insight: {nutrition_insight}. "
            f"The related blood markers ({marker_text}) are available in the blood panel "
            f"and are currently within normal range."
        )

    abnormal_lines = []
    for _, row in abnormal.iterrows():
        abnormal_lines.append(
            f"{row['marker']} = {row['value']} {row['unit']} ({row['flag']})"
        )

    abnormal_text = "; ".join(abnormal_lines)

    return (
        f"The uploaded image was classified as '{signal_word}', which maps to "
        f"the TCM pattern '{tcm_pattern}'. "
        f"Nutrition insight: {nutrition_insight}. "
        f"The related bloodwork shows the following flagged markers: {abnormal_text}."
    )
