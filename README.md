# SKU Image Checker

Paste SKUs, check Backcountry's CDN for images, and download a CSV report.

---

## Setup (one time per computer)

**Requires Python 3.9+**

1. Open Terminal and navigate to the folder containing these files.
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

---

## Running the app

```
streamlit run sku_checker_app.py
```

Your browser will open automatically at `http://localhost:8501`.

---

## Sharing with other editors

Just send them the two files:
- `sku_checker_app.py`
- `requirements.txt`

They follow the same Setup + Run steps above.

---

## Report columns

| Column | Description |
|---|---|
| SKU | The SKU you entered |
| HasImage | YES / NO — whether the main CDN image exists |
| MainType | UNKNOWN (model-detection not enabled by default) |
| TotalImages | Count of main + all variant images found |
| MainImageURL | Direct link to the main image (or — if missing) |
