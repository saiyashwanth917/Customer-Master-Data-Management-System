import re
import pandas as pd

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

def standardize_record(record):
    out = dict(record)
    for key in ("customer_name", "address", "city", "state", "country"):
        value = out.get(key)
        out[key] = " ".join(str(value).strip().split()).title() if value is not None and str(value).strip() else None
    for key in ("email", "external_id", "postal_code"):
        value = out.get(key)
        out[key] = str(value).strip().lower() if value is not None and str(value).strip() else None
    phone = out.get("phone")
    out["phone"] = re.sub(r"[\s()-]", "", str(phone)) if phone is not None and str(phone).strip() else None
    out["status"] = str(out.get("status") or "Active").strip().title()
    if out["status"] not in ("Active", "Inactive"):
        out["status"] = "Active"
    return out

def validate_record(record):
    issues = []
    if not str(record.get("customer_name") or "").strip():
        issues.append("Customer name is required")
    email = record.get("email")
    if email and not EMAIL_RE.match(str(email).strip()):
        issues.append("Invalid email format")
    phone = record.get("phone")
    if phone:
        digits = re.sub(r"\D", "", str(phone))
        if len(digits) < 7 or len(digits) > 15:
            issues.append("Phone should contain 7 to 15 digits")
    if not any(record.get(k) for k in ("email", "phone")):
        issues.append("At least one of email or phone is recommended")
    return issues

def quality_report(customers):
    if not customers:
        return pd.DataFrame(columns=["customer_id", "customer_name", "issues", "issue_count"])
    rows = []
    for c in customers:
        issues = validate_record(c)
        if issues:
            rows.append({
                "customer_id": c.get("customer_id"),
                "customer_name": c.get("customer_name"),
                "issues": "; ".join(issues),
                "issue_count": len(issues)
            })
    return pd.DataFrame(rows)

def detect_duplicates(customers):
    """Return candidate pairs; email/phone matches are suggestions, not automatic merges."""
    pairs, seen = [], set()
    for i, a in enumerate(customers):
        for b in customers[i + 1:]:
            if a.get("status") == "Inactive" or b.get("status") == "Inactive":
                continue
            reasons = []
            ae, be = (a.get("email") or "").strip().lower(), (b.get("email") or "").strip().lower()
            ap = re.sub(r"\D", "", str(a.get("phone") or ""))
            bp = re.sub(r"\D", "", str(b.get("phone") or ""))
            if ae and be and ae == be:
                reasons.append("Same email")
            if ap and bp and ap == bp:
                reasons.append("Same phone")
            if reasons:
                key = tuple(sorted((a["customer_id"], b["customer_id"])))
                if key not in seen:
                    pairs.append({
                        "Customer A ID": a["customer_id"],
                        "Customer A": a["customer_name"],
                        "Customer B ID": b["customer_id"],
                        "Customer B": b["customer_name"],
                        "Match reason": ", ".join(reasons)
                    })
                    seen.add(key)
    return pd.DataFrame(pairs)
