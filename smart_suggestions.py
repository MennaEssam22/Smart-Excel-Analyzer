import pandas as pd

from outliers import detect_outliers
from charts import (
    get_numeric_columns,
    get_categorical_columns
)


def generate_suggestions(df):
    """
    Generate smart suggestions based on dataset analysis.
    """

    suggestions = []

    # Missing Values

    missing_values = int(df.isnull().sum().sum())

    if missing_values > 0:

        suggestions.append(
            f"Your dataset contains {missing_values} missing values. "
            "Consider reviewing and handling them."
        )

    else:

        suggestions.append(
            "Great! No missing values were found in your dataset."
        )

    # Duplicate Rows

    duplicate_count = int(df.duplicated().sum())

    if duplicate_count > 0:

        suggestions.append(
            f"Your dataset contains {duplicate_count} exact duplicate rows. "
            "Consider removing unnecessary duplicates."
        )

    else:

        suggestions.append(
            "No exact duplicate rows were found."
        )

    # Numerical Columns

    numeric_columns = get_numeric_columns(df)

    if numeric_columns:

        suggestions.append(
            f"Your dataset contains {len(numeric_columns)} numerical columns. "
            "You can use histograms and box plots to explore their distributions."
        )

    else:

        suggestions.append(
            "No numerical columns were found."
        )

    # Categorical Columns

    categorical_columns = get_categorical_columns(df)

    if categorical_columns:

        suggestions.append(
            f"Your dataset contains {len(categorical_columns)} categorical columns. "
            "Bar charts can help you understand their distributions."
        )

    else:

        suggestions.append(
            "No categorical columns were found."
        )

    # Outliers

    outlier_results = detect_outliers(df)

    if not outlier_results.empty:

        total_outliers = int(
            outlier_results["Outliers Count"].sum()
        )

        if total_outliers > 0:

            suggestions.append(
                f"Your dataset contains {total_outliers} detected outlier values. "
                "Review them to determine whether they are valid or unusual records."
            )

        else:

            suggestions.append(
                "No numerical outliers were detected using the IQR method."
            )

    return suggestions