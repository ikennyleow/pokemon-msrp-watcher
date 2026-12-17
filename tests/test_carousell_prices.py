"""Unit tests for the daily Carousell price for tracker items (no network)."""

import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import carousell_prices as cp  # noqa: E402

GEM2 = {"id": "g2", "name": "Gem Pack Vol 2", "setName": "Gem Pack Vol 2", "category": "Booster Box",
        "variant": "Simplified Chinese, Shrink", "quantity": 1, "purchasePrice": 65.33, "currentPrice": 75,
        "manualPrice": False, "carousellPrice": True,
        "priceHistory": [{"date": "2026-12-01", "price": 65.33}, {"date": "2026-12-17", "price": 75}]}


def _l(title, price, lid):
    return {"title": title, "price": price, "url": f"https://www.carousell.sg/p/x-{lid}/"}


# Real titles from a Carousell search for "pokemon Gem Pack Vol 2 box", 17 Dec 2026.
LISTINGS = [
    _l("Pokemon Gem Pack Vol.2 Booster Box – Simplified Chinese", 82, 1456367901),
    _l("Pokemon Gem Pack Vol. 2 Chinese Booster Box (Shrinked)", 60, 1389918095),  # a year old
    _l("Pokemon Chinese 151 Vol 1 to 4 Suprise & Hope & Journey & Gathering / Gem Pack Vol 1 to Vol 7 "
       "In Booster Box & Case & Coin Box & Loose Pack", 99, 1393254899),
    _l("[XMAS PROMO] Pokemon TCG Chinese Gem Pack Vol 3 Shrinked Box Gengar Cubone Exclusive Authentic", 80, 1478748334),
    _l("(Guaranteed Authentic) Pokemon Chinese Gem Vol 2 Booster Box 151/Inferno X/UPC/ETB/Storm Emeralda", 85, 1459412537),
    _l("Chinese Pokemon gem pack 2 loose packs single unfiltered box", 4.7, 1466615980),
    _l("Pokémon Gem Pack Vol 2  Booster Box (Gem box 2)", 85, 1457255088),
    _l("Pokemon Gem pack volume 2 Cbb2c Shrinked & Unshrinked simplified chinese Booster box | Sealed box / Case", 80, 1477728783),
    _l("[CDC✅] Pokémon CBB2C Gem Pack VOL.2 Chinese Booster Box", 98, 1448056116),
    _l("Chinese pokemon gem box vol 2 CBB2C", 79, 1479510802),
    _l("Umbreon VMAX Chinese Gem pack vol 2 box hit", 10, 1440650731),
    _l("Pokemon Gem Pack Vol 2  Sets", 12, 1378828159),
    _l("Pokemon TCG Chinese Gem Pack Vol 2 Sylveon Exclusive Shrinked Box Authentic", 83, 1478749075),
    _l("Chinese Pokemon Gem Pack Vol. 7 Booster Box (shrinked)", 38, 1475840788),
]


def test_listing_matches_real_titles():
    m = lambda t: cp.listing_matches(t, GEM2)  # noqa: E731
    assert m("Pokemon Gem Pack Vol.2 Booster Box – Simplified Chinese")
    assert m("Chinese pokemon gem box vol 2 CBB2C")  # "Gem Box", no "Pack"
    assert m("(Guaranteed Authentic) Pokemon Chinese Gem Vol 2 Booster Box 151/Inferno X/UPC/ETB")
    assert m("Pokemon Gem Pack Volume 2 Booster Box")
    assert not m("[XMAS PROMO] Pokemon TCG Chinese Gem Pack Vol 3 Shrinked Box")  # another volume
    assert not m("Pokemon Gem Pack Vol 20 Booster Box")
    assert not m("Pokemon Gem Pack Vol 2 & 3 Booster Boxes")  # two products
    assert not m("Pokemon Gem Pack Vol 2  Sets")  # cards, not a box
    assert not m("Chinese Pokemon gem pack 2 loose packs single unfiltered box")
    assert not m("Pokemon Gem pack volume 2 Booster box | Sealed box / Case")
    assert not m("⭐Pokemon Gem box version 2 volume 1 ver vol⭐151 chinese simplified booster box")


