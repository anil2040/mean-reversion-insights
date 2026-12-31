# Mean Reversion Insights -- Session Log 16

Paste this file at the start of any new session so Claude has full context.
No need to summarize the previous chat.

---

## HOW TO START A NEW SESSION

**Option A (recommended -- no file paste needed):**
Send this as your first message:

> Fetch the session log from
> https://raw.githubusercontent.com/anil2040/mean-reversion-insights/main/SESSION_LOG.md
> and confirm you have full context before we start.
> I am working on [module name] and the task is [specific task].

Claude will fetch the live file directly from GitHub. No copy-paste, no upload.
This only works if SESSION_LOG.md on main is up to date (commit it at end of each session).

**Option B (fallback -- if GitHub fetch fails):**
1. Paste SESSION_LOG.md as your first message
2. Say which module you are working on and paste ONLY that file
3. State the specific task

Do NOT paste all modules at once -- that blows the context window immediately.

**Module map (which file to paste for which bug):**

| Issue area | Paste this file |
|---|---|
| Gold / CAPE / any FRED series | fred.py |
| VIX / SPX / PE / MHS / ERP | market.py |
| Dataroma / Magic Formula / AM / cache | screens.py |
| Email / Edward Jones / Yahoo calendar | news.py |
| Gemini / Haiku / AI output / prompt | ai_synthesis.py |
| Dashboard layout / cards / HTML | html_builder.py |
| Pipeline order / imports / new features | main.py |
| run_cache.json / cache fallback / MHS history | main.py |
| Cron schedule / GitHub Actions / secrets | daily.yml |
| Stale data warnings / freshness rules / banner logic | health.py |
| Boise time / daylight saving | timeutil.py |
| Refreshing the quarterly Dataroma 13F file by hand | fetch_cache.py (run on your PC) |
| Claude Routine (market prices / pre-market data) | clauderoutinedata.json |

---

## CODING REQUIREMENTS (permanent, apply every session)

1. **ALWAYS provide full file rewrites** for all modules EXCEPT html_builder.py.
   Never provide partial diffs, find/replace patches, or section snippets.
   Always output the complete file content so Anil can paste and save without merging.
   Partial patches have caused errors and wasted tokens.

2. **html_builder.py exception:** At 1561+ lines, full rewrites are error-prone.
   Use targeted Python string replacement scripts run in bash -- they are safer,
   verifiable with per-change confirmation prints, and syntax-checked after.
   Confirm each replacement succeeded before presenting the output file.

