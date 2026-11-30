"""Transaction Tax Categorizer.

Reads a bank transaction CSV, sorts business expenses into tax deduction
categories using keyword rules, prints a summary, and exports a CSV and an Excel report.
"""

import os
import sys

import pandas as pd

# Rules target Schedule C business expenses. Specific vendor names and phrases
# prevent personal items (like Netflix or casual lunches) from false-matching.
CATEGORY_RULES = {
    "Advertising & Marketing": [
        "facebook ads",
        "google ads",
        "vistaprint",
        "business cards",
    ],
    "Office Supplies": [
        "staples",
        "office depot",
        "printer",
        "office chair",
    ],
    "Software & Subscriptions": [
        "adobe",
        "zoom",
        "microsoft 365",
    ],
    "Travel": [
        "delta",
        "southwest",
        "airline",
        "hilton",
        "marriott",
        "hotel",
        "uber",
    ],
    "Business Meals": [
        "client dinner",
        "coffee meeting",
    ],
    "Utilities & Internet": [
        "comcast",
        "duke energy",
        "at&t",
        "internet",
        "electric",
        "cell phone",
    ],
    "Vehicle & Gas": [
        "shell",
        "gas",
    ],
}

# Holds personal or ambiguous transactions so they can be reviewed manually
# instead of inflating legitimate deduction totals.
FALLBACK_CATEGORY = "Unassigned / Review"

REQUIRED_COLUMNS = {"date", "transaction type", "payee", "description", "amount"}


def load_transactions(path):
    """Read the CSV at `path` and exit cleanly if the file is missing or empty."""
    if not os.path.exists(path):
        print(f"Error: File '{path}' not found.")
        sys.exit(1)

    if os.path.getsize(path) == 0:
        print(f"Error: File '{path}' is empty.")
        sys.exit(1)

    # Catch files that contain only blank lines or whitespace, where file size > 0
    # but pandas still finds no columns or rows to parse.
    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        print(f"Error: File '{path}' contains no readable data.")
        sys.exit(1)

    if df.empty:
        print(f"Error: File '{path}' has headers but no transaction rows.")
        sys.exit(1)

    return df


def clean_transactions(df):
    """Filter to valid expenses and standardize text for keyword matching."""
    cleaned = df.copy()
    cleaned.columns = cleaned.columns.str.strip().str.lower()

    # Fail clearly if the CSV does not match the expected bank export schema.
    missing = []
    for col in REQUIRED_COLUMNS:
        if col not in cleaned.columns:
            missing.append(col)

    if missing:
        print(f"Error: CSV is missing required column(s): {', '.join(sorted(missing))}")
        sys.exit(1)

    # Exclude deposits/income early so they are never counted as tax deductions.
    cleaned["transaction type"] = cleaned["transaction type"].str.strip().str.lower()
    cleaned = cleaned[cleaned["transaction type"] == "expense"].copy()

    # Rows without a dollar amount cannot be totaled in the deduction summary.
    cleaned["amount"] = pd.to_numeric(cleaned["amount"], errors="coerce")
    cleaned = cleaned.dropna(subset=["amount"])

    # Convert outflows from negative bank values to positive deduction totals.
    cleaned["amount"] = cleaned["amount"].abs()

    # Replace missing text (e.g., blank descriptions) with empty strings so rows
    # with a valid payee are not accidentally discarded.
    cleaned["payee"] = cleaned["payee"].fillna("").str.strip().str.lower()
    cleaned["description"] = cleaned["description"].fillna("").str.strip().str.lower()

    return cleaned


def categorize_transaction(text):
    """Return the first matching tax category for `text`, or the fallback."""
    for category, keywords in CATEGORY_RULES.items():
        for keyword in keywords:
            if keyword in text:
                return category
    return FALLBACK_CATEGORY


def categorize_all(df):
    """Add a Category column by checking both payee and description."""
    categorized = df.copy()
    combined_text = categorized["payee"] + " " + categorized["description"]
    categorized["category"] = combined_text.apply(categorize_transaction)
    return categorized


def summarize_by_category(df):
    """Group expenses by category and return total spending per category."""
    summary = (
        df.groupby("category", as_index=False)["amount"]
        .sum()
        .sort_values(by="amount", ascending=False)
    )
    return summary


def export_results(df, output_path):
    """Save the categorized transactions to a CSV file."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Saved {len(df)} categorized expenses to '{output_path}'.")


def export_excel(transactions_df, summary_df, output_path):
    """Save the categorized transactions and summary to a multi-sheet Excel workbook."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        transactions_df.to_excel(writer, sheet_name="Transactions", index=False)
        summary_df.to_excel(writer, sheet_name="Summary", index=False)
    print(f"Saved Excel tax report to '{output_path}'.")


def main():
    """Run the full pipeline from input CSV to exported report."""
    transactions = load_transactions("data/transactions.csv")
    cleaned = clean_transactions(transactions)

    if cleaned.empty:
        print("Error: No expenses found in this file.")
        sys.exit(1)

    categorized = categorize_all(cleaned)
    summary = summarize_by_category(categorized)

    # Format currency on a display copy so the numeric column stays intact for summing.
    display_summary = summary.copy()
    display_summary["amount"] = display_summary["amount"].map(lambda a: f"${a:,.2f}")

    print("\n=== Deduction Summary ===")
    print(display_summary.to_string(index=False))
    print(f"\nTotal Expenses: ${summary['amount'].sum():,.2f}\n")

    export_results(categorized, "output/categorized_transactions.csv")
    export_excel(categorized, summary, "output/tax_report.xlsx")


if __name__ == "__main__":
    main()