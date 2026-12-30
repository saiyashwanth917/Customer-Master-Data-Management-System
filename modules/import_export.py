import io
import pandas as pd
from modules.data_quality import standardize_record, validate_record

COLUMN_MAP = {
    "customer id": "external_id", "external id": "external_id",
    "name": "customer_name", "customer name": "customer_name",
    "email": "email", "email address": "email",
    "phone": "phone", "phone number": "phone",
    "address": "address", "city": "city", "state": "state",
    "postal code": "postal_code", "pincode": "postal_code",
    "country": "country", "status": "status"
}

def read_upload(uploaded_file):
    name = uploaded_file.name.lower()
    raw = uploaded_file.getvalue()
    if name.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(raw), dtype=str).fillna("")
    elif name.endswith((".xlsx", ".xls")):
        df = pd.read_excel(io.BytesIO(raw), dtype=str).fillna("")
    else:
        raise ValueError("Please upload a CSV or Excel (.xlsx) file.")
    df.columns = [str(c).strip().lower().replace("_", " ") for c in df.columns]
    df = df.rename(columns={c: COLUMN_MAP.get(c, c.replace(" ", "_")) for c in df.columns})
    return df

def prepare_import(df):
    accepted, rejected = [], []
    allowed = ["external_id", "customer_name", "email", "phone", "address",
               "city", "state", "postal_code", "country", "status"]
    for idx, row in df.iterrows():
        rec = {k: row.get(k, None) for k in allowed}
        rec = standardize_record(rec)
        issues = validate_record(rec)
        if issues and "At least one of email or phone is recommended" in issues:
            # Keep the row reviewable; this is a recommendation, not a hard rejection.
            issues.remove("At least one of email or phone is recommended")
        if issues:
            rejected.append({"Source row": int(idx) + 2, "Customer": rec.get("customer_name"), "Issues": "; ".join(issues)})
        else:
            accepted.append(rec)
    return accepted, rejected
