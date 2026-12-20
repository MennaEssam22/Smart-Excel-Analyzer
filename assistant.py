import pandas as pd


def answer_question(df, question):

    question = question.lower().strip()

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    # Total rows
    if any(word in question for word in ["rows", "records"]):
        return f"The dataset contains {len(df)} rows."

    # Total columns
    if "columns" in question:
        return f"The dataset contains {len(df.columns)} columns."

    # Missing values
    if "missing" in question:
        missing = df.isnull().sum()
        missing = missing[missing > 0]

        if missing.empty:
            return "Great! No missing values were found."

        return "Missing values:\n" + missing.to_string()

    # Duplicate rows
    if "duplicate" in question:
        count = df.duplicated().sum()
        return f"The dataset contains {count} duplicate rows."

    # Identify column mentioned in question
    selected_column = None

    for column in df.columns:
        if column.lower() in question:
            selected_column = column
            break

    # Average
    if any(word in question for word in ["average", "mean"]):

        if selected_column is None and len(numeric_columns) == 1:
            selected_column = numeric_columns[0]

        if selected_column in numeric_columns:
            value = df[selected_column].mean()
            return f"The average of {selected_column} is {value:.2f}."

        return "Please mention a numerical column name."

    # Maximum
    if any(word in question for word in ["highest", "maximum", "max"]):

        if selected_column in numeric_columns:
            value = df[selected_column].max()
            return f"The highest value in {selected_column} is {value}."

        return "Please mention a numerical column name."

    # Minimum
    if any(word in question for word in ["lowest", "minimum", "min"]):

        if selected_column in numeric_columns:
            value = df[selected_column].min()
            return f"The lowest value in {selected_column} is {value}."

        return "Please mention a numerical column name."

    # Most frequent category
    if any(word in question for word in ["most common", "most frequent"]):

        if selected_column in categorical_columns:
            value = df[selected_column].mode()

            if not value.empty:
                return (
                    f"The most frequent value in "
                    f"{selected_column} is {value.iloc[0]}."
                )

        return "Please mention a categorical column name."

    # Available columns
    if "column names" in question or "list columns" in question:
        return "Available columns:\n" + "\n".join(df.columns.tolist())

    return (
        "Sorry, I couldn't understand this question yet. "
        "Try asking about average, highest, lowest, "
        "missing values, duplicates, or dataset size."
    )