def test_price_is_median_of_cheapest_recent_asks():
    sgd, asks = cp.carousell_price(LISTINGS, GEM2, 1.3)
    # 60 is a year old, 10 is a single card, vol 3 / vol 7 are other products
    assert asks == [79, 82, 83, 85, 85, 98]
    assert sgd == 82


def test_too_few_asks_keeps_the_price():
    sgd, asks = cp.carousell_price(LISTINGS[:2], GEM2, 1.3)
    assert sgd is None and asks == [82]


def test_apply_prices_only_touches_carousell_items():
    other = {"id": "o", "name": "Destined Rivals", "category": "Booster Box", "currentPrice": 280}
    manual = {**GEM2, "id": "m", "carousellPrice": False, "manualPrice": True}
    out = cp.apply_prices([GEM2, other, manual], {"g2": {"sgd": 82, "usd": 63.08, "asks": 6},
                                                   "m": {"sgd": 1, "usd": 1, "asks": 9}}, "2026-12-18")
    g = out[0]
    assert g["currentPrice"] == 63.08 and g["carousellSgd"] == 82 and g["carousellAsks"] == 6
    assert g["priceHistory"][-1] == {"date": "2026-12-18", "price": 63.08} and len(g["priceHistory"]) == 3
    assert out[1] is other and out[2] is manual
    # same day again replaces today's point
    again = cp.apply_prices(out, {"g2": {"sgd": 80, "usd": 61.54, "asks": 5}}, "2026-12-18")
    assert len(again[0]["priceHistory"]) == 3 and again[0]["priceHistory"][-1]["price"] == 61.54


def test_search_url():
    assert cp.search_url(GEM2) == "https://www.carousell.sg/search/pokemon%20Gem%20Pack%20Vol%202%20box"


def test_run_end_to_end_retries_on_conflict(monkeypatch, tmp_path):
    monkeypatch.setattr(cp.w, "STATE_FILE", tmp_path / "s.json")
    monkeypatch.setattr(cp.sd, "tracker_password", lambda: "pw")
    monkeypatch.setattr(cp.w, "_cached", lambda *a: 1.3)
    stored = {"rev": "5", "holdings": [dict(GEM2), {"id": "o", "name": "Destined Rivals", "quantity": 2}]}

    def read(pw):
        return [dict(h) for h in stored["holdings"]], stored["rev"]

    saves = []

    def save(pw, holdings, base_rev):
        saves.append(base_rev)
        if base_rev != stored["rev"]:
            return False
        stored["holdings"], stored["rev"] = holdings, str(int(stored["rev"]) + 1)
        return True

    monkeypatch.setattr(cp, "read_holdings", read)
    monkeypatch.setattr(cp, "save_holdings", save)
    monkeypatch.setattr(cp, "fetch_search_pages", lambda urls: {u: LISTINGS for u in urls})
    # someone edits the tracker after the read: first save is refused, then re-read and saved
    real_read = cp.read_holdings
    calls = {"n": 0}

    def read_then_bump(pw):
        calls["n"] += 1
        out = real_read(pw)
        if calls["n"] == 1:
            stored["rev"] = "6"
        return out

    monkeypatch.setattr(cp, "read_holdings", read_then_bump)
    state = {}
    cp.run_carousell_prices(state, now=dt.datetime(2026, 12, 18, 8, 5))
    assert saves == ["5", "6"]
    g = stored["holdings"][0]
    assert g["carousellSgd"] == 82 and g["currentPrice"] == round(82 / 1.3, 2)
    assert stored["holdings"][1] == {"id": "o", "name": "Destined Rivals", "quantity": 2}
    assert state["carousell_price_date"] == "2026-12-18"
    cp.run_carousell_prices(state, now=dt.datetime(2026, 12, 18, 9, 0))
    assert saves == ["5", "6"]  # once a day


def test_not_before_8am():
    assert not cp.due({}, dt.datetime(2026, 12, 18, 7, 59))
    assert cp.due({}, dt.datetime(2026, 12, 18, 8, 0))
