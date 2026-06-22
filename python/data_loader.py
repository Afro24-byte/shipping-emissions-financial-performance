import pandas as pd

FILE_PATH = "data/Maritime_Transition_Public_Dataset.xlsx"

def load_kpi_scoring():

    df = pd.read_excel(
        FILE_PATH,
        sheet_name="ESG_KPI_Scoring_Refresh"
    )

    return df


if __name__ == "__main__":

    data = load_kpi_scoring()

    print("\nKPI Categories Distribution:\n")

    category_counts = (
        data["KPI_Category"]
        .value_counts()
        .sort_index()
    )

    print(category_counts)

    print("\nTotal Rows:", len(data))