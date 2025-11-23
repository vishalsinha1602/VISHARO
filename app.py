import streamlit as st
from components.code_editor import code_editor
from components.execution_log import execution_log
from components.control_buttons import control_buttons
from utils.simulator import run_code, reset_state, step_code
from components.register_file import render_register_file



#                     INITIAL SESSION SETUP

def init_session():

    if "registers" not in st.session_state:
        st.session_state["registers"] = {f"R{i}": 0 for i in range(32)}

    if "pc" not in st.session_state:
        st.session_state["pc"] = 0

    if "memory" not in st.session_state:
        st.session_state["memory"] = [0] * 65536  # 64KB RAM

    if "decoded_code" not in st.session_state:
        st.session_state["decoded_code"] = None

    if "label_map" not in st.session_state:
        st.session_state["label_map"] = None

    if "log" not in st.session_state:
        st.session_state["log"] = ""

    if "error_line" not in st.session_state:
        st.session_state["error_line"] = None

    if "simulation_result" not in st.session_state:
        st.session_state["simulation_result"] = None

    # Counters
    if "cycles" not in st.session_state:
        st.session_state["cycles"] = 0

    if "executed_instructions" not in st.session_state:
        st.session_state["executed_instructions"] = 0

    if "stalls" not in st.session_state:
        st.session_state["stalls"] = 0

    if "flushes" not in st.session_state:
        st.session_state["flushes"] = 0


init_session()


# ------------------CSS------------------


with open("styles/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)



# -------------------- Header --------------------
st.markdown("""
<div class="footer">
    <p class="footer-title">💻 COA PROJECT — RISC-V WEB VISUALIZER</p>
    <p class="footer-sub">Under the Guidance of <strong>Asutosh Srivastava Sir</strong></p>
    <p class="footer-team">Developed by Team <strong>VISHARO</strong>:</p>
    <p class="footer-names">
        Vishal Kumar Sinha &nbsp; | &nbsp; Roseline &nbsp; | &nbsp; Harshita Sharma &nbsp; | &nbsp; Shweta
    </p>
</div>

<hr style="border: 1px solid #444; margin-top: 40px; margin-bottom: 10px;">
""", unsafe_allow_html=True)



# -------------------- Title --------------------
st.markdown("<h3 class='title'>VISHARO → RISC-V WEB-VISUALIZER</h3>", unsafe_allow_html=True)



# layout
col1, col2 = st.columns([1, 1])


# ------------------- LEFT SIDE (Code Editor)
with col1:
    user_code = code_editor(st.session_state.get("error_line"))

    if st.session_state.get("error_line") is not None:
        st.markdown(
            f"<p style='color:red; font-weight:bold;'>Error at line {st.session_state['error_line']+1}</p>",
            unsafe_allow_html=True
        )


# ------------------- RIGHT SIDE (Execution Log)
with col2:
    log_panel = execution_log()   # <--- FIXED, correct way to create placeholder



# control_buttons
action = control_buttons()



# runtime logic
if action == "reset":
    reset_state()
    init_session()

elif action == "run":
    reset_state()
    init_session()

    result_data, output_log = run_code(user_code)
    st.session_state["simulation_result"] = result_data
    st.session_state["log"] = output_log + "<br><i>Code loaded. Use STEP to execute.</i>"

elif action == "step":
    result_data, output_log = step_code(user_code)
    st.session_state["simulation_result"] = result_data
    st.session_state["log"] = output_log

elif action == "execute_all":

    if st.session_state["decoded_code"] is None:
        reset_state()
        init_session()
        result_data, output_log = run_code(user_code)
        st.session_state["simulation_result"] = result_data
        st.session_state["log"] = output_log

    while True:
        result, out = step_code(user_code)
        st.session_state["simulation_result"] = result
        st.session_state["log"] += "<br>" + out

        if result["status"] in ["STOP", "ERROR"]:
            break



# execution log 
log_panel.markdown(
    f"""
    <div class='log-box'>
        <pre class='log-text'>{st.session_state.get('log', '')}</pre>
    </div>
    """,
    unsafe_allow_html=True
)



# register file 
render_register_file()


# memory view

from components.memory_view import render_memory_view
render_memory_view()


# sample code
from components.sample_code import render_sample_code
render_sample_code()