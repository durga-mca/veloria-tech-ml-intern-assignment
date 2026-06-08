# =============================================================================
# scraper.py
# Veloria Tech ML Internship Assignment — Task 1
# Web Scraping: CSK vs RCB IPL Match Data from HowStat.com
# =============================================================================
#
# What this script does:
#   1. Visits HowStat.com's IPL match list page (CSK vs RCB filter)
#   2. Scrapes the last 10 completed matches: date, teams, venue, result
#   3. For each match, visits its scorecard page on HowStat.com
#   4. Finds every batsman's <a> tag (href contains "PlayerOverview")
#      and reads the bold <b> number right after it — that is their runs
#   5. Tracks the highest scorer across both innings
#   6. Saves all 7 columns cleanly to match_data.csv
#
# Source : https://www.howstat.com  (public, no login required)
# Teams  : Chennai Super Kings vs Royal Challengers Bengaluru
# Format : IPL T20
#
# Install once:
#   pip install requests beautifulsoup4 pandas
#
# Run:
#   python scraper.py
# =============================================================================

import os, re, sys, time
import requests
import pandas as pd
from bs4 import BeautifulSoup

# ── CONFIGURATION ──────────────────────────────────────────────────────────────

BASE_URL = "https://www.howstat.com"
IPL_BASE = "https://www.howstat.com/Cricket/Statistics/IPL"

MATCH_LIST_URL = (
    "https://www.howstat.com/Cricket/Statistics/IPL/MatchList.asp"
    "?Team1=CSK&Team2=RCB"
)

# Use a real browser User-Agent so the server does not block us
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept":          "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Referer":         "https://www.howstat.com/",
    "Connection":      "keep-alive",
}

MATCH_LIMIT  = 10
DELAY        = 2   # seconds between requests — polite scraping
OUTPUT_FILE  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "match_data.csv")


# ── HELPER: Download page HTML ─────────────────────────────────────────────────

