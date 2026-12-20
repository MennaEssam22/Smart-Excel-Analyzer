import pandas as pd


def check_missing_values(df):
    """
    Check missing values in each column.
    """

    missing = pd.DataFrame({
        "Column Name": df.columns,
        "Missing Values": df.isnull().sum().values,
        "Missing Percentage": (
            df.isnull().mean().values * 100
        ).round(2)
    })

    return missing


def check_duplicates(df):
    """
    Check duplicated rows.
    """

    duplicate_count = int(df.duplicated().sum())

    return duplicate_count


def get_data_quality_report(df):
    """
    Generate a complete data quality report.
    """

    report = {
        "Total Missing Values": int(df.isnull().sum().sum()),
        "Total Duplicate Rows": int(df.duplicated().sum()),
        "Total Rows": int(df.shape[0]),
        "Total Columns": int(df.shape[1])
    }

    return report