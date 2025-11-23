import streamlit as st

from utils.code_validator import validate_code
from utils.tokenizer import preprocess_code
from utils.label_resolver import resolve_labels
from utils.decoder import decode_instruction
from utils.executor_i_type import execute_i_type
from utils.executor_r_type import execute_r_type

# Memory load/store
from utils.memory_executor import (
    load_byte, load_half, load_word,
    load_byte_u, load_half_u,
    store_byte, store_half, store_word
)


# ---------------------------------------------------------------
#  SIGN CONVERSION (32-bit)
# ---------------------------------------------------------------
def to_signed32(v):
    v &= 0xFFFFFFFF
    return v - 0x100000000 if (v & 0x80000000) else v


# ===============================================================
#                        RUN CODE
# ===============================================================
def run_code(code):

    # ---- 1. Validate labels ----
    errors = validate_code(code)
    if errors:
        line, msg = errors[0]
        st.session_state["error_line"] = line
        return (
            {"status": "ERROR", "message": msg},
            f"<span style='color:red;'>❌ Line {line+1}: {msg}</span>"
        )

    st.session_state["error_line"] = None

    # ---- 2. Preprocess ----
    processed = preprocess_code(code)

    # ---- 3. Label map ----
    label_map = resolve_labels(processed)

    # ---- 4. Decode each instruction ----
    decoded = []
    for item in processed:

        if item["type"] == "instruction":
            try:
                ins = decode_instruction(item["instruction"])
                ins["line_no"] = item["line_no"]
                decoded.append(ins)

            except ValueError as e:
                st.session_state["error_line"] = item["line_no"]
                return (
                    {"status": "ERROR", "message": str(e)},
                    f"<span style='color:red;'>❌ Line {item['line_no']+1}: {e}</span>"
                )

        else:
            decoded.append({
                "format": "LABEL",
                "label": item["label"],
                "line_no": item["line_no"]
            })

    # ---- Store for execution ----
    st.session_state["decoded_code"] = decoded
    st.session_state["label_map"] = label_map
    st.session_state["pc"] = 0

    # Reset counters
    st.session_state["cycles"] = 0
    st.session_state["executed_instructions"] = 0
    st.session_state["stalls"] = 0
    st.session_state["flushes"] = 0

    # ---- Build summary log ----
    log = "<b>Processed Instructions:</b><br>"
    for d in decoded:
        if d["format"] == "LABEL":
            log += f"{d['line_no']}: LABEL → {d['label']}<br>"
        else:
            log += f"{d['line_no']}: {d['opcode']} ({d['format']})<br>"

    log += "<br><b>Label Map:</b><br>"
    for name, idx in label_map.items():
        log += f"{name} → instruction[{idx}]<br>"

    return ({"status":"READY", "message":"Decode OK"}, log)



