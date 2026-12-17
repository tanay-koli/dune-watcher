"""Single check, meant to be run on a schedule by GitHub Actions."""
import os
import requests
from playwright.sync_api import sync_playwright

TOPIC = os.environ["NTFY_TOPIC"]
DATES = [d.strip() for d in os.environ.get("DATES", "20261221,20261222").split(",")]
URL = ("https://in.bookmyshow.com/movies/mumbai/dune-part-three/"
       "buytickets/ET00526290/{d}?etCodes=ET00526290&language=english")


def main():
    live = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"])
        page = browser.new_page(
            viewport={"width": 1400, "height": 900},
            user_agent=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"))
        for d in DATES:
            try:
                url = URL.format(d=d)
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(10000)
                body = page.inner_text("body").lower()
                ok = ("miraj" in body) and (d in page.url)
                print(d, "LISTED" if ok else "not yet",
                      "| title:", page.title(), "| url ok:", d in page.url)
                if not ok:
                    print("   page text:", body[:150].replace("\n", " "))
                if ok:
                    live.append(d)
            except Exception as e:
                print(d, "check failed:", e)
        browser.close()

    if live:
        requests.post(
            f"https://ntfy.sh/{TOPIC}",
            data=f"Miraj IMAX shows for Dune 3 are live for: {', '.join(live)}. Book now!".encode(),
            headers={"Title": "Dune 3 listing is live", "Priority": "urgent",
                     "Click": URL.format(d=live[0])},
            timeout=15)
        open("found.flag", "w").write(",".join(live))


if __name__ == "__main__":
    main()
