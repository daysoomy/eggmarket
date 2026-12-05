"""
components/styles.py - Memuat CSS kustom dari assets/styles/main.css.
"""

import streamlit as st

import config


def load_css() -> None:
    """st.html dengan Path ke file .css otomatis dibungkus tag <style>
    dan tidak memakan tempat di halaman."""
    if config.CSS_PATH.exists():
        st.html(config.CSS_PATH)
