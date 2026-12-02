# Quick Commerce Analytics Dashboard

An end-to-end analytics portfolio project built with **Python, SQL (SQLite), Pandas, Plotly, and Streamlit**. It explores quick-commerce operating metrics across cities, dates, product categories, and payment methods.

> **Important:** The included dataset is fully synthetic and generated for demonstration. It does not represent a real quick-commerce company, its customers, or actual industry performance. Do not present the dashboard's figures as real business results.

## Dashboard features

- GMV, orders placed, average order value (AOV), and cancellation rate
- Delivered orders, average delivery time, unique customers, and repeat customer rate
- Date-range and city filters
- Daily GMV trend
- Revenue and units sold by category
- City-level order and delivery performance
- Order-status and payment-method mix
- SQL-backed order preview
- Downloadable order-header CSV

## Tech stack

- **Python:** application logic and data preparation
- **SQL / SQLite:** KPI calculations, joins, CTEs, aggregations, and window functions
- **Pandas:** tabular data loading
- **Plotly:** interactive charts
- **Streamlit:** dashboard UI and deployment

## Project structure

```text
quick-commerce-analytics/
├── app.py
├── generate_data.py
├── queries.sql
├── requirements.txt
├── README.md
├── data/
│   ├── orders.csv
│   └── order_items.csv
└── src/
    ├── __init__.py
    ├── database.py
    └── queries.py
```

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/quick-commerce-analytics.git
cd quick-commerce-analytics
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install packages

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Start the dashboard

```bash
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

## Regenerate the sample data

The CSV files are already included. To recreate them deterministically:

```bash
python generate_data.py
```

This creates 6,000 synthetic order records and their order-item rows in `data/`.

## Deploy using GitHub + Streamlit Community Cloud

1. Create a new **public GitHub repository** named `quick-commerce-analytics`.
2. Put all project files and both CSV files into the repository. Keep `app.py` at the repository root.
3. Push the code using the Git commands below.
4. Sign in to Streamlit Community Cloud with GitHub and authorize access to the repository.
5. Choose **Create app**, select the repository and branch (`main`), and set the main file path to `app.py`.
6. Deploy. Streamlit installs dependencies from `requirements.txt` and starts the app.
7. Open the generated app URL and test the date and city filters.

### Git commands for the first push

Run these commands from the project folder after creating an empty GitHub repository:

```bash
git init
git add .
git commit -m "Build quick commerce analytics dashboard"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/quick-commerce-analytics.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. If Git says `origin` already exists, use `git remote set-url origin https://github.com/YOUR-USERNAME/quick-commerce-analytics.git` instead of the `git remote add` command.

### Update the deployed dashboard after code changes

```bash
git add .
git commit -m "Improve dashboard analytics"
git push
```

Streamlit Community Cloud normally redeploys when the connected branch receives a new commit.

## Optional Power BI version

The same CSV data can be used to build a genuine Power BI Desktop report. Follow [`POWER_BI_GUIDE.md`](POWER_BI_GUIDE.md) for the relationship, DAX measures, and suggested visuals. The repository does not include a `.pbix` file; you create that report in Power BI Desktop.

## SQL concepts demonstrated

See [`queries.sql`](queries.sql) for standalone examples of:

- `JOIN` between order headers and order items
- `GROUP BY`, `SUM`, `COUNT`, and `AVG`
- `CASE WHEN` conditional aggregation
- CTEs for repeat-customer calculations
- Window functions for a rolling seven-day GMV average

The live dashboard runs parameterized SQL queries in [`src/queries.py`](src/queries.py). The date and city filters are passed as query parameters rather than interpolated from user input.

## Metric definitions

| Metric | Definition |
|---|---|
| GMV | Sum of delivered `order_total` values |
| AOV | GMV / delivered orders |
| Cancellation rate | Cancelled orders / all orders placed |
| Average delivery time | Average delivery minutes for delivered orders |
| Repeat customer rate | Customers with 2+ delivered orders / customers with 1+ delivered order in the selected period |
| Category revenue | Sum of item line totals for delivered orders; excludes order-level discounts and delivery fees |

## Before using this in a job application

- Run the dashboard yourself and understand every KPI and SQL query.
- Be ready to explain why GMV uses delivered orders in this project and why category revenue differs from GMV.
- State clearly that the data is synthetic. Do not describe the generated numbers as company results.
- This is a Python/Streamlit dashboard, not a Power BI or Tableau report. Add Power BI to your resume only after building and being able to explain a real Power BI report.

## Possible next improvements

- Replace synthetic CSVs with a public, properly licensed dataset.
- Add inventory availability, stockout rate, picking time, and on-time delivery rate when the dataset supports them.
- Add unit tests for KPI definitions and data-quality checks.
