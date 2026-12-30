def customer_payload(values):
    return {
        "external_id": values.get("external_id") or None,
        "customer_name": values.get("customer_name", "").strip(),
        "email": values.get("email") or None,
        "phone": values.get("phone") or None,
        "address": values.get("address") or None,
        "city": values.get("city") or None,
        "state": values.get("state") or None,
        "postal_code": values.get("postal_code") or None,
        "country": values.get("country") or None,
        "status": values.get("status", "Active")
    }
