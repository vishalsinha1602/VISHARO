
import streamlit as st
def execute_r_type(inst, registers):
    op = inst["opcode"]
    rd = inst["rd"]
    rs1 = inst["rs1"]
    rs2 = inst["rs2"]

    a = registers[f"R{rs1}"]
    b = registers[f"R{rs2}"]

    # --------------------------------
    # R-type ALU operations
    # --------------------------------

    if op == "add":
        result = a + b

    elif op == "sub":
        result = a - b

    elif op == "and":
        result = a & b

    elif op == "or":
        result = a | b

    elif op == "xor":
        result = a ^ b

    elif op == "sll":
        result = a << (b & 0x1F)

    elif op == "srl":
        result = (a % (1 << 32)) >> (b & 0x1F)

    elif op == "sra":
        result = a >> (b & 0x1F)

    elif op == "slt":
        result = 1 if a < b else 0

    elif op == "sltu":
        result = 1 if (a & 0xFFFFFFFF) < (b & 0xFFFFFFFF) else 0

    else:
        raise ValueError(f"Unsupported R-Type opcode: {op}")

    # --------------------------------
    # x0 must ALWAYS remain 0
    # --------------------------------
    if rd != 0:
        registers[f"R{rd}"] = result & 0xFFFFFFFF

    st.session_state["registers"] = registers.copy()

    return f"{op.upper()} R{rd}, R{rs1}, R{rs2} → R{rd} = {registers[f'R{rd}']}"

