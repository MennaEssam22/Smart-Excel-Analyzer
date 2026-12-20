import pandas as pd
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak,
    KeepTogether
)

from analyzer import get_data_summary
from data_quality import check_missing_values
from outliers import detect_outliers

from charts import (
    get_numeric_columns,
    get_categorical_columns,
    create_bar_chart,
    create_histogram,
    create_scatter_chart,
    create_box_plot,
    get_top5_analysis,
    create_top5_chart,
    get_statistical_summary,
    get_correlation_matrix,
    create_correlation_chart
)


# =====================================
# COLOR THEME
# =====================================

GREEN = colors.HexColor("#16A34A")
DARK_GREEN = colors.HexColor("#166534")
LIGHT_GREEN = colors.HexColor("#DCFCE7")

ORANGE = colors.HexColor("#F97316")
LIGHT_ORANGE = colors.HexColor("#FFF7ED")

DARK_TEXT = colors.HexColor("#1F2937")
LIGHT_GRAY = colors.HexColor("#F3F4F6")
GRAY = colors.HexColor("#6B7280")


# =====================================
# PAGE SETTINGS
# =====================================

PAGE_WIDTH, PAGE_HEIGHT = A4

LEFT_MARGIN = 2 * cm
RIGHT_MARGIN = 2 * cm

CONTENT_WIDTH = PAGE_WIDTH - LEFT_MARGIN - RIGHT_MARGIN


# =====================================
# TABLE STYLE
# =====================================

def create_table_style():

    return TableStyle([

        ("BACKGROUND", (0, 0), (-1, 0), GREEN),

        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),

        ("FONTSIZE", (0, 0), (-1, -1), 8),

        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),

        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

        ("ALIGN", (0, 0), (-1, -1), "LEFT"),

        ("LEFTPADDING", (0, 0), (-1, -1), 7),

        ("RIGHTPADDING", (0, 0), (-1, -1), 7),

        ("TOPPADDING", (0, 0), (-1, -1), 7),

        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),

        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            LIGHT_GREEN
        ])

    ])


# =====================================
# PAGE HEADER AND FOOTER
# =====================================

def add_page_number(canvas, document):

    canvas.saveState()

    # Footer line

    canvas.setStrokeColor(LIGHT_GREEN)

    canvas.setLineWidth(1)

    canvas.line(
        LEFT_MARGIN,
        1.5 * cm,
        PAGE_WIDTH - RIGHT_MARGIN,
        1.5 * cm
    )

    # Footer text

    canvas.setFont("Helvetica", 8)

    canvas.setFillColor(DARK_GREEN)

    canvas.drawString(
        LEFT_MARGIN,
        1 * cm,
        "Smart Excel Analyzer"
    )

    canvas.setFillColor(GRAY)

    canvas.drawRightString(
        PAGE_WIDTH - RIGHT_MARGIN,
        1 * cm,
        f"Page {document.page}"
    )

    canvas.restoreState()


# =====================================
# PARAGRAPH STYLES
# =====================================

