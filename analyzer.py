import pandas as pd


def load_data(uploaded_file):
    """
    Load Excel or CSV files.
    """

    file_name = uploaded_file.name.lower()

    if file_name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)

    elif file_name.endswith((".xlsx", ".xls")):
        df = pd.read_excel(uploaded_file)

    else:
        raise ValueError("Unsupported file format.")

    return df


def get_data_summary(df):
    """
    Generate basic data summary.
    """

    summary = {
        "total_rows": df.shape[0],
        "total_columns": df.shape[1],
        "missing_values": int(df.isnull().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_usage": round(df.memory_usage(deep=True).sum() / 1024, 2)
    }

    return summary


def get_data_preview(df, rows=10):
    """
    Return the first rows of the dataset.
    """

    return df.head(rows)


def get_column_info(df):
    """
    Get information about dataset columns.
    """

    column_info = pd.DataFrame({
        "Column Name": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isnull().sum().values,
        "Unique Values": df.nunique().values
    })

    return column_info