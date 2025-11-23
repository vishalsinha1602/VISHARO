import streamlit as st
def execute_i_type(inst, registers):
    op = inst["opcode"]
    rd = inst["rd"]
    rs1 = inst["rs1"]
    imm = inst["imm"]

    a = registers[f"R{rs1}"]

    if op == "addi":
        result = a + imm
    elif op == "andi":
        result = a & imm
    elif op == "ori":
        result = a | imm
    elif op == "xori":
        result = a ^ imm
    elif op == "slti":
        result = 1 if a < imm else 0
    elif op == "sltiu":
        result = 1 if (a & 0xFFFFFFFF) < (imm & 0xFFFFFFFF) else 0
    elif op == "slli":
        result = a << (imm & 0x1F)
    elif op == "srli":
        result = (a & 0xFFFFFFFF) >> (imm & 0x1F)
    elif op == "srai":
        result = a >> (imm & 0x1F)
    else:
        raise ValueError(f"Unsupported I-type opcode: {op}")

    if rd != 0:
        registers[f"R{rd}"] = result & 0xFFFFFFFF

    # IMPORTANT FIX
    st.session_state["registers"] = registers.copy()

    return f"{op.upper()} R{rd}, R{rs1}, {imm} → R{rd} = {registers[f'R{rd}']}"
