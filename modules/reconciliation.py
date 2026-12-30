import pandas as pd

def reconcile_import(import_records, existing_customers):
    """Match imported rows to master records by email, phone, then external ID."""
    indexes = {"email": {}, "phone": {}, "external_id": {}}
    for c in existing_customers:
        for field in indexes:
            value = str(c.get(field) or "").strip().lower()
            if value:
                indexes[field].setdefault(value, c["customer_id"])
    results = []
    for rec in import_records:
        match_id, match_field = None, None
        for field in ("email", "phone", "external_id"):
            value = str(rec.get(field) or "").strip().lower()
            if value and value in indexes[field]:
                match_id, match_field = indexes[field][value], field
                break
        results.append({
            "Customer": rec.get("customer_name"),
            "Email": rec.get("email"),
            "Result": "Existing master record" if match_id else "New customer",
            "Matched by": match_field or "",
            "Master customer ID": match_id or ""
        })
    return pd.DataFrame(results)
