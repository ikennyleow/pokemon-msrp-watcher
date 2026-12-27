# Carousell watcher on your Mac

Carousell blocks cloud servers, so the GitHub Action can't check it. This
runs the Carousell part of the watcher on your Mac every 30 minutes and
sends alerts to the same Telegram bot.

It checks:

- **Sealed product**: newest-first Carousell searches for booster boxes,
  Chinese booster boxes, Elite Trainer Boxes, booster bundles and premium
  collections, priced against resale value the same way as the GitHub run
  (TCGplayer market for English and Japanese, resale list for Chinese).
- **Buyout lots**: newest listings for "pokemon binder", "pokemon
  collection", "old pokemon cards", "pokemon cards lot" and "pokemon cards
  clearance". You get one message per newly posted lot (S$20–400) with a
  link. Empty binders, sealed product, graded cards, wanted ads and dealers'
  keyword-stuffed titles are filtered out.

  With lot price-checks on (see below), the message also says Buy or Check,
  and lots marked Skip aren't posted.

- **Daily price check** (from 9am, once a day): reads your tracker holdings
  (read-only) and your @ikayley listings, then sends one message: what to cut
  or raise on the listings you have up, and the five most valuable unlisted
  holdings with today's lowest Carousell ask and market value. Needs your
  tracker password once: `./mac/add_tracker_password.sh`.
  If the check can't be done, a short message says why instead. So if nothing
  has arrived by 10am, the Mac is asleep or the watcher has stopped.

- **Empty searches**: if every Carousell search comes back empty in two runs
  in a row, you get one warning.

## Set up (once, about 5 minutes)

In Terminal:

```bash
git clone https://github.com/ikennyleow/pokemon-msrp-watcher.git ~/pokemon-msrp-watcher
cd ~/pokemon-msrp-watcher
./mac/setup_mac.sh
```

It installs what it needs into the folder, asks for the Telegram bot token
and your chat ID (the same ones saved in GitHub), does a first run, and
schedules the rest. The first run only records what's already listed, so you
don't get a flood of old listings.

## Day to day

- Runs every 30 minutes while the Mac is awake. If it was asleep, it runs
  again when it wakes.
- Each run pulls the latest code and `chinese_prices.json` from GitHub first,
  so changes reach the Mac automatically.
- Log: `~/pokemon-msrp-watcher/logs/watcher.log`
- Stop it: `./mac/uninstall_mac.sh`

## Lot price-checks (off until you turn them on)

For each new lot, the Mac opens the listing, sends its text, up to 10 photos
and close-ups of them to Claude, and looks up every card Claude names in
TCGplayer's market prices. A card whose number can be read gets one price. For
the others the name, attack, HP and look narrow it to the cheapest and dearest
it could be. The alert then says:

- **Buy**: worth it even if every card is the cheapest it could be.
- **Buy if not damaged**: the seller warns of wear, or the photos don't show the
  condition, and it wouldn't be worth it damaged. The message to the seller
  asks for close-ups and doesn't agree to the price.
- **Check**: worth an offer, or something needs your eye: a card that couldn't
  be priced and may matter (the alert names it and says why), photos that don't
  show the whole lot, a possible fake, or a sealed or graded product.
- **Skip**: too expensive even if every card is the dearest it could be. These
  aren't posted.

It lists the best cards (a "?" means the number couldn't be read), the most to
offer and a message to copy to the seller. If a check can't run, you get the plain alert
as before, with the reason.

```bash
./mac/lot_check.sh try      # check 10 real lots now; sends nothing, changes no setting
./mac/lot_check.sh on
./mac/lot_check.sh off
./mac/lot_check.sh status
```

### Sealed alerts (their own switch, off until you turn it on)

Sealed alerts are priced by the listing's title. With this on, Claude reads the
description and up to 5 photos before the alert goes out, and the alert says
what was confirmed and what wasn't:

- **Buy**: still a deal after the check. A Check only becomes a Buy when all of
  it is confirmed: the product, the price, and the item with its wrap in the
  seller's own photo.
- **Check**: something is off: a pre-order or an item still on its way, a price
  that's only for buying several, a sign of a fake or a scam, or a product with
  no market price.
- **Not a deal** (not posted): an opened box, loose packs, only the
  accessories, a deposit, a wanted ad, or a price that isn't low for what the
  photos show. If the title names the wrong product, it's priced again as the
  right one. A box without shrink wrap counts at 85% of market, which can lower
  a verdict but never raise one.

A listing that sells several products at separate prices shows each with its
share of market, and is never called a Buy.

What can't be told keeps today's verdict, with a line on what isn't confirmed.
If a check can't run, you get the plain alert. A sealed product found by a lot
search is priced the same way.

```bash
./mac/lot_check.sh sealed try   # check 8 of today's real alerts; sends nothing
./mac/lot_check.sh sealed on    # checks 3 first, and turns on only if all 3 work
./mac/lot_check.sh sealed off
./mac/lot_check.sh limit 25     # most checks a day, lots and sealed together
```

### What reaches Telegram

Buy and Check, and the plain alert for anything that couldn't be
checked. Check arrives without a sound. Skip and Not a deal are only kept in `logs/lot_checks.jsonl`. In
`lot_check.json`, `"post_skips": true` brings those back without a sound, and
`"post_looks": false` leaves out Check as well.

### The daily limit

Both share the daily limit of 25. Sealed alerts may use up to 60% of it (15).

**The rule for lots.** Resale value = TCGplayer market for each card, with cards under
S$3 counted at 30% because they sell as bulk, worn cards at 40% and damaged
ones at 20%. Plain bulk is shown but not counted. A card of S$30 or more whose
cheapest copy on sale is under half its market price only counts at that copy's
price for a Buy. Buy at 65% of resale value or less, if that leaves at least
S$20. Skip above 85%. In between: Check, with an offer. To change a number, put it in
`lot_check.json` next to the script, for example:

```json
{ "enabled": true, "buy_pct": 60, "min_profit_sgd": 30, "max_checks_per_day": 10 }
```

All the numbers are at the top of `lot_check.py`.

**What it uses.** Claude Code 2.1.248 or newer on this Mac, signed in with your
Claude plan. `try` and `on` offer to install or update it.
Each check counts towards your plan's normal limits. An API key is never used,
so there is no separate bill from one. At most 25 checks a day, and none once
80% of a plan limit is used. If you have paid usage credits turned on, turning
them off in Claude's Settings > Usage is the only complete guarantee against
extra charges.

**Limits.** In lots, Chinese and Korean cards and graded cards aren't priced.
Prices are US market prices in S$, not Carousell sales.
