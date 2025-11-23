import streamlit as st

def execution_log():
    st.markdown("<div class='log-title'>EXECUTION LOG</div>", unsafe_allow_html=True)

    container = st.container()
    with container:
        placeholder = st.empty()     

    return placeholder
