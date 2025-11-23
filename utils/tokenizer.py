def preprocess_code(raw_code):
    """
    Preprocess RISC-V code:
    - remove comments
    - remove empty lines
    - detect labels (.loop: or loop:)
    - keep instructions
    """

    processed = []
    lines = raw_code.split("\n")

    for idx, line in enumerate(lines):
        original = line
        line = line.strip()

        # Skip empty lines
        if not line:
            continue

        # Remove comments (# or //)
        if "#" in line:
            line = line.split("#")[0].strip()
        if "//" in line:
            line = line.split("//")[0].strip()

        if not line:
            continue

        # -------------------------------
        # LABEL DETECTION (updated)
        # Accepts:
        #   .loop:
        #   loop:
        # -------------------------------
        if line.endswith(":"):
            label_name = line[:-1].strip()  # remove ":"

            # VALID LABEL:
            # Starts with letter OR dot
            if label_name and (label_name[0].isalpha() or label_name[0] == "."):
                processed.append({
                    "type": "label",
                    "label": line,     # keep original e.g. "loop:"
                    "line_no": idx,
                    "text": original
                })
                continue

        # Otherwise, this must be an instruction
        processed.append({
            "type": "instruction",
            "instruction": line,
            "line_no": idx,
            "text": original
        })

    return processed
