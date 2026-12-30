# Customer 360 — Customer Master Data Management

A professional Streamlit application for customer master data management, including customer records, data import, data quality validation, duplicate review, reconciliation, audit tracking and reporting.

## Technology
- Python 3.10+
- Streamlit
- Pandas
- SQLite
- Plotly
- OpenPyXL

## Run in VS Code (Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If Python 3.12 is not installed, use `py -m venv .venv`.

The SQLite database is created automatically at `database/customer_mdm.db` on first launch.

## Modules
1. **Overview** — customer counts, status distribution and quality overview.
2. **Customer Records** — search, add, edit and deactivate customer records.
3. **Import Data** — CSV/Excel preview, validation and import.
4. **Data Quality** — review customer information validation issues.
5. **Duplicate Management** — identify records with matching email or phone and manually deactivate a reviewed record.
6. **Reconciliation** — compare incoming records with the master database.
7. **Audit Logs** — view customer activity and import history.
8. **Reports** — export customer data and a multi-sheet Excel report.

## Import file columns
Required: `customer_name`.

Optional: `external_id`, `email`, `phone`, `address`, `city`, `state`, `postal_code`, `country`, `status`.

Column names are matched case-insensitively. A sample file is provided at `sample_data/customers_sample.csv`.

## Data handling notes
- Customer records are stored locally in SQLite.
- Duplicate suggestions use matching email or phone; records are not automatically merged.
- Deactivation changes the record status to Inactive. It does not permanently delete customer data.
- The application is an educational MDM-inspired project and is not an implementation of a specific commercial MDM platform.
