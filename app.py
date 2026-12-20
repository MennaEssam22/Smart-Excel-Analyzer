
import streamlit as st
import extra_streamlit_components as stx
import uuid
from datetime import datetime, timedelta
import pandas as pd

from auth import (
    register,
    login,
    logout,
    is_logged_in,
    get_user,
    claim_free_trial,
    has_used_free_trial
)

from assistant import answer_question

from analyzer import (
    load_data,
    get_data_summary,
    get_data_preview,
    get_column_info
)

from data_quality import (
    check_missing_values,
    check_duplicates,
    get_data_quality_report
)

from report import create_pdf_report

from outliers import detect_outliers
from smart_suggestions import generate_suggestions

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
# Page Configuration
# =====================================

st.set_page_config(
    page_title="Smart Excel Analyzer",
    page_icon="📊",
    layout="wide"
)

# Browser cookie manager
cookie_manager = stx.CookieManager()

device_id = cookie_manager.get(cookie="smart_excel_device_id")

if not device_id:
    device_id = str(uuid.uuid4())

    cookie_manager.set(
        cookie="smart_excel_device_id",
        val=device_id,
        expires_at=datetime.now() + timedelta(days=365),
        key="save_device_id"
    )
# =====================================
# Custom CSS
# =====================================

st.markdown(
    """
    <style>
    .stApp {
        background-color: #f4f7fb;
        color: #18243a;
    }

    [data-testid="stSidebar"] {
        background-color: #14213d;
    }

    [data-testid="stSidebar"] * {
        color: #f4f7fb;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: 8px 10px;
        border-radius: 8px;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background-color: #263858;
    }

    h1, h2, h3 {
        color: #172b4d;
        font-weight: 700;
    }

    [data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e6ebf2;
        padding: 18px;
        border-radius: 12px;
        box-shadow: 0 3px 12px rgba(20, 40, 75, 0.06);
    }

    [data-testid="stDataFrame"] {
        background-color: #ffffff;
        border: 1px solid #e6ebf2;
        border-radius: 10px;
    }

    .stButton > button, .stDownloadButton > button {
        background-color: #315caa;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 600;
    }

    .stButton > button:hover, .stDownloadButton > button:hover {
        background-color: #244985;
        color: white;
    }

    hr {
        border-color: #e3e9f2;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# =====================================
# Sidebar
# =====================================

st.sidebar.title("📊 Smart Excel Analyzer")

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "📊 Dashboard",
        "📤 Upload Data",
        "📋 Data Overview",
        "🧹 Data Quality",
        "📈 Outlier Detection",
        "📉 Visual Analytics",
        "💡 Smart Suggestions",
        "🤖 AI Assistant",
        "🔐 Login",
        "📝 Register",
        "📄 Download Report"
    ],
    label_visibility="visible"
)

st.sidebar.markdown("---")




# =====================================
# Get Data from Session State
# =====================================

df = st.session_state.get("data")

# =====================================
# Main Application
# =====================================

st.markdown(
    """
    <div style="
        background: linear-gradient(120deg, #172b4d, #315caa);
        padding: 28px 32px;
        border-radius: 16px;
        margin-bottom: 22px;
    ">
        <h1 style="color: white; margin: 0 0 8px 0;">
            Smart Excel Analyzer
        </h1>
        <p style="color: #e8efff; margin: 0; font-size: 16px;">
            Turn spreadsheets into clear insights. Explore data quality,
            discover patterns, visualize results, and generate reports.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================
# Check Dataset Availability
# =====================================

# Allow these pages to open even when no dataset is uploaded
if df is None and page not in [
    "📤 Upload Data",
    "🔐 Login",
    "📝 Register"
]:

    st.markdown(
        """
        <div style="
            background: white;
            border: 1px solid #e6ebf2;
            border-radius: 14px;
            padding: 24px;
            margin-bottom: 18px;
        ">
            <h2 style="margin-top: 0;">Start analyzing your data</h2>
            <p style="margin-bottom: 0;">
                Upload an Excel or CSV file using the uploader in the
                left sidebar. Your dashboard and analysis tools will
                become available after the file is loaded.
            </p>
        </div>
        <h3>What you can do</h3>
        """,
        unsafe_allow_html=True
    )

    feature_cols = st.columns(3)
    feature_items = [
        ("Data overview", "Explore rows, columns, data types, and statistics."),
        ("Data quality", "Find missing values, duplicates, and outliers."),
        ("Insights and reports", "Create charts, view suggestions, and export a PDF.")
    ]

    for feature_col, item in zip(feature_cols, feature_items):
        with feature_col:
            st.markdown(
                f"""
                <div style="
                    background: white;
                    border: 1px solid #e6ebf2;
                    border-radius: 12px;
                    padding: 18px;
                    min-height: 125px;
                ">
                    <h3 style="margin-top: 0;">{item[0]}</h3>
                    <p style="margin-bottom: 0;">{item[1]}</p>
                </div>
                """,
                unsafe_allow_html=True
            )


else:

    # =====================================
    # Dashboard
    # =====================================

    if page == "📊 Dashboard":

        st.header("📊 Dashboard")

        st.write(
            "Here is a quick overview of your uploaded dataset."
        )

        summary = get_data_summary(df)

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Rows",
                summary["total_rows"]
            )

        with col2:
            st.metric(
                "Total Columns",
                summary["total_columns"]
            )

        with col3:
            st.metric(
                "Missing Values",
                summary["missing_values"]
            )

        with col4:
            st.metric(
                "Duplicate Rows",
                summary["duplicate_rows"]
            )

        st.markdown("---")

        st.subheader("Dataset Preview")

        st.dataframe(
            get_data_preview(df),
            use_container_width=True
        )

        st.markdown("---")

        st.subheader("Dataset Information")

        st.write(
            f"**Uploaded File:** "
            f"{st.session_state.get('file_name', 'Unknown')}"
        )

        st.write(
            f"**Memory Usage:** "
            f"{summary['memory_usage']} KB"
        )

    
    # =====================================
    # Upload Data
    # =====================================

    elif page == "📤 Upload Data":
        st.header("📁 Upload Your Dataset")

        st.write(
            "Upload your Excel or CSV file "
            "to start analyzing your data."
        )

        st.markdown("---")

        # Show the current uploaded dataset
        if df is not None:

            st.success(
                f"Current file: "
                f"{st.session_state.get('file_name', 'Unknown')}"
            )

            st.subheader("Uploaded Data Preview")

            st.dataframe(
                get_data_preview(df),
                use_container_width=True
            )

            st.info(
                "You can continue analyzing your current dataset."
            )

        else:

            # Allow uploading without login
            uploaded_file = st.file_uploader(
                "Choose Your Excel or CSV File",
                type=["xlsx", "xls", "csv"],
                key="main_data_uploader"
            )

            if uploaded_file is not None:

                try:

                    new_df = load_data(uploaded_file)

                    st.session_state["data"] = new_df
                    st.session_state["file_name"] = uploaded_file.name

                    st.session_state.pop(
                        "generated_pdf",
                        None
                    )

                    st.success(
                        f"Successfully uploaded: {uploaded_file.name}"
                    )

                    st.subheader("Dataset Preview")

                    st.dataframe(
                        get_data_preview(new_df),
                        use_container_width=True
                    )

                except Exception as e:

                    st.error(
                        f"Error loading file: {e}"
                    )

            else:

                st.info(
                    "Please upload an Excel or CSV file to continue."
                )
            st.markdown("---")

            st.subheader("Firestore Connection Test")

            if st.button("Test Firestore Connection"):

              from auth import test_firestore

              test_firestore()
    # =====================================
    # Data Overview
    # =====================================

    elif page == "📋 Data Overview":

        st.header("Data Overview")

        st.write(
            "Explore the structure and details "
            "of your dataset."
        )

        st.subheader("Dataset Preview")

        st.dataframe(
            get_data_preview(df, rows=20),
            use_container_width=True
        )

        st.markdown("---")

        st.subheader("Column Information")

        column_info = get_column_info(df)

        st.dataframe(
            column_info,
            use_container_width=True
        )

        st.markdown("---")

        st.subheader("Statistical Summary")

        st.dataframe(
            df.describe(include="all"),
            use_container_width=True
        )


    # =====================================
    # Data Quality
    # =====================================

    elif page == "🧹 Data Quality":

        st.header("Data Quality")

        st.write(
            "Check the quality of your dataset "
            "by identifying missing values and duplicates."
        )

        quality_report = get_data_quality_report(df)

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Total Missing Values",
                quality_report["Total Missing Values"]
            )

        with col2:

            st.metric(
                "Total Duplicate Rows",
                quality_report["Total Duplicate Rows"]
            )

        st.markdown("---")

        st.subheader("Missing Values Details")

        missing_info = check_missing_values(df)

        missing_info["Missing Percentage"] = (
            missing_info["Missing Percentage"].map(
                lambda x: f"{x:.2f}%"
            )
        )

        st.dataframe(
            missing_info,
            use_container_width=True
        )

        st.markdown("---")

        st.subheader("Duplicate Records")

        duplicate_count = check_duplicates(df)

        if duplicate_count > 0:

            st.warning(
                f"Found {duplicate_count} duplicate rows."
            )

        else:

            st.success(
                "No exact duplicate rows found."
            )


    # =====================================
    # Outlier Detection
    # =====================================

    elif page == "📈 Outlier Detection":

        st.header("Outlier Detection")

        st.write(
            "Detect unusual values in numerical columns "
            "using the IQR method."
        )

        outlier_results = detect_outliers(df)

        st.subheader("Outlier Detection Summary")

        if outlier_results.empty:

            st.info(
                "No numerical columns available for outlier detection."
            )

        else:

            st.dataframe(
                outlier_results,
                use_container_width=True
            )

            st.markdown("---")

            st.subheader("Outlier Details")

            numerical_columns = df.select_dtypes(
                include="number"
            ).columns

            for column in numerical_columns:

                Q1 = df[column].quantile(0.25)
                Q3 = df[column].quantile(0.75)

                IQR = Q3 - Q1

                lower_bound = Q1 - (1.5 * IQR)
                upper_bound = Q3 + (1.5 * IQR)

                outliers_data = df[
                    (df[column] < lower_bound) |
                    (df[column] > upper_bound)
                ]

                if not outliers_data.empty:

                    st.write(f"Outliers in: {column}")

                    st.dataframe(
                        outliers_data,
                        use_container_width=True
                    )

                else:

                    st.success(
                        f"No outliers found in {column}."
                    )

         # =====================================
    # Visual Analytics
    # =====================================

    elif page == "📉 Visual Analytics":

        st.header("📉 Smart Data Analytics")

        st.write(
            "Explore your dataset using automatic or manual analysis."
        )

        st.markdown("---")

        analysis_mode = st.radio(
            "Choose Analysis Mode",
            ["Automatic Analysis", "Manual Analysis"],
            horizontal=True
        )

        numeric_columns = get_numeric_columns(df)
        categorical_columns = get_categorical_columns(df)

        analysis_options = [
            "Data Summary",
            "Top 5 Analysis",
            "Categorical Analysis",
            "Numerical Analysis",
            "Statistical Analysis",
            "Correlation Analysis",
            "Outlier Analysis",
            "Missing Values Analysis"
        ]

        all_columns = list(df.columns)

        top5_column = None
        selected_analyses = []
        selected_categories = []
        selected_numerics = []
        outlier_columns = []
        x_column = None
        y_column = None

        # =====================================
        # Automatic Analysis
        # =====================================

        if analysis_mode == "Automatic Analysis":

            st.info(
                "The system will automatically select "
                "the appropriate analyses for your dataset."
            )

            selected_analyses = analysis_options

            selected_categories = categorical_columns
            selected_numerics = numeric_columns

            if categorical_columns:
                top5_column = categorical_columns[0]
            elif numeric_columns:
                top5_column = numeric_columns[0]

            if len(numeric_columns) >= 2:
                x_column = numeric_columns[0]
                y_column = numeric_columns[1]

            outlier_columns = numeric_columns

        # =====================================
        # Manual Analysis
        # =====================================

        else:

            st.subheader("Select Your Analyses")

            selected_analyses = st.multiselect(
                "Choose the analyses you need",
                analysis_options,
                default=["Data Summary", "Top 5 Analysis"]
            )

            if "Top 5 Analysis" in selected_analyses:

                if all_columns:

                    top5_column = st.selectbox(
                        "Select column for Top 5 Analysis",
                        all_columns
                    )

            if "Categorical Analysis" in selected_analyses:

                if categorical_columns:

                    selected_categories = st.multiselect(
                        "Select categorical columns",
                        categorical_columns,
                        default=categorical_columns[:5]
                    )

                else:
                    st.warning("No categorical columns found.")

            if "Numerical Analysis" in selected_analyses:

                if numeric_columns:

                    selected_numerics = st.multiselect(
                        "Select numerical columns",
                        numeric_columns,
                        default=numeric_columns[:5]
                    )

                else:
                    st.warning("No numerical columns found.")

            if "Correlation Analysis" in selected_analyses:

                if len(numeric_columns) >= 2:

                    col1, col2 = st.columns(2)

                    with col1:
                        x_column = st.selectbox(
                            "X-axis column",
                            numeric_columns
                        )

                    with col2:
                        y_column = st.selectbox(
                            "Y-axis column",
                            numeric_columns,
                            index=1
                        )

                else:
                    st.warning(
                        "Correlation analysis requires at least "
                        "two numerical columns."
                    )

            if "Outlier Analysis" in selected_analyses:

                if numeric_columns:

                    outlier_columns = st.multiselect(
                        "Select columns for outlier detection",
                        numeric_columns,
                        default=numeric_columns[:5]
                    )

                else:
                    st.warning("No numerical columns available.")

        st.markdown("---")

        # =====================================
        # Run Analysis
        # =====================================

        if st.button("🚀 Run Analysis", use_container_width=True):

            config = {
                "mode": analysis_mode,
                "selected_analyses": list(selected_analyses),
                "selected_categories": list(selected_categories),
                "selected_numerics": list(selected_numerics),
                "top5_column": top5_column,
                "x_column": x_column,
                "y_column": y_column,
                "outlier_columns": list(outlier_columns)
            }

            st.session_state["analysis_config"] = config
            st.session_state["analysis_completed"] = True

            st.session_state.pop("generated_pdf", None)

        # =====================================
        # Display Analysis Results
        # =====================================

        if st.session_state.get("analysis_completed", False):

            config = st.session_state.get("analysis_config", {})

            selected_analyses = config.get(
                "selected_analyses", []
            )

            st.markdown("---")
            st.header("📊 Analysis Results")

            # Data Summary

            if "Data Summary" in selected_analyses:

                st.subheader("Dataset Summary")

                summary = get_data_summary(df)

                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("Rows", summary["total_rows"])

                with col2:
                    st.metric("Columns", summary["total_columns"])

                with col3:
                    st.metric("Missing Values", summary["missing_values"])

                with col4:
                    st.metric("Duplicate Rows", summary["duplicate_rows"])

            # Top 5 Analysis

            if "Top 5 Analysis" in selected_analyses:

                column = config.get("top5_column")

                if column and column in df.columns:

                    st.subheader(f"🏆 Top 5: {column}")

                    top5_data = get_top5_analysis(df, column)

                    st.dataframe(
                        top5_data,
                        use_container_width=True
                    )

                    fig = create_top5_chart(df, column)

                    if fig is not None:
                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

            # Categorical Analysis

            if "Categorical Analysis" in selected_analyses:

                st.subheader("📊 Categorical Analysis")

                for column in config.get("selected_categories", []):

                    if column in df.columns:

                        st.write(f"Distribution of {column}")

                        fig = create_bar_chart(df, column)

                        if fig is not None:
                            st.plotly_chart(
                                fig,
                                use_container_width=True
                            )

            # Numerical Analysis

            if "Numerical Analysis" in selected_analyses:

                st.subheader("📈 Numerical Analysis")

                for column in config.get("selected_numerics", []):

                    if column in df.columns:

                        st.write(f"Distribution of {column}")

                        fig = create_histogram(df, column)

                        if fig is not None:
                            st.plotly_chart(
                                fig,
                                use_container_width=True
                            )

            # Statistical Analysis

            if "Statistical Analysis" in selected_analyses:

                st.subheader("📋 Statistical Analysis")

                statistics = get_statistical_summary(df)

                if statistics is not None:
                    st.dataframe(
                        statistics,
                        use_container_width=True
                    )

            # Correlation Analysis

            if "Correlation Analysis" in selected_analyses:

                st.subheader("🔗 Correlation Analysis")

                correlation = get_correlation_matrix(df)

                if correlation is not None:
                    st.dataframe(
                        correlation,
                        use_container_width=True
                    )

                correlation_fig = create_correlation_chart(df)

                if correlation_fig is not None:
                    st.plotly_chart(
                        correlation_fig,
                        use_container_width=True
                    )

                x = config.get("x_column")
                y = config.get("y_column")

                if x and y and x in df.columns and y in df.columns:

                    scatter_fig = create_scatter_chart(df, x, y)

                    if scatter_fig is not None:
                        st.subheader(f"{x} vs {y}")

                        st.plotly_chart(
                            scatter_fig,
                            use_container_width=True
                        )

            # Outlier Analysis

            if "Outlier Analysis" in selected_analyses:

                st.subheader("⚠️ Outlier Analysis")

                outlier_results = detect_outliers(df)

                selected_outliers = config.get(
                    "outlier_columns", []
                )

                if not outlier_results.empty:

                    if "Column" in outlier_results.columns:
                        outlier_results = outlier_results[
                            outlier_results["Column"].isin(selected_outliers)
                        ]

                    st.dataframe(
                        outlier_results,
                        use_container_width=True
                    )

                for column in selected_outliers:

                    if column in df.columns:

                        fig = create_box_plot(df, column)

                        if fig is not None:

                            st.write(f"Outliers in {column}")

                            st.plotly_chart(
                                fig,
                                use_container_width=True
                            )

            # Missing Values Analysis

            if "Missing Values Analysis" in selected_analyses:

                st.subheader("🧹 Missing Values Analysis")

                missing_info = check_missing_values(df)

                st.dataframe(
                    missing_info,
                    use_container_width=True
                )
   
    # =====================================
    # Smart Suggestions
    # =====================================

    elif page == "💡 Smart Suggestions":

        st.header("Smart Suggestions")

        st.write(
            "Get automatic suggestions to improve your dataset."
        )

        suggestions = generate_suggestions(df)

        st.markdown("---")

        st.subheader("Recommended Actions")

        for suggestion in suggestions:

            st.info(
                f"💡 {suggestion}"
            )

          # =====================================
    # AI Assistant
    # =====================================

    elif page == "🤖 AI Assistant":

        st.header("🤖 AI Data Assistant")

        st.write(
            "Ask questions about your Excel dataset."
        )

        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.write(message["content"])

        user_question = st.chat_input(
            "Ask something about your data..."
        )

        if user_question:

            st.session_state.chat_history.append({
                "role": "user",
                "content": user_question
            })

            answer = answer_question(
                df,
                user_question
            )

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer
            })

            st.rerun()
     # =====================================
    # Login Page
    # =====================================

    elif page == "🔐 Login":

        st.header("🔐 Login")

        # Login Form

        with st.form("login_form"):

            email = st.text_input(
                "Email",
                key="login_email"
            )

            password = st.text_input(
                "Password",
                type="password",
                key="login_password"
            )

            submit_login = st.form_submit_button("Login")

            if submit_login:

                if login(email, password):

                    st.success("Login successful!")

                    st.rerun()
    
    # =====================================
    # Register Page
    # =====================================

    elif page == "📝 Register":

        # Display Register page title
        st.header("📝 Create New Account")

        # Create Registration form
        with st.form("register_form"):

            # Username input
            username = st.text_input(
                "Username",
                key="register_username"
            )

            # Email input
            email = st.text_input(
                "Email",
                key="register_email"
            )

            # Show or hide password
            show_password = st.checkbox(
                "Show password",
                key="register_show_password"
            )

            # Password input
            password = st.text_input(
                "Password",
                type="default" if show_password else "password",
                key="register_password"
            )

            # Confirm password input
            confirm = st.text_input(
                "Confirm Password",
                type="default" if show_password else "password",
                key="register_confirm"
            )

            # Create Account button
            submitted = st.form_submit_button("Create Account")

            # Validate registration information
            if submitted:

                if not username or not email or not password:
                    st.warning("Please complete all fields.")

                elif password != confirm:
                    st.error("Passwords do not match.")

                elif len(password) < 8:
                    st.warning("Password must contain at least 8 characters.")

                else:

                    # Send registration data to Firebase
                    response = register(username, email, password)

                    # Check registration result
                    if response and response.user:

                        st.success(
                            "Account created successfully! "
                            "Please verify your email if required."
                        )                
     # =====================================
    # Download Report
    # =====================================

    elif page == "📄 Download Report":

        st.header("Download Report")

        st.write(
            "Generate and download a PDF report "
            "containing your dataset analysis."
        )

        st.subheader("Report Preview")

        summary = get_data_summary(df)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Rows", summary["total_rows"])

        with col2:
            st.metric("Total Columns", summary["total_columns"])

        with col3:
            st.metric("Missing Values", summary["missing_values"])

        st.markdown("---")

        if st.button("Generate PDF Report"):

            try:
                with st.spinner("Generating your PDF report..."):

                    pdf_file = create_pdf_report(
                        df,
                        st.session_state.get("file_name", "Dataset"),
                        st.session_state.get("analysis_config")
                    )

                    if hasattr(pdf_file, "getvalue"):
                        pdf_file = pdf_file.getvalue()

                    st.session_state["generated_pdf"] = pdf_file

                st.success("PDF Report generated successfully!")

            except Exception as e:
                st.error(f"Error generating PDF: {e}")

        # PDF Download Section

        if "generated_pdf" in st.session_state:

            if is_logged_in():

                st.success("Your report is ready!")

                st.download_button(
                    label="📄 Download PDF Report",
                    data=st.session_state["generated_pdf"],
                    file_name="Smart_Excel_Analyzer_Report.pdf",
                    mime="application/pdf",
                    key="download_pdf_report"
                )

            else:

                st.warning(
                    "🔐 Please log in or create an account "
                    "to download your report."
                )

        else:

            st.info("Please click Generate PDF Report first.")   
# =====================================
# Footer
# =====================================

st.markdown(
    """
    <style>
    .developer-footer {
        text-align: center;
        padding: 20px 10px;
        margin-top: 45px;
        border-top: 1px solid rgba(128, 128, 128, 0.25);
    }

    .developer-footer .app-name {
        color: #16A34A;
        font-size: 14px;
        font-weight: 600;
        margin-bottom: 5px;
    }

    .developer-footer .developer-name {
        color: #F97316;
        font-weight: 600;
        font-size: 12px;
        margin: 0;
    }
    </style>

    <div class="developer-footer">
        <div class="app-name">Smart Excel Analyzer</div>
        <p class="developer-name">
            Developed by Menna Essam
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
