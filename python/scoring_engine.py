import pandas as pd
import yaml

FILE_PATH = "data/Maritime_Transition_Public_Dataset.xlsx"

OUTPUT_PATH = (
    "python/output/transition_readiness_scores.csv"
)

SENSITIVITY_OUTPUT_PATH = (
    "python/output/scenario_sensitivity_analysis.csv"
)

CONFIG_PATH = (
    "python/config/scoring_weights.yaml"
)

ACTIVE_SCENARIO = "technology_transition"

TOTAL_CATEGORIES = 7


def load_all_scenarios():

    with open(CONFIG_PATH, "r") as file:
        config = yaml.safe_load(file)

    return config


def load_scenario_weights():

    config = load_all_scenarios()

    scenario_weights = config[ACTIVE_SCENARIO]

    print("\nSCENARIO LOADED:")
    print(ACTIVE_SCENARIO)

    print("\nSCENARIO WEIGHTS:")
    print(scenario_weights)

    return scenario_weights


def load_data():

    df = pd.read_excel(
        FILE_PATH,
        sheet_name="ESG_KPI_Scoring_Refresh"
    )

    return df


def clean_data(df):

    df = df.loc[
        :,
        ~df.columns.str.contains("^Unnamed")
    ]

    return df


def calculate_category_scores(df):

    scored_df = df.dropna(
        subset=["Adjusted_Final_Score_10"]
    )

    category_scores = (
        scored_df
        .groupby(
            ["Company", "Year", "KPI_Category"],
            as_index=False
        )
        .agg(
            Category_Score=(
                "Adjusted_Final_Score_10",
                "mean"
            ),
            KPI_Count=(
                "KPI",
                "count"
            )
        )
    )

    return category_scores


def calculate_transition_readiness_scores(
    category_scores
):

    weights = load_scenario_weights()

    category_scores["Category_Weight"] = (
        category_scores["KPI_Category"]
        .map(weights)
    )

    missing_weights = category_scores[
        category_scores["Category_Weight"].isna()
    ]["KPI_Category"].unique()

    if len(missing_weights) > 0:

        raise ValueError(
            f"Missing category weights for: "
            f"{missing_weights}"
        )

    category_scores["Weighted_Category_Score"] = (
        category_scores["Category_Score"]
        * category_scores["Category_Weight"]
    )

    final_scores = (
        category_scores
        .groupby(
            ["Company", "Year"],
            as_index=False
        )
        .agg(
            Transition_Readiness_Score=(
                "Weighted_Category_Score",
                "sum"
            ),
            Categories_Covered=(
                "KPI_Category",
                "count"
            ),
            Total_KPIs=(
                "KPI_Count",
                "sum"
            )
        )
    )

    final_scores["Coverage_Percentage"] = (
        final_scores["Categories_Covered"]
        / TOTAL_CATEGORIES
        * 100
    )

    final_scores["Coverage_Ratio"] = (
        final_scores["Coverage_Percentage"]
        / 100
    )

    final_scores["Coverage_Adjusted_Score"] = (
        final_scores[
            "Transition_Readiness_Score"
        ]
        * (
            final_scores["Coverage_Ratio"]
            ** 0.5
        )
    )

    final_scores["Coverage_Flag"] = (
        "Low Coverage"
    )

    final_scores.loc[
        final_scores["Coverage_Percentage"] >= 50,
        "Coverage_Flag"
    ] = "Medium Coverage"

    final_scores.loc[
        final_scores["Coverage_Percentage"] >= 80,
        "Coverage_Flag"
    ] = "High Coverage"

    final_scores["Rank"] = (
        final_scores
        .groupby("Year")[
            "Coverage_Adjusted_Score"
        ]
        .rank(
            ascending=False,
            method="dense"
        )
        .astype(int)
    )

    final_scores = final_scores.sort_values(
        by=[
            "Year",
            "Rank",
            "Company"
        ]
    )

    return final_scores


def run_scenario_comparison(
    category_scores
):

    global ACTIVE_SCENARIO

    scenarios = [
        "base_case",
        "regulatory_pressure",
        "technology_transition"
    ]

    scenario_results = []

    for scenario in scenarios:

        ACTIVE_SCENARIO = scenario

        scenario_scores = (
            calculate_transition_readiness_scores(
                category_scores.copy()
            )
        )

        scenario_results.append(
            scenario_scores[
                [
                    "Company",
                    "Year",
                    "Coverage_Adjusted_Score"
                ]
            ].rename(
                columns={
                    "Coverage_Adjusted_Score":
                    scenario
                }
            )
        )

    merged = scenario_results[0]

    for df in scenario_results[1:]:

        merged = merged.merge(
            df,
            on=["Company", "Year"]
        )

    merged["Sensitivity_Range"] = (
        (
            merged[
                [
                    "base_case",
                    "regulatory_pressure",
                    "technology_transition"
                ]
            ].max(axis=1)
            -
            merged[
                [
                    "base_case",
                    "regulatory_pressure",
                    "technology_transition"
                ]
            ].min(axis=1)
        )
        /
        merged[
            [
                "base_case",
                "regulatory_pressure",
                "technology_transition"
            ]
        ].min(axis=1)
        * 100
    )

    merged.to_csv(
        SENSITIVITY_OUTPUT_PATH,
        index=False
    )

    print(
        "\nScenario Sensitivity Analysis:"
    )

    print(merged)

    return merged

def create_executive_summary(sensitivity_df):

    scenario_columns = [
        "base_case",
        "regulatory_pressure",
        "technology_transition"
    ]

    summary = sensitivity_df.copy()

    summary["Best_Scenario"] = (
        summary[scenario_columns]
        .idxmax(axis=1)
    )

    summary["Best_Score"] = (
        summary[scenario_columns]
        .max(axis=1)
    )

    summary["Risk_Flag"] = "Low"

    summary.loc[
        summary["Sensitivity_Range"] >= 25,
        "Risk_Flag"
    ] = "Medium"

    summary.loc[
        summary["Sensitivity_Range"] >= 50,
        "Risk_Flag"
    ] = "High"

    executive = summary[
        [
            "Company",
            "Year",
            "Best_Scenario",
            "Best_Score",
            "Sensitivity_Range",
            "Risk_Flag"
        ]
    ]

    executive.to_csv(
        "python/output/executive_summary.csv",
        index=False
    )

    print("\nExecutive Summary:")
    print(executive)

    return executive

if __name__ == "__main__":

    print(
        f"\nRunning Scenario: "
        f"{ACTIVE_SCENARIO}"
    )

    data = load_data()

    clean_df = clean_data(data)

    category_scores = (
        calculate_category_scores(
            clean_df
        )
    )

    final_scores = (
        calculate_transition_readiness_scores(
            category_scores.copy()
        )
    )

    print("\nTransition Readiness Scores:")
    print(final_scores)

    final_scores.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print(
        f"\nOutput saved to: "
        f"{OUTPUT_PATH}"
    )

    sensitivity_results = (
    run_scenario_comparison(
        category_scores
    )
)

    create_executive_summary(
        sensitivity_results
    )
