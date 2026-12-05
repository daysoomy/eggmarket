"""
components/footer.py - Bagian paling bawah setiap halaman.
"""

from datetime import date

import streamlit as st


def render_footer() -> None:
    st.html(
        f"""
        <footer class="em-footer">
          <div><strong>EggMarket</strong> &middot; Katalog telur dari peternak dan pedagang lokal.</div>
          <div>Transaksi dilakukan langsung antara pembeli dan penjual melalui WhatsApp.</div>
          <div class="em-footer-small">&copy; {date.today().year} EggMarket &middot; Proyek pembelajaran Python &amp; Streamlit</div>
        </footer>
        """
    )
