"""
Daily Carousell market price for tracker items TCGplayer doesn't list
(Mac only, Dec 2026).

Simplified Chinese product (Gem Pack Vol 2-5, ...) has no TCGplayer price,
so those holdings are set to "Market price from: Carousell asks" in the
tracker. Once a day this searches Carousell for each one, keeps the
listings that are that product, and writes the median of the cheapest
CHEAPEST_N asks back into the tracker as its market price (stored in USD
like every other price, plus the S$ figure and how many asks it used).

Asking prices, not sold prices: what you'd have to undercut to sell today.
Only items marked "Carousell asks" are touched, and only their price fields.
A product with fewer than MIN_ASKS matching listings keeps its last price.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import statistics
import sys
from urllib.parse import quote

import requests

import pokemon_msrp_watcher as w
import sell_digest as sd

PRICE_HOUR = 8  # local time on the Mac: before the 9am sell digest, which then uses the new prices
CHEAPEST_N = 3
MIN_ASKS = 2
# Asks outside this band around the item's current price aren't the product
# as sold: single packs, deposits, cases, S$1 placeholders, typo prices.
LOW_BAND, HIGH_BAND = 0.4, 2.5
SAVE_TRIES = 3

_VOL = re.compile(r"\b(?:vol(?:ume)?|v)\s*\.?\s*(\d+)\b")
_BOX = re.compile(r"\b(box(es)?|display)\b")
_NOT_ONE_BOX = re.compile(r"\b(cases?|cartons?)\b")


def is_carousell_priced(h: dict) -> bool:
    return bool(h.get("carousellPrice"))


def _words(text: str) -> str:
    """Lowercase words only, with 'Vol.2' / 'Volume 2' / 'V2' all read as '2'
    so the volume number sits right after the product name."""
    t = (text or "").lower().replace("é", "e")
    t = _VOL.sub(r" \1 ", t)
    return " ".join(re.findall(r"[a-z0-9]+", t))


def _name_pattern(name: str) -> re.Pattern:
    """The product name as whole words in order. Sellers drop "Pack" and slip
    "Box"/"Booster" into the middle ("Gem Box Vol 2", "Gem Vol 2 Booster Box"),
    and a number may not be followed by another ("Gem Pack Vol 2 & 3")."""
    tokens = name.split()
    pieces = [f"(?:pack )?" if (t == "pack" and i) else f"{re.escape(t)} " for i, t in enumerate(tokens)]
    body = "(?:(?:box|booster) )*".join(pieces)
    tail = r"(?!\d)" if tokens[-1].isdigit() else ""
    return re.compile(f" {body}{tail}")  # searched in " <words> " (padded)


def listing_matches(title: str, holding: dict) -> bool:
    """True when a Carousell listing is this holding's product, as one sealed unit."""
    name = _words(holding.get("setName") or holding.get("name"))
    if not name or w._NOT_SEALED_LISTING.search(title):
        return False
    words = _words(title)
    if not _name_pattern(name).search(f" {words} "):
        return False
    category = holding.get("category") or ""
    if category == "Booster Box":
        return bool(_BOX.search(words)) and not _NOT_ONE_BOX.search(words)
    wanted = sd.TRACKER_CATEGORIES.get(category)
    if category == "Other" and holding.get("variant"):
        wanted = w.classify(f"pokemon {holding['variant']}")
    return wanted is None or w.classify(f"pokemon {title}") == wanted


def search_url(holding: dict) -> str:
    name = (holding.get("setName") or holding.get("name") or "").strip()
    category = holding.get("category")
    # "box", not "booster box": many box listings say just "Gem Box Vol 2" or "Shrinked Box"
    product = holding.get("variant") if category == "Other" else ("box" if category == "Booster Box" else category)
    return "https://www.carousell.sg/search/" + quote(f"pokemon {name} {product or ''}".strip())


def carousell_price(listings: list[dict], holding: dict, usd_sgd: float) -> tuple[float | None, list[float]]:
    """(S$ price or None, the asks used). Median of the cheapest few asks that
    are this product, within a sane band around the current price."""
    current_sgd = float(holding.get("currentPrice") or 0) * usd_sgd
    newest = max((sd._numeric_id(x["url"]) for x in listings), default=0)
    asks = sorted(
        x["price"] for x in listings
        if listing_matches(x["title"], holding)
        and not sd.is_stale(x["url"], newest)
        and (not current_sgd or LOW_BAND * current_sgd <= x["price"] <= HIGH_BAND * current_sgd)
    )
    if len(asks) < MIN_ASKS:
        return None, asks
    return round(statistics.median(asks[:CHEAPEST_N]), 2), asks


def with_price(h: dict, usd: float, today: str) -> dict:
    """Same price-history rule as the tracker (withPrice in priceMatching.js)."""
    hist = list(h.get("priceHistory") or [])
    i = next((k for k, p in enumerate(hist) if p.get("date") == today), -1)
    if len(hist) > 1 and i >= 0:
        hist[i] = {"date": today, "price": usd}
    else:
        hist.append({"date": today, "price": usd})
    return {**h, "currentPrice": usd, "priceHistory": hist}


