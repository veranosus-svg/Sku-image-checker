"""
sku_checker_app.py
------------------
Streamlit web app for the Backcountry SKU Image Checker.

Usage:
    streamlit run sku_checker_app.py

Paste SKUs (one per line) into the text box, click "Run Check",
and download the results as a CSV.
"""

import re
import csv
import io
from typing import List, Tuple

import streamlit as st

# ─── Core logic (from check_model_report.py) ──────────────────────────────────

SKU_EXT_RE = re.compile(r"(?i)\.jpe?g$")


def normalize_sku(line: str) -> str:
    return SKU_EXT_RE.sub("", line.strip())


def parse_sku(sku: str) -> Tuple[str, str, str]:
    if "-" in sku:
        style, color = sku.split("-", 1)
    else:
        style, color = sku, ""
    brand = style[:3]
    return brand.upper(), style.upper(), color.upper()


def main_image_url(brand: str, style: str, color: str) -> str:
    return f"https://content.backcountry.com/images/items/1200/{brand}/{style}/{color}.jpg"


def probe_url(url: str, timeout: float = 5.0) -> bool:
    try:
        import requests
        r = requests.head(url, timeout=timeout, allow_redirects=True)
        return r.status_code == 200
    except Exception:
        return False


def count_additional_images(brand: str, style: str, color: str) -> int:
    suffixes = []
    for i in range(2, 11):
        suffixes.append(f"_{i}.jpg")
    for i in range(1, 11):
        suffixes.append(f"_D{i}.jpg")
    for i in range(1, 11):
        suffixes.append(f"_M{i}.jpg")
    suffixes.extend(["_BACK.jpg", "_Back.jpg", "_back.jpg"])

    base = f"https://content.backcountry.com/images/items/1200/{brand}/{style}/{color}"
    return sum(1 for s in suffixes if probe_url(base + s))


def check_sku(sku: str) -> dict:
    brand, style, color = parse_sku(sku)
    main_url = main_image_url(brand, style, color)
    has_main = probe_url(main_url)
    if has_main:
        extra = count_additional_images(brand, style, color)
        total = 1 + extra
    else:
        total = 0
    return {
        "SKU": sku,
        "HasImage": "YES" if has_main else "NO",
        "MainType": "UNKNOWN",
        "TotalImages": total,
        "MainImageURL": main_url if has_main else "—",
    }


# ─── Streamlit UI ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="SKU Image Checker",
    page_icon="🖼️",
    layout="centered",
)

st.title("🖼️ SKU Image Checker")
st.caption("Checks Backcountry's CDN for product images and exports a report.")

st.divider()

# ── Input ──────────────────────────────────────────────────────────────────────
sku_input = st.text_area(
    "Paste SKUs here — one per line",
    height=200,
    placeholder="PATZAXS-BLA\nARCTBLK-RED\n...",
)

run_col, clear_col = st.columns([3, 1])
run_btn = run_col.button("▶ Run Check", type="primary", use_container_width=True)
clear_btn = clear_col.button("✕ Clear", use_container_width=True)

if clear_btn:
    st.session_state.pop("results", None)
    st.rerun()

# ── Run ────────────────────────────────────────────────────────────────────────
if run_btn:
    raw_lines = [l.strip() for l in sku_input.splitlines()]
    skus = [normalize_sku(l) for l in raw_lines if l and not l.startswith("#")]

    if not skus:
        st.warning("No SKUs found — please paste at least one SKU above.")
    else:
        results = []
        progress = st.progress(0, text="Starting…")
        status_text = st.empty()

        for i, sku in enumerate(skus):
            status_text.text(f"Checking {sku}  ({i + 1} / {len(skus)})")
            results.append(check_sku(sku))
            progress.progress((i + 1) / len(skus), text=f"{i + 1} / {len(skus)} checked")

        progress.empty()
        status_text.empty()
        st.session_state["results"] = results
        st.success(f"Done — {len(results)} SKUs checked.")

# ── Results ────────────────────────────────────────────────────────────────────
if "results" in st.session_state:
    results = st.session_state["results"]

    import pandas as pd
    df = pd.DataFrame(results)

    # Summary metrics
    total   = len(df)
    has_img = (df["HasImage"] == "YES").sum()
    missing = total - has_img

    m1, m2, m3 = st.columns(3)
    m1.metric("Total SKUs",    total)
    m2.metric("✅ Has Image",  int(has_img))
    m3.metric("❌ No Image",   int(missing))

    st.divider()

    # Highlight rows with no image
    def highlight_missing(row):
        if row["HasImage"] == "NO":
            return ["background-color: #fff0f0"] * len(row)
        return [""] * len(row)

    st.dataframe(
        df.style.apply(highlight_missing, axis=1),
        use_container_width=True,
        hide_index=True,
    )

    # CSV download
    csv_buf = io.StringIO()
    df.to_csv(csv_buf, index=False)
    st.download_button(
        label="⬇ Download CSV",
        data=csv_buf.getvalue(),
        file_name="sku_image_report.csv",
        mime="text/csv",
        type="primary",
        use_container_width=True,
    )
