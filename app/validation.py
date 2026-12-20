"""Checks what the user typed before anything is saved."""
from datetime import date


def validate(entity, data):
    """Return (clean_values, errors). errors is empty when everything is fine."""
    clean, errors = {}, {}
    for spec in entity["fields"]:
        name, label, kind = spec["name"], spec["label"], spec["kind"]
        raw = data.get(name)
        text = "" if raw is None else str(raw).strip()
        if not text:
            if spec["required"]:
                errors[name] = f"{label} is required."
            clean[name] = None
            continue
        value = text
        if kind in ("number", "ref"):
            try:
                value = int(text)
                if not -10000 <= value <= 10**9:
                    raise ValueError
            except ValueError:
                errors[name] = f"{label} must be a whole number."
        elif len(text) > spec["max"]:
            errors[name] = f"{label} can be at most {spec['max']} characters."
        elif kind == "url" and not text.lower().startswith(("http://", "https://")):
            errors[name] = f"{label} must start with http:// or https://"
        elif kind == "date":
            try:
                date.fromisoformat(text)
            except ValueError:
                errors[name] = f"{label} must look like 2026-12-31."
        elif kind == "select" and text not in spec["options"]:
            errors[name] = f"Choose a valid option for {label}."
        clean[name] = value
    return clean, errors