def apply_prices(holdings: list[dict], prices: dict[str, dict], today: str) -> list[dict]:
    """prices: {holding id: {"sgd", "usd", "asks"}}. Only those rows change."""
    out = []
    for h in holdings:
        p = prices.get(h.get("id"))
        if p and is_carousell_priced(h):
            h = with_price(h, p["usd"], today)
            h["carousellSgd"] = p["sgd"]
            h["carousellAsks"] = p["asks"]
        out.append(h)
    return out


# ----------------------------------------------------------------------
# I/O: tracker storage (revision-checked, see api/storage.js) and Carousell
# ----------------------------------------------------------------------
def read_holdings(password: str) -> tuple[list[dict], str]:
    resp = requests.get(sd.TRACKER_STORAGE_URL, params={"key": "holdings"},
                        headers={"x-app-password": password}, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return json.loads(data["value"]), str(data.get("rev", "0"))


def save_holdings(password: str, holdings: list[dict], base_rev: str) -> bool:
    """False when the holdings changed since they were read (HTTP 409)."""
    resp = requests.post(
        sd.TRACKER_STORAGE_URL,
        headers={"x-app-password": password, "Content-Type": "application/json"},
        json={"key": "holdings", "baseRev": base_rev,
              "value": json.dumps(holdings, ensure_ascii=False, separators=(",", ":"))},
        timeout=30,
    )
    if resp.status_code == 409:
        return False
    resp.raise_for_status()
    return True


def fetch_search_pages(urls: list[str]) -> dict[str, list[dict]]:
    from playwright.sync_api import sync_playwright

    results: dict[str, list[dict]] = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page(user_agent=w.HEADERS["User-Agent"])
            for url in urls:
                try:
                    page.goto(url, timeout=30000, wait_until="load")
                    page.wait_for_timeout(3000)
                    results[url] = sd._parse_cards(page.content(), url)
                except Exception as exc:  # noqa: BLE001
                    print(f"[warn] carousell price search failed: {exc}", file=sys.stderr)
                    results[url] = []
        finally:
            browser.close()
    return results


def due(state: dict, now: dt.datetime) -> bool:
    return now.hour >= PRICE_HOUR and state.get("carousell_price_date") != now.date().isoformat()


def run_carousell_prices(state: dict, now: dt.datetime | None = None) -> None:
    now = now or dt.datetime.now()
    if not due(state, now):
        return
    password = sd.tracker_password()
    if not password:
        print("[cprice] skipped: no tracker_password in secrets.json")
        return
    try:
        holdings, rev = read_holdings(password)
    except Exception as exc:  # noqa: BLE001
        print(f"[error] carousell prices: couldn't read tracker holdings: {exc}")
        return
    targets = [h for h in holdings if is_carousell_priced(h) and (h.get("quantity") or 0) > 0]
    if not targets:
        state["carousell_price_date"] = now.date().isoformat()
        w.save_state(state)
        return

    usd_sgd = float(w._cached("usd_sgd", w.fetch_usd_sgd_rate, 24, w.FALLBACK_USD_SGD))
    urls = {h["id"]: search_url(h) for h in targets}
    pages = fetch_search_pages(sorted(set(urls.values())))
    if not any(pages.values()):
        print("[cprice] Carousell returned nothing (blocked or offline?); will retry next run")
        return

    prices, report = {}, []
    for h in targets:
        sgd, asks = carousell_price(pages.get(urls[h["id"]], []), h, usd_sgd)
        label = f"{h.get('setName') or h.get('name')}"
        if sgd is None:
            report.append(f"{label}: {len(asks)} ask(s), kept last price")
            continue
        prices[h["id"]] = {"sgd": sgd, "usd": round(sgd / usd_sgd, 2), "asks": len(asks)}
        report.append(f"{label}: S${sgd:.0f} from {len(asks)} asks")
    print("[cprice] " + "; ".join(report))

    if prices:
        today = now.date().isoformat()
        for _ in range(SAVE_TRIES):
            try:
                if save_holdings(password, apply_prices(holdings, prices, today), rev):
                    break
                holdings, rev = read_holdings(password)  # changed meanwhile: re-apply to the latest
            except Exception as exc:  # noqa: BLE001
                print(f"[error] carousell prices: couldn't save to tracker: {exc}")
                return
        else:
            print("[error] carousell prices: tracker kept changing, not saved")
            return
    state["carousell_price_date"] = now.date().isoformat()
    w.save_state(state)


if __name__ == "__main__":
    # Run by mac/run_local.sh just before the watcher, so the 9am sell digest
    # sees the new prices. WATCHER_MODE=local there, so this shares the Mac's state file.
    _state = w.load_state()
    run_carousell_prices(_state)
