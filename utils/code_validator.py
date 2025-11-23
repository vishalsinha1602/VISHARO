def validate_code(raw_code):
    errors = []
    lines = raw_code.split("\n")

    has_main = False
    has_end = False

    for i, line in enumerate(lines):
        stripped = line.strip()

        # remove comments BEFORE validation
        if "#" in stripped:
            stripped = stripped.split("#")[0].strip()
        if "//" in stripped:
            stripped = stripped.split("//")[0].strip()

        if stripped == "":
            continue

        # Check .main:
        if stripped == ".main:":
            has_main = True

        # Check .end:
        if stripped == ".end:":
            has_end = True

        # Label validation
        if stripped.startswith(".") and ":" in stripped:
            if not stripped.endswith(":"):
                errors.append((i, f"Invalid label format: {stripped}"))

    if not has_main:
        errors.append((0, "Missing required label: .main:"))

    if not has_end:
        errors.append((len(lines) - 1, "Missing required label: .end:"))

    return errors
