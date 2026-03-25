import pandas as pd

def load_data():
    tcm_df = pd.read_csv('data/tcm_reference.csv')
    bloodwork_df = pd.read_csv('data/mock_bloodwork.csv')
    return tcm_df, bloodwork_df