3. **One file at a time.** If multiple files need changes, do them sequentially,
   one complete file (or one replacement script) per response.
   Do not batch multiple files into one response, EXCEPT (owner's wish, Session 15): when the changes are
   small and closely related, deliver them together to save steps and chat usage, and always list the exact
   files to replace with their line counts so a bad copy can be spotted.

4. **Confirm understanding before writing code.** State which file you are about to
   rewrite and what changes you are making, then write the full file.

---

## INFRASTRUCTURE SNAPSHOT

- **Live site:** https://anil2040.github.io/mean-reversion-insights
- **Repo:** https://github.com/anil2040/mean-reversion-insights (public; was market-pulse-ai until Nov 2 2026)
- **Owner:** Anil Abraham -- deep-value mean reversion investor, Boise ID
- **Style:** Greenblatt / Carlisle / Howard Marks / Burry / Pabrai
- **Local:** VS Code on Windows 11 Home (never give Mac instructions or shortcuts)
- **When the pipeline runs (Session 14 continued, Oct 1 2026):** PUSH-TRIGGERED. The Claude Routine pushes
  clauderoutinedata.json (weekdays 7:40 AM MDT, set in the Claude app) and that push starts the workflow within
  a minute (`on: push: paths: clauderoutinedata.json`). Running the routine by hand, or editing that file, also
  starts it. Code pushes do NOT. A single BACKUP schedule (`17 15 * * 1-5`, 9:17 AM MDT / 8:17 AM MST, works in
  both seasons) covers days the routine fails, and skips itself if index.html was already built today (Boise date).
  Manual "Run workflow" always runs. No daylight-saving gate and no second cron any more.
- **Why not cron only:** GitHub's scheduler is best-effort. On Sep 30 2026 both crons fired about 4h45m late
  (platform-wide delays since Aug 26, see GitHub community discussions #156282 / #207346). Push events are not affected.
- **"pages build and deployment"** entries are GitHub's own publisher: one per push to main from anyone (you, the
  routine, the bot). It only publishes files already in the repo; it never rebuilds the HTML. Free and normal.
- **Claude Routine:** "Daily Market Warmup", weekdays 7:40 AM MDT, Sonnet 4.6 Medium (owner's choice: Sonnet 5.5 High
  felt like overthinking), Claude_Code_Remote, commits clauderoutinedata.json. Its schedule text says MDT
  explicitly: check around Nov 2 2026 that it still fires at 7:40 local. If it shifts, nothing breaks, because the
  pipeline now follows its push.
- **Python:** GitHub workflow uses 3.13 (same as the owner's laptop, 3.13.15). Latest stable is 3.14; 3.15 is due
  Oct 1 2026; 3.11 is supported until Oct 2027. Test on the workflow's version before delivering.
- **Runtime:** about 30 to 70 seconds, 17/17 indicators (27 s on the Sep 30 evening run, Haiku first)

**9 GitHub Secrets (all confirmed set):**
GEMINI_API_KEY, ANTHROPIC_API_KEY, YAHOO_EMAIL, YAHOO_APP_PASSWORD,
FRED_API_KEY, MFI_EMAIL, MFI_PASSWORD, AM_EMAIL, AM_PASSWORD

**Pipeline order (main.py) -- runs after each routine push (Session 14 continued):**
```
Step 0:  load_claude_routine    (clauderoutinedata.json + REAL commit time from git history)
Step 1:  fetch_fred_data        (17 indicators, DAILY rates, per-indicator cache fallback)
Step 2:  fetch_fear_greed
Step 3:  fetch_market_indicators (uses routine PE as priority 0)
Step 4:  compute_mhs + _append_mhs_history (writes to run_cache.json)
Step 5:  value screens          (Dataroma: saved list, contacted only after a 13F deadline, one try/day;
                                 Magic Formula and Acquirer's Multiple: today's saved copy -> live -> run_cache.json)
Step 6:  news                   (Edward Jones, CNBC, Yahoo Brief; real dates checked; no cache)
Step 7:  health checks          (health.py: one list of ok/warn/bad items)
Step 8:  synthesize_with_ai     (Claude Haiku 4.5 -> Gemini 3.6 Flash (free) -> fallback text; ONE try each, no waits)
Step 9:  build_html             (one-line status at the top, badges, all cards)
Step 10: save run_cache.json    (workflow commits index.html + run_cache.json + dataroma_cache.json in ONE commit)
Step 11: exit code 1 if a red item needs attention (GitHub then emails you); NOTIFY_ON_FAILURE in main.py
```

One normal run per weekday (plus the skip-if-built backup). Macro Insights and the Investor Note regenerate each run.
Stale content on weekends is expected (no routine, no run).

---

## MODULE SUMMARY

| File | Lines | Responsibility |
|---|---|---|
| fred.py | ~800 | Macro series (daily rates DGS10/DGS2/DFF), Yahoo gold and WTI (FRED oil fallback), CAPE from multpl by-month table, ICSA, GDPC1, lookback windows by frequency, trend colors, sparklines, interpretive insights (no symbols) |
| market.py | ~330 | Yahoo SPX/RUT/VIX (previous close from bars), Claude Routine PE (priority 0), iShares CSV PE, PE_CONFIG fallback, MHS, ERP |
| screens.py | ~400 | Dataroma (saved list, live only after a 13F deadline, one try/day, last_attempt stored in dataroma_cache.json), Magic Formula, Acquirer's Multiple. Every function returns (data, meta) and raises ScreenError on failure. |
| news.py | ~790 | Edward Jones scrape (300 line cap), ONE shared Yahoo login per run (close_mail) for CNBC, Yahoo, WSJ Markets A.M., Axios Markets, Yardeni QuickTakes (INBOX + Bulk/Spam, real Date header, read-only). Cuts each newsletter BY SECTION (_extract_sections), prints an input receipt per source, calendar extractor (6000 chars). Returns (text, meta). |
| ai_synthesis.py | ~580 | Haiku 4.5 -> Gemini 3.6 Flash (free) -> fallback text. One try each, no retries, no waits; 2000 max tokens. Returns (briefing, failed, ai_info). Short prompt (about 130 words) writing MACRO INSIGHTS (8 to 10 items) from the news only: six sources (whole kept text, 1500 word safety ceiling each), the Claude Routine pre-market block, the week-ahead calendar and data caveats. NO dashboard numbers in the prompt. _no_dashes() removes em and en dashes from every answer. |
| health.py | ~335 | All freshness rules and health items (ok/warn/bad), per-row age limits (max_age_for), 13F deadline helpers. check_news treats meta["optional"] sources (WSJ, Axios, Yardeni) as OK when missing or old. Pure functions, no network. |
| timeutil.py | ~70 | NEW. Boise time with daylight saving (zoneinfo, with a built-in fallback for Windows without tzdata). |
| html_builder.py | ~1720 | Full dashboard HTML, one-line status at the top, warning-triangle badges, gauge cards, MHS history chart, 5-day calendar, conviction chips, collapsed screens card (badges and a 13F cadence line in its header), ONE numbered Macro Insights card, Run Log (also holds the FRED notice). No footer. |
| main.py | ~700 | Orchestrator, per-source cache fallback, same-day reuse for Magic Formula / Acquirer's Multiple, six news sources, health assembly, step summary, exit code |
| fetch_cache.py | ~60 | Local tool only (not in the workflow). Refreshes dataroma_cache.json from your PC. |
| debug_etf_pe.py | 214 | Quarterly diagnostic -- run manually to re-audit PE sources |

---

## KEY ARCHITECTURE DECISIONS (confirmed, do not revisit)

**AAII:** Fully removed. Incapsula CDN blocks GitHub Actions IPs permanently.
Quiet footnote link remains. Check manually at aaii.com every Thursday.

**Gold:** Yahoo Finance GC=F (GOLDAMGBD228NLBM discontinued by FRED in 2025).

**Shiller CAPE:** multpl.com scrape (FRED never hosted this series).
multpl.com updates monthly -- all three columns (3mo, 12mo, today) showing the same
value is expected behaviour when CAPE hasn't moved in 3 months due to 10yr smoothing.

**ISM Manufacturing PMI -- permanently dropped:**
- ISM asked FRED to remove ALL 22 ISM series in June 2016. NAPM is deleted from FRED.
- No reliable free alternative found. S&P Global PMI (formerly Markit) data is proprietary.
- ICSA (jobless claims) already covers the labor/cycle signal faster and for free.
- Do NOT try to add ISM PMI again without a confirmed working FRED series ID.

**ETF PE (URTH/EFA) -- 3-priority system:**
- Priority 1 (since Dec 18 2026): market.py reads the iShares fund pages directly every run (_fetch_ishares_pe:
  webqc-datapoint="fundamentalsAndRisk-priceEarnings" and its "as of" date; fund name checked in the page title;
  5 to 60 sanity range). Tested from GitHub runners: 6 of 6 reads OK.
- Priority 2 (changed Dec 31 2026): Claude Routine JSON (clauderoutinedata.json). Every weekday the routine copies the last
  live iShares P/E and its "as_of" date from run_cache.json (saved by the previous build). It opens no web pages. If the
  last build had no valid live number, it keeps the previous one. This is a recent copy, not a separate route to iShares.
- Page shows "iShares Dec 17" (date of the number shown). Health: amber when the iShares page could not be read;
  amber "update needed" after 21 days (PE_STALE_DAYS); red + red run + GitHub email after 35 days (PE_ALARM_DAYS).
- Priority 3: PE_CONFIG dict in market.py (hardcoded fallback)
  Shows amber "UPDATE NEEDED" warning if >90 days stale.
- Yahoo v8/v10 broken for ETFs since mid-2026. etf.com/etfdb.com blocked by Cloudflare.
- Current PE_CONFIG values: URTH=23.49x, EFA=18.31x (iShares, Dec 17 2026)
- The old iShares .ajax CSV links stopped returning the P/E (Dec 2026) and were replaced by the page read.
- Yahoo's own ETF P/E (yfinance trailingPE: URTH 20.36, EFA 16.30 on Dec 18) is a different measure; do not mix it
  with iShares. Yahoo ETF prices do work from GitHub.

**Claude Routine -- TWO separate routines:**

Routine 1: 4:00am MT -- "Pre-Market Briefing" (personal reading only, no file output; not re-checked in Session 15: ask the owner if it still runs)
- Outputs formatted pre-market text briefing for Anil to read
- Covers: futures, overnight macro (3 events), global markets, rates/oil, what to watch
- Format: emoji-headed sections (OVERNIGHT / GLOBAL MARKETS / FUTURES / RATES & OIL / WATCH TODAY)
- NO GitHub commit, NO clauderoutinedata.json write

Routine 2: 7:40am MT -- "Daily Market Warmup" (machine-readable JSON, writes clauderoutinedata.json)
- (Old note: a 6 minute gap before a fixed 7:50am pipeline. Since the push-triggered change the pipeline starts from the routine's push, so no gap needs managing.)
- Model: Sonnet 4.6 (changed from Opus 5.5 in Session 12 -- same output, lower cost)
- Contains sections A-G: futures, ETF PE, macro/rates, sector movers, global markets,
  open_focus, AND market_prices
- ETF PE from routine used as priority 0 in market.py _yq_pe()
- market_prices block used as PRIMARY source for Market Performance card in html_builder.py
- Injected into AI synthesis prompt as PRE-MARKET INTELLIGENCE block (once only)
- Staleness: if routine date != today MT, amber banner shown in valuation block
- Commits directly to main branch using explicit git command sequence (fixed Session 12)

**Stale routine warning root cause (confirmed Sep 23 2026, fixed Session 12):**
- Pipeline reads clauderoutinedata.json right after actions/checkout
- If GitHub hasn't fully propagated the 7:40am routine commit by the time checkout runs,
  the pipeline sees yesterday's file and flags it stale
- Fix: added `git pull origin main` step in daily.yml immediately after actions/checkout

**Claude Routine branch issue (confirmed Sep 23 2026, fixed Session 12):**
- Claude Code Remote always initializes sessions on a new branch, not main
- Vague "push to main" instruction caused commit to land on side branch
- Fix: Step 3 of routine instructions now uses explicit git command sequence:
    git checkout main
    git pull origin main
    git add clauderoutinedata.json
    git commit -m "Auto-update: claude routine data YYYY-MM-DD"
    git push origin main
  Fallback: if checkout fails due to uncommitted changes, run git checkout -- . then retry
- After push succeeds, hard stop: do not respond to hook prompts, no further commands

**clauderoutinedata.json schema (written by 7:40am routine):**
```json
{
  "date": "YYYY-MM-DD",
  "time_collected_utc": "HH:MM",
  "futures": {
    "sp500":     {"change_pct": 0.00, "direction": "up"},
    "nasdaq100": {"change_pct": 0.00, "direction": "up"},
    "dow":       {"change_pct": 0.00, "direction": "up"},
    "sentiment": "bullish"
  },
  "etf_pe": {
    "URTH": {"pe_ttm": 0.00, "proxy_for": "MSCI World",           "source": "stockanalysis.com"},
    "EFA":  {"pe_ttm": 0.00, "proxy_for": "MSCI EAFE ex-US Developed", "source": "stockanalysis.com"}
  },
  "rates_commodities": {
    "treasury_10yr_pct": 0.00,
    "crude_oil_usd":     0.00,
    "crude_oil_type":    "WTI"
  },
  "macro_events": ["event1", "event2", "event3"],
  "sector_movers": {
    "leading": [{"sector": "...", "change_pct": 0.00, "reason": "..."}],
    "lagging":  [{"sector": "...", "change_pct": 0.00, "reason": "..."}]
  },
  "global_markets": {
    "europe": {"index": "STOXX600", "direction": "up", "change_pct": 0.00},
    "asia":   {"index": "Nikkei",   "direction": "up", "change_pct": 0.00}
  },
  "open_focus": "One sentence on what traders are watching at the open.",
  "market_prices": {
    "sp500": {"prev_close": 0.00, "current": 0.00, "change_pct": 0.00, "source_time_et": "07:44"},
    "rut":   {"prev_close": 0.00, "current": 0.00, "change_pct": 0.00, "source_time_et": "07:44"},
    "vix":   {"prev_close": 0.00, "current": 0.00}
  }
}
```

**Market Performance Card -- data source priority:**
- PRIMARY: routine_data["market_prices"] (browser-fetched at 7:40am MT, no CORS issue)
- FALLBACK: mkt_data from market.py pipeline fetch (server-side, may show stale after close)
- NO live JS fetch -- removed entirely. Yahoo Finance CORS-blocks requests from github.io.
  Chrome extension works because extensions bypass CORS via host_permissions in manifest.
  github.io static pages cannot bypass CORS -- all browser fetch attempts return ERR_FAILED.
- Card header shows "as of HH:MM ET · via Claude Routine" when routine data present
- All classify/color/label logic is Python-side (_classify_idx, _classify_vix, etc.)
- routine_fresh_prices flag: True if market_prices present and sp500.current > 0

**MHS (Macro Heat Score):** FRAMEWORK LOCKED AT V1.0 -- do not change thresholds or weights.
- 0-33 DEPLOY | 34-65 SELECTIVE | 66-85 OVERHEATED | 86-100 EXTREME OVERHEATED
- Base = 50. Components: Core PCE, VIX, Fear & Greed, HY Credit, Yield Curve,
  Fed Posture, Shiller CAPE, Gold Signal.
- EXTREME OVERHEATED posture text: "Macro is at its most stretched since dot-com."
  (macro observation only -- no stock-picking prescription, no behavioral advice)
- History stored in run_cache.json under "mhs_history" key as array of
  {date, score, label} objects. Appended once per weekday run. Capped at 252 entries.
- Chart: inline SVG W=680px, zone labels overlaid INSIDE chart bands (not separate panel).
  Zones top-to-bottom: EXTREME (86-100), OVERHEATED (66-85), SELECTIVE (34-65), DEPLOY (0-33).
  Daily score = blue line. 20-day SMA = amber line. Zone labels right-aligned inside bands.
  20-day SMA appears ~Oct 17 2026 (4 trading weeks from Sep 19 2026 start).
- mhs_scale text block below card REMOVED (legend is now inside chart bands).
- Card h2 display: "🌡 Macro Heat Score" (no MHS acronym -- removed Session 14)
- Chart legend: "Trend ({days}d)" (no MHS prefix -- removed Session 14)

**Market State Detection:**
- marketState taken from SPX (%5EGSPC) only -- VIX marketState is NOT used (unreliable).
- REGULAR -> OPEN, PRE -> PRE, POST -> POST, CLOSED -> CLOSED.
- GitHub Actions IPs blocked by Yahoo for JS/crumb-based API -- only v8 basic fetch works.

**AI Synthesis fallback chain (current since Session 15, Sep 30 2026; confirmed working on the 9:02 PM run):**
```
claude-haiku-4-5      (paid, $1 / $5 per million tokens, about $0.007 to $0.015 per run)
  -> gemini-3.6-flash (free tier, one try, no wait, a different company)
  -> structured text  (always works, no AI narrative)
```
(Claude Sonnet 5.5 was first until Session 15 and was dropped, see the AI model chain rule below.
gemini-3.5-flash was a second Gemini step earlier and was dropped from the chain before Session 15.)

**Critical Gemini notes:**
- _call_gemini() uses client.models.generate_content() NOT client.interactions.create()
  interactions.create is the new Interactions API (GA June 2026) but causes 90s+ timeouts
  under free-tier load. generate_content is stateless, fast, and fully supported.
- gemini-2.5-flash does NOT exist as a valid API model string -- causes 404. Use gemini-3.5-flash.
- gemini-1.5-flash is dead/removed from free tier.
- gemini-3.6-flash free tier limit: ~20 RPD (confirmed from AI Studio rate limit dashboard).
  If it fails (503 high demand or the daily limit), the fallback text is used. Gemini 3.8 Flash also exists (released
  Sep 2 2026, paid $0.75 / $3.75 per million, doubles Jan 1 2027); it is not in the chain.
- AFC warning from Google SDK is advisory only -- not an error. No code change needed.
  Appears as "Direct use of AFC in Models.generate_content is not recommended" in run log.
- Do NOT set up Gemini billing -- Haiku costs less and produces better output (Haiku is now the first model).

**Haiku cost math (confirmed from Anthropic dashboard Sep 2026):**
- Haiku 4.5 pricing: $1.00/M input tokens, $5.00/M output tokens
- Observed runs: 3,753 in + 953 out = $0.0085 | 6,990 in + 1,522 out = $0.0146
- Token count varies because prompt includes news email text + calendar + FRED block (all variable)
- Cost logged dynamically from message.usage object -- no hardcoded estimate

**AI Synthesis -- 1 section (rewritten Session 15; before that 4 sections):**
```
MACRO INSIGHTS
```
- MACRO INSIGHTS: one full-width card shown as a NUMBERED list, 8 to 10 items, most important first, ending with what could
  change the picture. Each item 1 to 3 sentences. The model writes "- " lines; the page numbers them (html_builder strips any
  number or dash the model adds).
- Removed along the way: the two columns (Macro Interpretation / What to Watch), Fun Fact, AI Learning, and (part 3) the
  Investor Note, which repeated the same story every day.
- The prompt contains NO dashboard indicators (part 3). The first real run showed why: with FRED values, CAPE and the Macro
  Heat Score in the prompt, 5 of 10 insights mixed dashboard numbers into the news story and added opinions no newsletter
  said. Prompt inputs now: the news, the Claude Routine pre-market block, the week-ahead calendar, data caveats.
- VALUE SCREENS intentionally NOT in AI prompt (removed Session 14):
  si_tickers, mf_list, am_list accepted as parameters for signature compat but NOT sent to AI.
  Saves ~200-250 input tokens/run. Prevents AI generating ticker-specific commentary in briefing.
  Screen data belongs in dashboard chips and Chrome extension div, not the macro briefing.
- No data regurgitation -- interpretive macro implications only.
- Yahoo calendar injected as WEEK AHEAD block in prompt for date-specific events.
- Claude Routine pre-market intelligence injected as PRE-MARKET INTELLIGENCE block (once only).
- NEWS INPUT (Session 15): no character caps. news.py keeps the useful sections of each of six sources
  (about 3,000 words in total); ai_synthesis.py sends them whole with a 1500 word safety ceiling per source
  (a log line prints if it ever bites). Sources missing today are left out of the prompt.

**Value Screens -- return types (Sep 2026):**
- SI: dict {ticker: count} -- unchanged
- MF: ordered list of (ticker, rank_int) tuples -- rank 1 = highest conviction
- AM: ordered list of (ticker, multiple_str) tuples -- position 1 = lowest multiple
- Both preserve site rank order (set() destroyed it before)
- Conviction chips: all3/two3 chips show enriched tags e.g. (4SI,MF#12,AM 8.00x)
- MF-only chips show rank: ANF #1, ADBE #2
- AM-only chips show multiple: SYF (2.50x), EQNR (3.40x)
- SI-only: filtered to >= 3 managers (removes 1-2 SI noise)
- two3 sorted by conviction: MF rank asc, then AM multiple asc, then SI count desc, then alpha
- **Value Screens card: collapsed by default** (Session 14). Click header to expand.
  ID: screens-body (content div), screens-tog (button label). Toggle JS inline onclick.

**Chrome extension #market-context div (updated Session 14):**
- Now contains three full ranked lists for stock-specific analysis:
  MAGIC_FORMULA_FULL(all_ranked,Greenblatt_earnings_yield_plus_ROIC): ANF #1|ADBE #2|...
  ACQUIRERS_MULTIPLE_FULL(all_by_multiple,Carlisle_EV_over_EBIT): SYF 2.40x|EQNR 3.30x|...
  SUPER_INVESTORS_FULL(all_by_count,Dataroma_13F_quarterly): MSFT 18|META 14|V 14|...
- Screen labels renamed: SCREENS_SUPER_INVESTORS_ONLY, SCREENS_MAGIC_FORMULA_ONLY,
  SCREENS_ACQUIRERS_MULTIPLE_ONLY (spelled out, no abbreviations)
- Helper functions added: _tlist_mf_full(), _tlist_am_full(), _tlist_si_full() in html_builder.py
- _build_market_context() signature updated: mf_list, am_list now passed in (before mf_only, am_only)

**FRED Macro Indicators table (17 rows as of Sep 28 2026):**

| Group | Icon | Indicators |
|---|---|---|
| Inflation | 🔥 | CPI, Core CPI, PCE, Core PCE |
| Interest Rates | 📊 | 10Y, 2Y, Yield Curve, Fed Funds |
| Credit | 💳 | HY Spread |
| Labor | 👷 | Unemployment, Jobless Claims (ICSA) |
| Commodities | 🛢 | WTI Crude, Gold |
| Currency | 💵 | US Dollar Index (Broad) -- Fed DTWEXBGS, NOT the ICE DXY |
| Consumer Sentiment | 🎭 | U of Michigan |
| Valuation | 📐 | Shiller CAPE |
| Economic Growth | 📈 | GDP Growth YoY |

**ICSA (Jobless Claims) -- LABOR group:**
- FRED series: ICSA (weekly initial claims, seasonally adjusted)
- Placed in LABOR alongside Unemployment. ICSA leads unemployment by 6-8 weeks.
- 4-week moving average computed and prepended to the insight string.
- Thresholds: <250K=healthy, >300K=stress emerging, >400K=recession territory
- Weekly so `is_daily=True` path applies (13-week = 3mo, 52-week = 12mo comparison)
- Sep 28 2026 reading: 197,000 ▼ (very healthy)

**GDPC1 (GDP Growth YoY) -- GROWTH group:**
- FRED series: GDPC1 (real GDP, quarterly, chained 2017 dollars)
- Special handling in _fetch_one_fred: YoY % = (obs[0] - obs[4]) / obs[4] * 100
  (obs[4] = same quarter 1 year ago, i.e., 4 quarterly periods back)
- 3mo col = prior quarter's YoY (obs[1] vs obs[5])
- 12mo col = 2-year-ago YoY (obs[4] vs obs[8]) -- requires 9+ quarterly obs
- Date shown as "Q2 2026" format (quarter label, not day-level)
- FRED window extended 460 -> 1200 days to get 13+ quarterly obs (bug: 460 days only gave
  ~5 obs, obs[8] fell back to obs[4], numerator = 0, 12mo column showed "0.0%" incorrectly)
- Sep 28 2026 reading: 2.1% ▲ (Q2 2026 YoY vs Q2 2025)

**Monthly FRED date format (changed Session 14):**
- Monthly series (PCE, CPI etc.): "Jul 2026" (no day -- monthly precision only)
- Daily series (10Y, 2Y, Fed Funds, WTI, gold, dollar, HY, CAPE): "Sep 26 2026" (day-level)
- Weekly (ICSA): "Sep 19 2026". Each row also carries obs_date (ISO) used by health.py.
- Quarterly GDPC1: "Q2 2026" (custom quarter label)

**Valuation section (updated Session 14):**
- h2 header: "📐 Global Market Valuation" (subtitle removed -- was showing source notes)
- Box labels renamed: "US Market P/E (Shiller CAPE)", "MSCI World P/E (URTH)", "ex-US Dev. P/E (EFA)"
- CAPE box: added "(dot-com peak: Dec 1999 at 44.2x)" below "Hist avg 17x · 2nd highest ever"
- Shiller CAPE _insight: 40x+ branch now says "dot-com peak (44.2x, Dec 1999)" in context

**Amber badge / Macro Indicators legend (updated Session 14):**
- Note text: "sparkline = 12mo → 3mo → today · green = good for equities · red = bad ·
  ⚠️ = interpretive insight · 🟡 = cached (2+ days old)"
- Was: "amber pill = cached (live FRED fetch failed)" -- now uses emoji for clarity

**Weekly Economic Calendar:**
- Yahoo Morning Brief IMAP fetch returns (brief_text, calendar_text) tuple
- Monday brief has full week Mon-Fri calendar
- Stored in run_cache.json under "weekly_calendar": {week_of: "YYYY-MM-DD", text: "..."}
- Tue-Fri: reads from cache if same week's Monday date matches
- Monday storage guard: _is_real_calendar() validates text contains a weekday name before storing.
  If extraction invalid: keeps existing cache rather than overwriting with garbage.
- Renders as 5-day box grid with TODAY badge and blue border
- Day labels show actual date: MON 9/22, TUE 9/23, etc.
- Economic items split on semicolons and rendered as individual bullets
- Earnings items: BS4 inserts newlines inside <a> tags; _parse_calendar_into_days() uses
  earn_buffer state machine to reconstruct "Company (TICKER)" from fragmented lines
- Section header: "Earnings & Economic Calendar for the Week"

**Amber Badge (FRED Macro Indicators table):**
- Fires only on weekdays (pipeline and FRED don't update on weekends)
- Fires only when fetched date is strictly older than yesterday (2+ days old)
- Monday: Friday's data correctly shows as stale until pipeline runs at 7:50am MT
- Weekends: no badges shown (expected -- no weekend runs)
- Determined by comparing cache["fred_{label}"]["fetched"] date to today UTC
- Warning in Insights column = fred.py interpretive sig text prefix (separate from amber badge)
  Stripped with re.sub() in td rendering. Subtitle clarifies the difference.

**McClellan Oscillator:** Fully removed Sep 2026. Paid teaser only.

**Dashboard layout (DO NOT CHANGE WIDTH/LAYOUT):**
```
1.  (Investor Note card removed in Session 15 part 3)
2.  Earnings & Economic Calendar  -- full width single card
3.  MHS score + history SVG chart -- full width single card
4.  Market Performance + Market Sentiment -- display:grid 1fr 1fr (always side by side)
5.  Global Market Valuation       -- full width (CAPE + URTH + EFA + ERP)
6.  Macro Insights                -- full width, ONE NUMBERED list (Session 15)
7.  Value Screens                 -- full width, COLLAPSED by default (click header to expand)
8.  Macro Indicators table        -- full width (17 rows: 15 original + ICSA + GDPC1)
9.  Run log                       -- collapsed button, expands to show all pipeline steps
10. Hidden #market-context div    -- for Chrome extension (now includes 3 full ranked lists)
```

**run_cache.json structure:**
```
Every entry is {"value", "fetched", "as_of"}. Empty values are never written.
fred_{label}:         per indicator fallback (used per indicator, not only on total failure)
fear_greed:           CNN Fear & Greed
market_indicators:    SPX/RUT/VIX/PE block
screens_si:           {ticker: count} dict
screens_mf:           [[ticker, rank], ...] list of pairs
screens_am:           [[ticker, multiple_str], ...] list of pairs
(news_* keys REMOVED (Session 14 continued): old news is worse than none; main.py deletes them)
weekly_calendar:      {week_of, text} -- stored Monday, used all week
mhs_history:          [{date, score, label}, ...] -- up to 252 entries, appended daily
```

**Yahoo Morning Brief -- email fetch architecture:**
- Yahoo email has TWO MIME parts: tiny text/plain (~1200 chars, spam-filter teaser only)
  and full newsletter in text/html. Code MUST use prefer_html=True to get full content.
- Calendar section is at the END of the email (~char 7,874 in clean text, ~20,000+ in raw HTML).
  char_limit must be None to avoid truncating before the calendar section.
- _fetch_email_raw(prefer_html=True, char_limit=None) for Yahoo Brief only.
- CNBC Morning Squawk: plain text part works fine; Session 15 keeps the market line and the five numbered items
  and drops "The Daily Dividend" and everything after it.
- Yahoo main text (Session 15): from "Good morning" up to "Market snapshot" (intro, issue list, what we are
  watching, headlines), about 250 words. Safety net: if that cut is under 150 words it retries with the
  "Powered by" line. The calendar is still extracted separately from the full email.
- New optional sources (HTML, paragraphs kept together by _html_to_blocks): WSJ Markets A.M. (sender
  access@interactive.wsj.com, subject must contain "Markets A.M.", domain fallback OFF), Axios Markets
  (markets@axios.com), Yardeni QuickTakes (yardeni-research@ghost.io, domain fallback OFF, newest within 7 days,
  cut at the "Upgrade to continue reading" paywall line, labelled "(Posted <date>)").

**fetch_cache.py (RESOLVED Session 14 continued):**
- It is no longer part of the workflow and no longer touches Acquirer's Multiple (that was the old
  AM_EMAIL problem, now moot). It only refreshes dataroma_cache.json from YOUR PC: `python fetch_cache.py`,
  then commit. Needed after each 13F deadline (Feb 14, May 15, Aug 14, Nov 14). The dashboard turns amber
  3 days after a deadline if the file predates it, and red after 45 days.

**SESSION 14 (CONTINUED) ARCHITECTURE RULES (confirmed):**
- Warning triangle = DATA problem only. Amber = cached or later than expected. Red = missing. Nothing else uses it.
- Every source reports the date of its REAL content. Freshness rules live in health.py (MAX_AGE_DAYS by frequency).
- Failure never becomes an empty success. Live -> saved copy -> visible flag. Never overwrite a good copy with empty.
- The top of the page has ONE quiet line: "Data health OK · Briefing by Claude Haiku 4.5" (plain grey text). It becomes an
  amber or red box, listing each problem, only when something is wrong. There is no separate AI banner any more.
- Red items marked notify=True end the run with exit code 1 (after publishing) so GitHub emails you.
  AI and news problems never trigger the email. Switch: NOTIFY_ON_FAILURE in main.py.
- No routine time is shown on the page (owner decision Oct 1: the pipeline now starts right after the routine push, so the
  single "Updated" time is enough). The routine's git commit time is still used for freshness checks and the health detail.
- Routine PRICES are used only when the routine data is from today.
- Dataroma: the saved list is used at ANY age. No contact at all until a 13F deadline (Feb 14, May 15, Aug 14, Nov 14, +3 days
  grace) has passed since it was fetched, then ONE try per day until success. Magic Formula and Acquirer's Multiple: a second
  run on the same Boise day reuses today's saved copy. FRED, prices, Fear & Greed, emails and Edward Jones stay live every run
  (tiny requests; caching news would bring back stale-news risk).
- All-3 and 2-of-3 accept any SI count >= 1; SI-only needs 3+.
- Boise time: never hard-code a UTC offset. Use timeutil.now_mt().
- Insight text has no leading symbols. MHS framework v1.0 thresholds are UNCHANGED.
- Owner rule: HUMAN IN THE LOOP. Ask before coding or deciding; propose any change that was not asked for BEFORE making it.
  When coding: deliver full files, list every change, and summarize at the end.
- Dollar row: Fed broad index DTWEXBGS has a value for every day but FRED receives it weekly (Mondays, through the prior
  Friday), so it may be up to 10-11 days old: max_age_days = 11 in fred.py (health.max_age_for). Note text kept to 2 lines.
- AI model chain (owner's design, REVISED in Session 15, Sep 30 2026 evening): ONE try per model, NO retries, NO waits (the
  owner does not want the assistant to choose retry counts or waits: ask before changing any of this). Order: Claude Haiku 4.5
  ($1 / $5 per million tokens, about $0.007 to $0.015 per run) -> Gemini 3.6 Flash (free tier, a different vendor, one try,
  immediately) -> fallback text. Output limit 2000 tokens (raised from 1500; the owner asked for a suggestion; Haiku wrote 608
  tokens on the Sep 30 evening run and 1,522 on one older run). All text blocks are joined. A blank answer counts as a failure and
  moves on. Any Haiku failure, temporary or permanent, goes straight to Gemini and the top line of the page says why, for example
  "Haiku 4.5 HTTP 404: model not found".
  WHY SONNET 5.5 WAS DROPPED: it thinks by default. On its first runs it used all 1,500 output tokens thinking, returned no text
  ("Blank response"), and Haiku rescued every run, so each run cost about 3 cents for Haiku quality text. The owner was offered
  A (turn Sonnet's up-front thinking off, about 1.7 cents a run), B (keep thinking, raise max tokens) and C (Haiku first) and
  chose C. The planned Oct 8 Sonnet versus Haiku comparison therefore did not happen (Sonnet never produced a briefing).
  TO TRY SONNET AGAIN: the header of ai_synthesis.py lists the three edits, and Anthropic's docs must be checked first for how
  to switch off or limit its thinking (the setting names mentioned earlier, such as "between_tools", were NOT verified).
- Haiku 4.5 retirement: Anthropic lists it Active with "tentative retirement not sooner than Oct 15 2026" (a floor, not a date)
  and promises at least 60 days notice by email. Third-party sites that call Oct 15 a firm date are wrong. When Anthropic
  deprecates it, move the first slot to the replacement. Haiku became the FIRST model in Session 15, so a retirement email matters more now
  (re-checked Sep 30 2026: still Active, floor Oct 15 2026, no replacement published).
- Pricing reference (Sep 30 2026): Haiku 4.5 $1/$5, Sonnet 5.5 $2/$10 (released Sep 28), Opus 5.5 $4/$20, Gemini 3.8 Flash
  $0.75/$3.75 (doubles Jan 1 2027; thinking tokens bill as output). Gemini free tier: rate limited, data may be used by Google.
  Real Haiku cost from the Anthropic dashboard: $0.008 to $0.015 per run. Sep 30 9:02 PM run: $0.0065 (3,501 in + 608 out).
- TEST ON THE WORKFLOW'S PYTHON (3.13 since Oct 1 2026; was 3.11). The Sep 30 outage came from testing on a newer Python
  than the workflow used (3.11 forbids backslashes inside f-string {...}). Keep the laptop and the workflow on the same version.
- (OUTDATED since Dec 18 2026: the routine's web-fetch agent opens the iShares pages fine.) ROUTINE = SEARCH ONLY: the Claude Code routine environment blocks page fetching (proxy allowlist; every fetch fails).
  Only web SEARCH works. Never write routine instructions that open URLs. Old instructions finished in ~1 minute by
  using only searches; a version that told it to open Yahoo/CNBC/MarketWatch/iShares pages took 12 minutes and
  produced 21 failed fetches. Routine instructions are the ORIGINAL ones restored Sep 30 plus small fixes (S&P INDEX wording,
  separate "Europe stock markets today" / "Asia stock markets today" searches, EFA fallback "EFA P/E ratio iShares", HH:MM
  time placeholder, no hook prompts, no pull request). Do NOT add dates to queries, scripts or validators: that version
  returned almost empty data. The pipeline no longer races the routine (it starts from the routine's push).

---

## TOOLING NOTES: Claude Chat vs Claude Code CLI vs GSD

**Why repo file timestamps don't mean stale data:**
- "X days ago" on a Python module file = last code change, not last data refresh
- index.html and run_cache.json update every weekday run
- Python modules only change when you edit and push code

**Claude Chat (this interface) -- current setup:**
- Can read GitHub files via raw URL fetch (Option A session start above)
- Cannot write to GitHub directly -- no repo connector available in chat sessions
- Produces full file rewrites you paste into VS Code and commit manually
- Best for: code review, bug diagnosis, full module rewrites, architecture decisions
- The LIVE SITE fetched through chat can be an OLD cached copy (on Sep 30 evening it returned the 12:37 PM build). To see what
  the pipeline really built, clone the repo and read index.html, or read the Actions run summary.

**Claude Code CLI -- what it adds:**
- Native read/write access to your entire repo without pasting any files
- Can open fred.py, understand it, fix it, and commit directly in one step
- You say "fix the stale routine warning" and it reads daily.yml, edits it, commits, done
- No copy-paste workflow at all -- the AI works directly in your codebase
- Install: open VS Code terminal, run `npm install -g @anthropic-ai/claude-code`
  then `claude` to start a session in your repo directory
- Best for: iterative code fixes, multi-file changes, anything where you are currently
  doing paste-save-commit manually

**GSD (Git. Ship. Done.) -- what it is:**
- A framework for agentic coding with fresh sub-agents + .planning/ coordination files
- Solves the same "AI loses context" problem as SESSION_LOG.md but differently:
  instead of one long log file, each task gets its own short planning file
- Sub-agents read only what they need, stay focused, don't blow context window
- SESSION_LOG.md is your current manual version of the same idea
- For new projects: `npx @opengsd/gsd-core@latest --claude --local` in Claude Code
- Not needed for this project -- SESSION_LOG.md is working well and the project is mature
- Worth evaluating if you start a new larger project from scratch

**Read/write in Claude Chat future:**
- Anthropic will likely add GitHub connector support to Claude chat over time
- For now: raw URL fetch for reading works today (Option A above)
- Writing still requires Claude Code CLI or manual paste-commit

**Claude Skills (claude.ai) vs Cowork plugins:**
- Skills in claude.ai: add them from the tools menu in this interface. No Cowork needed.
  They trigger automatically when you describe a task that matches their description.
  Good for: repeatable workflows, house style, specialized domain tasks.
- Cowork plugins: bundle skills + connectors + commands together for agentic desktop automation.
  More powerful but require Cowork mode to be active.
- For the learning session demo: triggering a skill naturally by describing a task
  (without naming the skill) is a good talking point about how the system works.

---

## GITHUB ACTIONS NOTES

- ubuntu-latest PINNED to ubuntu-24.04 as of Sep 20 2026 (migrates to Ubuntu 26 on Oct 19 2026).
- actions/checkout bumped to @v5, actions/setup-python bumped to @v6 (Node.js 22, clears warnings).
- The github-pages Bot "pages build and deployment" workflow is GitHub-internal -- its ubuntu-latest
  warning cannot be fixed by you. Not your workflow, ignore it.
- Canceling/superseded Pages deployments are normal when two commits happen close together.
- "Run job" = "trigger the workflow" = click Run workflow in Actions tab.
- Workflow dispatch (manual trigger): repo -> Actions -> MarketPulse Daily Briefing -> Run workflow
- Triggers: routine push (normal), backup schedule 15:17 UTC (skips if built today), manual button. See daily.yml header.
- Scheduled runs are best-effort and were hours late on Sep 30 2026 (platform-wide since Aug 26): never depend on cron timing.
- Manual trigger re-runs the FULL pipeline every time -- all steps, all modules. No partial runs (but screens reuse today's copy).
  For fast HTML iteration, test locally with `python main.py` in VS Code terminal before pushing.

---

## OPEN ITEMS / NEXT SESSION

0. **Decided Nov 11 2026 (owner):**
   - Macro Heat Score moves to a sliding (continuous) scale instead of fixed steps. Cause found Nov 11: VIX crossing 20
     (Nov 9 to 10) and Fear & Greed crossing 35 (Nov 10 to 11) each jumped the score 8 points (78, 86, 94).
     First check: the score at the dot-com peak (early 2000) from real FRED history. This unlocks MHS V1.0 for that session only.
   - Dashboard redesign in its own session: the page is both a showcase and an input to the stock audits; lean toward
     leading indicators (yield curve, credit spread, jobless claims, sentiment) and a more actionable AI read.
   - Stay on Claude Haiku for the daily briefing (about $0.012 a run); no Gemini.

1. **Watch the next push-triggered run (Thu Oct 1 2026, about 7:40 to 7:50 AM MT) with Haiku first:**
   - After the routine's push, a "Mean Reversion Insights Daily Briefing" run starts within about a minute (event shows "push").
   - Top of page: grey line "Data health OK · Briefing by Claude Haiku 4.5". The Actions log shows a Cost line of about $0.007
     to $0.015 and no "hit the 2000-token limit" warning.
   - Page footer lists Haiku 4.5, then Gemini 3.6 Flash (fixed in Session 15).
   - The backup run around 9:17 AM is a quick green "already built today" skip.
   - If the top line shows Gemini plus an error, Haiku had a problem: read the error text on the page and tell the assistant.

   **To-dos for the owner:** (a) DONE Nov 2: the routine was on a UTC clock and slipped to 6:40 AM after daylight saving ended; it now runs 9:30 AM Boise time with the time zone built in (Session 16); (b) after Nov 17, watch for
   the amber 13F reminder, the pipeline retries daily, else run `python fetch_cache.py` on the PC and commit dataroma_cache.json;
   (c) DONE: test_haiku.py and validate_routine.py were deleted (commit 63e1294); (d) when a real Axios Markets / WSJ Markets A.M.
   issue arrives, copy the sender address so it can be added to news.py; (e) decide later whether to keep the routine's
   stockanalysis.com / Robinhood P/E or switch to an iShares reference (both give the same URTH vs EFA discount of about 27%;
   absolute levels differ about 6%); (f) the Sonnet evaluation was dropped in Session 15 (see the AI model chain rule);
   (g) newsletters: Axios Markets arrives in the morning (add to the pipeline), Axios Macro (Neil Irwin, around lunchtime ET)
   and Closer (after the close) arrive later in the day, so they suit personal reading, not the 7:45 AM run; AM/PM/Finish Line are
   the general-news Daily Essentials bundle (Finish Line is wellness); (h) learning Claude Code in VS Code (Manual mode,
   CLAUDE.md added): ask the assistant to explain its prompts; (i) watch for an Anthropic email about Haiku 4.5 retirement.

2. **MHS 20-day SMA** -- will appear ~Oct 17 2026 (4 trading weeks from Sep 19 2026 start).
   No action needed, just wait for data to accumulate.

3. **ubuntu-24.04 deadline** -- Oct 19 2026, GitHub migrates ubuntu-latest to Ubuntu 26.
   If any pip packages break after that date, check Ubuntu 26 compatibility.

4. **fetch_cache.py AM fix** -- OBSOLETE. fetch_cache.py is a local Dataroma-only tool.

5. **Future: SEC EDGAR 13F API as Dataroma backup.**
   Dataroma working fine. EDGAR full-text search provides same 13F data if it goes down.

6. **Future: Chrome extension for stock-specific mean reversion analysis.**
   Extension reads #market-context div (macro) + stock-specific page data (valuation,
   52-week range, revenue trend, balance sheet, insider buying).
   Combined context fed to Claude for buy/hold/avoid analysis.
   Key stock metrics needed: trailing P/E, P/B, EV/EBIT, EV/FCF, debt/equity,
   interest coverage, return on capital, 52-week range position, insider activity.
   Full ranked lists (MF, AM, SI) now in #market-context div and ready for the extension.

7. **Future: Claude Code in VS Code** (or the CLI) for direct repo read/write without copy and paste. Two of the three
   Sep 29-30 outages came from copy/paste or a Python version mismatch that it avoids. Try it on a small task first and add a
   CLAUDE.md with the standing rules (ask before coding, no dashes, Windows only, test on the workflow's Python).
   Install docs: https://code.claude.com/docs/en/vs-code

8. **Future: read more newsletters in the pipeline** (WSJ Markets A.M., Axios Markets; Daily Upside optional; Yardeni is weekly
   and teaser-length so it is not worth a special freshness rule). Needs each sender address from a real issue.

9. **Reword the top line when only the AI fell back** (owner item, not done): "Data health OK" next to a warning triangle looks odd.
   Rarer now that Haiku is first. Propose the wording first.

10. **Market state says OPEN at night** (found Sep 30 9:02 PM MDT: log and run log both said OPEN). market.py (about line 305) maps
    Yahoo's marketState and DEFAULTS to OPEN for any value it does not list (Yahoo may send values such as "POSTPOST"). The exact
    value was not seen, so the cause is unconfirmed. Harmless at 7:45 AM MT (market really is open). Seen again on the Oct 1 8 PM MDT
    run (page said OPEN). Propose a fix before coding.

11. **AI prompt review: DONE in Session 15 part 2.** New short prompt (see the ai_synthesis.py header). Judge the first real
    briefings: are the bullets coherent, no invented reasons, no dashboard numbers repeated, no em dashes? If the ISM style
    mistake (a forecast read as a limit) comes back, add one short line about "expected" values.

12. **Macro Heat Score fell from 87 to 77 on Sep 30** (owner's analysis: only because of the Core PCE band and trend rules, a
    cliff effect). The v1.0 thresholds stay LOCKED. Discuss changing them only if the owner asks.

13. **Stale main.py comment about Sonnet: FIXED in Session 15 part 2.**

14. **CNBC Squawk: RESOLVED.** Real issues arrive now (Oct 1 issue was 2,500 characters of news).

15. **Check the first real run's INPUT RECEIPTS** (Actions log, lines starting with the receipt icon, and the Run Log on the
    page). For each of WSJ, Axios, CNBC, Yahoo, Yardeni the method should say "sections". If it says "no markers" or "no end
    marker", that newsletter's layout differs from the sample and its start or end markers in news.py need adjusting.
    Also see how many words Edward Jones sends: the old cap was 120 lines and may have cut the recap; it is now 300 lines.
    Expected total about 3,000 words. The mailbox is logged into ONCE per run now (shared connection).

16. **FRED terms of use (owner to read before sharing the page broadly).** The St. Louis Fed's 2024 update says the API may not be
    used to store or cache FRED content, to give stored FRED content to third parties, or in connection with developing or
    training AI systems. This pipeline keeps FRED values in run_cache.json (public repo) and sends them to Haiku in the prompt
    (use, not training). Not a lawyer; the full terms text was not read. The footer was removed at the owner's request (part 3); the notice the terms ask for now sits inside the collapsed Run Log.

17. **Newsletters reviewed and skipped (do not revisit without a new reason):** Five With Fitz (his footer forbids submitting the
    content to any AI tool, and the tone is momentum hype, the opposite of a value lens), The Daily Upside (about 10% macro, rest
    single companies and ads), Morning Brew (about 20% macro, varying lead story, duplicates the others), Finks (three paid
    sponsor blocks for an OTC share offering; the one useful nugget was memory stocks at single-digit forward earnings).
    Morning Brew mentions a separate "Brew Markets" edition that was never seen.

18. **As-of dates one day ahead on evening runs** (found Oct 1 evening): the page showed WTI crude and Gold as of "Oct 02 2026"
    on a run at 8:15 PM Boise time on Oct 1 (the UTC date had rolled over). Probably a UTC date used for quotes in fred.py.
    Cosmetic. Propose a fix (use Boise time) before coding.

19. **GDP row label** (check): the page shows "GDP Growth YoY 2.2%" for Q2 while the newsletters say Q2 growth was revised to 2.2%
    ANNUALIZED quarter over quarter. Different measures; the match may be a coincidence. Verify how fred.py computes the row.

20. **Briefing claims not traceable to the six newsletters** (Oct 1 evening run): ISM 54.5 with 14 months of expansion, "from 76%",
    and Chinese export suspensions appear in no newsletter or routine file I could read. The Edward Jones recap (not visible to the
    assistant) may carry them, because the run happened after the Oct 1 close. If it keeps happening, print the first and last
    words of the Edward Jones text in the receipt, or ask the owner to compare with the Edward Jones page.

21. **After the Session 16 rename (owner, Nov 2 2026):** (a) rename the repo on GitHub (Settings, Repository name:
    mean-reversion-insights); the old live link anil2040.github.io/market-pulse-ai stops working (owner accepted this);
    (b) in VS Code run `git remote set-url origin https://github.com/anil2040/mean-reversion-insights.git`;
    (c) update the Claude Routine's repo to the new name; (d) Finviz Research Assistant extension: new live address and block
    label "MEAN REVERSION INSIGHTS"; (e) audit skill: replace the 9 "MacroPulse" mentions; (f) session skill: new raw address
    and new name mean-reversion-insights-session. (g) Next run: check the hidden block has the ICSA line and no POSTURE.

22. ~~Edward Jones recap is empty~~ FIXED Nov 3 (Session 16 part 3): the recap was in the page all along, inside a JSON script block.

---

## SESSION HISTORY

### Sessions 1-3 (pre-modularization)
**Date:** Pre Sep 2026
**Status:** Pipeline built. All 15 indicators working.
**Key fixes:** AAII removed (CDN blocks), Gold -> Yahoo GC=F,
CAPE -> multpl.com, ANTHROPIC_API_KEY added to daily.yml.

---

### Session 4
**Date:** Sep 7 2026
**Files changed:** main.py (monolith), daily.yml
**Done:**
- Fixed Gold (GOLDAMGBD228NLBM discontinued -- now Yahoo GC=F)
- Fixed CAPE (SHILLER_CAPE invalid -- now multpl.com)
- Fixed URTH/EFA PE (Yahoo broken -- hardcoded PE_CONFIG)
- Fixed ANTHROPIC_API_KEY missing from daily.yml env block
- Confirmed 15/15 indicators working, 39s runtime

**Last known good run:** Sep 7 2026, 3:17 PM MT
MHS: 94/100 EXTREME OVERHEATED
SPX: 7,719 | RUT: 2,976 | VIX: 15.3 | CAPE: 41.4x | Gold: $4,477
SCREENS_ALL3: CTSH | SCREENS_2OF3: BBY, BMY, CI, CVS, FOXA, HPQ, LDOS, MO, OMC, TEL, ZTS

---

### Session 5 (Part 1) -- Modularization
**Date:** Sep 10 2026
**Files changed:** All 7 modules created + debug_etf_pe.py
**Done:**
- Modularized main.py (1967 lines) into 7 self-contained modules
- PE_CONFIG with PE_LAST_UPDATED + stale warning (>90 days)
- Label "US Shiller CAPE" -> "Shiller CAPE (US)"
- MHS 90+ = EXTREME OVERHEATED (darker red #7f1d1d, 4-tier scale)
- Equity Risk Premium row added (ERP = CAPE yield - 10Y, was -2.24%)
- debug_etf_pe.py: full audit of all ETF PE sources (all blocked/broken)

**Confirmed working:** Sep 10 2026 run, 39s, 15/15 indicators

---

### Session 5 (Part 2) -- UX Improvements
**Date:** Sep 10 2026
**Files changed:** market.py, html_builder.py, SESSION_LOG.md created
**Done:**
- iShares CSV PE fetch added (tries live first, PE_CONFIG fallback)
- EXTREME OVERHEATED posture text softened (quality + patience, not panic)
- Gauge-style market performance card (cloned from Chrome extension)
- SI-only filter changed to >= 3 managers (removes 1-2 SI noise)
- AI briefing changed to 2-column grid

---

### Session 6
**Date:** Sep 11 2026
**Files changed:** market.py, main.py, html_builder.py, ai_synthesis.py, daily.yml
**Done:**
- PE_CONFIG confirmed permanent solution (all live sources blocked by GitHub Actions IPs)
- PE_CONFIG updated: URTH=22.57x, EFA=18.35x (Sep 10 2026, from Yahoo Finance browser)
- MHS EXTREME OVERHEATED threshold lowered from 90 to 86 (tighter top tier)
- MHS scale locked: 0-33 DEPLOY | 34-65 SELECTIVE | 66-85 OVERHEATED | 86-100 EXTREME
- run_cache.json implemented: per-indicator persistent fallback
- daily.yml: git add index.html run_cache.json added to final commit step
- Dir column removed from FRED macro table
- AI prompt rewritten: no data regurgitation, interpret combinations and tensions

**Confirmed working:** Sep 11 2026 run, 74s, 15/15 indicators, Gemini succeeded

---

### Session 7
**Date:** Sep 17 2026
**Files changed:** market.py, html_builder.py, daily.yml
**Done:**
- Market state detection fixed -- SPX marketState as single source of truth
- Gauge section rebuilt with individual element IDs
- Cron changed from 6:55 AM MT to 7:50 AM MT

---

### Session 8 -- Claude Routine Integration + Major UX Overhaul
**Date:** Sep 19-22 2026
**Files changed:** ALL 7 modules + run_cache.json + daily.yml

**Claude Routine integration (clauderoutinedata.json):**
- 7:44am routine writes pre-market JSON to repo before 7:50am pipeline
- ETF PE from routine used as priority 0 in market.py (above iShares CSV)
- Routine pre-market data injected into AI synthesis prompt as PRE-MARKET INTELLIGENCE block
- Staleness detection: amber banner if routine date != today MT
- routine_data and routine_fresh passed through entire pipeline

**daily.yml:** ubuntu-24.04 pinned, checkout@v5, setup-python@v6

**screens.py:**
- fetch_magic_formula() returns ordered list of (ticker, rank) tuples
- fetch_acquirers_multiple() returns ordered list of (ticker, multiple_str) tuples

**news.py:**
- McClellan removed entirely
- fetch_yahoo_morning_brief() returns (brief_text, calendar_text) tuple
- Yahoo Brief char limit raised from 2000 to 4000

**ai_synthesis.py:**
- Earnings & Events section removed
- 4 sections: MARKET AND MACRO | WHAT TO WATCH | AI FUN FACT | AI LEARNING
- routine_data and routine_fresh params added

**html_builder.py:**
- Amber badge: weekday-only, fires only when data is 2+ days old
- two3 chips sorted by conviction: MF rank asc, AM multiple asc, SI count desc
- Calendar: 5-day grid, TODAY badge, actual date labels
- Market & Macro: true 2-column CSS grid (Macro Interpretation / What to Watch)
- Page sequence reordered: Calendar -> MHS -> Market -> Valuation -> Macro -> Screens -> Indicators

**Confirmed working:** Sep 19-22 2026, MHS: 91/100 EXTREME OVERHEATED

---

### Session 9 -- Yahoo Calendar, MHS Legend, Market Performance, CORS Resolution
**Date:** Sep 22 2026
**Files changed:** news.py, html_builder.py

**Issue 1: Yahoo calendar not populating -- 3-layer root cause fixed**
- char_limit=12000 truncated body before calendar section
- text/plain MIME part (~1200 chars teaser) found first -- never read text/html (full content)
- _build_weekly_calendar guard overwrote good cache with bad extraction
- Fix: prefer_html=True, char_limit=None in _fetch_email_raw() for Yahoo Brief only
- Fix: _is_real_calendar() validates weekday name present before storing
- Fix: removed broken regex from _extract_calendar()

**Issue 2: Earnings clunky display -- fixed**
- BS4 get_text() splits "THOR Industries (THO)" into 4 lines
- Complete rewrite of _parse_calendar_into_days() with earn_buffer state machine

**Issue 3: MHS chart legend -- fixed**
- Zone labels now overlaid INSIDE chart bands, right-aligned, vertically centred
- Width W=680, mhs_scale text block below removed

**Issue 4: Market Performance +0.00% FLAT -- CORS root cause found**
- Yahoo Finance CORS-blocks all browser fetches from github.io (ERR_FAILED every time)
- Solution: Claude Routine fetches SPX/RUT/VIX at 7:44am MT, writes to clauderoutinedata.json
- Pipeline reads and bakes values into HTML -- no live JS needed

**Confirmed working:** Sep 22 2026 run

---

### Session 10 -- Model fixes, cost math, coding requirements
**Date:** Sep 22 2026
**Files changed:** ai_synthesis.py, SESSION_LOG.md

**Gemini model fixes:**
- gemini-1.5-flash dead -> replaced with gemini-3.5-flash (gemini-2.5-flash is not a valid ID)
- Haiku cost display updated to use dynamic token counts from message.usage

**Token math confirmed:** 10,743 in + 2,454 out = $0.023 total across 2 Haiku runs
**Coding requirement added:** Always full file rewrites, never partial diffs.

---

### Session 11 -- Gemini timeout fix, width fix, VIX to Sentiment
**Date:** Sep 23 2026
**Files changed:** ai_synthesis.py, html_builder.py, SESSION_LOG.md

**Gemini timeout root cause found and fixed:**
- _call_gemini() was using client.interactions.create() -- new Interactions API
  causes 90s+ timeout under free-tier load due to stateful session overhead
- Fixed to client.models.generate_content() -- stateless, fast, fully supported

**HTML width fixed:**
- Fun Fact + AI Learning: changed from class="grid-2" to display:grid;grid-template-columns:1fr 1fr
- Market Performance + Sentiment: same treatment
- All top-level layout sections now use identical grid or full-width -- consistent width throughout
- DO NOT change this layout -- it is confirmed working

**VIX moved to Sentiment card:**
- Removed VIX block from gauge_section (Market Performance card)
- Added VIX as first row in Sentiment table: VIX | Fear & Greed | Consumer Sentiment
- Pulse line kept at bottom of Market Performance card for index context

**Confirmed working:** Sep 23 2026 run
MHS: 99/100 EXTREME OVERHEATED
SPX: 7,779 | RUT: 2,875 | VIX: 14.93 | CAPE: 41.6x
AI synthesis: Haiku fallback, $0.0074 (3,371 in + 804 out tokens)

---

### Session 12 -- Claude Routine Branch Fix + daily.yml git pull
**Date:** Sep 23 2026
**Files changed:** daily.yml, Claude Routine instructions (in-app, not a repo file)

**Issue 1: Stale Claude Routine warning (root cause confirmed)**
- Pipeline reads clauderoutinedata.json right after actions/checkout
- If GitHub hasn't propagated the 7:44am routine commit before checkout runs,
  pipeline sees yesterday's file and flags stale
- Fix: added `git pull origin main` step in daily.yml after actions/checkout@v5

**Issue 2: Routine pushing to side branch instead of main**
- Claude Code Remote initializes every session on a new branch by default
- Fix: Step 3 of routine instructions replaced with explicit git command sequence
- After fix: routine completes in under 90 seconds, 2 commands, zero failures

**Other routine improvements:**
- Model changed from Opus 5.5 to Sonnet 4.6 (faster, lower cost, same output quality)
- Treasury yield cross-check added
- source_time_et now records actual ET collection time
- Hard stop after push: do not respond to hook prompts

**AFC warning (confirmed non-issue):**
- Advisory only. Gemini still falls through correctly to Haiku. No code change needed.

---

### Session 13 -- Architecture visualization, PPTX slide, macro gap analysis
**Date:** Sep 24 2026
**Files changed:** SESSION_LOG.md only (no code changes this session)

**Sep 24 2026 run verification (confirmed):**
- Session 12 fixes working. Routine date = 2026-09-24 on main, no side branch
- No stale routine warning in pipeline log
- Dashboard shows "via Claude Routine" label on Market Performance

**Architecture visualization (for learning session):**
- Built interactive SVG flowchart + compact 7-box PPTX slide (16:9)
- Stat strip: ~3,000 lines | 8 modules | 3 AI models | $0-$3/month | 9 API secrets
- Agency cost estimate: $25-50K build, $2-5K/month retainer

**Macro coverage gap analysis:**
- Gap identified: no cycle direction indicator
- Three additions agreed: ICSA (Priority 1), ISM PMI (Priority 2), GDPC1 (Priority 3)
- None touch MHS (framework locked V1.0)

---

### Session 14 -- Leading Indicators + UI Overhaul + Prompt Cleanup
**Date:** Sep 28-29 2026
**Files changed:** ai_synthesis.py, fred.py, html_builder.py

**ICSA + GDPC1 added to Macro Indicators table:**
- ICSA (Initial Jobless Claims, weekly): placed in LABOR group alongside Unemployment
  4-week moving average prepended to insight string. Sep 28 reading: 197K ▼ (healthy)
- GDPC1 (Real GDP YoY, quarterly): placed in new GROWTH group (📈, #059669)
  Special quarterly YoY handling: obs[0] vs obs[4] = 4 quarters back = 1 year
  Sep 28 reading: 2.1% ▲ (Q2 2026 vs Q2 2025)
- Monthly series date format changed: "Jul 2026" not "Jul 01 2026"
- FRED window: 460 -> 1200 days (GDPC1 needed 9+ quarterly obs for valid 12mo column;
  460 days gave only ~5 obs, making obs[8] fall back to obs[4], showing 0% as bug)
- max_workers: 15 -> 17

**ISM Manufacturing PMI -- permanently dropped:**
- Investigated NAPM: ISM asked FRED to remove ALL 22 ISM series in June 2016. Series dead.
- Tried USAMFGPMISMMT (S&P Global US Mfg PMI): unconfirmed series ID, fragile
- Decision: drop PMI entirely. ICSA already covers labor/cycle direction faster.
- Do NOT attempt to add PMI without a verified working FRED series ID

**AI synthesis prompt cleanup:**
- HIGH CONVICTION SCREENS block removed (~200-250 input tokens/run saved)
- Rationale: AI was generating ticker-specific lines in macro briefing (wrong format)
  Screen data belongs in chips and Chrome extension div, not the macro briefing
- si_tickers, mf_list, am_list still accepted as function parameters (main.py unchanged)
- Both columns: "max 5 bullets each" (was 6-8 left / 3-4 right)
- Text limits raised: EJ 1500, CNBC 1200, Yahoo 1200 chars. Log prints when truncated.

**html_builder.py UI changes (20 changes, all verified):**
- MHS acronym removed from h2 ("🌡 Macro Heat Score", not "MHS · Macro Heat Score")
- Chart legend: "Trend ({days}d)" not "MHS TREND ({days}d)"
- Valuation boxes renamed: "US Market P/E (Shiller CAPE)", "MSCI World P/E (URTH)", "ex-US Dev. P/E (EFA)"
- CAPE box: added "(dot-com peak: Dec 1999 at 44.2x)" below "Hist avg 17x · 2nd highest ever"
- Global Valuation header subtitle removed (was showing source notes)
- Amber legend: "⚠️ = interpretive insight · 🟡 = cached (2+ days old)"
- Value Screens card: collapsed by default; clickable header shows "▶ Expand / ▼ Collapse"
- group_order: "LEADING" replaced with "GROWTH" (bug fix: ICSA and GDPC1 were not rendering
  because group_order in html_builder.py had hardcoded list that never included LEADING/GROWTH)
- Chrome extension div: three full ranked lists added (MF with ranks, AM with multiples,
  SI with counts). Screen labels spelled out in full. Helper functions added.

**Confirmed working:** Sep 28 2026 run (manual trigger)
MHS: 86/100 EXTREME OVERHEATED
17/17 indicators | Gemini 3.6 Flash (1749 chars) | 36s runtime
SPX: 7,684 | RUT: 2,818 | VIX: 16.07 | CAPE: 41.2 | Gold: $4,165

---

### Session 14 (continued), part 1 -- "Never be blindsided" overhaul
**Date:** Sep 29-30 2026
**Files changed:** main.py, screens.py, news.py, fred.py, market.py, ai_synthesis.py, html_builder.py,
fetch_cache.py, daily.yml. NEW: health.py, timeutil.py. Deleted (by you): test_pe_fetch.yml, am_cache.json.

**Problems found (all confirmed from files and logs):**
1. Empty-overwrite bug: screens.py swallowed its own errors and returned {} or []; main.py saw "success" and wrote
   the EMPTY result over the good run_cache.json copy, so its fallback never ran. Dataroma showed 0 stocks.
   Dataroma returned HTTP 409 to GitHub's IPs (worked from your PC).
2. Three overlapping cache files; am_cache.json was never committed so it never survived a run; fetch_cache.py had
   no AM secrets. Freshness stamps recorded the RUN date, not the source date. Error strings were cached as news.
3. CNBC email on the page was really Sep 3 (26 days old) with nothing saying so. Cause of no new mail: you had
   unsubscribed; resubscribed since. Search now also covers Bulk/Spam.
4. Rates came from FRED MONTHLY averages (GS10, GS2, FEDFUNDS): dashboard 10Y 4.68% (Aug) vs real 5.24%;
   "Fed on hold 3.63%" after the Sep 16 hike. Now DGS10, DGS2, DFF. WTI via Yahoo CL=F (FRED fallback).
5. ICSA 3mo/12mo columns looked back 65/260 WEEKS (weekly series treated as daily). CAPE 3mo/12mo silently equalled
   the current value (41.2 all three) because the scraped page has no history. Gold insight showed "++13%".
6. market.py _yq read a field that does not exist, so % change was stuck at +0.00% FLAT.
7. Routine timestamps inside the JSON are the model's guess (said 12:15 UTC; real run 7:45 AM MDT). Real time now
   comes from git commit time.
8. Hard-coded UTC-6 offset in main.py and html_builder.py; on Nov 1 the single cron would fire at 6:50 AM MST.
9. html_builder used %-m/%-d (Linux only; crashes local Windows runs). Calendar was capped at 3000 chars (Friday cut).
10. Routine prices were used whenever a file had prices, even when stale (silent staleness).
11. Legend said the warning triangle meant "interpretive insight" (never true; the column already hid it).
12. Haiku fallback on Sep 29: 503 "credential validation failed" (a bad key gives 401). test_haiku.py returned 200
    from your PC with a 108-character key. Unresolved; treated as transient plus possible secret mismatch.
    Gemini 503 "high demand" is Google capacity, NOT quota (the old banner claimed quota exhausted).

**What was built:** see the pipeline and rules above. Key additions: health.py (all freshness rules), the health
banner and one-symbol badges, per-indicator cache fallback, Dataroma cache used at any age with a 13F refresh
reminder, real source dates for news, calendar repair (merges saved Monday with fresh Tue-Fri), DST-proof two-cron
workflow with a gate, single commit with push retry, red-X email on critical failures, ai_info explaining exactly
why models failed, Haiku retries temporary errors (503/529/429/timeouts) at most 2 extra times with exponential backoff (5 s then 10 s); bad-key and bad-request errors fail at once; SDK auto-retry is off. Set by the owner: HAIKU_RETRIES / HAIKU_BASE_DELAY in ai_synthesis.py. RULE: tell the owner BEFORE making any change he did not ask for.

**Dollar explained (for future sessions):** ICE DXY = dollar vs 6 currencies (euro about 58%), base 100 in 1973,
usual range 90-110, Yahoo ticker DX-Y.NYB. Our row is the Fed Nominal Broad Dollar Index (DTWEXBGS): 26 currencies,
base 100 in Jan 2006, about 120 today. They move together most days. Direction matters more than level: a falling
index is a tailwind for international ADRs (EQNR, PBR, SNY, NVO, SHEL, BP). Thresholds re-based (>=125 = strong).

**Tested offline (fake network, real code):** good day, Gemini down, everything broken at once, all AI down, total
blackout. All published a page, none crashed. DST gate tested across Nov 1 2026 and Mar 14 2027.

**Known limits:** monthly and quarterly macro data lag by nature (CPI, PCE, unemployment, sentiment, GDP); they are
labelled with their real as-of month. ISM PMI stays excluded. A Friday calendar cut before this overhaul is repaired the
first Tue-Fri run that has a fuller brief.

---

### Session 14 (continued), part 2 -- Sep 30 2026 (same day)
**Files delivered later:** html_builder.py (Python 3.11 fix), ai_synthesis.py (Haiku retries), routine instructions (later restored to the original, see rules).

1. **Outage 1: ImportError on market.** The delivered market.py was fine; the copy in the repo was not the delivered file
   (copy/paste or partial overwrite). Lesson: verify file size/line count after copying, or stop copy-pasting (see below).
2. **Outage 2: SyntaxError in html_builder.py** (backslash inside an f-string expression). Invisible on Python 3.12, fatal on
   3.11. Fixed; every file now checked with python3.11 before delivery.
3. **Routine v2 took 12 minutes** with 21 failed page fetches (see rule above). Fixed in v3: search only, budget of 14 searches,
   no URLs anywhere in the text, all-or-nothing prices (market_prices = {} falls back to the pipeline's own Yahoo feed).
   Routine schedule is now 7:40 AM MDT (owner changed it); pipeline stays 7:50.
4. **ETF P/E finding:** the same fund (EFA) showed P/E 16.6, 19.5, 32.1, "-" and 0 on different sites via search results.
   The routine had been mixing gurufocus (URTH 18.86) with ishares (EFA 18.71). iShares' own figure for URTH is about 26.4x
   (BlackRock page, as of Sep 24 2026). Search results rarely show iShares' EFA figure, so the routine now tries once per fund,
   accepts only ishares.com/blackrock.com with an as-of date, and otherwise leaves null. PLAN (owner to confirm): update
   PE_CONFIG in market.py monthly from the iShares fact sheets, using iShares for BOTH funds. Until then the dashboard shows
   the amber "verify source" badge and a possibly wrong EFA-versus-URTH label.
5. **README:** not needed. SESSION_LOG.md is the project memory. (Optional later: a CLAUDE.md file so Claude Code loads the
   standing rules automatically.)
6. **Live page check (Sep 29 evening):** the deployed page was still the 8:02 AM Sep 29 build (old labels, empty 13F, old 10Y)
   right after manual run #77 (success, 1m 0s; summary showed only CNBC red). Expect it to update within minutes; if not,
   inspect the "Commit and push dashboard" step of the run.
7. **Known stale comments (harmless, fix next time those files change):** main.py, html_builder.py and daily.yml still say the
   routine runs at 7:44/7:45; fred.py comments say "18 series" (there are 17).

**LESSONS LEARNED**
- Copy/paste of multi-file changes through a chat window caused two of the three outages. A coding agent that works inside the
  repo (Claude Code) removes the copy step, can run the same Python version as the workflow, and can run the tests itself.
- Test where the code will run: same Python version, same network limits (the routine cannot fetch pages).
- Every change to something that already worked (routine instructions especially) needs a before/after time or output check.
- Do not add complexity without evidence it is needed; prefer the smallest change that fixes the observed problem.
- Watch the first real scheduled run after any deployment: read the health banner and the Actions run summary.

---

### Session 14 (continued), part 3 -- written as "Oct 1 2026" but really Sep 30 2026 Boise time (commit 1d3b504, 4:59 PM MDT): push-triggered pipeline and polish
**Files changed:** daily.yml, main.py, screens.py, health.py, fred.py, ai_synthesis.py, html_builder.py, fetch_cache.py, SESSION_LOG.md.
Unchanged: news.py, market.py, timeutil.py. Everything tested on Python 3.13 (five failure scenarios plus same-day reuse and
a date-simulated Dataroma test).

**Why:** on Sep 30 GitHub started both scheduled runs about 4h45m late, so the page stayed stale until 12:37 PM MT.
The earlier assumption that a manual run had caused the 12:37 build was WRONG (both runs said "Scheduled").

**Changes (all approved by the owner before coding):**
1. daily.yml: runs when the routine pushes clauderoutinedata.json; one backup schedule (15:17 UTC) that skips if today's
   page exists; manual button; Python 3.13. Daylight-saving gate and second cron removed.
2. ai_synthesis.py: model order alias first (gemini-flash-latest), then gemini-3.6-flash, gemini-3.5-flash, Haiku. The page
   shows the model Google reports (response.model_version). Fixed the stray ". ." in the notice.
3. fred.py / health.py: dollar row max_age_days = 11 via health.max_age_for(); dollar note shortened to fit two lines
   ("Fed broad dollar index · 26 currencies · Jan 2006 = 100 · above 100 = stronger than 2006 · falling helps intl ADRs").
   Comment fixes (17 series, routine time 7:40).
4. html_builder.py: removed the "as of ... via Claude Routine" labels (card heading and S&P line); replaced the top banner and
   AI banner with one status line; removed the duplicate "Trend colors" line (legend header now says trend colors: green /
   red / amber = depends, and the warning triangle = data problem); kept the AAII reminder; removed "Not financial advice";
   footer lists the new model order.
5. screens.py / main.py: Dataroma only after a 13F deadline and once a day (last_attempt in dataroma_cache.json);
   Magic Formula / Acquirer's Multiple reuse today's saved copy on a second run; cache dates now use the Boise day.
6. Session log renumbered: this work is folded under Session 14 (continued).

**Decisions and explanations recorded for the owner:**
- Pages build vs MarketPulse run: see INFRASTRUCTURE. Code commits do not start the pipeline any more.
- 13F deadlines are fixed dates, 45 days after quarter end; Nov 14 2026 is a Saturday so filings are due Mon Nov 16.
- FRED's dollar index is daily data delivered weekly. ICSA = Initial Claims, Seasonally Adjusted (weekly, Thursdays 8:30 ET).
- AAII (not "AI") = American Association of Individual Investors sentiment survey; blocks automated access.
- Dollar index 120.3 = about 20% stronger than Jan 2006 against a 26-currency basket; it is not an exchange rate.
- Emails and Edward Jones are NOT cached (tiny requests; stale-news risk). A one-time CNBC welcome email counted as a real
  issue; owner chose not to build a check for it.
- Both the URTH/EFA P/E sources (stockanalysis.com and Robinhood) and iShares give about a 27% ex-US discount.

---

### Session 14 (continued), part 4 -- Sep 30 2026 evening (first written as "Oct 1", the UTC date): AI order and tooling answers (the Sonnet-first part was reversed in Session 15)
**Files changed:** ai_synthesis.py, html_builder.py (footer and status-line wording), main.py (comments only), SESSION_LOG.md.
Tested on Python 3.13 (eight scenarios including Sonnet down, no access to Sonnet, Claude both down, everything down) and 3.14.

**Change (owner approved):** Claude Sonnet 5.5 first, Haiku 4.5 second, one free Gemini 3.5 Flash try third. See the rules above for
the reasons and costs. The page line now reads "Data health OK · Briefing by Claude Sonnet 5.5".
REVISED the same evening at the owner's request: no retries at all (one try per model), a single 10 s wait between Sonnet and
Haiku only after a temporary error, permanent errors go straight to Haiku with a visible hint, and the last-resort Gemini is
3.6 Flash (the owner's choice; note 3.6 answered 503 on some days while 3.5 answered, and the free tier allows few requests).

**Answers recorded for the owner:**
- Does a failed Gemini call count toward limits? Google does not say (not found). The dashboard showed RPM warnings, so quick
  repeated calls are a plausible cause.
- Seeing the screen: Claude in Chrome (extension side panel, Chrome only) reads and clicks pages; Claude Desktop computer use works
  with desktop apps and asks permission per app. Images cost about width x height / 750 tokens (roughly 1,000 to 1,500 per screenshot).
- VS Code Source Control: Commit = local snapshot; Commit & Push = save and upload; Commit & Sync = save, pull others' changes
  (the routine and bot commit daily), then upload (best default); Amend = rewrite the last commit (avoid). Undo: Discard Changes
  before committing; Undo Last Commit before pushing; after pushing git history still holds every version.
- Claude Code in VS Code: with extension v2.1.283 or later the starting permission mode is Auto (edits most files without asking).
  For a first try switch the mode chip at the bottom of the prompt box to Manual ("Ask before edits"). To use a newer model such as
  Sonnet 5.5 the extension must be updated: Extensions view (Ctrl+Shift+X), find Claude Code, Update, then reload the window.

---

### Session 15 -- Sep 30 2026 (evening, Boise time): Haiku first, Sonnet dropped, log cleanup
**Files changed:** ai_synthesis.py, html_builder.py (two lines), SESSION_LOG.md. Tested on Python 3.13.13.

**Problem found:** Sonnet 5.5 thinks by default, used all 1,500 output tokens thinking and returned no text ("Blank response").
Haiku rescued every run, so each run cost about 3 cents for Haiku quality text. The live page showed it: "Briefing by Claude
Haiku 4.5 (Sonnet 5.5 ValueError: Blank response...)".

**Owner decision: option C.** Haiku 4.5 first, Sonnet dropped for now. Output limit raised 1500 to 2000 on the assistant's suggestion
(owner asked for one). Item "judge Sonnet around Oct 8" is retired.

**Changes:**
1. ai_synthesis.py (full file, 566 lines): order Haiku -> Gemini 3.6 Flash -> fallback text; Sonnet removed; the 10 s wait, the
   temporary-error check (_is_temporary) and the time import removed (they only served the Sonnet to Haiku wait); CLAUDE_MAX_TOKENS
   2000; price table has Haiku only; header explains why Sonnet was dropped and how to put it back.
2. html_builder.py (two lines): footer now says "Claude Haiku 4.5 · Gemini 3.6 Flash (fallback)"; a docstring example fixed.
3. SESSION_LOG.md: stale parts fixed (old model chain, top-line example, finished to-dos, routine details, date labels), this entry
   and open items 9 to 14 added.

**Tested (fake network, real code, Python 3.13):** Haiku works; Haiku 503 then Gemini; Haiku 404 then Gemini; Haiku blank then
Gemini; everything down gives the fallback text. No test waited at all.

**Confirmed working: Sep 30 2026, 9:02 PM MDT manual run:** 17/17 indicators, 27 s, MHS 77/100 OVERHEATED, SPX 7,652, RUT 2,797,
VIX 16.34, CAPE 41.0, Haiku 2,394 chars, cost $0.0065 (3,501 in + 608 out). Page top line: "Data health OK · Briefing by Claude Haiku 4.5".

**Facts checked by search:** Haiku 4.5 is Active, retirement not sooner than Oct 15 2026 (a floor), at least 60 days notice. Gemini
3.8 Flash is real (released Sep 2 2026); the chain keeps 3.6 Flash as the owner chose.

**Found, not fixed (see open items):** market state says OPEN at night (10); Haiku bullets longer than the prompt limit, repeated
numbers and an em dash (11); CNBC only sends its welcome email (14); main.py comment (13). The live site fetched through chat was an
old cached copy, so the repo's index.html was used to verify the build.

**Date note:** entries first written as "Oct 1 2026" in Session 14 were really Sep 30 evening Boise time (the UTC date had rolled over).

---

### Session 15 part 2 -- Oct 1 2026 (evening, Boise time): six news sources, new prompt, one Macro Insights card
**Why:** the AI only read about 200 words each of CNBC and Yahoo (1,200 character caps cut off the Fed story and most items). The
owner wants the briefing to REPLACE reading the newsletters and to feed a stock-analysis project.

**Owner decisions (all recorded here):**
- Six sources: Edward Jones (website recap), CNBC, Yahoo, plus new WSJ Markets A.M., Axios Markets, Yardeni QuickTakes.
  Skipped: see open item 17.
- Words, not characters. Cut by section (ads, quote tables, sponsor blocks, sign-offs removed), not by a blind cap.
- Source tags and "one strategist argues" attributions rejected as wasted output tokens. The sources are not named in the briefing.
- Bullet limits dropped (5 bullets and 20 words were unrealistic). One Macro Insights card instead of two columns.
- Fun Fact and AI Learning replaced by one Investor Note. Footer reduced to FRED (with its notice) and the AI line.
- Yahoo: Monday's calendar is kept for the week by html_builder's cache (unchanged). The AI still gets the "week ahead from today" block.
- The three new newsletters are OPTIONAL: missing or old is shown as OK ("not used today"), never as a warning.

**Files changed (5):** news.py, main.py, health.py, ai_synthesis.py, html_builder.py (plus this log).
**Tested (Python 3.13, fake network, your newsletter PDFs' text plus an HTML test):** each cut keeps what it should and drops what it should;
changed layouts fall back to the whole email minus footer (1500 word ceiling); empty and missing emails are quiet; the AI answer parser
handles markdown, bold, numbered and colon headers; all models failing still builds the page; the full dashboard builds.
Prompt measured: about 2,840 news words, about 3,700 words in total, zero dashes. Expected cost about $0.01 to $0.015 per run.
**Not tested (cannot be, offline):** the real HTML of today's emails. The first real run prints a receipt per source (open item 15).

---

### Session 15 part 3 -- Oct 1 2026 (night, Boise time): after the first real run
**What the first real run showed:** it worked (Haiku, 10 insights, optional sources fine). Checking the insights against the newsletters:
facts taken from the newsletters were mostly faithful (wealth effect, Williams "no urgency", 38% October hike odds, Friday payrolls
forecast). Problems: (1) five insights repeated dashboard numbers and mixed measures (a 3.7% CPI called "headline" next to 3.0% core
PCE, while the newsletters said PCE was 3.4%); (2) opinions the newsletters never said ("credit stress building quietly", "not
fundamentals"); (3) a hedged view ("most optimistic explanation" for higher yields) became a conclusion; (4) "nearly all the
heavy lifting" overstated "half of consumption growth"; (5) four em dashes on the page despite the prompt.

**Owner requests, all done:**
- Numbered list (1, 2, 3...) for Macro Insights.
- Investor Note removed (it repeated the same story). Prompt shortened.
- Footer removed entirely (FRED notice moved into the Run Log).
- Value Screens header shows the 13F quarter covered, when saved, next due date and refresh date.
- One shared Yahoo login for all newsletters (was one per newsletter, 5 per run).
- Replies should not list file sizes in bytes (wasted tokens).

**Assistant decisions the owner can veto:** dashboard numbers removed from the prompt (see the AI Synthesis notes); em and en dashes are
replaced in code (_no_dashes), so the prompt rule is no longer relied on.
**Files changed:** news.py, main.py, ai_synthesis.py, html_builder.py (health.py unchanged this round), plus this log.
**Tested (Python 3.13):** all earlier tests plus new ones for the shared login (one login, dead connection replaced, failed login not
retried), dash removal, numbered list, no footer, 13F line, and the prompt without dashboard data.

### Session 16 -- Nov 2 2026: rename to Mean Reversion Insights, POSTURE removed, ICSA in the market context
**First session run from Claude Code in the cloud** (branch plus pull request, owner merges) instead of copy and paste in VS Code.

**Owner decisions:**
- Name is **Mean Reversion Insights** everywhere (pairs with the Mean Reversion Audit). Replaces MarketPulse, MacroPulse and
  "Mean Reversion Macro Insights". The repo is renamed too (option B); the owner accepts that the old live link breaks.
  The dashboard card "Macro Insights" keeps its name (it names the card, not the project).
- **POSTURE removed everywhere** (the owner's own mental model, not for the page or the AI): market.py no longer creates it,
  and it is gone from the hidden block, the Macro Heat Score card and the AI prompt. The MHS score, bands, labels and colors
  are unchanged (v1.0 still locked). "Fed Posture" inside the MHS breakdown is a different thing and stays.
- **ICSA added to the hidden market-context block** (the audit skill expected it and never got it): the LABOR line now ends with
  `|ICSA=194,000[3m:...,12m:...]dn/dn|ICSA_4wk=196,750(200-250K=healthy,>300K=stress)`. Thresholds match the audit skill.
- Unused block lines (CREDIT, COMMODITIES, CURRENCY, SENTIMENT, VALUATION, data health) stay; check on the laptop what the
  extension forwards before trimming anything.
- Macro Indicators table: no change (same 17 rows, values, colors, insight text).
- **Run time moved to 9:30 AM Boise time** (11:30 AM ET, two hours after the open, past the choppy opening hour, 4.5 hours
  before the close). The Daily Market Warmup routine now uses CRON_TZ=America/Boise, so daylight saving is automatic (it had
  slipped to 6:40 AM because its clock was UTC). Routine wording changed from "pre-market" to "today so far"; JSON keys
  unchanged. daily.yml backup moved from 15:17 to 18:17 UTC (11:17 AM MST / 12:17 PM MDT) so it is always after the routine
  (branch and pull request, per the trigger rule). No logic change: the Pre-Market banner only shows when Yahoo says PRE.
- **Changes now go straight to main** after a shadow test and the owner's go (CLAUDE.md rule 6); branch and pull request
  only for risky changes (workflow triggers, secrets, deleting files).

**Files changed:** market.py (POSTURE text and "action" key removed), html_builder.py (POSTURE line and card line removed, ICSA
line added, title and header renamed), fred.py (ICSA row now carries its 4-week average as "ma4"), ai_synthesis.py ("Posture:"
removed, "MARKET PULSE:" label renamed "S&P AND RUSSELL TODAY:"), daily.yml (names only: workflow, step, bot, commit message,
concurrency group; triggers unchanged), main.py, the other .py headers, CLAUDE.md, README.md, this log.
**Tested (Python 3.13):** all files compile; shadow test on run_cache.json, old vs new hidden block: only the POSTURE line
(removed) and the LABOR line (ICSA added) differ, all other lines identical.

---

### Session 16 part 2 -- Nov 3 2026: data health warnings traced in the run logs
**What the Actions logs showed (last 8 push runs, Oct 23 to Nov 2):**
- **Edward Jones:** 83 words every day since at least Oct 23 ("recap date not found on page"). The recap page is now titled
  "Daily market snapshot" and loads its text by JavaScript, so requests only gets the page frame. The briefing has had no Edward
  Jones recap since then. Not fixed yet; options: (A) find the data address the page loads, (B) Playwright (adds about 45 to 60
  seconds per run), (C) drop Edward Jones. Owner to pick.
- **HY Credit Spread (BAMLH0A0HYM2):** failed once (Nov 2), worked every other day. FRED shows the series (latest Oct 30, 3.44);
  since April 2026 ICE series keep only 3 years on FRED and are marked "Copyrighted: Pre-Approval Required" (see open item 16).
- **Acquirer's Multiple:** login says "Logged in: False" on some days (Oct 29, Nov 2) and True on others; without a login the
  screener page has no table, so 0 tickers and the saved copy is used.

**Fixes (branch feed-retries, waiting for the owner's go):** fred.py prints FRED's own error and retries once after 3 seconds with
a 1,000 day window; screens.py moves the login into _am_login() and retries once with a fresh session after 5 seconds. Success path
unchanged. Tested with fake responses (first call fails, second works; both fail).
**Also today:** routine recreated by Claude (the old one could not be edited from Claude Code), Sonnet 5.5; Finviz Research
Assistant 3.5 fixed two paste bugs (CREDIT line lost "<3%=calm,Wide>"; Damodaran industry "null"); Learning tab topics on branches
and pull requests and on UTC schedules (Workbench version 71).

### Session 16 part 3 -- Nov 3 2026: feed-retries merged, Edward Jones fixed (option A)
- **feed-retries** fast-forwarded into main after the owner's go (no conflicts; both files compile on Python 3.13).
- **Edward Jones:** opening the page in a real browser showed the recap is NOT loaded from a separate address. It is already in
  the HTML that requests downloads, inside `<script type="application/json">` under the rich-text-editor widget (key
  `rteContent`, about 580 words with the "Monday, 11/2/2026 p.m." date line). The scraper removed every script tag first, so it
  threw the recap away. news.py now reads that block first (`_ej_recap_from_json`) and falls back to the old page-text method if
  the block is missing. Shadow test on a saved copy of the page: old 16 words, no date; new 160 words, date 2026-11-02. No
  Playwright needed. Lesson: before reaching for Playwright, search the raw HTML for a sentence you can see on the page.

---

### Nov 10 2026 (evening, Claude chat session)
**Files changed:** html_builder.py, main.py, SESSION_LOG.md
**Done:**
- Page build crash fixed (pushed first, commit "Fix page build crash when the routine writes empty prices"):
  the Nov 10 routine wrote null for the Russell 2000 and VIX, and html_builder.py crashed formatting them
  (TypeError at the rut_val line). Routine prices are used only when every gauge value is a number;
  otherwise the live prices from market.py are used for all three gauges. A manual run rebuilt the Nov 10 page (MHS 86).
- Acquirer's Multiple dropped (owner's decision): acquirersmultiple.com now offers only "Continue with Google" or
  "Email me a sign-in link", and the screener shows no rows unless signed in, so a script can never log in again.
  main.py no longer fetches it or checks its health (am stays an empty list); the page shows
  "Both Screens -- Superinvestors + Magic Formula" instead of All 3 / 2 of 3 / AM only; the hidden block drops
  SCREENS_ALL3, SCREENS_ACQUIRERS_MULTIPLE_ONLY and ACQUIRERS_MULTIPLE_FULL and renames SCREENS_2OF3 to SCREENS_BOTH.
  screens.py still holds fetch_acquirers_multiple (unused). Finviz extension 3.8.3 counts "of 2" and reads both names.
  The audit skill's screens lift is now +1 for 1 of 2, +2 for 2 of 2.
- Why the run emailed on Nov 5, 6 and 9: the Acquirer's Multiple saved copy (Oct 30) was over 7 days old, which is red
  plus email by design. That stops now that the screen is dropped.

---

## PLAYWRIGHT REFERENCE (for future use)

When you need to scrape JavaScript-rendered pages, Playwright is the tool.

**Install in daily.yml** (add before pip install step):
```yaml
- name: Install Playwright
  run: |
    pip install playwright --break-system-packages
    playwright install chromium --with-deps
```

**Python usage pattern:**
```python
from playwright.sync_api import sync_playwright

def scrape_with_playwright(url, selector):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page    = browser.new_page()
        page.goto(url, wait_until="networkidle", timeout=30000)
        text    = page.locator(selector).text_content()
        browser.close()
        return text
```

**When to use:** Any page that returns blank/incomplete HTML with regular requests
because the content loads via JavaScript after page load.
**Tradeoff:** Adds 45-60 seconds per page to pipeline runtime.
**Current status:** Not in pipeline. Evaluated for iShares PE -- rejected (quarterly data,
overhead not worth it). Ready to implement if a daily JS-rendered source is needed.

---

## NOTES ON INVESTING STYLE (for AI prompt context)

- Deep value, mean reversion framework
- Greenblatt (Magic Formula), Carlisle (Acquirer's Multiple), Howard Marks, Burry, Pabrai
- US-focused, holds international ADRs (EQNR, PBR, SNY, NVO, SHEL, BP etc.)
- Long-term holder, not a trader
- Key metrics: Left Leg score, Margin of Safety (MoS >25%)
- MHS is the macro backdrop gauge -- sets the bar, not a buy/sell trigger
- EXTREME OVERHEATED (86+): raise bar, not panic. Quality and patience above all.
- Loves the value screens (All-3 = highest conviction, 2-of-3 = strong convergence)
- Does NOT want prescriptive rule-based instructions hardcoded in the AI prompt
- Prefers genuine insights over data regurgitation
- No repeated news stories across days (e.g. same Nvidia headline daily)
- No em dashes, no en dashes in Claude responses
- Windows 11 Home -- never give Mac instructions or shortcuts
- US stocks primary focus, mean reversion style, NOT interested in FOMO or growth stocks
### Dec 7 2026: Shiller CAPE moved to Robert Shiller's own data file
- Problem: multpl.com stopped answering on Nov 24 2026 (it also fails in a home browser, so the site is down, not blocking GitHub). CAPE stayed on the Nov 23 cached value (36.4); after 3 days the cache counts as BAD, so every run since Nov 27 ended with a red X email.
- Fix (fred.py `_fetch_cape_shiller`): read ie_data.xls from shillerdata.com (its address changes, so the link is read off the page each run), sheet "Data", label row = the row with Date, P and CAPE (row 6 also says "CAPE" but that is the Excess CAPE Yield column). Today's CAPE = latest monthly CAPE's 10-year earnings (E10 = P / CAPE) times the live S&P 500 close from Yahoo. If Yahoo fails, the monthly reading shows with a WARN. Then multpl.com, then the cache, as before. Sanity check: CAPE must be 5 to 80.
- daily.yml: `xlrd` added to the install line (no trigger change). html_builder.py: source label says Shiller data.
- Tested on GitHub runners on side branch cape-shiller-test2: CAPE 37.4, 3mo 40.3, 12mo 39.6, green run, MHS CAPE points unchanged (+12). Side branches cape-shiller-test and cape-shiller-test2 can be deleted.
### Dec 16 2026: CNBC Morning Squawk removed; backup schedule fix on a branch
- CNBC Morning Squawk: last edition Dec 4 2026 (CNBC's own archive stops there; a new "briefing-room" pre-market post appears in the same slot from Dec 16). Every run since Dec 5 showed HEALTH BAD and a red X. Anil picked option A: remove it (WSJ, Axios, Yahoo Brief, Edward Jones and Yardeni already cover the pre-market headlines). Removed from news.py (fetch_cnbc_email), main.py (fetch and health line; cnbc_text stays "" so signatures do not change) and the AI prompt list in ai_synthesis.py.
- Claude Routine "stale" alarm: the 18:17 UTC backup schedule starts many hours late on GitHub (Dec 10 12:39 AM, Dec 11 2:15 AM, Dec 12 2:35 AM, Dec 15 6:57 AM, Dec 16 1:34 AM Boise), lands before that day's 9:30 AM routine and builds a page from yesterday's routine data, plus one wasted Haiku call. Fix on branch backup-gate-fix (workflow trigger change, so pull request per CLAUDE.md rule 6): a schedule run that starts before 11 AM Boise skips. Real miss: no routine commit on Fri Dec 12.
- Lean routine (Anil's go, Dec 16): Daily Market Warmup now collects only URTH and EFA P/E (2 searches) on Claude Haiku 5.5 and still pushes clauderoutinedata.json to start the build. Prices come from Yahoo (page fallback), 10Y from FRED, oil from Yahoo, news from the newsletters. Sector movers dropped (Anil). ai_synthesis.py skips the routine block when the lean file has no narrative fields.
### Dec 18 2026: P/E source moved to iShares, weekly check with carry-forward
- Problem: from Dec 4 to Dec 16 the routine pushed URTH 22.34 / EFA 16.22 every day. Those are stockanalysis.com copies from Oct 27 and Nov 21 (search and fetch both return old copies). Dec 17 and Dec 18 morning: search snippets had no numbers, so nulls; both code fallbacks then failed (iShares CSV: URTH no P/E row, EFA 404 from a wrong product ID) and the page showed the Sep 10 PE_CONFIG numbers (22.6 / 18.4). A manual run at 18:10 UTC pushed 20.69 / 16.74 and Gemini gave 20.13 / 16.48; neither matches any source we could check.
- Checked source: iShares fund pages, "P/E Ratio" in Portfolio Characteristics, as of Dec 17 2026: URTH 23.49, EFA 18.31. iShares and stockanalysis measure P/E differently, so do not mix them.
- Anil's decisions: use iShares; check once a week (Mondays) and carry the number forward, since index P/E moves slowly and 2 to 3 weeks old is fine; tell him when it breaks; stay on Haiku 5.5.
- Routine "Daily Market Warmup" (scheduled task, weekdays 8:10 AM Boise, Haiku 5.5): new prompt. Pulls main first, reads the last file, fetches iShares only on Mondays or when the saved number is over 7 days old or the last check failed, validates (fund name, 5 to 60, as_of within 7 days), keeps the old numbers on failure, writes "as_of" and a "pe_check" block, sends a phone notification on failure, and always pushes.
- Code: market.py (PE_CONFIG 23.49 / 18.31 Dec 17, EFA CSV product ID 239623, reads as_of, PE_STALE_DAYS 21, PE_ALARM_DAYS 35), health.py (check_pe_age), main.py (calls it), html_builder.py ("iShares Dec 17" under each P/E). Shadow test old vs new on 5 scenarios: only the intended differences.
- Later the same day (Anil: keep it simple; daily is fine): tested on side branch pe-source-test that GitHub runners can read the iShares pages directly (6 of 6), so market.py now reads iShares every run as priority 1, the routine's weekly number is priority 2 and PE_CONFIG priority 3. Price-adjusting a weekly number with Yahoo prices was considered and dropped (not needed with a daily official number). Shadow test on GitHub, old vs new on the same data: identical page today; simulated iShares failures fall back as designed with amber/red warnings.
- Cleanup and open items (end of Dec 18): Anil deleted every side branch on GitHub (pe-source-test, pe-ishares-live, backup-gate-fix, lean-routine, feed-retries and seven old claude/... routine branches); only main is left. Branch deletes from the Claude cloud session are blocked by its proxy, so Anil deletes branches on the GitHub website. Open: (1) phone alerts for a failed weekly check need notifications turned on for the Daily Market Warmup task in the Claude app; (2) the iShares read runs inside the Yahoo market block, so a Yahoo outage reuses yesterday's cached P/E (accepted, harmless); (3) debug_etf_pe.py notes are outdated (say no automated source works): delete or update when convenient; (4) late Jan 2027: if the direct iShares read never failed, consider dropping the routine's weekly fetch. First live test of all of this: Mon Dec 21 8:10 AM Boise.
### Dec 31 2026: routine stops opening iShares, copies the saved live P/E instead
- Problem: the routine's own iShares check failed on all 9 scheduled runs from Dec 21 to Dec 31. The web page reader asks for permission and nobody is there to answer. The page was never affected: market.py read iShares live on every weekday morning build (Dec 30 numbers on Dec 31: URTH 24.79, EFA 19.24). Only the backup was stuck at Dec 17.
- Fix (Anil's go, Dec 31): new prompt for Daily Market Warmup. A small script inside the prompt copies urth_pe and efa_pe from run_cache.json when the source starts with "iShares (live", the value is 5 to 60 and the date is not older than the saved one; otherwise it keeps the previous number. No web fetch, no agent, no phone alert. It still pushes every run to start the build. Tested on 9 scenarios on Python 3.13. No page code, schedule or workflow change.
- If iShares breaks: amber the same day, second amber after 21 days, red plus GitHub email after 35 days. Closes the Dec 18 open items (1) phone alerts and (4) late January review.
- If market.py ever renames urth_pe, urth_pe_asof, urth_pe_source (or the efa_ ones), or changes the "iShares (live" wording, update the routine prompt too.
- To check: first scheduled run with the new prompt is Fri Jan 1 2027, 8:10 AM Boise.
