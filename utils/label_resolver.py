def resolve_labels(processed):
    """
    Correct label → PC mapping.
    PC must match the index inside DECODED LIST, not instruction-only index.
    """

    label_map = {}

    # PC grows for EVERY decoded entry (labels included)
    pc = 0

    for item in processed:

        if item["type"] == "label":
            raw = item["label"]          # ".loop:"
            clean = raw.rstrip(":")      # ".loop"
            clean = clean.lstrip(".")    # "loop"

            label_map[clean] = pc        # IMPORTANT: map to decoded PC

        # Every line in processed becomes 1 line in decoded (label or instruction)
        pc += 1

    return label_map
