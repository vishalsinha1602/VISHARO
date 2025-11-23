# utils/memory_executor.py

import streamlit as st

MEM_SIZE = 65536  # 64 KB

def load_byte(addr):
    """Load one byte, signed."""
    addr &= 0xFFFF
    b = st.session_state["memory"][addr]
    return b if b < 128 else b - 256  # sign extend 8-bit


def load_byte_u(addr):
    """Load one byte, unsigned."""
    addr &= 0xFFFF
    return st.session_state["memory"][addr]


def load_half(addr):
    """Load 2 bytes, signed. Must be half-word aligned."""
    if addr % 2 != 0:
        raise ValueError(f"Misaligned LH at address {addr}")

    b0 = st.session_state["memory"][addr]
    b1 = st.session_state["memory"][addr + 1]

    value = b0 | (b1 << 8)
    return value if value < 32768 else value - 65536  # sign extend


def load_half_u(addr):
    """Load 2 bytes unsigned."""
    if addr % 2 != 0:
        raise ValueError(f"Misaligned LHU at address {addr}")

    b0 = st.session_state["memory"][addr]
    b1 = st.session_state["memory"][addr + 1]
    return b0 | (b1 << 8)


def load_word(addr):
    """Load 4 bytes (LW). Must be word-aligned."""
    if addr % 4 != 0:
        raise ValueError(f"Misaligned LW at address {addr}")

    b0 = st.session_state["memory"][addr]
    b1 = st.session_state["memory"][addr + 1]
    b2 = st.session_state["memory"][addr + 2]
    b3 = st.session_state["memory"][addr + 3]

    value = (b0 | (b1 << 8) | (b2 << 16) | (b3 << 24))
    if value & 0x80000000:
        value -= 0x100000000
    return value


# ---------------- STORE ----------------

def store_byte(addr, value):
    addr &= 0xFFFF
    st.session_state["memory"][addr] = value & 0xFF


def store_half(addr, value):
    if addr % 2 != 0:
        raise ValueError(f"Misaligned SH at address {addr}")

    st.session_state["memory"][addr] = value & 0xFF
    st.session_state["memory"][addr + 1] = (value >> 8) & 0xFF


def store_word(addr, value):
    if addr % 4 != 0:
        raise ValueError(f"Misaligned SW at address {addr}")

    st.session_state["memory"][addr] = value & 0xFF
    st.session_state["memory"][addr + 1] = (value >> 8) & 0xFF
    st.session_state["memory"][addr + 2] = (value >> 16) & 0xFF
    st.session_state["memory"][addr + 3] = (value >> 24) & 0xFF
