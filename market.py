# ============================================================
# market.py -- Market data, PE config, MHS, ERP
# Mean Reversion Insights
# ============================================================
#
# PUBLIC FUNCTIONS (called by main.py):
#   fetch_market_indicators(routine_data={}) -> dict
#   compute_mhs(fred_data, fg_data, mkt_data) -> dict
#   compute_erp(fred_data, cape_val_str) -> (erp, cape_yield, ten_y) | (None,None,None)
#
# ETF PE SOURCING STRATEGY (in priority order):
#   0. Claude Routine JSON (clauderoutinedata.json, fresh = today's date)
#      Written by the 4am Claude Routine, read before pipeline runs.
#   1. iShares fund characteristics CSV (free, no auth, updated daily)
#      Parses "P/E Ratio" row from the same CSV iShares uses for their pages.
#   2. PE_CONFIG fallback (hardcoded quarterly from iShares.com)
#      Update PE_LAST_UPDATED + PE_CONFIG values each quarter.
#      Dashboard shows amber warning if data is >90 days stale.
#
# Yahoo v8/v10: broken server-side for ETFs since mid-2026.
# etf.com / etfdb.com: Cloudflare CDN blocks GitHub Actions.
# Playwright: overkill for quarterly PE (adds 45-60s per run).
# See debug_etf_pe.py for full source audit history.
#
# _yq() CHG FIX (Sep 2026):
#   Yahoo's regularMarketChangePercent resets to 0.00 in three windows:
#   pre-market, first minutes after open, and after close.
#   Fix: always compute chg = (price - previousClose) / previousClose * 100
#   manually. Yahoo reliably returns price and previousClose at all times.
#
# MHS SCALE:
#   0-33:  DEPLOY   -- panic/dislocation, deploy aggressively
#   34-65: SELECTIVE -- best setups only, Left Leg <4, MoS >25%
#   66-85: OVERHEATED -- build cash, trim winners
#   86-100: EXTREME OVERHEATED -- most stretched macro since dot-com
#
# MARKET STATE DETECTION:
#   marketState from SPX (%5EGSPC) is the authoritative source.
#   REGULAR -> OPEN, PRE -> PRE, POST -> POST, CLOSED -> CLOSED.
#   VIX marketState is NOT used (it can differ from equity state).
# ============================================================

import os
import re
import concurrent.futures
from datetime import date, datetime, timezone
import requests

# ============================================================
# ETF PE CONFIG -- quarterly fallback (last resort)
# ============================================================
# Update manually each quarter if iShares CSV fetch fails AND
# Claude Routine is unavailable.
# Check: iShares product page > Fund Characteristics > P/E Ratio
# URTH: https://www.ishares.com/us/products/239696
# EFA:  https://www.ishares.com/us/products/239623

PE_LAST_UPDATED = date(2026, 12, 17)

PE_CONFIG = {
    "URTH": {"pe": 23.49, "label": "iShares MSCI World ETF"},
    "EFA":  {"pe": 18.31, "label": "iShares MSCI EAFE ETF"},
}

# The routine reads iShares once a week (Mondays) and carries the number
# forward on other days. "as_of" in clauderoutinedata.json is the iShares date.
PE_STALE_DAYS = 21   # older than this: amber "update needed" badge on the page
PE_ALARM_DAYS = 35   # older than this: red health item, run turns red, GitHub emails

# iShares fund pages (the old .ajax CSV links stopped returning the P/E in Dec 2026).
# (page URL, fund name that must appear in the page title)
ISHARES_PAGE_URLS = {
    "URTH": ("https://www.ishares.com/us/products/239696/ishares-msci-world-etf", "iShares MSCI World ETF"),
    "EFA":  ("https://www.ishares.com/us/products/239623/ishares-msci-eafe-etf",  "iShares MSCI EAFE ETF"),
}

# ============================================================
# CLASSIFICATION HELPERS
# ============================================================

