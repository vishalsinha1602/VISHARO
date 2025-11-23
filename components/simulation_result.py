import streamlit as st

def simulation_result(result=None):

    st.markdown("<h3 class='section-title'>📊 Simulation Result</h3>", unsafe_allow_html=True)

    if result is None:
        result = {
            "status": "NOT RUN",
            "message": "Load and execute code.",
            "total_cycle": 0,
            "cpi": 0.0,
            "total_instructions": 0,
            "stalls": 0,
            "flushes": 0
        }

    res = st.session_state

    # --- TOP ROW ---
    c1, c2 = st.columns([1,2])

    with c1:
        st.markdown(f"""
        <div class="result-card">
            <p class="result-title">STATUS</p>
            <p class="result-value">{result.get("status","N/A")}</p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="result-card">
            <p class="result-title">MESSAGE</p>
            <p class="result-value">{result.get("message","N/A")}</p>
        </div>
        """, unsafe_allow_html=True)

    # --- BOTTOM ROW (CYCLES / CPI / INSTR) ---
    c3, c4, c5 = st.columns(3)

    c3.markdown(f"""
    <div class="result-card">
        <p class="result-title">TOTAL CYCLES</p>
        <p class="result-value">{res.get('cycles',0)}</p>
    </div>
    """, unsafe_allow_html=True)

    executed = res.get("executed_instructions", 0)
    cycles   = res.get("cycles", 1)

    c4.markdown(f"""
    <div class="result-card">
        <p class="result-title">CPI</p>
        <p class="result-value">{cycles / max(executed,1):.2f}</p>
    </div>
    """, unsafe_allow_html=True)

    c5.markdown(f"""
    <div class="result-card">
        <p class="result-title">EXECUTED INSTR</p>
        <p class="result-value">{executed}</p>
    </div>
    """, unsafe_allow_html=True)

    # --- STALL & FLUSH ---
    s1, s2 = st.columns(2)

    s1.markdown(f"""
    <div class="result-card">
        <p class="result-title">STALLS</p>
        <p class="result-value">{res.get("stalls",0)}</p>
    </div>
    """, unsafe_allow_html=True)

    s2.markdown(f"""
    <div class="result-card">
        <p class="result-title">FLUSHES</p>
        <p class="result-value">{res.get("flushes",0)}</p>
    </div>
    """, unsafe_allow_html=True)
