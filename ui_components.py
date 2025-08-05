import streamlit as st

def apple_metric_card(icon: str, title: str, value: str, delta: str = ""):
    """Creates a custom, Apple-styled metric card."""
    delta_color = "normal"
    if delta:
        if delta.startswith("-"):
            delta_color = "inverse"
        else:
            # Add a plus sign if it's a positive change
            delta = f"+{delta}"

    st.markdown(f"""
    <div style="display: flex; align-items: center; justify-content: start; margin-bottom: 0.5rem;">
        <span style="font-size: 1.5rem; margin-right: 0.75rem;">{icon}</span>
        <span style="font-size: 1rem; color: #A1A1A6;">{title}</span>
    </div>
    <div style="display: flex; align-items: flex-end; justify-content: start;">
        <span style="font-size: 2.25rem; font-weight: 700; line-height: 1;">{value}</span>
        <span style="font-size: 1rem; font-weight: 500; color: {'#FF453A' if delta_color == 'inverse' else '#32D74B'}; margin-left: 0.5rem; margin-bottom: 0.25rem;">{delta}</span>
    </div>
    """, unsafe_allow_html=True)