def _classify_vix(v):
    if v < 15: return "CALM",    "#059669"
    if v < 20: return "NORMAL",  "#6b7280"
    if v < 25: return "CAUTIOUS","#e97316"
    if v < 30: return "FEARFUL", "#c81e1e"
    return "PANIC", "#7f1d1d"

def _classify_idx(c):
    if c >  1.0: return "RALLY",   "#057a55"
    if c >  0.1: return "UP",      "#86c440"
    if c > -0.1: return "FLAT",    "#6b7280"
    if c > -1.0: return "DOWN",    "#e97316"
    return "SELLOFF", "#c81e1e"

def _vix_sig(v):
    if v >= 30: return "⚠️ Panic -- forced selling, mean reversion entries emerging"
    if v >= 25: return "⚠️ Elevated fear -- watch for entry points"
    if v >= 20: return "→ Slightly elevated -- no broad panic signal"
    if v >= 15: return "→ Normal -- market calm, no stress signal"
    return "✅ Calm · low fear · complacency = less opportunity for value investors"

# ============================================================
# ETF PE FETCHERS -- priority 0: Claude Routine
# ============================================================

def _routine_pe(ticker, routine_data):
    """
    Extract PE from clauderoutinedata.json if present.
    Returns (pe_float, source_str, age_days) or (None, reason_str, None).
    age_days = days since the iShares "as_of" date (None if the file has no as_of).
    """
    if not routine_data:
        return None, "no routine data", None
    etf_pe = routine_data.get("etf_pe", {})
    entry  = etf_pe.get(ticker, {})
    pe_val = entry.get("pe_ttm")
    if pe_val is None:
        return None, f"no {ticker} in routine etf_pe", None
    try:
        pe = float(pe_val)
        if pe <= 0:
            return None, f"routine {ticker} PE is zero or negative", None
    except (ValueError, TypeError) as e:
        return None, f"routine {ticker} PE parse error: {e}", None
    age = pe_age_days(entry.get("as_of"))
    src = "Claude Routine"
    if age is not None:
        src = "Claude Routine (iShares, as of " + str(entry.get("as_of")) + ")"
    return pe, src, age

def pe_age_days(as_of, today=None):
    """Days between an 'YYYY-MM-DD' as_of string and today. None if missing or unreadable."""
    if not as_of:
        return None
    try:
        d = datetime.strptime(str(as_of), "%Y-%m-%d").date()
    except ValueError:
        return None
    return ((today or date.today()) - d).days

# ============================================================
# ISHARES PE FETCHERS -- priority 1
# ============================================================

def _parse_ishares_page_pe(page, fund_name):
    """
    Read the P/E and its as-of date from an iShares fund page (tested from
    GitHub runners Dec 18 2026). The page shows them in the Portfolio
    Characteristics box:
      webqc-datapoint="fundamentalsAndRisk-priceEarnings">23.49<
      data-id="fundamentalsAndRisk-priceEarnings-asOf">as of Dec 17, 2026
    Returns (pe_float, as_of 'YYYY-MM-DD') or (None, reason_str).
    """
    title = re.search(r"<title>([^<]*)</title>", page)
    if not title or fund_name.lower() not in title.group(1).lower():
        return None, "fund name not found on page"
    m = re.search(r'webqc-datapoint="fundamentalsAndRisk-priceEarnings">\s*([0-9]+(?:\.[0-9]+)?)\s*<', page)
    if not m:
        return None, "P/E not found on page"
    pe = float(m.group(1))
    if not 5 <= pe <= 60:
        return None, f"P/E {pe} outside 5 to 60"
    a = page.find('fundamentalsAndRisk-priceEarnings-asOf"')
    near = re.sub(r"<[^>]*>", " ", page[a:a + 400]) if a >= 0 else ""
    d = re.search(r"as of\s+([A-Z][a-z]{2})\s+(\d{1,2}),\s+(\d{4})", near)
    if not d:
        return None, "as-of date not found on page"
    as_of = datetime.strptime(" ".join(d.groups()), "%b %d %Y").date().isoformat()
    return pe, as_of