def fetch_html(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        print(f"    [HTTP {r.status_code}] {url}")
        return r.text if r.status_code == 200 else None
    except requests.RequestException as e:
        print(f"    [ERROR] {e}")
        return None


# ── HELPER: Build full URL from relative href ──────────────────────────────────
# HowStat scorecard hrefs look like: "MatchScorecard.asp?MatchCode=1034"
# We must prepend the IPL base path to make it a valid URL

def build_url(href):
    if href.startswith("http"):  return href
    if href.startswith("/"):     return BASE_URL + href
    return IPL_BASE + "/" + href


# ── STEP 1: Scrape match list ──────────────────────────────────────────────────
#
# The match list page has a <table>.
# Each match row <tr> has exactly 7 <td> cells:
#   [0] Season  [1] Match#  [2] Date(link→scorecard)
#   [3] Team1   [4] Team2   [5] Venue   [6] Result

def scrape_match_list():
    print("\nSTEP 1 — Scraping match list from HowStat.com ...")
    html = fetch_html(MATCH_LIST_URL)
    if not html:
        print("  FAILED — cannot download match list page.")
        return []

    soup = BeautifulSoup(html, "html.parser")
    rcb_names = {"Royal Challengers Bengaluru", "Royal Challengers Bangalore"}
    matches = []

    for tr in soup.find_all("tr"):
        tds = tr.find_all("td")
        if len(tds) != 7:
            continue

        # Date cell (index 2) contains an <a> tag with the scorecard link
        a = tds[2].find("a")
        if not a:
            continue

        date = a.get_text(strip=True)
        if not re.match(r"\d{2}/\d{2}/\d{4}", date):
            continue   # skip header rows

        team2  = tds[4].get_text(strip=True)
        result = tds[6].get_text(strip=True)

        if team2 not in rcb_names:
            continue
        if not result or "no result" in result.lower() or "abandoned" in result.lower():
            continue

        matches.append({
            "date":          date,
            "team1":         tds[3].get_text(strip=True),
            "team2":         "Royal Challengers Bengaluru",
            "venue":         tds[5].get_text(strip=True),
            "result":        result,
            "scorecard_url": build_url(a.get("href", "")),
        })
        print(f"    Found: {date} | {result[:50]}")

    # Take only the most recent MATCH_LIMIT matches
    selected = matches[-MATCH_LIMIT:] if len(matches) >= MATCH_LIMIT else matches
    print(f"\n  Total all-time matches : {len(matches)}")
    print(f"  Selected last {len(selected)} matches")
    return selected


# ── STEP 2: Scrape top scorer from each scorecard ─────────────────────────────
#
# HOW THE SCORECARD HTML WORKS:
#
# Every batsman on the HowStat scorecard appears as an <a> tag
# whose href contains "PlayerOverview" — this is their profile link.
#
# Immediately after that <a> tag in the HTML comes:
#   dismissal text ... <b>RUNS</b> balls 4s 6s SR %
#
# Example (real HTML from the page):
#   <a href=".../PlayerOverview.asp?PlayerID=3644">Ravindra Jadeja</a>
#   not out <b>62</b> 28 4 5 221.43 32.46%
#
# So our strategy is:
#   1. Find ALL <a> tags with "PlayerOverview" in href  → these are batsmen
#   2. For each, use .find_next("b") to get the very next <b> tag
#   3. Parse that <b> text as an integer (remove * for not-out)
#   4. Track the maximum → that is the top scorer

def scrape_top_scorer(scorecard_url):
    html = fetch_html(scorecard_url)
    if not html:
        return "N/A", "N/A"

    soup     = BeautifulSoup(html, "html.parser")
    top_name = "N/A"
    top_runs = -1

    # Find every player link on the page
    player_tags = soup.find_all("a", href=lambda h: h and "PlayerOverview" in h)

    if not player_tags:
        print("    [WARN] No PlayerOverview links found on scorecard page.")
        return "N/A", "N/A"

    for player_tag in player_tags:
        name = player_tag.get_text(strip=True)
        if not name:
            continue

        # Find the very next <b> tag after this player link
        # On HowStat, this <b> tag always contains the runs scored
        b_tag = player_tag.find_next("b")
        if not b_tag:
            continue

        runs_text = b_tag.get_text(strip=True).replace("*", "").strip()

        # Convert to integer — skip if not a number
        try:
            runs = int(runs_text)
        except ValueError:
            continue

        # A batting score is always >= 0
        # We take the maximum across all batsmen in both innings
        if runs > top_runs:
            top_runs = runs
            top_name = name

    if top_runs < 0:
        return "N/A", "N/A"

    return top_name, top_runs


# ── MAIN ───────────────────────────────────────────────────────────────────────

def run():
    print("=" * 65)
    print("  HowStat.com Web Scraper — Veloria Tech Assignment Task 1")
    print("  Teams  : CSK vs RCB | Format: IPL T20")
    print("=" * 65)

    # ── Step 1: Scrape match list ──────────────────────────────────────────────
    matches = scrape_match_list()
    if not matches:
        print("\nNo matches found. Check internet connection.")
        sys.exit(1)

    # ── Step 2: Scrape top scorer for each match ───────────────────────────────
    print("\nSTEP 2 — Scraping scorecards for top scorer ...")
    print("-" * 65)

    rows = []
    for i, m in enumerate(matches, 1):
        print(f"\n  [{i}/{len(matches)}] {m['date']} | {m['result']}")
        time.sleep(DELAY)

        top_scorer, top_runs = scrape_top_scorer(m["scorecard_url"])
        print(f"    Top Scorer → {top_scorer} : {top_runs} runs")

        rows.append({
            "Match Date":      m["date"],
            "Team 1":          m["team1"],
            "Team 2":          m["team2"],
            "Venue":           m["venue"],
            "Result":          m["result"],
            "Top Scorer":      top_scorer,
            "Top Scorer Runs": top_runs,
        })

    # ── Step 3: Save to CSV ────────────────────────────────────────────────────
    print("\n" + "=" * 65)
    print("STEP 3 — Saving match_data.csv ...")

    df = pd.DataFrame(rows, columns=[
        "Match Date", "Team 1", "Team 2",
        "Venue", "Result", "Top Scorer", "Top Scorer Runs"
    ])

    try:
        df.to_csv(OUTPUT_FILE, index=False)
    except PermissionError:
        print("\n[ERROR] match_data.csv is open in Excel. Close it and run again.")
        sys.exit(1)

    print(f"\n{df.to_string(index=False)}")
    print("\n" + "=" * 65)
    print(f"  Saved {len(df)} rows × {len(df.columns)} columns → match_data.csv")
    print(f"  Columns: {list(df.columns)}")
    print("=" * 65)


if __name__ == "__main__":
    run()
