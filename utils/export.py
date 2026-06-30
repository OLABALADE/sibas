"""Reusable CSV / PDF export helpers for dataframes shown across the app."""

from __future__ import annotations

from io import BytesIO

import pandas as pd
import streamlit as st


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode()


def to_pdf_bytes(df: pd.DataFrame, title: str) -> bytes:
    from reportlab.lib.pagesizes import landscape, A4
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=landscape(A4),
        leftMargin=20, rightMargin=20, topMargin=30, bottomMargin=20,
    )
    styles = getSampleStyleSheet()
    elements = [Paragraph(title, styles["Title"]), Spacer(1, 12)]

    col_names = [str(c) for c in df.columns]
    data = [col_names] + [[str(v) for v in row] for _, row in df.iterrows()]

    col_width = (landscape(A4)[0] - 40) / max(len(col_names), 1)
    table = Table(data, colWidths=[col_width] * len(col_names), repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2d55d6")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6fb")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d0d0d0")),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    elements.append(table)
    doc.build(elements)
    return buf.getvalue()


def export_buttons(df: pd.DataFrame, filename_base: str, title: str, key_prefix: str = "") -> None:
    """Render a CSV + PDF download button pair for the given dataframe."""
    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            ":material/download: Export CSV",
            to_csv_bytes(df),
            f"{filename_base}.csv",
            "text/csv",
            use_container_width=True,
            key=f"{key_prefix}_csv",
        )
    with c2:
        try:
            st.download_button(
                ":material/picture_as_pdf: Export PDF",
                to_pdf_bytes(df, title),
                f"{filename_base}.pdf",
                "application/pdf",
                use_container_width=True,
                key=f"{key_prefix}_pdf",
            )
        except Exception:
            st.info("Install reportlab to enable PDF export: `pip install reportlab`")