def _fetch_ishares_pe(ticker):
    """
    Read the live P/E straight from the iShares fund page.
    Returns (pe_float, source_str, as_of) or (None, reason_str, None).
    """
    url, fund_name = ISHARES_PAGE_URLS.get(ticker, (None, None))
    if not url:
        return None, "no iShares page configured", None
    try:
        hdrs = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept":     "text/html,application/xhtml+xml",
            "Accept-Language": "en-US,en;q=0.9",
        }
        resp = requests.get(url, headers=hdrs, timeout=20)
        if resp.status_code != 200:
            return None, f"iShares page HTTP {resp.status_code}", None
        pe, as_of = _parse_ishares_page_pe(resp.text, fund_name)
        if pe is None:
            return None, as_of, None
        return pe, "iShares (live, as of " + as_of + ")", as_of
    except Exception as e:
        return None, str(e)[:60], None

def _yq_pe(ticker, routine_data=None):
    """
    Return (pe_float, is_stale_bool, source_str, as_of) for URTH and EFA.
    Priority 1: iShares fund page, read live by this code every run
    Priority 2: Claude Routine JSON (the routine's weekly iShares check, carried forward)
    Priority 3: PE_CONFIG (hardcoded fallback)
    is_stale = the number is older than PE_STALE_DAYS (PE_CONFIG: older than 90 days).
    """
    # Priority 1: iShares page, live
    pe_live, source, as_of = _fetch_ishares_pe(ticker)
    if pe_live is not None:
        print(f"  ✅ {ticker} PE from iShares page: {pe_live:.2f}x (as of {as_of})")
        return pe_live, False, source, as_of
    print(f"  ⚠️ {ticker} PE iShares page failed ({source}) -- trying Claude Routine")

    # Priority 2: Claude Routine (weekly check)
    if routine_data:
        pe_routine, src_routine, age = _routine_pe(ticker, routine_data)
        if pe_routine is not None:
            print(f"  ✅ {ticker} PE from Claude Routine: {pe_routine:.2f}x ({src_routine})")
            r_as_of = ((routine_data.get("etf_pe") or {}).get(ticker) or {}).get("as_of")
            return pe_routine, (age is not None and age > PE_STALE_DAYS), src_routine, r_as_of
        print(f"  ℹ️ {ticker} PE routine miss ({src_routine})")

    # Priority 3: PE_CONFIG hardcoded fallback
    print(f"  ⚠️ {ticker} PE using PE_CONFIG fallback")
    cfg = PE_CONFIG.get(ticker)
    if not cfg:
        return None, False, "not configured", None
    days_stale = (date.today() - PE_LAST_UPDATED).days
    return cfg["pe"], (days_stale > 90), f"PE_CONFIG ({PE_LAST_UPDATED})", PE_LAST_UPDATED.isoformat()

# ============================================================
# YAHOO FINANCE PRICE FETCHER
# ============================================================

def _yq(ticker):
    """
    Fetch price, prev close, % change, market state from Yahoo Finance v8.
    Returns (price, prev_close, pct_change, market_state).

    PREVIOUS-CLOSE FIX (Sep 29 2026): the old code read meta["previousClose"],
    a field the v8 chart endpoint does not return, so it silently fell back to
    the current price and every change showed +0.00% FLAT. The chart endpoint
    does return the daily bars, so the previous close is now taken from them:
      - if the last bar is TODAY's (in progress or just closed), the previous
        close is the bar before it;
      - otherwise (pre-market, weekend) it is the last bar itself.
    Change is always computed by hand, never from Yahoo's percent field.
    """
    url  = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?interval=1d&range=5d"
    hdrs = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept":     "application/json",
    }
    resp   = requests.get(url, headers=hdrs, timeout=12)
    result = resp.json()["chart"]["result"][0]
    meta   = result["meta"]
    p      = float(meta.get("regularMarketPrice", 0))

    pairs = []
    try:
        pairs = [(t, c) for t, c in zip(result.get("timestamp", []),
                                        result["indicators"]["quote"][0]["close"])
                 if c is not None]
    except Exception:
        pairs = []

    pv = None
    rmt = meta.get("regularMarketTime")
    if pairs and rmt:
        last_day = datetime.fromtimestamp(pairs[-1][0], tz=timezone.utc).date()
        quote_day = datetime.fromtimestamp(rmt, tz=timezone.utc).date()
        if last_day == quote_day and len(pairs) >= 2:
            pv = float(pairs[-2][1])
        else:
            pv = float(pairs[-1][1])
    if pv is None:
        pv = float(meta.get("previousClose") or meta.get("chartPreviousClose") or p)

    chg = ((p - pv) / pv * 100) if pv else 0
    return p, pv, chg, meta.get("marketState", "UNKNOWN")

