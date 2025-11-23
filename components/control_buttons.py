import streamlit as st

def control_buttons():

    if "running" not in st.session_state:
        st.session_state["running"] = False

    box = st.container()

    with box:
        col1, col2, col3, col4 = st.columns([1,1,1,1])

        # RESET
        with col1:
            r = st.button("RESET", use_container_width=True, key="reset_btn")

        # RUN / STOP toggle
        with col2:
            label = "STOP" if st.session_state["running"] else "RUN"
            run = st.button(label, use_container_width=True, key="run_btn")

        # STEP
        with col3:
            s = st.button("STEP", use_container_width=True, key="step_btn")

        # EXECUTE ALL
        with col4:
            exec_all = st.button("EXECUTE ALL", use_container_width=True, key="exec_all_btn")

    # --- Return actions ---
    if r:
        return "reset"

    if run:
        st.session_state["running"] = not st.session_state["running"]
        return "run"

    if s:
        return "step"

    if exec_all:
        return "execute_all"

    return None
