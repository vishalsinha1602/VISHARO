import streamlit as st
import streamlit.components.v1 as components

def render_memory_view():

    st.markdown("""
        <h3 style='margin-top:30px; ;'>
            <span style="font-size:28px;">🧠</span> Memory
        </h3>
    """, unsafe_allow_html=True)

    memory = st.session_state["memory"]

    # ---------- CSS ----------
    css = """
    <style>
        .mem-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 12px;
            background: #1a1a1a;
            border: 1px solid #333;
            border-radius: 10px;
            overflow: hidden;
        }
        .mem-table th {
            background: #2d2d2d;
            color: #f1f1f1;
            padding: 10px;
            text-align: left;
            font-size: 15px;
            border-bottom: 1px solid #3a3a3a;
        }
        .mem-table td {
            padding: 10px;
            font-size: 14px;
            border-bottom: 1px solid #333;
            color: #ddd;
        }
        .addr-text { font-weight:700; color:#ffdd8b; }
        .hex-text { color:#76b7ff; font-family:monospace; }
        .bin-text { color:#98f7a6; font-family:monospace; font-size:13px; word-break:break-all; }
        .no-data { color:#888; padding:12px; text-align:center; }
    </style>
    """

    # ---------- ROWS ----------
    rows = ""
    non_zero = False

    for i, val in enumerate(memory):
        if val != 0:
            non_zero = True
            rows += f"""
            <tr>
                <td class="addr-text">{i}</td>
                <td>{val}</td>
                <td class="hex-text">0x{val:08X}</td>
                <td class="bin-text">{val:032b}</td>
            </tr>
            """

    if not non_zero:
        rows = """
        <tr>
            <td colspan="4" class="no-data">
                Memory is empty — no stored values yet.
            </td>
        </tr>
        """

    # ---------- FULL HTML ----------
    full_html = f"""
    {css}
    <table class="mem-table">
        <thead>
            <tr>
                <th>Memory Address</th>
                <th>Decimal</th>
                <th>Hex</th>
                <th>Binary</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    """

    # ---------- RENDER USING components.html ----------
    components.html(full_html, height=400, scrolling=True)