# ===============================================================
#                        STEP EXECUTION
# ===============================================================
def step_code(code):

    decoded = st.session_state.get("decoded_code")
    labels  = st.session_state.get("label_map", {})
    pc      = st.session_state.get("pc", 0)
    regs    = st.session_state["registers"]

    if decoded is None:
        return ({"status": "ERROR", "message": "Run first"}, "❌ Run preprocessing first.")

    if pc >= len(decoded):
        return (
            {"status": "STOP", "message": "PC out of range"},
            f"❌ PC {pc} out of range."
        )

    inst = decoded[pc]

    # Each step = 1 cycle
    st.session_state["cycles"] += 1


    # ---------------------------------------------------------
    # LABEL
    # ---------------------------------------------------------
    if inst["format"] == "LABEL":

        if inst["label"].strip().lower() == ".end:":
            return (
                {"status":"STOP","message":"Program finished"},
                "✔ Program completed."
            )

        st.session_state["pc"] += 1
        return (
            {"status":"OK","message":"Label skipped"},
            f"Skipped label: {inst['label']}"
        )


    # ---------------------------------------------------------
    # R-TYPE
    # ---------------------------------------------------------
    if inst["format"] == "R":
        msg = execute_r_type(inst, regs)

        st.session_state["registers"] = regs.copy()
        st.session_state["pc"] += 1
        st.session_state["executed_instructions"] += 1

        return (
            {"status":"OK","message":"R executed"},
            msg
        )


    # ---------------------------------------------------------
    # I-TYPE (ADDI, ORI, XORI…)
    # ---------------------------------------------------------
    if inst["format"] == "I":

        msg = execute_i_type(inst, regs)

        st.session_state["registers"] = regs.copy()
        st.session_state["pc"] += 1
        st.session_state["executed_instructions"] += 1

        return (
            {"status":"OK","message":"I executed"},
            msg
        )


    # ---------------------------------------------------------
    # BRANCH (BEQ, BNE, BLT…)
    # ---------------------------------------------------------
    if inst["format"] == "B":

        op = inst["opcode"]
        rs1_val = regs[f"R{inst['rs1']}"]
        rs2_val = regs[f"R{inst['rs2']}"]
        target  = inst["imm"]

        taken = False

        if op == "beq":  taken = (rs1_val == rs2_val)
        if op == "bne":  taken = (rs1_val != rs2_val)
        if op == "blt":  taken = (to_signed32(rs1_val) <  to_signed32(rs2_val))
        if op == "bge":  taken = (to_signed32(rs1_val) >= to_signed32(rs2_val))
        if op == "bltu": taken = ((rs1_val & 0xFFFFFFFF) < (rs2_val & 0xFFFFFFFF))
        if op == "bgeu": taken = ((rs1_val & 0xFFFFFFFF) >= (rs2_val & 0xFFFFFFFF))

        if taken:
            if target not in labels:
                err = f"❌ Unknown label: {target}"
                return ({"status":"ERROR","message":err}, err)

            st.session_state["pc"] = labels[target]
            st.session_state["flushes"] += 1

            msg = f"{op.upper()} taken → PC={labels[target]}"

        else:
            st.session_state["pc"] += 1
            msg = f"{op.upper()} NOT taken → PC={st.session_state['pc']}"

        st.session_state["executed_instructions"] += 1
        return ({"status":"OK","message":"Branch"}, msg)


    # ---------------------------------------------------------
    # LOAD INSTRUCTIONS
    # ---------------------------------------------------------
    if inst["format"] == "LOAD":

        rs1 = inst["rs1"]
        imm = inst["imm"]
        rd = inst["rd"]
        addr = (regs[f"R{rs1}"] + imm) & 0xFFFF

        try:
            if inst["opcode"] == "lb":  val = load_byte(addr)
            elif inst["opcode"] == "lbu": val = load_byte_u(addr)
            elif inst["opcode"] == "lh": val = load_half(addr)
            elif inst["opcode"] == "lhu": val = load_half_u(addr)
            elif inst["opcode"] == "lw": val = load_word(addr)
            else:
                raise ValueError("Unknown LOAD")

        except Exception as e:
            return ({"status":"ERROR","message":str(e)}, f"❌ LOAD error: {e}")

        if rd != 0:
            regs[f"R{rd}"] = val & 0xFFFFFFFF

        st.session_state["registers"] = regs.copy()
        st.session_state["pc"] += 1
        st.session_state["executed_instructions"] += 1

        return ({"status":"OK","message":"LOAD"}, f"{inst['opcode']} → R{rd}={val}")


    # ---------------------------------------------------------
    # STORE INSTRUCTIONS
    # ---------------------------------------------------------
    if inst["format"] == "STORE":

        rs1_val = regs[f"R{inst['rs1']}"]
        rs2_val = regs[f"R{inst['rs2']}"]
        addr = (rs1_val + inst["imm"]) & 0xFFFF

        try:
            if inst["opcode"] == "sb":
                store_byte(addr, rs2_val)
            elif inst["opcode"] == "sh":
                store_half(addr, rs2_val)
            elif inst["opcode"] == "sw":
                store_word(addr, rs2_val)
            else:
                raise ValueError("Unknown store")

        except Exception as e:
            return (
                {"status":"ERROR","message":str(e)},
                f"❌ STORE error: {e}"
            )

        st.session_state["pc"] += 1
        st.session_state["executed_instructions"] += 1

        return ({"status":"OK","message":"STORE"}, f"{inst['opcode']} MEM[{addr}]={rs2_val}")


    # ---------------------------------------------------------
    # UNKNOWN
    # ---------------------------------------------------------
    msg = f"❌ Unsupported instruction: {inst['opcode']}"
    return ({"status":"ERROR","message":msg}, msg)



# ===============================================================
#                            RESET
# ===============================================================
def reset_state():
    st.session_state["registers"] = {f"R{i}":0 for i in range(32)}
    st.session_state["pc"] = 0
    st.session_state["memory"] = [0]*65536
    st.session_state["decoded_code"] = None
    st.session_state["label_map"] = None
    st.session_state["log"] = ""
    st.session_state["cycles"] = 0
    st.session_state["executed_instructions"] = 0
    st.session_state["stalls"] = 0
    st.session_state["flushes"] = 0


def run_execution():
    """
    Execute instructions continuously until:
    - .end: is reached
    - PC goes out of range
    - an error occurs
    """

    output_log = ""
    total_instructions = 0

    while True:
        result, msg = step_code("")   # we don't need code text, step_code uses session_state
        output_log += msg + "\n"

        status = result["status"]

        if status == "STOP":
            break

        if status == "ERROR":
            break

        total_instructions += 1

    # Fill summary for simulation_result UI
    final_summary = {
        "status": "FINISHED",
        "message": "Program executed successfully.",
        "total_instructions": total_instructions,
        "total_cycle": total_instructions,  # 1 cycle per instruction
        "cpi": 1.00
    }

    return final_summary, output_log
