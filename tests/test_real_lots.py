"""Kinds of lots seen on Carousell, with a known answer.

The cards were read from each listing's photos by eye, the way Claude is asked
to list them, and the prices are TCGplayer market prices (US$) of 22 to 24 Dec
2026 from tcgcsv.com. So these check the matching and the verdicts, not how
well Claude reads a photo: ./mac/lot_check.sh try does that."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import lot_check as lc  # noqa: E402
import pokemon_msrp_watcher as w  # noqa: E402

USD_SGD = 1.29
S = dict(lc.DEFAULTS)

# set | name | number | rarity | HP | attack | finish | US$
TABLE = """
Base Set|Zapdos|016/102|Holo Rare|90|Thunder|Holofoil|55.46
Base Set|Gyarados|006/102|Holo Rare|100|Dragon Rage|Holofoil|53.03
Base Set|Charmeleon|024/102|Uncommon|80|Slash|Normal|4.05
Base Set|Farfetch'd|027/102|Uncommon|50|Leek Slap|Normal|1.39
Base Set|Jynx|031/102|Uncommon|70|Doubleslap|Normal|0.91
Base Set|Wartortle|042/102|Uncommon|70|Withdraw|Normal|5.46
Base Set|Caterpie|045/102|Common|40|String Shot|Normal|1.07
Base Set|Machop|052/102|Common|50|Low Kick|Normal|0.65
Base Set|Metapod|054/102|Common|70|Stiffen|Normal|1.01
Base Set|Pidgey|057/102|Common|40|Whirlwind|Normal|2.46
Base Set|Ponyta|060/102|Common|40|Smash Kick|Normal|0.96
Base Set|Staryu|065/102|Common|40|Slap|Normal|0.77
Base Set|Tangela|066/102|Common|50|Bind|Normal|1.19
Base Set|Weedle|069/102|Common|40|Poison Sting|Normal|0.58
Base Set 2|Zapdos|020/130|Holo Rare|90|Thunder|Holofoil|50.10
Base Set 2|Gyarados|007/130|Holo Rare|100|Dragon Rage|Holofoil|71.31
Base Set 2|Charmeleon|035/130|Uncommon|80|Slash|Normal|2.12
Base Set 2|Wartortle|063/130|Uncommon|70|WIthdraw|Normal|1.63
Base Set 2|Pidgey|086/130|Common|40|Whirlwind|Normal|1.90
Neo Destiny|Cyndaquil|061/105|Common|40|Smokescreen|1st Edition|22.15
Neo Destiny|Cyndaquil|061/105|Common|40|Smokescreen|Unlimited|3.52
Neo Destiny|Girafarig|066/105|Common|60|Tail Bite|1st Edition|16.46
Neo Destiny|Girafarig|066/105|Common|60|Tail Bite|Unlimited|10.52
Neo Destiny|Growlithe|068/105|Common|50|Bite|1st Edition|20.67
Neo Destiny|Growlithe|068/105|Common|50|Bite|Unlimited|5.45
WoTC Promo|Mewtwo (Movie Promo)|03/53|Promo|70|Energy Absorption|Normal|39.19
WoTC Promo|Mewtwo (12)|12/53|Promo|60|Energy Control|Normal|159.27
WoTC Promo|Mewtwo (14)|14/53|Promo|70|Energy Absorption|Normal|34.62
SWSH04: Vivid Voltage|Allister|146/185|Uncommon|||Normal|0.12
SWSH04: Vivid Voltage|Allister (Full Art)|179/185|Ultra Rare|||Holofoil|5.23
SWSH04: Vivid Voltage|Allister (Secret)|192/185|Secret Rare|||Holofoil|5.21
SWSH04: Vivid Voltage|Opal|158/185|Uncommon|||Normal|0.11
SWSH04: Vivid Voltage|Opal (Full Art)|184/185|Ultra Rare|||Holofoil|1.45
SWSH04: Vivid Voltage|Opal (Secret)|197/185|Secret Rare|||Holofoil|3.71
SWSH08: Fusion Strike|Schoolboy|238/264|Uncommon|||Normal|0.08
SWSH08: Fusion Strike|Schoolboy (Full Art)|261/264|Ultra Rare|||Holofoil|1.39
SWSH08: Fusion Strike|Dancer|232/264|Uncommon|||Normal|0.12
SWSH08: Fusion Strike|Dancer (Full Art)|259/264|Ultra Rare|||Holofoil|1.33
SWSH07: Evolving Skies|Gordie|149/203|Uncommon|||Normal|0.09
SWSH07: Evolving Skies|Gordie (Full Art)|201/203|Ultra Rare|||Holofoil|1.99
SWSH07: Evolving Skies|Gordie (Secret)|223/203|Secret Rare|||Holofoil|3.40
SWSH11: Lost Origin Trainer Gallery|Boss's Orders|TG24/TG30|Ultra Rare|||Holofoil|7.97
SWSH10: Astral Radiance Trainer Gallery|Milo|TG27/TG30|Ultra Rare|||Holofoil|2.49
Celebrations|Professor's Research [Professor Oak]|023/025|Holo Rare|||Holofoil|0.30
Celebrations|Professor's Research [Professor Oak] (Full Art)|024/025|Ultra Rare|||Holofoil|0.84
SWSH12: Silver Tempest|Lugia V|138/195|Ultra Rare|220|Read the Wind|Holofoil|15.21
SWSH12: Silver Tempest Trainer Gallery|Druddigon|TG09/TG30|Ultra Rare|120|Revenge|Holofoil|3.83
ME02: Phantasmal Flames|Dewgong - 022/094|022/094|Common|130|Slam|Normal|0.10
ME02: Phantasmal Flames|Dewgong - 097/094|097/094|Illustration Rare|130|Slam|Holofoil|3.49
ME02: Phantasmal Flames|Flygon - 053/094|053/094|Rare|150|Cutting Wind|Holofoil|0.14
ME02: Phantasmal Flames|Flygon - 101/094|101/094|Illustration Rare|150|Cutting Wind|Holofoil|3.87
SV: Paldean Fates|Pawmi - 142/091|142/091|Shiny Rare|60|Toss|Holofoil|6.25
SV: Paldean Fates|Pawmi - 226/091|226/091|Illustration Rare|60|Light Punch|Holofoil|2.85
SV08: Surging Sparks|Milotic ex - 042/191|042/191|Double Rare|270|Hypno Splash|Holofoil|0.63
SV08: Surging Sparks|Milotic ex - 217/191|217/191|Ultra Rare|270|Hypno Splash|Holofoil|2.0
SV08: Surging Sparks|Milotic ex - 237/191|237/191|Special Illustration Rare|270|Hypno Splash|Holofoil|96.65
SV: Scarlet & Violet Promo Cards|Koraidon ex - 029|029|Promo|230|Wild Impact|Holofoil|0.45
SV: Scarlet & Violet Promo Cards|Koraidon ex - 197|197|Promo|230|Claw Slash|Holofoil|0.51
ME: Ascended Heroes|Beautifly - 013/217|013/217|Uncommon|130|Stun Spore|Normal|0.15
ME: Ascended Heroes|Stunfisk ex - 114/217|114/217|Double Rare|210|Big Bite|Holofoil|0.52
ME: 30th Celebration|Kommo-o - 143/128|143/128|Illustration Rare|180|Blazing Uppercut|Holofoil|0.78
ME: 30th Celebration|Pikachu - 026/128|026/128|Pikachu Rare|70|Peer At|Holofoil|0.42
ME: 30th Celebration|Pikachu - 027/128|027/128|Pikachu Rare|80|Nap|Holofoil|0.52
ME: 30th Celebration|Pikachu - 031/128|031/128|Pikachu Rare|50|Gnaw|Holofoil|0.36
ME: 30th Celebration|Pikachu - 038/128|038/128|Pikachu Rare|60|Targeted Spark|Holofoil|0.40
ME: 30th Celebration|Pikachu - 040/128|040/128|Pikachu Rare|80|Overwriting Bolt|Holofoil|1.76
ME: 30th Celebration|Pikachu - 046/128|046/128|Pikachu Rare|60|Get Some Air|Holofoil|0.38
ME: 30th Celebration|Pikachu - 048/128|048/128|Pikachu Rare|70|Store Up|Holofoil|0.37
ME: 30th Celebration|Pikachu - 159/128|159/128|Futuristic Rare|60||Holofoil|29.91
ME: 30th Celebration Classic Collection|Uxie|43/146|Classic Collection|70|Psychic Restore|Holofoil|1.69
ME: 30th Celebration Classic Collection|Zacian V|138/202|Classic Collection|220|Brave Blade|Holofoil|4.33
ME: 30th Celebration Classic Collection|Sneasel|25/111|Classic Collection|60|Fury Swipes|Holofoil|1.83
ME: 30th Celebration Classic Collection|Palkia LV.X|106/106|Classic Collection|120|Hydro Reflect|Holofoil|5.19
ME: 30th Celebration Classic Collection|Buzzwole GX|57/111|Classic Collection|190|Jet Punch|Holofoil|1.58
ME: 30th Celebration Classic Collection|Scizor ex|108/115|Classic Collection|120|Steel Wing|Holofoil|5.99
ME: 30th Celebration Classic Collection|M Gardevoir EX|106/160|Classic Collection|210|Brilliant Arrow|Holofoil|6.48
ME: 30th Celebration Classic Collection|Magikarp|203/193|Classic Collection|30|Expert Splasher|Holofoil|55.47
ME: 30th Celebration Classic Collection|Greninja BREAK|41/122|Classic Collection|170||Holofoil|6.01
jp M6a: MEGA Expansion 30th Celebration|Metagross|146/103|Classic Collection|||Holofoil|4.82
jp M6a: MEGA Expansion 30th Celebration|Fuecoco ex|009/103|Double Rare|||Holofoil|0.35
jp M6a: MEGA Expansion 30th Celebration|Fuecoco ex|124/103|Special Art Rare|||Holofoil|9.14
jp M6a: MEGA Expansion 30th Celebration|Shining Celebi|141/103|Classic Collection|||Holofoil|11.08
jp M6a: MEGA Expansion 30th Celebration|Pikachu|017/103|Pikachu Rare|||Holofoil|0.66
jp M6a: MEGA Expansion 30th Celebration|Pikachu|018/103|Pikachu Rare|||Holofoil|0.60
jp M6a: MEGA Expansion 30th Celebration|Pikachu|019/103|Pikachu Rare|||Holofoil|0.91
jp M6a: MEGA Expansion 30th Celebration|Pikachu|020/103|Pikachu Rare|||Holofoil|0.81
jp M6a: MEGA Expansion 30th Celebration|Pikachu|021/103|Pikachu Rare|||Holofoil|0.90
jp M6a: MEGA Expansion 30th Celebration|Pikachu|022/103|Pikachu Rare|||Holofoil|1.19
jp M6a: MEGA Expansion 30th Celebration|Pikachu|023/103|Pikachu Rare|||Holofoil|0.59
jp M6a: MEGA Expansion 30th Celebration|Pikachu|024/103|Pikachu Rare|||Holofoil|0.50
jp M6a: MEGA Expansion 30th Celebration|Pikachu|025/103|Pikachu Rare|||Holofoil|1.00
jp M6a: MEGA Expansion 30th Celebration|Pikachu|026/103|Pikachu Rare|||Holofoil|1.57
jp M6a: MEGA Expansion 30th Celebration|Pikachu|027/103|Pikachu Rare|||Holofoil|0.76
jp M6a: MEGA Expansion 30th Celebration|Pikachu|028/103|Pikachu Rare|||Holofoil|0.89
jp M6a: MEGA Expansion 30th Celebration|Pikachu|029/103|Pikachu Rare|||Holofoil|0.66
jp M6a: MEGA Expansion 30th Celebration|Pikachu|030/103|Pikachu Rare|||Holofoil|1.01
jp M6a: MEGA Expansion 30th Celebration|Pikachu|031/103|Pikachu Rare|||Holofoil|0.86
jp M6a: MEGA Expansion 30th Celebration|Pikachu|032/103|Pikachu Rare|||Holofoil|0.74
jp M6a: MEGA Expansion 30th Celebration|Pikachu|033/103|Pikachu Rare|||Holofoil|0.96
jp M6a: MEGA Expansion 30th Celebration|Pikachu|034/103|Pikachu Rare|||Holofoil|2.73
jp M6a: MEGA Expansion 30th Celebration|Pikachu|035/103|Pikachu Rare|||Holofoil|0.65
jp M6a: MEGA Expansion 30th Celebration|Pikachu|036/103|Pikachu Rare|||Holofoil|0.82
jp M6a: MEGA Expansion 30th Celebration|Pikachu|037/103|Pikachu Rare|||Holofoil|0.88
jp M6a: MEGA Expansion 30th Celebration|Pikachu|038/103|Pikachu Rare|||Holofoil|1.00
jp M6a: MEGA Expansion 30th Celebration|Pikachu|039/103|Pikachu Rare|||Holofoil|0.91
jp M6a: MEGA Expansion 30th Celebration|Pikachu|040/103|Pikachu Rare|||Holofoil|1.45
jp M6a: MEGA Expansion 30th Celebration|Pikachu|041/103|Pikachu Rare|||Holofoil|1.20
jp M6a: MEGA Expansion 30th Celebration|Pikachu|042/103|Pikachu Rare|||Holofoil|1.53
jp M6a: MEGA Expansion 30th Celebration|Pikachu|043/103|Pikachu Rare|||Holofoil|1.28
jp M6a: MEGA Expansion 30th Celebration|Pikachu|044/103|Pikachu Rare|||Holofoil|0.77
jp M6a: MEGA Expansion 30th Celebration|Pikachu|045/103|Pikachu Rare|||Holofoil|0.86
jp M6a: MEGA Expansion 30th Celebration|Pikachu|046/103|Pikachu Rare|||Holofoil|1.05
jp M6a: MEGA Expansion 30th Celebration|Pikachu|136/103|None|||Holofoil|24.04
jp S6K: Jet-Black Spirit|Gengar|027/070|Rare|130|Pain Burst|Holofoil|6.29
jp S4a: Shiny Star V|Gengar|071/190|None|110|Hypnoblast|Normal|13.49
jp S12a: VSTAR Universe|Gengar|048/172|None|120|Screaming Circle|Holofoil|2.06
"""


def _catalog():
    out: dict = {"3/groups": [], "85/groups": []}
    ids: dict = {}
    for n, row in enumerate(TABLE.strip().splitlines(), 1):
        group, name, number, rarity, hp, attack, finish, usd = row.split("|")
        cat = "85" if group.startswith("jp ") else "3"
        group = group.removeprefix("jp ")
        if (cat, group) not in ids:
            ids[cat, group] = len(ids) + 1
            out[f"{cat}/groups"].append({"groupId": ids[cat, group], "name": group})
        base = f"{cat}/{ids[cat, group]}"
        products = out.setdefault(f"{base}/products", [])
        prices = out.setdefault(f"{base}/prices", [])
        found = next((p for p in products if (p["name"], p["number"]) == (name, number)), None)
        if not found:
            data = {"Number": number, "Rarity": rarity, "HP": hp, "Attack 1": f"[C] {attack} (10)" if attack else ""}
            found = {"productId": n, "name": name, "number": number,
                     "extendedData": [{"name": k, "value": v} for k, v in data.items() if v]}
            products.append(found)
        prices.append({"productId": found["productId"], "marketPrice": float(usd), "subTypeName": finish})
    return out


CATALOG = _catalog()


def c(name, sets, number=None, look="standard", finish="holo", **over):
    """A card as Claude would list it. A number means it can be read in the photo."""
    return {"name": name, "number": number, "number_is_legible": bool(number), "sets": sets.split("; "),
            "attack": None, "hp": None, "language": "english", "look": look, "finish": finish, "variant": "none",
            "condition": "cannot_tell", "quantity": 1, "seen_in_photo": True, "sure": True,
            "could_be_valuable": False, **over}


def lot(price, *cards, rest="nothing_else", bulk=0, concerns=(), contents="loose_cards"):
    return price, {"contents": contents, "cards": list(cards), "bulk_count": bulk, "unreadable_count": 0,
                   "rest_of_lot": rest, "concerns": list(concerns)}


def verdict(entry, tmp_path, condition=None):
    price, raw = entry
    if condition:
        raw = {**raw, "cards": [{**card, "condition": condition} for card in raw["cards"]]}
    answer = lc.clean_answer(raw)
    answer.warned = condition == "worn"
    prices = lc.CardPrices(fetch=lambda u: CATALOG[u.replace(w.TCGCSV + "/", "")], cache_dir=tmp_path)
    priced, unpriced = lc.price_cards(answer, prices, USD_SGD, S)
    return lc.decide(price, answer, priced, unpriced, S)


BS = "Base Set; Base Set 2"
CC = "ME: 30th Celebration Classic Collection"
EN30, JP30 = "ME: 30th Celebration", "M6a: MEGA Expansion 30th Celebration"
VV, FS = "SWSH04: Vivid Voltage", "SWSH08: Fusion Strike"
JP = {"language": "japanese"}
OLD = {"finish": "normal"}

# Made up, from real cards and prices
VINTAGE_5 = lot(30, c("Zapdos", BS, "16/102", could_be_valuable=True), c("Gyarados", BS, "6/102", could_be_valuable=True),
                c("Charmeleon", BS, "24/102", **OLD), c("Wartortle", BS, "42/102", **OLD), c("Machop", BS, **OLD))

# S$80: 13 Base Set and 3 Neo Destiny commons and uncommons
VINTAGE_16 = lot(
    80, *[c(n, BS, **OLD, attack=a) for n, a in
          [("Charmeleon", "Slash"), ("Farfetch'd", "Leek Slap"), ("Jynx", "Doubleslap"), ("Wartortle", "Withdraw"),
           ("Caterpie", "String Shot"), ("Machop", "Low Kick"), ("Metapod", "Stiffen"), ("Pidgey", "Whirlwind"),
           ("Ponyta", "Smash Kick"), ("Tangela", "Bind"), ("Weedle", "Poison Sting")]],
    c("Staryu", BS, **OLD, attack="Slap", quantity=2),
    *[c(n, "Neo Destiny", **OLD) for n in ("Cyndaquil", "Girafarig", "Growlithe")])

# S$40: three Japanese cards, numbers legible
CELEBI_3 = lot(40, c("Metagross", JP30, "146/103", **JP), c("Shining Celebi", JP30, "141/103", **JP),
               c("Fuecoco ex", JP30, "124/103", "full_art", **JP))

# S$148: nine 30th Celebration Classic Collection cards
CLASSIC_9 = lot(
    148, c("Uxie", CC), c("Zacian V", CC, "138/202", "ex_or_v"), c("Sneasel", CC), c("Palkia LV.X", CC),
    c("Buzzwole GX", CC, "57/111", "ex_or_v"), c("Scizor ex", CC, "108/115", "ex_or_v"),
    c("Mega Gardevoir EX", CC, look="ex_or_v"), c("Magikarp", CC, "203/193", "full_art", could_be_valuable=True),
    c("Greninja BREAK", CC, look="full_art"))

# 1392538404, S$108: nine full art trainers. Peony's price wasn't looked up.
TRAINERS_9 = lot(
    108, *[c(n, s, look="full_art") for n, s in
           [("Schoolboy", FS), ("Dancer", FS), ("Gordie", "SWSH07: Evolving Skies"),
            ("Milo", "SWSH10: Astral Radiance Trainer Gallery"), ("Professor's Research", "Celebrations")]],
    c("Allister", VV, "179/185", "full_art"), c("Opal", VV, "197/185", "full_art"),
    c("Boss's Orders", "SWSH11: Lost Origin Trainer Gallery", "TG24/TG30", "full_art"),
    c("Peony", "SWSH06: Chilling Reign", look="full_art"))

# 1267295560, S$50: Lugia V and eight cheap ones; Beautifly and Stunfisk full arts weren't found
LUGIA_9 = lot(
    50, c("Lugia V", "SWSH12: Silver Tempest", "138/195", "ex_or_v", could_be_valuable=True),
    c("Dewgong", "ME02: Phantasmal Flames", look="full_art"), c("Flygon", "ME02: Phantasmal Flames", look="full_art"),
    c("Druddigon", "SWSH12: Silver Tempest Trainer Gallery", look="full_art"),
    c("Pawmi", "SV: Paldean Fates", look="full_art", attack="Light Punch"),
    c("Milotic ex", "SV08: Surging Sparks", "217/191", "full_art"),
    c("Koraidon ex", "SV: Scarlet & Violet Promo Cards", "197", "ex_or_v"),
    c("Beautifly", "ME: Ascended Heroes", "219/217", "full_art"),
    c("Stunfisk ex", "ME: Ascended Heroes", "252/217", "full_art"))

# S$40: four Japanese Gengar holos, one from a set that couldn't be told
GENGAR_4 = lot(
    40, c("Gengar", "S6K: Jet-Black Spirit", "027/070", **JP, could_be_valuable=True),
    c("Gengar", "S4a: Shiny Star V", "071/190", **JP, could_be_valuable=True),
    c("Gengar", "S12a: VSTAR Universe", "048/172", **JP),
    c("Gengar", "S11: Lost Abyss", attack="Screaming Circle", hp=120, **JP, could_be_valuable=True))

# S$20: 28 cards, all Pikachu but for one Kommo-o
PIKACHU_28 = lot(
    20, c("Kommo-o", EN30, look="full_art", attack="Blazing Uppercut"),
    *[c("Pikachu", EN30, attack=a) for a in ("Gnaw", "Nap", "Get Some Air", "Store Up", "Targeted Spark")],
    *[c("Pikachu", EN30)] * 2, *[c("Pikachu", JP30, **JP)] * 20)

# S$50: commons, reverse holos and code cards from 72 packs
BULK_72 = lot(50, bulk=600, rest="plain_cards")
# S$50: 67 Japanese Poke Ball pattern commons, 13 of them readable
POKE_BALL_67 = lot(50, *[c(n, "SV11B: Black Bolt", variant="poke_ball", **JP) for n in ("Krookodile", "Dewott")],
                   bulk=65, rest="plain_cards")
# S$55 for one of seven piles of 25 art rares, top cards showing
AR_PILES = lot(55, c("Slowbro", "M5: Abyss Eye", "087/081", "full_art", **JP, could_be_valuable=True),
               c("Lapras", JP30, "106/103", "full_art", **JP, could_be_valuable=True),
               rest="may_have_good_cards", concerns=["price_not_for_everything"])
# S$75: a bag of about 100 Japanese ex, only the top card showing
EX_BAG = lot(75, c("Tapu Koko ex", "SV5a: Crimson Haze", "019/062", "ex_or_v", **JP), bulk=104, rest="unknown")

LOTS = {
    "made-up vintage 5, S$30": (VINTAGE_5, "worn", "buy"),
    "vintage 16, S$80": (VINTAGE_16, None, "skip"),
    "Celebi 3, S$40": (CELEBI_3, "clean", "skip"),
    "classic 9, S$148": (CLASSIC_9, "clean", "skip"),
    "trainers 9, S$108": (TRAINERS_9, "clean", "skip"),
    "Lugia 9, S$50": (LUGIA_9, "clean", "skip"),
    "Gengar 4, S$40": (GENGAR_4, "clean", "look"),
    "Pikachu 28, S$20": (PIKACHU_28, None, "skip"),
    "bulk of 72 packs, S$50": (BULK_72, None, "skip"),
    "Poke Ball 67, S$50": (POKE_BALL_67, None, "skip"),
    "art rare piles, S$55": (AR_PILES, None, "look"),
    "bag of 100 ex, S$75": (EX_BAG, None, "look"),
}


@pytest.mark.parametrize("name", LOTS)
def test_real_lot(name, tmp_path):
    entry, condition, expected = LOTS[name]
    v = verdict(entry, tmp_path, condition)
    assert v.verdict == expected, (v.reason, v.low, v.high, v.offer, lc.explain(v))


def test_a_worn_vintage_buy_waits_for_close_ups(tmp_path):
    v = verdict(VINTAGE_5, tmp_path, "worn")
    assert v.ask == "condition" and v.offer >= 30 > v.offer_damaged
    assert "take the whole lot" not in lc.seller_message(30, v)


def _one(tmp_path, *cards):
    prices = lc.CardPrices(fetch=lambda u: CATALOG[u.replace(w.TCGCSV + "/", "")], cache_dir=tmp_path)
    return lc.price_cards(lc.clean_answer(lot(0, *cards)[1]), prices, 1.0, S)


def test_quirks_of_tcgplayers_own_lists(tmp_path):
    # Promos print "14", TCGplayer lists "14/53"
    (p,), _ = _one(tmp_path, c("Mewtwo", "WoTC Promo", "14"))
    assert p.exact and p.label == "Mewtwo 14/53" and p.hi_each == 34.62
    assert not lc.same_number("14/102", "14/53") and not lc.same_number("", "14/53")
    # "Mega Gardevoir EX" is listed as "M Gardevoir EX"
    assert _one(tmp_path, c("Mega Gardevoir EX", CC))[0]
    # Rarity "None" above the set's count is a secret rare, so an ordinary Pikachu can't be the US$24 one
    (p,), _ = _one(tmp_path, c("Pikachu", JP30, **JP))
    assert p.hi_each == 2.73
    (p,), _ = _one(tmp_path, c("Pikachu", JP30, look="full_art", **JP))
    assert p.lo_each == p.hi_each == 24.04


def test_an_art_rare_never_gets_the_ordinary_cards_price(tmp_path):
    priced, (missing,) = _one(tmp_path, c("Beautifly", "ME: Ascended Heroes", "219/217", "full_art"))
    assert not priced and "no printing" in missing.why


def test_different_artworks_cannot_all_be_the_dearest(tmp_path):
    priced, _ = _one(tmp_path, *[c("Pikachu", JP30, **JP)] * 30)
    assert sum(p.hi_each for p in priced) < 35 and max(p.hi_each for p in priced) == 2.73
    (one,), _ = _one(tmp_path, c("Pikachu", JP30, quantity=3, **JP))  # three copies of one artwork can
    assert (one.quantity, one.hi_each) == (3, 2.73)