def create_report_styles():

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=25,
        leading=32,
        textColor=DARK_GREEN,
        alignment=TA_CENTER,
        spaceAfter=12
    )

    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=12,
        leading=18,
        textColor=ORANGE,
        alignment=TA_CENTER,
        spaceAfter=15
    )

    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=DARK_GREEN,
        spaceBefore=14,
        spaceAfter=10
    )

    chart_title_style = ParagraphStyle(
        "ChartTitle",
        parent=styles["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=10,
        textColor=GREEN,
        spaceBefore=8,
        spaceAfter=6
    )

    normal_style = ParagraphStyle(
        "ReportNormal",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=14,
        textColor=DARK_TEXT
    )

    small_style = ParagraphStyle(
        "ReportSmall",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=11,
        textColor=GRAY
    )

    return {
        "title": title_style,
        "subtitle": subtitle_style,
        "section": section_style,
        "chart_title": chart_title_style,
        "normal": normal_style,
        "small": small_style
    }


# =====================================
# SAFE VALUE CONVERSION
# =====================================

def safe_text(value):

    if pd.isna(value):
        return "-"

    return str(value)


# =====================================
# CREATE PDF TABLE
# =====================================

def create_pdf_table(data, col_widths=None):

    table = Table(
        data,
        colWidths=col_widths,
        repeatRows=1,
        hAlign="LEFT"
    )

    table.setStyle(create_table_style())

    return table


# =====================================
# CREATE WIDE TABLE
# =====================================

def create_wide_table(data):

    if not data or len(data[0]) == 0:
        return None

    number_of_columns = len(data[0])

    first_width = 3 * cm

    remaining_width = CONTENT_WIDTH - first_width

    if number_of_columns > 1:

        other_width = remaining_width / (number_of_columns - 1)

        widths = [first_width] + [
            other_width
        ] * (number_of_columns - 1)

    else:

        widths = [CONTENT_WIDTH]

    table = Table(
        data,
        colWidths=widths,
        repeatRows=1
    )

    table.setStyle(create_table_style())

    return table


# =====================================
# CHART TO IMAGE
# =====================================

def chart_to_image(fig):

    image_bytes = fig.to_image(
        format="png",
        width=1000,
        height=550,
        scale=2
    )

    image_buffer = BytesIO(image_bytes)

    chart_image = Image(
        image_buffer,
        width=15 * cm,
        height=8 * cm,
        kind="proportional"
    )

    chart_image.hAlign = "CENTER"

    return chart_image


# =====================================
# ADD CHART SAFELY
# =====================================

def add_chart(story, fig, normal_style):

    try:

        if fig is not None:

            story.append(
                chart_to_image(fig)
            )

            story.append(Spacer(1, 10))

    except Exception:

        story.append(
            Paragraph(
                "Chart could not be generated.",
                normal_style
            )
        )


# =====================================
# REPORT COVER
# =====================================

def add_cover_page(
    story,
    file_name,
    analysis_mode,
    summary,
    styles
):

    story.append(Spacer(1, 3 * cm))

    story.append(
        Paragraph(
            "SMART EXCEL ANALYZER",
            styles["title"]
        )
    )

    story.append(
        Paragraph(
            "DATA ANALYSIS REPORT",
            styles["subtitle"]
        )
    )

    story.append(Spacer(1, 1 * cm))

    # Orange separator

    separator = Table(
        [[""]],
        colWidths=[10 * cm],
        rowHeights=[4]
    )

    separator.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), ORANGE)
        ])
    )

    separator.hAlign = "CENTER"

    story.append(separator)

    story.append(Spacer(1, 2 * cm))

    # Report information

    information = [

        ["REPORT INFORMATION", ""],

        ["File Name", escape(str(file_name))],

        ["Analysis Mode", escape(str(analysis_mode))],

        [
            "Generated On",
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ]

    ]

    info_table = Table(
        information,
        colWidths=[5 * cm, 10 * cm]
    )

    info_table.setStyle(
        TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0), DARK_GREEN),

            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

            ("SPAN", (0, 0), (-1, 0)),

            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

            ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),

            ("BACKGROUND", (0, 1), (0, -1), LIGHT_GREEN),

            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

            ("FONTSIZE", (0, 0), (-1, -1), 9),

            ("PADDING", (0, 0), (-1, -1), 10),

            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")

        ])
    )

    story.append(info_table)

    story.append(Spacer(1, 2 * cm))

    # Summary metrics

    story.append(
        Paragraph(
            "DATASET OVERVIEW",
            styles["section"]
        )
    )

    metrics = [

        ["Total Rows", "Total Columns"],

        [
            str(summary["total_rows"]),
            str(summary["total_columns"])
        ],

        ["Missing Values", "Duplicate Rows"],

        [
            str(summary["missing_values"]),
            str(summary["duplicate_rows"])
        ]

    ]

    metrics_table = Table(
        metrics,
        colWidths=[7.5 * cm, 7.5 * cm]
    )

    metrics_table.setStyle(
        TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0), GREEN),

            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

            ("BACKGROUND", (0, 1), (-1, 1), LIGHT_GREEN),

            ("BACKGROUND", (0, 2), (-1, 2), ORANGE),

            ("TEXTCOLOR", (0, 2), (-1, 2), colors.white),

            ("BACKGROUND", (0, 3), (-1, 3), LIGHT_ORANGE),

            ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),

            ("FONTSIZE", (0, 0), (-1, -1), 11),

            ("ALIGN", (0, 0), (-1, -1), "CENTER"),

            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

            ("GRID", (0, 0), (-1, -1), 0.5, colors.white),

            ("PADDING", (0, 0), (-1, -1), 12)

        ])
    )

    story.append(metrics_table)

    story.append(PageBreak())


