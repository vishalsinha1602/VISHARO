def execute_branch(inst, registers, label_map, pc):
    op = inst["opcode"]
    rs1 = inst["rs1"]
    rs2 = inst["rs2"]
    label = inst["imm"]       # label name

    a = registers[f"R{rs1}"]
    b = registers[f"R{rs2}"]

    taken = False

    if op == "beq":
        taken = (a == b)
    elif op == "bne":
        taken = (a != b)
    elif op == "blt":
        taken = (a < b)
    elif op == "bge":
        taken = (a >= b)
    elif op == "bltu":
        taken = ((a & 0xFFFFFFFF) < (b & 0xFFFFFFFF))
    elif op == "bgeu":
        taken = ((a & 0xFFFFFFFF) >= (b & 0xFFFFFFFF))
    else:
        return pc + 1, f"Invalid branch opcode: {op}"

    if taken:
        if label not in label_map:
            return pc + 1, f"❌ Label not found: {label}"

        new_pc = label_map[label]
        return new_pc, f"{op.upper()} taken → Jump to {label} (PC={new_pc})"

    return pc + 1, f"{op.upper()} NOT taken → PC={pc+1}"
