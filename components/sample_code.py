import streamlit as st

def render_sample_code():
    sample = """
.main:
    addi x1, x0, 10
    addi x2, x0, 100

    sw x1, 100(x0)     # store 10 at address 100
    lw x3, 100(x0)     # load → x3 = 10

    # More sample:
    addi x4, x0, 20
    sw x4, 104(x0)
    lw x5, 104(x0)

    add x6, x1, x4     # x6 = 10 + 20 = 30
    sw x6, 108(x0)

.end:
"""

    st.markdown("""
        <h4 >📘 Sample RISC-V Program</h4>
    """, unsafe_allow_html=True)

    st.code(sample, language="assembly")