# =====================================
# MAIN PDF REPORT
# =====================================

def create_pdf_report(
    df,
    file_name="Dataset",
    analysis_config=None
):

    buffer = BytesIO()

    document = SimpleDocTemplate(

        buffer,

        pagesize=A4,

        rightMargin=RIGHT_MARGIN,

        leftMargin=LEFT_MARGIN,

        topMargin=2 * cm,

        bottomMargin=2 * cm

    )

    styles = create_report_styles()

    story = []

    # =====================================
    # VALIDATE DATA
    # =====================================

    if df is None or df.empty:

        raise ValueError(
            "No dataset available to generate the report."
        )

    # =====================================
    # ANALYSIS CONFIGURATION
    # =====================================

    if analysis_config is None:

        available_columns = (
            get_categorical_columns(df)
            + get_numeric_columns(df)
        )

        analysis_config = {

            "mode": "Automatic Analysis",

            "selected_analyses": [

                "Data Summary",
                "Top 5 Analysis",
                "Categorical Analysis",
                "Numerical Analysis",
                "Statistical Analysis",
                "Correlation Analysis",
                "Outlier Analysis",
                "Missing Values Analysis"

            ],

            "selected_categories": get_categorical_columns(df),

            "selected_numerics": get_numeric_columns(df),

            "top5_column": (
                available_columns[0]
                if available_columns
                else None
            ),

            "x_column": None,

            "y_column": None,

            "outlier_columns": get_numeric_columns(df)

        }

    selected = analysis_config.get(
        "selected_analyses", []
    )

    # =====================================
    # DATA SUMMARY
    # =====================================

    summary = get_data_summary(df)

    # =====================================
    # COVER PAGE
    # =====================================

    add_cover_page(

        story,

        file_name,

        analysis_config.get(
            "mode",
            "Automatic Analysis"
        ),

        summary,

        styles

    )

    # =====================================
    # 1. DATA SUMMARY
    # =====================================

    if "Data Summary" in selected:

        story.append(
            Paragraph(
                "1. Dataset Summary",
                styles["section"]
            )
        )

        summary_data = [

            ["Metric", "Value"],

            ["Total Rows", str(summary["total_rows"])],

            ["Total Columns", str(summary["total_columns"])],

            ["Missing Values", str(summary["missing_values"])],

            ["Duplicate Rows", str(summary["duplicate_rows"])],

            ["Memory Usage", f"{summary['memory_usage']} KB"]

        ]

        story.append(
            create_pdf_table(
                summary_data,
                [8 * cm, 7 * cm]
            )
        )

        story.append(Spacer(1, 15))

    # =====================================
    # 2. TOP 5 ANALYSIS
    # =====================================

    if "Top 5 Analysis" in selected:

        column = analysis_config.get("top5_column")

        if column and column in df.columns:

            story.append(
                Paragraph(
                    "2. Top 5 Analysis",
                    styles["section"]
                )
            )

            top5_data = get_top5_analysis(
                df,
                column
            )

            if top5_data is not None and not top5_data.empty:

                table_data = [

                    [str(c) for c in top5_data.columns]

                ]

                for _, row in top5_data.iterrows():

                    table_data.append([
                        safe_text(value)
                        for value in row.tolist()
                    ])

                story.append(
                    create_pdf_table(table_data)
                )

                story.append(Spacer(1, 10))

                try:

                    fig = create_top5_chart(
                        df,
                        column
                    )

                    add_chart(
                        story,
                        fig,
                        styles["normal"]
                    )

                except Exception:

                    story.append(
                        Paragraph(
                            "Top 5 chart could not be generated.",
                            styles["normal"]
                        )
                    )

    # =====================================
    # 3. CATEGORICAL ANALYSIS
    # =====================================

    if "Categorical Analysis" in selected:

        story.append(
            Paragraph(
                "3. Categorical Analysis",
                styles["section"]
            )
        )

        for column in analysis_config.get(
            "selected_categories", []
        ):

            if column not in df.columns:
                continue

            story.append(
                Paragraph(
                    f"Distribution of {escape(str(column))}",
                    styles["chart_title"]
                )
            )

            try:

                fig = create_bar_chart(
                    df,
                    column
                )

                add_chart(
                    story,
                    fig,
                    styles["normal"]
                )

            except Exception:

                story.append(
                    Paragraph(
                        "Could not generate categorical chart.",
                        styles["normal"]
                    )
                )

    # =====================================
    # 4. NUMERICAL ANALYSIS
    # =====================================

    if "Numerical Analysis" in selected:

        story.append(
            Paragraph(
                "4. Numerical Analysis",
                styles["section"]
            )
        )

        for column in analysis_config.get(
            "selected_numerics", []
        ):

            if column not in df.columns:
                continue

            story.append(
                Paragraph(
                    f"Distribution of {escape(str(column))}",
                    styles["chart_title"]
                )
            )

            try:

                fig = create_histogram(
                    df,
                    column
                )

                add_chart(
                    story,
                    fig,
                    styles["normal"]
                )

            except Exception:

                story.append(
                    Paragraph(
                        "Could not generate numerical chart.",
                        styles["normal"]
                    )
                )

    # =====================================
    # 5. STATISTICAL ANALYSIS
    # =====================================

    if "Statistical Analysis" in selected:

        story.append(
            Paragraph(
                "5. Statistical Analysis",
                styles["section"]
            )
        )

        statistics = get_statistical_summary(df)

        if statistics is not None and not statistics.empty:

            table_data = [

                ["Column"] + [
                    str(c) for c in statistics.columns
                ]

            ]

            for column, row in statistics.iterrows():

                table_data.append(

                    [str(column)] + [

                        (
                            f"{v:.2f}"
                            if pd.notna(v)
                            else "-"
                        )

                        for v in row.tolist()

                    ]

                )

            story.append(
                create_wide_table(table_data)
            )

        else:

            story.append(
                Paragraph(
                    "No numerical columns available.",
                    styles["normal"]
                )
            )

    # =====================================
    # 6. CORRELATION ANALYSIS
    # =====================================

    if "Correlation Analysis" in selected:

        story.append(
            Paragraph(
                "6. Correlation Analysis",
                styles["section"]
            )
        )

        correlation = get_correlation_matrix(df)

        if correlation is not None and not correlation.empty:

            table_data = [

                ["Column"] + [
                    str(c) for c in correlation.columns
                ]

            ]

            for column, row in correlation.iterrows():

                table_data.append(

                    [str(column)] + [

                        (
                            f"{v:.2f}"
                            if pd.notna(v)
                            else "-"
                        )

                        for v in row.tolist()

                    ]

                )

            story.append(
                create_wide_table(table_data)
            )

            story.append(Spacer(1, 10))

            try:

                fig = create_correlation_chart(df)

                add_chart(
                    story,
                    fig,
                    styles["normal"]
                )

            except Exception:

                story.append(
                    Paragraph(
                        "Could not generate correlation chart.",
                        styles["normal"]
                    )
                )

            x = analysis_config.get("x_column")

            y = analysis_config.get("y_column")

            if (
                x and y
                and x in df.columns
                and y in df.columns
                and x != y
            ):

                try:

                    story.append(
                        Paragraph(
                            f"{escape(str(x))} vs {escape(str(y))}",
                            styles["chart_title"]
                        )
                    )

                    fig = create_scatter_chart(
                        df,
                        x,
                        y
                    )

                    add_chart(
                        story,
                        fig,
                        styles["normal"]
                    )

                except Exception:

                    pass

        else:

            story.append(
                Paragraph(
                    "At least two numerical columns are required.",
                    styles["normal"]
                )
            )

    # =====================================
    # 7. OUTLIER ANALYSIS
    # =====================================

    if "Outlier Analysis" in selected:

        story.append(
            Paragraph(
                "7. Outlier Analysis",
                styles["section"]
            )
        )

        outlier_results = detect_outliers(df)

        chosen_columns = analysis_config.get(
            "outlier_columns", []
        )

        if (
            outlier_results is not None
            and not outlier_results.empty
        ):

            if "Column Name" in outlier_results.columns:

                filtered = outlier_results[
                    outlier_results["Column Name"].isin(
                        chosen_columns
                    )
                ]

            else:

                filtered = outlier_results

            if not filtered.empty:

                table_data = [

                    [str(c) for c in filtered.columns]

                ]

                for _, row in filtered.iterrows():

                    table_data.append([

                        safe_text(value)
                        for value in row.tolist()

                    ])

                story.append(
                    create_pdf_table(table_data)
                )

            else:

                story.append(
                    Paragraph(
                        "No outliers found in the selected columns.",
                        styles["normal"]
                    )
                )

        else:

            story.append(
                Paragraph(
                    "No outlier results available.",
                    styles["normal"]
                )
            )

        # Box plots

        for column in chosen_columns:

            if column not in df.columns:
                continue

            try:

                story.append(
                    Paragraph(
                        f"Box Plot: {escape(str(column))}",
                        styles["chart_title"]
                    )
                )

                fig = create_box_plot(
                    df,
                    column
                )

                add_chart(
                    story,
                    fig,
                    styles["normal"]
                )

            except Exception:

                pass

        story.append(
            Paragraph(
                "<b>Note:</b> Outliers are unusual values "
                "identified using the IQR method. "
                "They are not necessarily errors.",
                styles["small"]
            )
        )

    # =====================================
    # 8. MISSING VALUES ANALYSIS
    # =====================================

    if "Missing Values Analysis" in selected:

        story.append(
            Paragraph(
                "8. Missing Values Analysis",
                styles["section"]
            )
        )

        missing_info = check_missing_values(df)

        missing_data = [

            [
                "Column Name",
                "Missing Values",
                "Percentage"
            ]

        ]

        if missing_info is not None and not missing_info.empty:

            for _, row in missing_info.iterrows():

                missing_data.append([

                    safe_text(row["Column Name"]),

                    safe_text(row["Missing Values"]),

                    f"{float(row['Missing Percentage']):.2f}%"

                ])

        else:

            missing_data.append([

                "No missing values",

                "0",

                "0.00%"

            ])

        story.append(
            create_pdf_table(
                missing_data,
                [7 * cm, 4 * cm, 4 * cm]
            )
        )

        story.append(Spacer(1, 10))

        story.append(
            Paragraph(
                "Missing values represent empty or unavailable "
                "data entries in the dataset.",
                styles["small"]
            )
        )

    # =====================================
    # REPORT END
    # =====================================

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "End of Report",
            ParagraphStyle(
                "EndReport",
                fontName="Helvetica-Bold",
                fontSize=12,
                textColor=DARK_GREEN,
                alignment=TA_CENTER
            )
        )
    )

    # =====================================
    # BUILD PDF
    # =====================================

    document.build(

        story,

        onFirstPage=add_page_number,

        onLaterPages=add_page_number

    )

    buffer.seek(0)

    return buffer.getvalue()