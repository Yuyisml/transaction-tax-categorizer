# Transaction Tax Categorizer

A lightweight Python tool that ingests raw bank transaction CSVs, automatically categorizes Schedule C business expenses into tax deduction buckets using custom keyword rules, and exports clean CSV and Excel reports.

## The Problem

Sorting through bank and credit card statements at tax time is tedious and error-prone. Small business owners and freelancers often mix personal purchases, client deposits, and deductible business expenses in the same account, making it time-consuming to separate legitimate Schedule C deductions from non-deductible items.

## The Solution

This Python script reads a local bank transaction CSV, filters out deposits/income, normalizes text, and classifies each expense into Schedule C tax categories (such as Travel, Advertising & Marketing, Office Supplies, Utilities & Internet, Business Meals, Software & Subscriptions, and Vehicle & Gas) using keyword matching. Unmatched or personal transactions are routed to an `Unassigned / Review` bucket rather than inflating deduction totals.

The original plan targeted personal itemized deductions and live Plaid API integration. During development, the scope shifted to Schedule C business expenses using local CSV files so anyone can run and test the pipeline immediately without needing banking API keys. Plaid API integration remains on the roadmap for a future version.

## How It Works

The pipeline runs in six sequential stages:

1. **Load:** Reads the input CSV and validates that the file exists and contains readable data.
2. **Validate:** Verifies required columns (`Date`, `Transaction Type`, `Payee`, `Description`, `Amount`) are present.
3. **Filter & Clean:** Removes `Deposit` rows early so income is never counted as a tax deduction, drops rows missing dollar amounts, and converts negative outflows to positive totals.
4. **Categorize:** Combines `Payee` and `Description` text and matches against keyword rules, routing unmatched items to `Unassigned / Review`.
5. **Summarize:** Groups expenses by tax category, totals each bucket, and prints a formatted summary table to the terminal.
6. **Export:** Saves the categorized transactions to `output/categorized_transactions.csv` and generates a multi-sheet workbook at `output/tax_report.xlsx` (`Transactions` and `Summary` tabs).

![System Diagram](docs/Flowchart%20System%20Diagram.drawio.png)

*The diagram was made in draw.io; the `.drawio.png` file contains the editable draw.io source and can be opened directly in draw.io.*

## Setup

Clone the repository, set up a Python virtual environment, and install the dependencies:

```bash
git clone https://github.com/Yuyisml/transaction-tax-categorizer.git
cd transaction-tax-categorizer
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Run the categorizer from the project root:

```bash
python3 src/categorizer.py
```

### Example Input (`data/transactions.csv`)

```csv
Date,Transaction Type,Payee,Description,Amount
2026-01-05,Expense,Adobe Inc,Creative Cloud monthly subscription,-59.99
2026-01-08,Expense,Staples,Printer paper and ink cartridges,-84.37
2026-01-12,Deposit,Client - Rivera Consulting,Invoice 1001 payment,2500.00
2026-01-15,Expense,Delta Air Lines,Flight to Chicago client meeting,-412.60
2026-01-28,Expense,Netflix,Streaming subscription,-15.49
```

### Example Output (Terminal)

```text
=== Deduction Summary ===
                category    amount
                  Travel $1,639.00
 Advertising & Marketing   $350.00
         Office Supplies   $304.36
    Utilities & Internet   $299.21
     Unassigned / Review   $167.40
          Business Meals   $109.20
Software & Subscriptions    $88.48
           Vehicle & Gas    $48.90

Total Expenses: $3,006.55

Saved 22 categorized expenses to 'output/categorized_transactions.csv'.
Saved Excel tax report to 'output/tax_report.xlsx'.
```

## Roadmap

### Completed (MVP & Schedule Feature)

- [x] CSV ingestion and schema validation (load_transactions)
- [x] Data cleaning, null handling, and income/deposit filtering (clean_transactions)
- [x] Edge-case handling for missing files, empty/whitespace files, and deposit-only files
- [x] Keyword-based Schedule C categorization engine (categorize_transaction / categorize_all)
- [x] Terminal category summary with currency formatting (summarize_by_category)
- [x] Clean CSV export (output/categorized_transactions.csv)
- [x] Multi-sheet Excel report export (output/tax_report.xlsx — Schedule feature built on excel-export branch)


### Planned for V2.0+

- [ ] Plaid API integration for automated bank transaction imports
- [ ] Custom rule configuration via external JSON/YAML file
- [ ] Unit test suite in tests/
- [ ] Interactive CLI flags for custom input/output file paths

### Scope Decisions (Eisenhower Matrix)

- **Delegate (Handled with Libraries/Tools):** Data parsing and grouping via Pandas, Excel generation via OpenPyXL, and mock transaction generation.
- **Delete (Out of Scope):** Live banking credentials in MVP, full GUI, and non-transaction tax forms (W-2, W-9, 1095-A).

Full matrix: [Eisenhower Matrix (PDF)](docs/Eisenhower%20Matrix%20Diagram-2.pdf)

## Tech Stack

- **Language:** Python 3
- **Libraries:** Pandas, OpenPyXL
- **Data Storage:** CSV input (data/), CSV and Excel .xlsx output (output/)
- **Version Control:** Git / GitHub

Possible future additions: Rich, Matplotlib, SQLite, FastAPI, and the Plaid API.


## Demo

Video Walkthrough: https://youtu.be/Ot_B_TWjocM


## Repository Structure

```
transaction-tax-categorizer/
├── README.md
├── requirements.txt
├── src/
│   └── categorizer.py   # Main pipeline script
├── data/
│   └── transactions.csv # Sample/testing CSV dataset
├── output/              # Generated CSV and Excel reports (created at runtime)
├── tests/               # Planned unit tests (currently empty)
└── docs/                # System diagram and Eisenhower Matrix
```
