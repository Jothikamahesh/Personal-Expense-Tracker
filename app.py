
import streamlit as st
import pandas as pd
import os
from datetime import date, datetime

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# ---------------- CUSTOM CSS DESIGN ----------------

st.markdown("""
<style>
    .stApp {
        background-color: #f5f7fb;
    }

    [data-testid="stSidebar"] {
        background-color: #172554;
    }

    [data-testid="stSidebar"] * {
        color: white;
    }

    .main-title {
        font-size: 34px;
        font-weight: 800;
        color: #172554;
        margin-bottom: 5px;
    }

    .sub-title {
        color: #64748b;
        font-size: 15px;
        margin-bottom: 25px;
    }

    [data-testid="stMetric"] {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }

    [data-testid="stMetricLabel"] {
        color: #64748b;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #172554;
        font-weight: 800;
    }

    div.stButton > button {
        background-color: #2563eb;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 8px 18px;
        font-weight: 600;
    }

    div.stButton > button:hover {
        background-color: #1d4ed8;
        color: white;
    }

    div[data-testid="stDownloadButton"] button {
        background-color: #15803d;
        color: white;
        border-radius: 8px;
        border: none;
        font-weight: 600;
    }

    h1, h2, h3 {
        color: #172554;
    }

    hr {
        border-color: #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">💰 Personal Expense Tracker</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">Manage your money. Track your spending. Plan your savings.</div>',
    unsafe_allow_html=True
)

FILE_NAME = "transactions.csv"
BUDGET_FILE = "budgets.csv"

COLUMNS = ["Type", "Amount", "Category", "Description", "Date"]


# ---------------- SAVE AND LOAD DATA ----------------

def save_data():
    pd.DataFrame(
        st.session_state.transactions,
        columns=COLUMNS
    ).to_csv(FILE_NAME, index=False)


def save_budgets():
    budget_data = [
        {"Month": month, "Budget": amount}
        for month, amount in st.session_state.budgets.items()
    ]

    pd.DataFrame(
        budget_data,
        columns=["Month", "Budget"]
    ).to_csv(BUDGET_FILE, index=False)


if "transactions" not in st.session_state:
    if os.path.exists(FILE_NAME):
        try:
            saved_df = pd.read_csv(FILE_NAME)

            for column in COLUMNS:
                if column not in saved_df.columns:
                    saved_df[column] = None

            st.session_state.transactions = saved_df[COLUMNS].to_dict("records")

        except Exception:
            st.session_state.transactions = []
    else:
        st.session_state.transactions = []


if "budgets" not in st.session_state:
    st.session_state.budgets = {}

    if os.path.exists(BUDGET_FILE):
        try:
            budget_df = pd.read_csv(BUDGET_FILE)

            for _, row in budget_df.iterrows():
                st.session_state.budgets[str(row["Month"])] = float(row["Budget"])

        except Exception:
            st.session_state.budgets = {}


# ---------------- PREPARE DATA ----------------

df = pd.DataFrame(
    st.session_state.transactions,
    columns=COLUMNS
)

if not df.empty:
    df["Amount"] = pd.to_numeric(
        df["Amount"], errors="coerce"
    ).fillna(0)

    df["Date"] = pd.to_datetime(
        df["Date"], errors="coerce"
    )

    df = df.reset_index(drop=True)
    df["Record ID"] = df.index

else:
    df["Amount"] = pd.Series(dtype="float")
    df["Date"] = pd.Series(dtype="datetime64[ns]")
    df["Record ID"] = pd.Series(dtype="int")


total_income = df.loc[
    df["Type"] == "Income", "Amount"
].sum()

total_expenses = df.loc[
    df["Type"] == "Expense", "Amount"
].sum()

balance = total_income - total_expenses


# ---------------- SIDEBAR ----------------

st.sidebar.markdown("## 💰 Money Manager")
st.sidebar.caption("PERSONAL FINANCE DASHBOARD")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Add Transaction",
        "Transaction History",
        "Analysis",
        "Monthly Budget"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Personal Expense Tracker")


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.header("📊 Dashboard")
    st.caption("Your financial overview at a glance.")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "💚 Total Income",
        f"₹{total_income:,.2f}"
    )

    col2.metric(
        "🔴 Total Expenses",
        f"₹{total_expenses:,.2f}"
    )

    col3.metric(
        "💙 Remaining Balance",
        f"₹{balance:,.2f}"
    )

    st.divider()

    st.subheader("Income vs Expenses")

    if not df.empty:

        chart_data = pd.DataFrame({
            "Amount": [total_income, total_expenses]
        }, index=["Income", "Expenses"])

        st.bar_chart(chart_data)

        st.subheader("🕒 Recent Transactions")

        st.dataframe(
            df[COLUMNS].tail(5),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No transactions available. Add your first transaction!")


# ---------------- ADD TRANSACTION ----------------

elif page == "Add Transaction":

    st.header("➕ Add New Transaction")
    st.caption("Record your income or expenses.")

    with st.container(border=True):

        transaction_type = st.selectbox(
            "Transaction Type",
            ["Income", "Expense"]
        )

        amount = st.number_input(
            "Amount (₹)",
            min_value=0.0,
            step=100.0
        )

        if transaction_type == "Income":
            categories = [
                "Salary", "Business", "Gift", "Other"
            ]
        else:
            categories = [
                "Food", "Health", "Education",
                "Travel", "Shopping", "Bills", "Other"
            ]

        category = st.selectbox(
            "Category",
            categories
        )

        description = st.text_input("Description")

        transaction_date = st.date_input(
            "Date",
            value=date.today()
        )

        if st.button("💾 Save Transaction"):

            if amount <= 0:
                st.error("Please enter an amount greater than zero.")

            else:
                new_transaction = {
                    "Type": transaction_type,
                    "Amount": amount,
                    "Category": category,
                    "Description": description,
                    "Date": transaction_date
                }

                st.session_state.transactions.append(
                    new_transaction
                )

                save_data()

                st.success("Transaction saved successfully!")
                st.rerun()


# ---------------- TRANSACTION HISTORY ----------------

elif page == "Transaction History":

    st.header("📜 Transaction History")
    st.caption("Search, filter, download and manage your transactions.")

    if not df.empty:

        search = st.text_input("🔍 Search by Description")

        type_filter = st.selectbox(
            "Filter by Type",
            ["All", "Income", "Expense"]
        )

        filtered_df = df.copy()

        if search:
            filtered_df = filtered_df[
                filtered_df["Description"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        if type_filter != "All":
            filtered_df = filtered_df[
                filtered_df["Type"] == type_filter
            ]

        valid_dates = df["Date"].dropna()

        if not valid_dates.empty:

            st.subheader("📅 Filter by Date")

            min_date = valid_dates.min().date()
            max_date = valid_dates.max().date()

            start_date = st.date_input(
                "Start Date",
                value=min_date,
                key="history_start"
            )

            end_date = st.date_input(
                "End Date",
                value=max_date,
                key="history_end"
            )

            if start_date > end_date:
                st.error("Start Date cannot be after End Date.")
                filtered_df = filtered_df.iloc[0:0]

            else:
                filtered_df = filtered_df[
                    filtered_df["Date"].notna()
                    & (filtered_df["Date"].dt.date >= start_date)
                    & (filtered_df["Date"].dt.date <= end_date)
                ]

        st.subheader("Transaction Records")

        st.dataframe(
            filtered_df[COLUMNS],
            use_container_width=True,
            hide_index=True
        )

        st.write("Total Records:", len(filtered_df))

        csv_data = filtered_df[COLUMNS].to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "📥 Download Filtered Transactions",
            data=csv_data,
            file_name="filtered_transactions.csv",
            mime="text/csv"
        )

        st.divider()
        st.subheader("🗑️ Delete Transaction")

        record_options = {
            f'{row["Type"]} - ₹{row["Amount"]:.2f} - {row["Description"]} - {row["Date"].strftime("%d-%m-%Y") if pd.notna(row["Date"]) else "No date"}':
            int(row["Record ID"])
            for _, row in df.iterrows()
        }

        selected_record = st.selectbox(
            "Select a transaction to delete",
            list(record_options.keys())
        )

        if st.button("Delete Selected Transaction"):

            record_id = record_options[selected_record]

            st.session_state.transactions.pop(record_id)

            save_data()

            st.success("Transaction deleted successfully!")
            st.rerun()

    else:
        st.info("No transaction history available.")


# ---------------- ANALYSIS ----------------

elif page == "Analysis":

    st.header("📈 Financial Analysis")
    st.caption("Understand your spending and monthly savings.")

    if not df.empty:

        valid_df = df.dropna(subset=["Date"]).copy()

        if not valid_df.empty:

            valid_df["Month"] = (
                valid_df["Date"].dt.to_period("M").astype(str)
            )

            st.subheader("Expenses by Category")

            expense_df = valid_df[
                valid_df["Type"] == "Expense"
            ]

            if not expense_df.empty:

                category_summary = expense_df.groupby(
                    "Category"
                )["Amount"].sum()

                st.bar_chart(category_summary)

            else:
                st.info("No expense transactions available.")

            st.subheader("Monthly Income vs Expenses")

            monthly_summary = valid_df.pivot_table(
                index="Month",
                columns="Type",
                values="Amount",
                aggfunc="sum",
                fill_value=0
            )

            st.line_chart(monthly_summary)

            st.subheader("Monthly Savings Summary")

            monthly_summary["Savings"] = (
                monthly_summary.get("Income", 0)
                - monthly_summary.get("Expense", 0)
            )

            st.dataframe(
                monthly_summary,
                use_container_width=True
            )

            st.subheader("Category Summary")

            if not expense_df.empty:

                category_table = expense_df.groupby(
                    "Category"
                )["Amount"].sum().reset_index()

                category_table.columns = [
                    "Category", "Total Expense"
                ]

                st.dataframe(
                    category_table,
                    use_container_width=True,
                    hide_index=True
                )

            # -------- MONTHLY REPORT DOWNLOAD --------

            st.divider()
            st.subheader("📥 Download Monthly Report")

            available_months = sorted(
                valid_df["Month"].unique(),
                reverse=True
            )

            selected_month = st.selectbox(
                "Select Month",
                available_months
            )

            monthly_report = valid_df[
                valid_df["Month"] == selected_month
            ].copy()

            monthly_income = monthly_report.loc[
                monthly_report["Type"] == "Income",
                "Amount"
            ].sum()

            monthly_expenses = monthly_report.loc[
                monthly_report["Type"] == "Expense",
                "Amount"
            ].sum()

            monthly_savings = (
                monthly_income - monthly_expenses
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Monthly Income",
                f"₹{monthly_income:,.2f}"
            )

            col2.metric(
                "Monthly Expenses",
                f"₹{monthly_expenses:,.2f}"
            )

            col3.metric(
                "Monthly Savings",
                f"₹{monthly_savings:,.2f}"
            )

            st.dataframe(
                monthly_report[COLUMNS],
                use_container_width=True,
                hide_index=True
            )

            report_csv = monthly_report[COLUMNS].to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "📥 Download Monthly Report",
                data=report_csv,
                file_name=f"monthly_report_{selected_month}.csv",
                mime="text/csv"
            )

        else:
            st.info("No valid transaction dates available for analysis.")

    else:
        st.info("Add transactions to view financial analysis.")


# ---------------- MONTHLY BUDGET ----------------

elif page == "Monthly Budget":

    st.header("💵 Monthly Budget")
    st.caption("Set your spending limit and monitor your expenses.")

    current_month = datetime.now().strftime("%Y-%m")

    current_budget = st.session_state.budgets.get(
        current_month, 0.0
    )

    with st.container(border=True):

        new_budget = st.number_input(
            "Set Monthly Budget (₹)",
            min_value=0.0,
            value=float(current_budget),
            step=500.0
        )

        if st.button("💾 Save Budget"):

            st.session_state.budgets[current_month] = new_budget

            save_budgets()

            st.success("Monthly budget saved successfully!")
            st.rerun()

    current_month_expenses = 0.0

    if not df.empty:

        current_month_df = df[
            (df["Type"] == "Expense")
            & (df["Date"].dt.strftime("%Y-%m") == current_month)
        ]

        current_month_expenses = current_month_df[
            "Amount"
        ].sum()

    remaining_budget = (
        current_budget - current_month_expenses
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Monthly Budget",
        f"₹{current_budget:,.2f}"
    )

    col2.metric(
        "Expenses",
        f"₹{current_month_expenses:,.2f}"
    )

    col3.metric(
        "Remaining Budget",
        f"₹{remaining_budget:,.2f}"
    )

    if current_budget > 0:

        progress = min(
            current_month_expenses / current_budget,
            1.0
        )

        st.subheader("Budget Usage")

        st.progress(progress)

        usage_percentage = (
            current_month_expenses / current_budget
        ) * 100

        st.write(
            f"Budget Used: {usage_percentage:.1f}%"
        )

        if usage_percentage >= 100:
            st.error(
                "⚠️ Your monthly budget has been exceeded!"
            )

        elif usage_percentage >= 90:
            st.warning(
                "⚠️ Critical! You are close to your budget limit."
            )

        elif usage_percentage >= 75:
            st.warning(
                "You have used more than 75% of your budget."
            )

        else:
            st.success(
                "You are within your monthly budget."
            )

    else:
        st.info(
            "Set your monthly budget to track your expenses."
        )