# ============================================================
# MARKET INDICATORS
# ============================================================

def fetch_market_indicators(routine_data=None):
    """
    Fetch SPX, RUT, VIX in parallel via Yahoo Finance v8.
    Market state is taken from SPX (authoritative), NOT VIX.
    PE priority: iShares page (live) -> Claude Routine (weekly) -> PE_CONFIG fallback.
    routine_data: loaded clauderoutinedata.json dict (or None/empty if unavailable).
    """
    if routine_data is None:
        routine_data = {}

    print("\n📊 Fetching Market Performance (SPX, RUT, VIX, URTH PE, EFA PE)...")

    res = {
        "vix":    {"value": "N/A", "label": "N/A", "color": "#6b7280",
                   "signal": "", "prev": "N/A"},
        "spx":    {"value": "N/A", "chg": "N/A", "label": "N/A",
                   "color": "#6b7280", "prev": "N/A"},
        "rut":    {"value": "N/A", "chg": "N/A", "label": "N/A",
                   "color": "#6b7280", "prev": "N/A"},
        "urth_pe": None, "urth_pe_stale": False, "urth_pe_source": "",
        "efa_pe":  None, "efa_pe_stale":  False, "efa_pe_source":  "",
        "market_state": "UNKNOWN", "market_status_label": "", "pulse": "",
    }

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
            fv = ex.submit(_yq, "%5EVIX")
            fs = ex.submit(_yq, "%5EGSPC")
            fr = ex.submit(_yq, "%5ERUT")

        vp, vpr, _,  _   = fv.result(timeout=15)
        sp, spr, sc, ss  = fs.result(timeout=15)  # ss = SPX market state (authoritative)
        rp, rpr, rc, _   = fr.result(timeout=15)

        urth_pe, urth_stale, urth_src, urth_asof = _yq_pe("URTH", routine_data)
        efa_pe,  efa_stale,  efa_src,  efa_asof  = _yq_pe("EFA",  routine_data)

        res["urth_pe"]        = urth_pe
        res["urth_pe_stale"]  = urth_stale
        res["urth_pe_source"] = urth_src
        res["urth_pe_asof"]   = urth_asof
        res["efa_pe"]         = efa_pe
        res["efa_pe_stale"]   = efa_stale
        res["efa_pe_source"]  = efa_src
        res["efa_pe_asof"]    = efa_asof

        # Use SPX marketState as the single source of truth
        state_map    = {"REGULAR": "OPEN", "PRE": "PRE", "POST": "POST", "CLOSED": "CLOSED"}
        mkt_state    = state_map.get(ss, "OPEN")   # default OPEN if unrecognised
        status_label = {
            "OPEN":   "",
            "PRE":    "Pre-Market",
            "POST":   "After-Hours",
            "CLOSED": "Last Close",
        }.get(mkt_state, "")

        res["market_state"]        = mkt_state
        res["market_status_label"] = status_label

        vl, vc = _classify_vix(vp)

        # Classify SPX / RUT -- label and colour depend on market state
        if mkt_state == "PRE":
            sl,  sc2 = "PRE-MKT",  "#6366f1"
            rl,  rc2 = "PRE-MKT",  "#6366f1"
            scs      = "Pre-Market"
            rcs      = "Pre-Market"
        elif mkt_state in ("POST", "CLOSED"):
            sl,  sc2 = _classify_idx(sc)
            rl,  rc2 = _classify_idx(rc)
            scs      = f"{sc:+.2f}%"
            rcs      = f"{rc:+.2f}%"
        else:  # OPEN
            sl,  sc2 = _classify_idx(sc)
            rl,  rc2 = _classify_idx(rc)
            scs      = f"{sc:+.2f}%"
            rcs      = f"{rc:+.2f}%"

        res["vix"] = {"value": f"{vp:.2f}", "label": vl, "color": vc,
                      "signal": _vix_sig(vp), "prev": f"{vpr:.2f}"}
        res["spx"] = {"value": f"{sp:,.0f}", "chg": scs,
                      "label": sl, "color": sc2, "prev": f"{spr:,.0f}"}
        res["rut"] = {"value": f"{rp:,.0f}", "chg": rcs,
                      "label": rl, "color": rc2, "prev": f"{rpr:,.0f}"}

        # Pulse summary line
        if mkt_state == "OPEN":
            if vp >= 30 or sl == "SELLOFF":
                tone = "broad stress -- mean reversion entries emerging"
            elif sl in ("UP", "RALLY") and rl in ("UP", "RALLY"):
                tone = "broad strength -- be selective"
            elif sl == "FLAT":
                tone = "indecisive -- focus on individual catalysts"
            else:
                tone = "mixed -- stay selective"
            res["pulse"] = (f"S&P {scs} ({sl}) · Russell {rcs} ({rl}) "
                            f"· VIX {vp:.1f} ({vl}) -- {tone}")
        elif mkt_state == "PRE":
            res["pulse"] = (f"Pre-Market · S&P last close {sp:,.0f} "
                            f"· Russell {rp:,.0f} · VIX {vp:.1f} ({vl})")
        else:
            res["pulse"] = (f"S&P {sp:,.0f} ({scs}) · Russell {rp:,.0f} "
                            f"({rcs}) · VIX {vp:.1f} ({vl})")

        urth_str = f"URTH PE: {urth_pe:.1f}x ({urth_src})" if urth_pe else "URTH PE: N/A"
        efa_str  = f"EFA PE: {efa_pe:.1f}x ({efa_src})"   if efa_pe  else "EFA PE: N/A"

        print(f"  ✅ S&P 500:  {sp:,.0f} ({scs} {sl}) | State: {mkt_state} (from SPX)")
        print(f"  ✅ Russell:  {rp:,.0f} ({rcs} {rl})")
        print(f"  ✅ VIX:      {vp:.2f} ({vl})")
        print(f"  ✅ {urth_str} | {efa_str}")

    except Exception as e:
        print(f"  ❌ Market indicators failed: {e}")
        res["pulse"] = "Market data unavailable."

    return res

