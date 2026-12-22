import time
import requests
from src.config import ODS_FACT_SHEETS, ODS_HTML_DIR

HEADERS = {
    "User-Agent": "fitness-evidence-rag/0.1 (portfolio project; educational use)"
}


def download_all_fact_sheets() -> None:
    ODS_HTML_DIR.mkdir(parents=True, exist_ok=True)

    for sheet in ODS_FACT_SHEETS:
        out_path = ODS_HTML_DIR / f"{sheet['slug']}.html"
        if out_path.exists() and out_path.stat().st_size > 1000:
            print(f"[skip] {out_path.name} already downloaded")
            continue

        print(f"[fetch] {sheet['title']} ...")
        resp = requests.get(sheet["url"], headers=HEADERS, timeout=30)
        resp.raise_for_status()
        out_path.write_text(resp.text, encoding="utf-8")
        time.sleep(1.0)  # Polite pause between requests

    print(f"\nDone. Saved fact sheets to: {ODS_HTML_DIR}")


if __name__ == "__main__":
    download_all_fact_sheets()