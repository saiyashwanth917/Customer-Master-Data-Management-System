# Customer 360 – Customer Master Data Management System

A professional, web-based Customer Master Data Management (MDM) application built using Python and Streamlit. It helps organizations manage customer information, maintain data quality, identify duplicate records, reconcile incoming data, and track customer-related activities through a centralized dashboard.

## 🚀 Live Application

**Try the application here:**

[Customer 360 – Open Live Application](https://customer-master-data-management-system.streamlit.app/)

## 📌 Project Overview

Customer Master Data Management (MDM) is the process of maintaining accurate, consistent, and reliable customer information across an organization.

This project provides a centralized platform to manage customer records, validate customer information, identify potential duplicates, reconcile imported data with existing master records, and generate reports.

## ✨ Key Features

### 1. Dashboard Overview

- Total customer records.
- Active and inactive customer statistics.
- Customer status distribution.
- Data quality overview.

### 2. Customer Records Management

- Add new customer records.
- View and search customer information.
- Edit existing customer details.
- Deactivate customer records.

### 3. Data Import

- Import customer information from CSV and Excel files.
- Preview uploaded records.
- Validate imported customer information.
- Identify invalid records before importing.

### 4. Data Quality Management

- Validate customer information.
- Standardize customer records.
- Identify missing or incorrect information.
- Generate data quality reports.

### 5. Duplicate Management

- Identify potential duplicate customer records.
- Detect matching email addresses and phone numbers.
- Review duplicate suggestions.
- Manually deactivate reviewed records.

### 6. Data Reconciliation

- Compare incoming customer records with existing master data.
- Match records using email, phone number, and external ID.
- Identify existing and new customer records.

### 7. Audit Logs

- Track customer creation activities.
- Monitor customer record updates.
- Maintain deactivation history.
- View import activity history.

### 8. Reports & Export

- Export customer information.
- Generate Excel reports.
- Download reports for further analysis.

## 🛠️ Technologies Used

| Technology | Purpose                               |
| ---------- | ------------------------------------- |
| Python     | Core programming language             |
| Streamlit  | Web application and dashboard         |
| Pandas     | Data processing and manipulation      |
| SQLite     | Database management                   |
| Plotly     | Interactive charts and visualizations |
| OpenPyXL   | Excel file processing                 |

## 📂 Project Structure

```text
Customer-Master-Data-Management/
│
├── app.py
│
├── database/
│   ├── db.py
│   └── schema.sql
│
├── modules/
│   ├── data_quality.py
│   ├── duplicate_management.py
│   ├── import_export.py
│   └── reconciliation.py
│
├── utils/
│   └── helpers.py
│
├── sample_data/
│   └── customers_sample.csv
│
├── .streamlit/
│   └── config.toml
│
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.10 or above.
- Visual Studio Code.
- Git.

### Step 1: Clone the repository

```bash
git clone https://github.com/saiyashwanth917/Customer-Master-Data-Management-System.git
```

### Step 2: Navigate to the project folder

```bash
cd Customer-Master-Data-Management
```

### Step 3: Create a virtual environment

```bash
python -m venv .venv
```

### Step 4: Activate the virtual environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 5: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the application

```bash
streamlit run app.py
```

The application will open in your browser at:

`http://localhost:8501`

## 📊 Sample Dataset

A sample customer dataset is included in the `sample_data` folder.

Supported import formats:

- CSV
- Excel (.xlsx)

Required field:

- `customer_name`

Optional fields include customer ID, email, phone, address, city, state, postal code, country, and status.

## 🗄️ Database

The application uses SQLite to store:

- Customer master records.
- Customer activity audit logs.
- Data import history.

The database is automatically initialized when the application starts.

**Note:** The deployed application uses its local SQLite database. Data persistence across cloud restarts or redeployments is not guaranteed without a persistent external database.

## 🎯 Project Objectives

- Develop a centralized customer master data management solution.
- Improve customer data accuracy and consistency.
- Identify and manage duplicate customer records.
- Validate and standardize customer information.
- Reconcile incoming customer data with existing records.
- Maintain audit trails and generate reports.

## 👨‍💻 Developer

**Sai Yashwanth Boddapati**

GitHub: [saiyashwanth917](https://github.com/saiyashwanth917)

## 📄 License

This project is developed for educational and portfolio purposes.
