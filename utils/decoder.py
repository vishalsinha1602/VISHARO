import re

# -------------------- Helpers --------------------
def parse_register(reg):
    reg = reg.strip()
    if not reg.startswith("x"):
        raise ValueError(f"Invalid register: {reg}")
    num = int(reg[1:])
    if not (0 <= num <= 31):
        raise ValueError(f"Invalid register number: {reg}")
    return num

def parse_immediate(imm):
    imm = imm.strip()
    if imm.lower().startswith("0x"):
        return int(imm, 16)
    return int(imm)


# ================================================================
#                       MAIN DECODER
# ================================================================
def decode_instruction(text):
    text = text.strip()
    parts = re.split(r"[,\s]+", text)
    opcode = parts[0].lower()

    # ---------------------- R-TYPE ----------------------
    R_TYPE = ["add","sub","and","or","xor","sll","srl","sra","slt","sltu"]
    if opcode in R_TYPE:
        if len(parts) != 4:
            raise ValueError(f"Invalid operands for {opcode}")
        return {
            "format": "R",
            "opcode": opcode,
            "rd":  parse_register(parts[1]),
            "rs1": parse_register(parts[2]),
            "rs2": parse_register(parts[3]),
            "imm": None
        }

    # ---------------------- I-TYPE ----------------------
    I_TYPE = ["addi","andi","ori","xori","slti","sltiu","slli","srli","srai","jalr"]
    LOADS  = ["lb","lh","lw","lbu","lhu"]

    if opcode in LOADS:
        match = re.match(rf"{opcode}\s+(x\d+),\s*([-\d]+)\((x\d+)\)", text)
        if not match:
            raise ValueError(f"Invalid load format: {text}")
        return {
            "format": "LOAD",
            "opcode": opcode,
            "rd":  parse_register(match.group(1)),
            "rs1": parse_register(match.group(3)),
            "imm": parse_immediate(match.group(2)),
            "rs2": None
        }

    if opcode in I_TYPE:
        if len(parts) != 4:
            raise ValueError(f"Invalid operands for {opcode}")
        return {
            "format": "I",
            "opcode": opcode,
            "rd":  parse_register(parts[1]),
            "rs1": parse_register(parts[2]),
            "imm": parse_immediate(parts[3]),
            "rs2": None
        }

    # ---------------------- S-TYPE ----------------------
    # ---------------- S-type (sb, sh, sw) ----------------
    if opcode in ["sb", "sh", "sw"]:
        # Example: sw x3, 100(x1)
        match = re.match(rf"{opcode}\s+(x\d+),\s*([-\d]+)\((x\d+)\)", text)
        if not match:
            raise ValueError(f"Invalid store format: {text}")

        rs2 = parse_register(match.group(1))  # value register
        imm = parse_immediate(match.group(2))
        rs1 = parse_register(match.group(3))  # base register

        return {
            "format": "STORE",
            "opcode": opcode,
            "rd": None,
            "rs1": rs1,
            "rs2": rs2,
            "imm": imm
        }


    # ---------------------- B-TYPE ----------------------
    if opcode in ["beq","bne","blt","bge","bltu","bgeu"]:
        if len(parts) != 4:
            raise ValueError(f"Invalid B-type format: {text}")
        return {
            "format": "B",
            "opcode": opcode,
            "rs1": parse_register(parts[1]),
            "rs2": parse_register(parts[2]),
            "imm": parts[3].lstrip("."),   # label name clean
            "rd": None
        }

    

    

    # ---------------------- SYSTEM ----------------------
    if opcode in ["ecall","ebreak"]:
        return {
            "format": "SYS",
            "opcode": opcode,
            "rd": None, "rs1": None, "rs2": None, "imm": None
        }

    raise ValueError(f"Unknown instruction: {text}")
