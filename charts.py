import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff


# =====================================
# COLOR THEME
# =====================================

CHART_TEMPLATE = "plotly_white"

CHART_COLOR = "#16A34A"
SECONDARY_COLOR = "#F97316"

CHART_COLORS = ["#16A34A", "#F97316"]


# =====================================
# COLUMN DETECTION
# =====================================

def get_numeric_columns(df):

    columns = df.select_dtypes(include="number").columns

    return [
        col for col in columns
        if "id" not in col.lower()
    ]


def get_categorical_columns(df):

    return df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()


# =====================================
# BAR CHART
# =====================================

def create_bar_chart(df, column):

    chart_data = (
        df[column]
        .fillna("Missing")
        .astype(str)
        .value_counts()
        .head(20)
        .reset_index()
    )

    chart_data.columns = [column, "Count"]

    fig = px.bar(
        chart_data,
        x=column,
        y="Count",
        title=f"Distribution of {column}",
        text="Count",
        color="Count",
        color_continuous_scale=[
            "#BBF7D0",
            "#16A34A",
            "#F97316"
        ],
        template=CHART_TEMPLATE
    )

    fig.update_traces(textposition="outside")

    fig.update_layout(
        showlegend=False,
        title_x=0.02
    )

    return fig


# =====================================
# HISTOGRAM
# =====================================

def create_histogram(df, column):

    fig = px.histogram(
        df,
        x=column,
        title=f"Distribution of {column}",
        nbins=20,
        color_discrete_sequence=[CHART_COLOR],
        template=CHART_TEMPLATE
    )

    fig.update_layout(
        xaxis_title=column,
        yaxis_title="Frequency",
        title_x=0.02
    )

    return fig


# =====================================
# SCATTER PLOT
# =====================================

def create_scatter_chart(df, x_column, y_column):

    fig = px.scatter(
        df,
        x=x_column,
        y=y_column,
        title=f"{x_column} vs {y_column}",
        color_discrete_sequence=[SECONDARY_COLOR],
        template=CHART_TEMPLATE,
        opacity=0.75
    )

    fig.update_traces(
        marker=dict(size=9)
    )

    return fig


# =====================================
# BOX PLOT
# =====================================

def create_box_plot(df, column):

    fig = px.box(
        df,
        y=column,
        title=f"Box Plot of {column}",
        color_discrete_sequence=[CHART_COLOR],
        template=CHART_TEMPLATE,
        points="outliers"
    )

    return fig


# =====================================
# TOP 5 ANALYSIS
# =====================================

def get_top5_analysis(df, column):

    if column in get_categorical_columns(df):

        result = (
            df[column]
            .fillna("Missing")
            .astype(str)
            .value_counts()
            .head(5)
            .reset_index()
        )

        result.columns = [column, "Count"]

    else:

        result = (
            df[column]
            .dropna()
            .nlargest(5)
            .reset_index(drop=True)
        )

        result = result.to_frame(name=column)

    return result


def create_top5_chart(df, column):

    if column in get_categorical_columns(df):

        result = get_top5_analysis(df, column)

        fig = px.bar(
            result,
            x=column,
            y="Count",
            title=f"Top 5 Values in {column}",
            text="Count",
            color_discrete_sequence=[CHART_COLOR],
            template=CHART_TEMPLATE
        )

    else:

        result = get_top5_analysis(df, column)

        result["Rank"] = range(1, len(result) + 1)

        fig = px.bar(
            result,
            x="Rank",
            y=column,
            title=f"Top 5 Values in {column}",
            text=column,
            color_discrete_sequence=[SECONDARY_COLOR],
            template=CHART_TEMPLATE
        )

    fig.update_layout(title_x=0.02)

    return fig


# =====================================
# STATISTICAL ANALYSIS
# =====================================

def get_statistical_summary(df):

    numeric_columns = get_numeric_columns(df)

    if not numeric_columns:
        return pd.DataFrame()

    return df[numeric_columns].describe().T.round(2)


# =====================================
# CORRELATION ANALYSIS
# =====================================

def get_correlation_matrix(df):

    numeric_columns = get_numeric_columns(df)

    if len(numeric_columns) < 2:
        return pd.DataFrame()

    return df[numeric_columns].corr().round(2)


def create_correlation_chart(df):

    correlation = get_correlation_matrix(df)

    if correlation.empty:
        return None

    fig = px.imshow(
        correlation,
        text_auto=True,
        color_continuous_scale=[
            "#F97316",
            "#FFFFFF",
            "#16A34A"
        ],
        zmin=-1,
        zmax=1,
        title="Correlation Matrix",
        template=CHART_TEMPLATE
    )

    fig.update_layout(title_x=0.02)

    return fig