def route_department(category: str):
    mapping = {
        "Network": "Network Ops",
        "Billing": "Finance",
        "SIM": "Customer Support",
        "Data Speed": "Network Ops",
        "Call Drop": "Network Ops",
        "General": "Customer Support",
    }

    return mapping.get(category, "Customer Support")
