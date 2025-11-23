import streamlit as st

def code_editor(error_line=None):
    default_code = """.main:
    # write your RISC-V code here
    

.end:
    ebreak
"""

    # If there's an error, highlight the bad line inside the code
    if error_line is not None:
        lines = default_code.split("\n")
        lines[error_line] = f"❌ {lines[error_line]}"
        default_code = "\n".join(lines)

    code = st.text_area(
        "Code Editor Input",
        default_code if st.session_state.get("code_editor") is None else st.session_state["code_editor"],
        height=300,
        key="code_editor",
        label_visibility="collapsed"
    )
    return code