# ============================================================
# MACRO HEAT SCORE
# ============================================================

def compute_mhs(fred_data, fg_data, mkt_data):
    """
    Compute Macro Heat Score (0-100 inverted -- higher = more overheated).
    No aaii_data -- AAII removed (Incapsula CDN blocks GH Actions).
    Scale: 0-33 DEPLOY | 34-65 SELECTIVE | 66-85 OVERHEATED | 86-100 EXTREME
    """
    raw       = 50
    breakdown = []

    def get_fred(lbl):
        r = next((x for x in fred_data if x["label"] == lbl), None)
        if not r or r["current"] == "N/A":
            return None, None
        try:
            return float(re.sub(r"[%$,]", "", r["current"])), r["trend"]
        except Exception:
            return None, None

    # Core PCE
    cp, cpt = get_fred("Core PCE")
    if cp is not None:
        if   cp > 3.5: adj = +15; note = f"Core PCE {cp:.1f}% -- well above 2% target"
        elif cp > 3.0: adj = +10; note = f"Core PCE {cp:.1f}% -- above 2% target"
        elif cp > 2.5: adj = +5;  note = f"Core PCE {cp:.1f}% -- mildly elevated"
        elif cp > 2.0: adj = +2;  note = f"Core PCE {cp:.1f}% -- near target"
        else:          adj = -5;  note = f"Core PCE {cp:.1f}% -- at/below 2% target"
        if cpt == "▲": adj += 5; note += " & rising"
        elif cpt == "▼": adj -= 5; note += " & cooling"
        raw += adj; breakdown.append(f"Inflation {adj:+d} ({note})")

    # VIX
    try:
        vix = float(mkt_data["vix"]["value"])
        if   vix >= 40: adj = -20; note = f"VIX {vix:.1f} -- panic/forced selling"
        elif vix >= 30: adj = -15; note = f"VIX {vix:.1f} -- fear"
        elif vix >= 25: adj = -8;  note = f"VIX {vix:.1f} -- cautious"
        elif vix >= 20: adj = -3;  note = f"VIX {vix:.1f} -- slightly elevated"
        elif vix >= 15: adj = +5;  note = f"VIX {vix:.1f} -- calm/normal"
        else:           adj = +10; note = f"VIX {vix:.1f} -- complacent"
        raw += adj; breakdown.append(f"VIX {adj:+d} ({note})")
    except Exception:
        pass

    # Fear & Greed
    try:
        fg = int(fg_data.get("score", 50))
        if   fg <= 20: adj = -20; note = f"Fear and Greed {fg} -- extreme fear"
        elif fg <= 35: adj = -12; note = f"Fear and Greed {fg} -- fear"
        elif fg <= 50: adj = -4;  note = f"Fear and Greed {fg} -- mild fear"
        elif fg <= 65: adj = +4;  note = f"Fear and Greed {fg} -- neutral/mild greed"
        elif fg <= 80: adj = +12; note = f"Fear and Greed {fg} -- greed"
        else:          adj = +20; note = f"Fear and Greed {fg} -- extreme greed"
        raw += adj; breakdown.append(f"Fear&Greed {adj:+d} ({note})")
    except Exception:
        pass

    # HY Credit Spread
    hy, _ = get_fred("HY Credit Spread")
    if hy is not None:
        if   hy >= 8.0: adj = -15; note = f"HY {hy:.2f}% -- very wide (credit stress)"
        elif hy >= 6.0: adj = -10; note = f"HY {hy:.2f}% -- wide"
        elif hy >= 4.5: adj = -4;  note = f"HY {hy:.2f}% -- elevated"
        elif hy <= 2.5: adj = +12; note = f"HY {hy:.2f}% -- very tight (complacent)"
        elif hy <= 3.5: adj = +6;  note = f"HY {hy:.2f}% -- tight"
        else:           adj = +2;  note = f"HY {hy:.2f}% -- normal"
        raw += adj; breakdown.append(f"Credit {adj:+d} ({note})")

    # Yield Curve
    cv, _ = get_fred("Yield Curve (10Y-2Y)")
    if cv is not None:
        if   cv < -0.5: adj = -8; note = f"Deeply inverted {cv:.2f}%"
        elif cv < 0.0:  adj = -4; note = f"Inverted {cv:.2f}%"
        elif cv < 0.3:  adj = +2; note = f"Nearly flat {cv:.2f}%"
        elif cv >= 0.5: adj = +4; note = f"Steep {cv:.2f}%"
        else:           adj = +2; note = f"Positive {cv:.2f}%"
        raw += adj; breakdown.append(f"Yield Curve {adj:+d} ({note})")

    # Fed Posture
    fed, fedt = get_fred("Fed Funds Rate")
    if fed is not None:
        if   fedt == "▼": adj = -6; note = f"Fed cutting at {fed:.2f}%"
        elif fedt == "▲": adj = +8; note = f"Fed hiking at {fed:.2f}%"
        elif fed >= 5.0:  adj = +6; note = f"Fed restrictive {fed:.2f}%"
        elif fed <= 3.0:  adj = -4; note = f"Fed accommodative {fed:.2f}%"
        else:             adj = +2; note = f"Fed on hold at {fed:.2f}%"
        raw += adj; breakdown.append(f"Fed {adj:+d} ({note})")

    # Shiller CAPE
    cape, _ = get_fred("Shiller CAPE (US)")
    if cape is not None:
        if   cape >= 40: adj = +15; note = f"Shiller CAPE {cape:.1f}x -- extreme (98th pctile, only dot-com was higher)"
        elif cape >= 35: adj = +12; note = f"Shiller CAPE {cape:.1f}x -- very high (>2x hist avg 17x)"
        elif cape >= 30: adj = +8;  note = f"Shiller CAPE {cape:.1f}x -- elevated"
        elif cape >= 25: adj = +5;  note = f"Shiller CAPE {cape:.1f}x -- moderately high"
        elif cape >= 20: adj = 0;   note = f"Shiller CAPE {cape:.1f}x -- fair value range"
        elif cape >= 15: adj = -5;  note = f"Shiller CAPE {cape:.1f}x -- below avg (opportunity)"
        else:            adj = -15; note = f"Shiller CAPE {cape:.1f}x -- deep value territory"
        raw += adj; breakdown.append(f"Shiller CAPE {adj:+d} ({note})")

    # Gold Signal
    gold, gold_trend = get_fred("Gold Price")
    try:
        vix_now = float(mkt_data["vix"]["value"])
        if gold is not None and gold_trend == "▲" and vix_now < 20:
            adj = +3; note = "Gold rising with low VIX -- stealth fear/inflation signal"
            raw += adj; breakdown.append(f"Gold Signal {adj:+d} ({note})")
        elif gold is not None and gold_trend == "▼" and vix_now >= 25:
            adj = -3; note = "Gold falling with high VIX -- fear already priced in"
            raw += adj; breakdown.append(f"Gold Signal {adj:+d} ({note})")
    except Exception:
        pass

    score = max(0, min(100, round(raw)))

    # MHS band label and color only. The POSTURE text was removed on Nov 2 2026 (owner's
    # decision): the posture is the owner's own mental model and is not shown or sent anywhere.
    if score >= 86:
        lbl    = "🚨 EXTREME OVERHEATED"
        col    = "#7f1d1d"
    elif score >= 66:
        lbl    = "⛔ OVERHEATED"
        col    = "#c81e1e"
    elif score >= 34:
        lbl    = "🟠 SELECTIVE"
        col    = "#b45309"
    else:
        lbl    = "🟢 DEPLOY"
        col    = "#057a55"

    print(f"\n📊 MHS (Macro Heat Score): {score}/100 ({lbl})")
    for b in breakdown:
        print(f"   {b}")

    return {"score": score, "label": lbl, "color": col,
            "breakdown": breakdown}

# ============================================================
# EQUITY RISK PREMIUM
# ============================================================

def compute_erp(fred_data, cape_val_str):
    """
    Equity Risk Premium = (1/CAPE)*100 - 10Y Treasury yield (both as %).
    Negative ERP = bonds yield more than stocks. Last negative: ~2002.
    """
    try:
        cape = float(re.sub(r"[^0-9.]", "", str(cape_val_str)))
        if cape <= 0:
            return None, None, None
        cape_yield = round((1 / cape) * 100, 2)
    except Exception:
        return None, None, None

    ten_y_row = next((r for r in fred_data if r["label"] == "10Y Treasury"), None)
    if not ten_y_row or ten_y_row["current"] == "N/A":
        return None, None, None
    try:
        ten_y = float(re.sub(r"[^0-9.]", "", str(ten_y_row["current"])))
    except Exception:
        return None, None, None

    return round(cape_yield - ten_y, 2), cape_yield, ten_y