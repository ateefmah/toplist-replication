> **Repository note:** this is the report as written in November 2026. Where it says `scripts/…`, the files now live in this repo:
> logs and hashes in `evidence/`, the original scripts in `archive/november_2026_scripts/`, results in `results/recorded_2026-11/`.
> "You" in the report means the person who commissioned the replication.

# Top-list claim replication, revision 2

The claim set is the same 20 claims as revision 1. All work ran on downloaded files. I never contacted, resolved or scanned any domain from any list as a measurement subject. Hosts contacted only to download public files, or to check whether files exist, are listed in Appendix A.

## 0. Conventions

**Tiers**
- **EXACT:** the paper's method applied to the list.
- **APPROXIMATE:** a stated deviation in method, data or date, with its size measured where possible.
- **NOT RECOMPUTABLE (NR):** no defensible proxy exists, or one exists but is blocked or unrun. The blocked or unrun cases are flagged ⚑ under "Open items".

**Reason codes:** `PROHIBITED_METHOD`, `GATED_DATA`, `UNPUBLISHED_DATA`, `EXPIRED_EVENT`, `WRONG_POPULATION`, `LIST_DID_NOT_EXIST`, `METHOD_UNAVAILABLE`.

**Verdict tolerance (fixed in advance, applied to every cell).** Let *h* be half the unit of the paper's last reported digit (0.5 pp for an integer %, 0.05 pp for one decimal), and *s* be 10% of the paper's stated value.
- **Point claim X:** HOLDS if |v − X| ≤ h + s. Outside that band, REVERSES if the qualitative comparison the paper draws from the number flips, otherwise WEAKENS.
- **Upper bound (< T, "at most T"):** HOLDS if v ≤ T + h; WEAKENS if v ≤ T + h + s; otherwise REVERSES.
- **Lower bound (> T):** HOLDS if v ≥ T − h; WEAKENS if v ≥ T − h − s; otherwise REVERSES.
- **"Almost half"** is treated as X = 50, h = 0.5.
- **NR cells** are UNDEFINED.

Each list is compared against the paper's value for that claim. Where the paper gives provider-specific values (3c), each provider is compared to its own value.

## 1. Freeze provenance (step 6)

Full table, with SHA-256, MD5, bytes, rows and local mtime for all 27 list files: `scripts/hashes_v2.tsv`. Wayback origin headers: `scripts/provenance_wayback.tsv`.

**Frozen lists**

| File | Source URL | Retrieved (UTC) | Last-Modified / ETag | SHA-256 (prefix) | Rows | ID / embedded date |
|---|---|---|---|---|---|---|
| Tranco | `tranco-list.eu/top-1m.csv.zip` → `/download/daily/top-1m.csv.zip` | 2026-11-16 01:40:28 | LM Sun 15 Nov 2026 22:21:16 GMT; ETag `"18e8580f8e2df87a-93c340"` | a2113e43… | 1,000,000 | **JZWZY**, list date 2026-11-15 (window 10-17→11-15). Content-identical to `/download/JZWZY/1000000`. |
| Umbrella | `s3-us-west-1.amazonaws.com/umbrella-static/top-1m.csv.zip` | 2026-11-16 01:40:29 | LM Mon 16 Nov 2026 01:09:51 GMT; ETag `"f4a91ced…dd75c"` = file MD5 ✔ | 059fe0a5… | 1,000,000 | No ID; inner file mtime 2026-11-16 01:08 |
| Majestic | `downloads.majestic.com/majestic_million.csv` | 2026-11-16 01:40:33 | LM **Sun 15 Nov 2026 06:00:24 GMT**; ETag `"4c95a76-6604a609131cf"` | 4b221f7a… | 1,000,000 | No ID; the list is dated **2026-11-15** (revision 1 wrongly implied 11-16) |

**How the headers were obtained.** The `Last-Modified`/`ETag` values come from HEAD requests at 2026-11-16 02:48 UTC. They apply to the frozen files because Content-Length still equalled the frozen sizes, and for Umbrella the MD5 equals the ETag. Revision 1 did not save headers at fetch time, so this is a reconstruction one hour later.

**Archived Tranco lists.** All came from `tranco-list.eu/download/<ID>/1000000`, with metadata from `/api/lists/date/<date>` (saved as `scripts/api_*.json`).

| ID | List date |
|---|---|
| 64VVX | 2026-10-16 |
| 947V2 | 2026-11-14 |
| Y8JGG | 2026-10-15 |
| 66W3X | 2024-08-25 |
| V9K5N | 2024-08-24 |
| 93VP2 | 2024-08-26 |
| RNVW | 2019-02-18 |
| RJYY | 2019-02-19 |

The 61 daily lists from 2026-09-16 to 2026-11-15 (IDs, retrieval times, SHA-256) are in `scripts/tranco_daily_log.tsv`. Tranco serves no ETag, and its `last-modified` is the time of generation.

**Wayback lists.** These are 10 Umbrella and 5 Majestic captures fetched via `web.archive.org/web/<ts>id_/<origin>`. Each one's archived origin Last-Modified confirms its effective list date. **All 10 Umbrella captures match the archived S3 ETag (MD5), so they are byte-identical to Cisco's originals.** Majestic ETags are not MD5s, so they cannot be checked this way.

## 2. List existence at each claim's original date (step 4)

| Paper (original date) | Tranco (earliest archived list **2019-02-18**; none on 02-17) | Umbrella (launched Dec 2016 per Tranco paper §II-B; earliest Wayback 2017-01-20) | Majestic (launched Oct 2012 per Tranco paper §II-C; earliest Wayback CSV 2015-03-18) |
|---|---|---|---|
| 1 Babylon (2024-08-25) | yes | yes | yes |
| 2 WeakDH (Mar 2015) | **no** | **no** | yes (capture 2015-03-18 is within the window) |
| 3 Tranco paper (Jan–Nov 2018) | **no** (the public list starts 2019) | yes | yes |
| 4 GFWatch (Apr–Dec 2020) | yes (e.g. Z7NG, 2020-08-15, "full" list) | yes | yes |
| 5 Heartbleed (Oct 2013–Apr 2014; list 2014-04-28) | **no** | **no** | yes, but no archived file before 2015-03-18 |
| 6 Carlini (Aug 2022 / Jul 2023) | yes | yes | yes |

## 3. Lists as of the paper's date, and closest achieved (step 5)

A Tranco single-provider custom list is **not possible without credentials**: the API docs say `/lists/create` "Requires authentication". I did not use any.

| Claim | Target | Tranco achieved (offset) | Umbrella achieved (offset) | Majestic achieved (offset) |
|---|---|---|---|---|
| 1a/1b | 2024-08-25 | 66W3X, 2024-08-25 (0 d) | 2024-07-29 (−27 d) and 2024-09-20 (+26 d) | 2024-09-20 (+26 d) |
| 3a/3b | 2018-05-11 (crawl date; window Jan–Nov 2018) | RNVW, 2019-02-18 (+283 d; +80 d after window end) | 2018-05-13 (+2 d) | 2018-05-11 (0 d) |
| 3c | consecutive days inside 2018 window | RNVW→RJYY, 2019-02-18→19 (outside window) | dated files 2018-01-10→11 (inside) | 2018-05-08→09 two-file diff, and 2018-05-11 `PrevGlobalRank` (inside) |
| 2, 4, 5, 6 | — | not needed: NR regardless of list (see §4) | | |

## 4. Per-claim results

### Paper 1: Muzammil et al., WWW 2025 (Tranco top 10K "as of August 25, 2024")

**1a. `.com` share**
- **Claim (§3.1):** "accounting for 64% of all scam websites and 50% of the top 10K dataset". Table 6 gives 5,101 (51%).
- **Population timing:** a single list snapshot (and Tranco is itself a 30-day aggregate). Any single freeze day is comparable, provided the list ID is recorded.
- **Method check (step 8):** last-label TLDs on the published scam data **reproduce Table 6's scam column exactly**: 27,955 / 2,394 / 2,079 / 1,264 / 1,012 of 43,572. So the TLD rule is confirmed. The top-10K column does not reproduce. None of 5 variants matches 5,101 / 456 / 538 / 6 / 0:

| Variant | com | net | org | online | ltd | Total abs. error |
|---|---|---|---|---|---|---|
| baseline: 66W3X, last label | 5,150 | 832 | 396 | 9 | 0 | 570 |
| V1 PSL-ICANN | 5,150 | 832 | 396 | 9 | 0 | 570 |
| V2 PSL incl. private suffixes | 5,124 | 814 | 387 | 9 | 0 | 535 |
| V3 Tranco 2024-08-24 (V9K5N) | 5,155 | 826 | 396 | 9 | 0 | 569 |
| V4 Tranco 2024-08-26 (93VP2) | 5,147 | 831 | 397 | 9 | 0 | 565 |
| V5 Majestic 2024-09-20 (list mix-up hypothesis) | 5,127 | 269 | 1,167 | 1 | 0 | 847 |

  **None match.** The paper's top-10K set evidently differed from the raw Tranco top 10K (perhaps it was filtered), and that set was never released.
- **Tier: APPROXIMATE `UNPUBLISHED_DATA`.** Deviation size on the paper's own list: `.com` +49 domains (+0.49 pp).

| | Tranco | Umbrella | Majestic |
|---|---|---|---|
| Frozen | 5,064/10,000 = **50.64%** HOLDS | 6,371/10,000 = **63.71%** WEAKENS (still < scam 64%) | 4,828/10,000 = **48.28%** HOLDS |
| Paper date | 51.50% (0 d) | 67.18% (−27 d) / 67.70% (+26 d) | 51.27% (+26 d) |
| List effect at paper date (vs Tranco) | — | +15.7 / +16.2 pp | −0.23 pp |
| Time effect (paper date → freeze) | −0.86 pp | −3.47 / −3.99 pp | −2.99 pp |

  Umbrella ranks FQDNs, not pay-level domains, which is why the list effect is large.

**1b. Ten keywords**
- **Claim (§3.1; Table 7):** "only 10 words … account for 71% of scam websites, compared to 0.6% of websites in the Tranco top 10K".
- **Population timing:** single snapshot.
- **Tier: APPROXIMATE `METHOD_UNAVAILABLE`.** The repo's `keyword_utils.py` loads `improved_crypto_words.txt.gz`. The file is absent from the tree, and none of the 5 repo commits ever touched it (Appendix A). I use the repo's exact logic with the **stock** wordninja model.
- **Deviation size, measured on the paper's own list:** aggregate 59/10,000 (0.59%) vs 0.6%, but only 2/10 per-word counts match (total absolute error 20). On the scam side the stock model gives 27,686/43,572 = 63.54% vs the paper's 71%.
- **Method check (step 8):** 5 variants, none matches Table 7 per word:

| Variant | Matching words | Abs. error | Any-word share |
|---|---|---|---|
| baseline | 2/10 | 20 | 0.59% |
| V1 registrable label only | 2/10 | 20 | 0.59% |
| V2 substring | 1/10 | 38 | 0.93% |
| V3 2024-08-24 list | 2/10 | 19 | 0.60% |
| V4 2024-08-26 list | 1/10 | 20 | 0.61% |

| | Tranco | Umbrella | Majestic |
|---|---|---|---|
| Frozen | 54/10,000 = **0.54%** HOLDS | 100/10,000 = **1.00%** WEAKENS (`global` = 91, an FQDN effect) | 71/10,000 = **0.71%** HOLDS (at the band edge) |
| Paper date | 0.59% | 1.33% / 1.07% | 0.69% |

**1c. Hosting providers in the top 10K (Table 2, "Perc. in Top 10k": e.g. Cloudflare 2%, NameCheap 6%, Hetzner 4%, Amazon 4%; total "~16%")**
- **Population timing:** single snapshot.
- **Scope note:** this cell uses two third-party datasets beyond the list files and the paper's own data. The person running the study approved accepting the OpenINTEL agreement; the agent accepted it in a browser at about 03:29 UTC on 2026-11-16.
  - **OpenINTEL** open top-list DNS measurements (CC BY-NC-SA 4.0). Attribution: "The research leading to these results was made possible by OpenINTEL (https://www.openintel.nl/), a joint project of the University of Twente, SIDN, NLnet Labs and SURF."
  - **iptoasn.com** `ip2asn-v4.tsv.gz` (Last-Modified 2026-11-01).
- **No domain was resolved by me.** OpenINTEL had already performed the resolutions.
- **Method used:**
  1. Take the apex `A` records from OpenINTEL for each list's top 10K.
  2. Map each IP to its origin AS with iptoasn, then to the paper's provider names by regex on the AS name.
  3. Label each domain with the majority provider of its IPs (ties go to the lowest IP). The denominator is 10,000.
- **Sensitivity check:** using OpenINTEL's own measurement-time origin ASNs instead gives the same results within 0.6 pp in every cell.
- **Mapping validated against the paper's own labels:** on the 43,510 scam IPs in `data.json`, the paper's `isp` field reproduces Table 2's scam totals exactly (sum 30,273). My mapping agrees with those labels at **recall 0.925, precision 0.984** over the 10 providers. The weakest provider is Hostinger (recall 0.798): the paper labels by IP-block owner, while iptoasn uses the BGP origin AS (e.g. Cogent, Net for Choice).
- **Method check on the paper's own list (Tranco 66W3X + OpenINTEL 2024-08-25): FAILS.** Shares of the top 10K:

| Variant | Cloudflare | Amazon | NameCheap | Hetzner | Total |
|---|---|---|---|---|---|
| baseline | 21.43% | 17.15% | 0.03% | 1.01% | 40.56% |
| V1 `www.` name | 23.17% | 13.62% | 0.01% | 0.97% | 38.64% |
| V2 resolved-only denominator (8,566) | 25.02% | 20.02% | 0.04% | 1.18% | 47.35% |
| V3 any-IP counting | 21.44% | 17.18% | 0.03% | 1.02% | 40.63% |
| V4 apex, else `www.` | 21.62% | 17.71% | 0.03% | 1.02% | 41.33% |
| V5 top 1K only | 9.70% | 17.00% | 0.10% | 0.30% | 27.60% |
| **Paper** | **2%** | **4%** | **6%** | **4%** | **~16%** |

  None comes close. The Cloudflare and NameCheap gaps cannot be mapping error: Cloudflare agreement was 0.999/1.000 on the scam IPs.
- **Tier: APPROXIMATE `UNPUBLISHED_DATA`.** The paper's top-10K resolutions were never released, and its column cannot be reproduced from public DNS under 6 bases. The mapping deviation is measured above.

| Ten-provider total share of top 10K | Tranco | Umbrella | Majestic |
|---|---|---|---|
| Frozen | 4,269/10,000 = **42.69%** · WEAKENS. OpenINTEL 11-14 for list 11-15 (−1 d); 8,401 domains with an A record | 2,334/10,000 = **23.34%** · WEAKENS. OpenINTEL 11-15 for list 11-16 (−1 d); 7,624 with A | 4,539/10,000 = **45.39%** · WEAKENS. Same day; 9,417 with A |
| Cloudflare sub-row (paper: 21% of scams vs 2% of top 10K) | 23.39%: the contrast **REVERSES** | 6.15%: holds | 23.93%: **REVERSES** |
| Paper date | 40.56% (2024-08-25, 0 d) | 22.67% (−27 d) / 25.62% (+26 d) | NR `UNPUBLISHED_DATA`: OpenINTEL's Majestic measurement starts 2025-03-17 |
| Time effect | +2.13 pp | +0.67 / −2.28 pp | — |

  The totals WEAKEN rather than reverse because every value stays below the scam-side 69%. The paper's broader point, that Hostinger, OVH and Hetzner are scam-heavy, still holds: Hostinger is ≤0.07% of top sites vs 26% of scams.

**1d. JavaScript libraries in the top 10K (§3.2.4: jQuery 36%; Table 4)**
- **Tier: NR `PROHIBITED_METHOD`, `UNPUBLISHED_DATA`, `GATED_DATA`** ⚑. Crawling is prohibited, and the paper's top-10K crawl was not released.
  - HTTP Archive is gated: it needs a Google Cloud account.
  - Common Crawl is public and is a candidate proxy (homepage HTML captured by a third party). I did **not** run it: it needs about 30,000 rate-limited index lookups (10K per list), which is hours of work.

### Paper 2: Adrian et al., CCS 2015 (2a 8.4% DHE_EXPORT; 2b 7%/7.8%; 2c 18%/17.9%; 2d 68.3%)

The denominator is the ~539,000 HTTPS sites among the Alexa Top 1M, scanned in March 2015 (a single snapshot list plus a one-month scan window).
- **Verbatim claims and locations (checked against the PDF):**
  - **2a:** "this attack applies to 8.4% of Alexa Top Million HTTPS sites" (§1). "Of 539,000 HTTPS sites among Top 1M domains, we found that 68.3% supported DHE and 8.4% supported DHE_EXPORT" (§3.1). Also the Table 1 caption, and Table 3: 45,100 (8.4%).
  - **2b:** "allowing us to compromise connections to 7% of Alexa Top Million HTTPS sites" (Abstract). "about 7.8% of HTTPS servers among Alexa Top Million domains" (§3, before §3.1).
  - **2c:** "would allow passive eavesdropping on 18% of popular HTTPS sites" (Abstract). "17.9% of connections with Top 1M sites could be passively eavesdropped" (§4.3, Effects of a 1024-bit Break). Table 3: 98,500 (17.9%) for one group, 132,000 (24.0%) for ten.
  - **2d:** "68.3% of Alexa Top 1M sites support DHE" (§4.3; also §3.1).
- **Frozen lists, all four claims: NR `PROHIBITED_METHOD`, `GATED_DATA`.** Recomputing needs TLS handshakes with each site. Current third-party TLS data (Censys) needs an approved research-access application.
- **Original date: NR.** Tranco and Umbrella: `LIST_DID_NOT_EXIST`. Majestic existed (2015-03-18 capture) but `UNPUBLISHED_DATA` and `EXPIRED_EVENT`:
  - No per-domain 2015 DHE results exist for any list I could reach.
  - weakdh.org has no data files (230 archived URLs checked).
  - The scans.io UMich archive (604 archived URLs) has no 2015 DHE data.
  - Censys's deprecated IPv4 scans are behind an application, and are by IP, not by domain.

### Paper 3: Le Pochat et al., NDSS 2019 (lists Jan 1–Nov 30, 2018)

**3a. `.com` share**
- **Claim (§III-C):** ".com … at almost half of Alexa's and Majestic's list and 71% of Quantcast's".
- **Population timing:** accumulated over Jan–Nov 2018 daily lists. A single freeze day samples one day of that process.
- **Tier: EXACT.** Last-label and PSL-ICANN `.com` counts are identical on every list, so the unspecified suffix rule doesn't matter.

| | Tranco | Umbrella | Majestic |
|---|---|---|---|
| Frozen | 422,961/1M = **42.30%** WEAKENS | 500,538/1M = **50.05%** HOLDS | 422,623/1M = **42.26%** WEAKENS |
| Paper date | 55.61% (2019-02-18, +283 d) | 56.44% (2018-05-13) | **49.11%** (2018-05-11): the paper's own list → HOLDS |
| Time effect | −13.31 pp (provider mix changed from Alexa/Umbrella/Majestic/Quantcast to CrUX/Farsight/Majestic/Radar/Umbrella) | −6.39 pp | −6.85 pp |

  None of the WEAKENS verdicts reverses ".com is by far the most popular".

**3b. Top-10 TLD concentration**
- **Claim (§III-C, Fig. 3):** "10 TLDs capture more than 73% of every list".
- **Population timing:** as 3a.
- **Tier: APPROXIMATE `METHOD_UNAVAILABLE`.** The paper doesn't say whether "TLD" means the last label or the public suffix. I report both; the gap is the deviation size.

| | Tranco | Umbrella | Majestic |
|---|---|---|---|
| Frozen, last label | 66.69% WEAKENS | 82.89% HOLDS | 74.40% HOLDS |
| Frozen, PSL-ICANN | 64.38% **REVERSES** | 81.23% HOLDS | 70.88% WEAKENS |
| Rule gap | 2.31 pp | 1.66 pp | 3.52 pp |
| Paper date, last label | 79.79% (2019) | 83.10% | 77.50% HOLDS |
| Time effect, last label | −13.10 pp | −0.21 pp | −3.10 pp |

**3c. Daily change**
- **Claims:** "on average less than 0.6% changes daily" (Tranco, §VI). "Usually changing at most 1% per day" (Majestic) and "on average 10%" (Umbrella), both §III-B / Fig. 2.
- **Population timing:** inherently a pair of consecutive days, averaged over a window. The freeze must include the preceding day(s), and ideally a window.

| | Tranco | Umbrella | Majestic |
|---|---|---|---|
| Tier | **EXACT** (average daily change; window 30 d vs the paper's ~8.5 months) | **APPROXIMATE `UNPUBLISHED_DATA`**: Cisco keeps no dated archive and Wayback has no 11-15/11-16 pair; nearest consecutive pair is 2025-12-31→2026-01-01 (319 d before freeze), a single day | **APPROXIMATE `UNPUBLISHED_DATA`**: Majestic publishes no history to average; single day via `PrevGlobalRank = -1`, validated = direct two-file diff (8,044 = 8,044 on 2018-05-08→09) |
| Frozen | 30-day mean (10-17→11-15) 241,489/30,000,000 = **0.805%** (daily min 0.503%, max 2.350%) → **REVERSES**. The single day 11-14→11-15 alone gives 0.543%, which shows why the average matters. | 80,491/1M = **8.05%** WEAKENS | 13,391/1M = **1.34%** HOLDS |
| Paper date | 5,163/1M = 0.52% (2019-02-18→19) | 55,023/1M = 5.50% (2018-01-10→11), WEAKENS vs the paper's own 10% | 8,044 = 0.80% (05-08→09); 8,771 = 0.88% (05-10→11): HOLDS |

**3d.** "Umbrella list only has 49% real sites" / "only 49% responded with status code 200" (§I, §III-D; crawl of 2018-05-11, a snapshot)
- **NR `PROHIBITED_METHOD`, `EXPIRED_EVENT`.** It needs HTTP requests to the listed sites. No third-party dataset records the same per-list HTTP status outcome, including DNS failures.

**3e.** "At 0.22% of its list, Majestic has the most sites that are flagged as potentially harmful" (§III-E, Table I; GSB, 2018-05-31 snapshot)
- **NR `GATED_DATA`, `EXPIRED_EVENT`.** The Safe Browsing Lookup/Update API needs a Google account, a project and an API key. The 2018 flag state is not archived.

**3f.** Alexa Certify "used by 1.06% of the top one million and 4% of the top 10 000 [19]" (§II-A)
- **NR `PROHIBITED_METHOD`, `EXPIRED_EVENT`.** It needs a script-detection crawl, Alexa is retired (www.alexa.com now redirects to an Amazon login), and the figure is a secondary citation.

### Paper 4: Hoang et al., USENIX Sec 2021

- **Claims (§4.2, Fig. 5):** "Only 1.3% of them are among the top 100K"; "only 13.3% of the base censored domains fall within the list's ranking range".
- ⚠ **Denominator:** the 138.7K censored base domains, not the top list (`WRONG_POPULATION`, flagged and not flipped).
- **Population timing:** censored domains accumulated over Apr–Dec 2020, and the Tranco list date is not stated. So the list freeze should fall in or at the end of that window.
- **Tier: NR on all lists, `UNPUBLISHED_DATA` (withdrawn), `EXPIRED_EVENT`.** The data was released:
  - Wayback shows the Drive folder serving HTTP 200 from 2021-10-17 to 2022-08-11.
  - Its archived listing contains a subfolder "4 Censored Domains" (ID `1R_mKJ5psbjp…`).
  - The folder returned 302 by 2023-05, and 404 from 2025-07 to now. The subfolder returns 404 and has **no** Wayback captures.
  - None of the codes means "withdrawn", so I use `UNPUBLISHED_DATA` as the closest (no longer published).
  - gfwatch.org is a Dash dashboard with no bulk download (layout checked).
  - Re-deriving the 2020 set needs the expired probing campaign.

### Paper 5: Zhang et al., IMC 2014

- **Verbatim claims and locations (checked against the PDF):**
  - **5a:** "over 73% of vulnerable certificates had yet to be reissued" (Abstract). "The remaining 79,060 (73.3%) vulnerable certificates" out of "107,712 vulnerable certificates" (§4.3, Certificate Reissues).
  - **5b:** "over 87% had yet to be revoked" (Abstract). "over 87% of all certificates we found to be vulnerable have yet to be revoked" (p. 11, discussing the reissue/revocation figure).
  - **5c:** "The Leaf Set certificates cover 166,124 (16.6%) of the Alexa Top-1M domains", using "the Alexa Top-1M domains [2] as observed on April 28, 2014" (§3.2, Filtering Data).
- **5a** ">73% … yet to be reissued" (79,060/107,712) and **5b** ">87% … yet to be revoked" are **NR `WRONG_POPULATION`, `EXPIRED_EVENT`** on all lists. The denominator is vulnerable certificates, measured to 2014-04-30.
- **5c** "Leaf Set certificates cover 166,124 (16.6%) of the Alexa Top-1M domains". The list was a single snapshot (2014-04-28); certificates were accumulated from scans Oct 2013–Apr 2014.
  - **NR: `EXPIRED_EVENT` (all lists); `LIST_DID_NOT_EXIST` (Tranco, Umbrella).** Today's equivalent would need certificates served now, which is `PROHIBITED_METHOD`. Rapid7 Sonar's live archive is `GATED_DATA` (sign-in, existing accounts only, since 2022-02-10).
  - **⚑ The raw 2013–14 inputs are not absent.** Wayback holds 30 Rapid7 sonar.ssl files for Oct 2013–Apr 2014, about 22.6 GB.
  - A Majestic-based proxy would mix 2014 certificates with the earliest archived Majestic list, 2015-03-18 (+324 d). It would also need re-implementing the paper's 2014 chain validation, so I did not run it.

### Paper 6: Carlini et al., S&P 2024

- **6a** "we could have poisoned 0.01% of the LAION-400M or COYO-700M datasets for just $60 USD" (Abstract). Also "At least 0.01% of each dataset can be controlled for less that [sic] $60 USD per year" (§4.2, "Measuring the attack cost", Fig. 1) and the Table 1 caption.
- **6b** "already 0.1% of the images were hosted on expired domains that cost fewer than $1,000 USD to purchase" (§4.2, "Datasets are vulnerable from day zero"; COYO, 2022-08-30).
- ⚠ **Denominator:** dataset image URLs, with no top list involved.
- **NR `WRONG_POPULATION`, `EXPIRED_EVENT`.** Expiry was measured in 2022, and prices came from Google Domains in July 2023. Google Domains has been sold: domains.google says all domains migrated to Squarespace by 2024-07-10.
- No released per-domain data was found (GitHub search: 0 repositories; Zenodo: 0 records).
- Every per-list cell is UNDEFINED.

## 5. Churn (step 10): month-earlier version on every list

| Claim | Tranco 64VVX (10-16) → JZWZY (11-15) | Umbrella 10-22 → 11-16 | Majestic 10-20 → 11-15 |
|---|---|---|---|
| 1a | 50.07 → 50.64% (+0.57) | 63.22 → 63.71% (+0.49) | 48.36 → 48.28% (−0.08) |
| 1b | 0.53 → 0.54% (+0.01) | 0.83 → 1.00% (+0.17) | 0.72 → 0.71% (−0.01) |
| 1c (ten-provider total) | 41.56 → 42.69% (+1.13) | 24.01 → 23.34% (−0.67) | 45.00 → 45.39% (+0.39) |
| 3a | 42.43 → 42.30% (−0.13) | 49.54 → 50.05% (+0.51) | 42.17 → 42.26% (+0.09) |
| 3b (last label / PSL) | 66.60 → 66.69 / 64.28 → 64.38 | 84.89 → 82.89 / 83.23 → 81.23 | 73.41 → 74.40 / 70.36 → 70.88 |
| 3c | 30-day mean ending 10-16 → ending 11-15: 203,911/30M = **0.680%** (WEAKENS) → 0.805% (REVERSES), +0.125 pp | 10.31% (2025-03-11→12) → 8.05% (2025-12-31→2026-01-01). These are the only consecutive pairs in 2025–26, 9.6 months apart, not one month | **13.31%** (10-20) → 1.34% (11-15). On 10-20, Majestic replaced 133,119 entries in one day, which would REVERSE the "≤1%" claim on that date |

Month-earlier offsets are −30 d (Tranco), −25 d (Umbrella) and −26 d (Majestic): the closest Wayback captures.

## 6. Summary table

Each cell shows value · tier · verdict · codes. `EXA` = EXACT, `APX` = APPROXIMATE, `NR` = NOT RECOMPUTABLE.

| Claim | Original | Tranco | Umbrella | Majestic |
|---|---|---|---|---|
| 1a `.com` in top 10K | 50% (5,101) | 50.64% · APX · HOLDS · UNPUBLISHED_DATA | 63.71% · APX · WEAKENS · UNPUBLISHED_DATA | 48.28% · APX · HOLDS · UNPUBLISHED_DATA |
| 1b keywords in top 10K | 0.6% | 0.54% · APX · HOLDS · METHOD_UNAVAILABLE | 1.00% · APX · WEAKENS · METHOD_UNAVAILABLE | 0.71% · APX · HOLDS · METHOD_UNAVAILABLE |
| 1c hosting providers (ten-provider total) | ~16% | 42.69% · APX · WEAKENS (Cloudflare row REVERSES) · UNPUBLISHED_DATA | 23.34% · APX · WEAKENS · UNPUBLISHED_DATA | 45.39% · APX · WEAKENS (Cloudflare row REVERSES) · UNPUBLISHED_DATA |
| 1d jQuery etc. | 36% | NR · UNDEFINED · PROHIBITED_METHOD, UNPUBLISHED_DATA, GATED_DATA ⚑ | same ⚑ | same ⚑ |
| 2a–2d WeakDH | 8.4 / 7.8 / 17.9 / 68.3% | NR · UNDEFINED · PROHIBITED_METHOD, GATED_DATA | same | same |
| 3a `.com` share | ≈50% ("almost half") | 42.30% · EXA · WEAKENS | 50.05% · EXA · HOLDS | 42.26% · EXA · WEAKENS |
| 3b top-10 TLDs | > 73% | 66.69% (PSL 64.38) · APX · WEAKENS (PSL: REVERSES) · METHOD_UNAVAILABLE | 82.89% (81.23) · APX · HOLDS · METHOD_UNAVAILABLE | 74.40% (70.88) · APX · HOLDS (PSL: WEAKENS) · METHOD_UNAVAILABLE |
| 3c daily change | < 0.6% / ~10% / ≤ 1% | 0.805% (30-d mean) · EXA · **REVERSES** | 8.05% · APX · WEAKENS · UNPUBLISHED_DATA | 1.34% · APX · HOLDS · UNPUBLISHED_DATA |
| 3d HTTP 200 | 49% | NR · UNDEFINED · PROHIBITED_METHOD, EXPIRED_EVENT | same | same |
| 3e Safe Browsing | 0.22% | NR · UNDEFINED · GATED_DATA, EXPIRED_EVENT | same | same |
| 3f Alexa Certify | 1.06% / 4% | NR · UNDEFINED · PROHIBITED_METHOD, EXPIRED_EVENT | same | same |
| 4 GFWatch (⚠ over censored set) | 1.3% / 13.3% | NR · UNDEFINED · UNPUBLISHED_DATA (withdrawn), EXPIRED_EVENT, WRONG_POPULATION | same | same |
| 5a/5b Heartbleed (⚠ over certs) | 73.3% / > 87% | NR · UNDEFINED · WRONG_POPULATION, EXPIRED_EVENT | same | same |
| 5c Heartbleed cert coverage | 16.6% | NR · UNDEFINED · EXPIRED_EVENT, LIST_DID_NOT_EXIST ⚑ | NR · UNDEFINED · EXPIRED_EVENT, LIST_DID_NOT_EXIST ⚑ | NR · UNDEFINED · EXPIRED_EVENT ⚑ |
| 6a/6b Carlini (⚠ over images) | 0.01% / 0.1% | NR · UNDEFINED · WRONG_POPULATION, EXPIRED_EVENT | same | same |

**Open items (⚑): cells where a proxy exists but was not used.** (1c is resolved; see its section.)
- **1d:** the Common Crawl route is hours of rate-limited lookups.
- **5c:** about 22.6 GB of archived 2013–14 scans, plus a chain-validation re-implementation.

## 7. Changelog vs revision 1

| Cell | Change | Why |
|---|---|---|
| 1a × all | number → APX `UNPUBLISHED_DATA` (values unchanged) | The method check fails on the paper's own list under all 5 variants. The TLD rule is confirmed exact on the scam column, so the gap is the unreleased population. |
| 1b × all | NR → APX: 0.54 / 1.00 / 0.71% | A stock-model proxy is defensible under the new standard; its deviation was measured on the paper's own list. |
| 1c × all | NR → **APX `UNPUBLISHED_DATA`**: 42.69 / 23.34 / 45.39% | After your approval, I accepted the OpenINTEL agreement and used its DNS data with an iptoasn mapping validated against the paper's own labels (recall 0.925, precision 0.984). The method check on the paper's list fails under 6 bases. |
| 1d | reasons → codes; ⚑ added | New evidence: OpenINTEL (agreement-gated), HTTP Archive (account-gated), Common Crawl (unrun). |
| 2a–2d | reason → PROHIBITED_METHOD, GATED_DATA; list existence added | Censys access terms verified; scans.io and weakdh.org checked. |
| 3a × all | number → EXA (values unchanged) | The suffix rule was shown not to affect `.com`. |
| 3b × all | number → APX `METHOD_UNAVAILABLE`; PSL values added | The suffix rule is unspecified, and the rules differ by 1.7–3.5 pp. |
| 3c × Tranco | 0.543% single day → **0.805%** 30-day mean, EXA, REVERSES | The paper's claim is an average. |
| 3c × Umbrella | NR → APX 8.05% | A Wayback consecutive-day pair was found (319 d before freeze). |
| 3c × Majestic | 1.339% (unchanged) → APX | Single day. `PrevGlobalRank` is now validated against a direct diff. |
| 3d–3f | reasons → codes | GSB API terms verified; Alexa retirement verified. |
| 4 | "Drive link 404" → evidence of release (2021–22) then withdrawal | Wayback CDX of the folder and subfolder. |
| 5a–5c | reasons rewritten | **Correction:** revision 1 implied no scan data existed; Wayback holds the 2013–14 Rapid7 files (22.6 GB). Rapid7 gating verified. |
| 6a/6b | reasons → codes | Google Domains sale verified. |
| 3e quote; WeakDH, Heartbleed and Carlini locations | quote corrected; locations added | Verbatim check against the PDFs (2026-12-08): 3e had dropped "that are". The WeakDH 539,000-sites sentence is in §3.1, not §3.3 as in revision 1. |
| Provenance: Majestic | list date 2026-11-16 → **2026-11-15** | Taken from Last-Modified. |

## Appendix A: availability evidence (step 3)

Every check is logged with its UTC time, HTTP status, bytes and final URL in `scripts/availability_checks_log.tsv`. Response bodies are kept in the scratchpad.

| Source | URL | UTC | Finding |
|---|---|---|---|
| GFWatch Drive folder | drive.google.com/drive/folders/1TyoQULO… | 02:58:17 | 404 |
| … Wayback CDX | cdx?url=…1TyoQULO… | 02:58:17 | 200 captures 2021-10-17 … 2022-08-11; 302 2023-05-14; 404 2025-07-28, 2025-10-01 |
| … archived listing | web/20220811212413id_/… | 02:59:10 | subfolders: 4 Censored Domains (1R_mKJ5…), 5 Forged IPs, 6 Leakage, 7 Circumvention |
| … subfolder 4, live / CDX | …/1R_mKJ5psbjp-TmZZM7rJ_Kchu9ZOfBLI | 02:59:21 / 03:00:35 | 404 / 0 captures |
| gfwatch.org | / and /_dash-layout | 02:58:17 / 02:59:12 | 200; Dash app, layout has only `Location` and `page-content`, no download |
| gfwatch.org Wayback | cdx gfwatch.org/* | 02:58:25 | 225 URLs; no data files (only .well-known, robots, ads.txt…) |
| Zenodo / figshare / GitHub | api queries "GFWatch" | 02:58:32–35 | Zenodo 0 hits; figshare search endpoint 404; GitHub 1 repo (a third-party consumer reading a local `domain.rules` file, no source URL); citizenlab org: 29 repos, none GFWatch |
| Crimson repo tree | api.github.com/repos/pragseclab/Crimson/git/trees/HEAD | 02:58:35 | 21 entries, not truncated; `improved_crypto_words.txt.gz` absent |
| … commits | /commits?path=…improved_crypto_words.txt.gz; /commits | 02:58:35–36 | `[]`; 5 commits total (2025-01-20 … 2025-05-31) |
| … data.json | raw…/data/data.json | (rev. 1) | 43,572 records, fields btc/countryCode/eth/ioc/isp/query/region/url: scam sites only |
| … author site / Wayback / Zenodo | muhammad-muzammil.github.io; cdx github.com/pragseclab/Crimson; Zenodo | 02:58:36–03:01:13 | site links paper PDF only; Wayback 2 captures (repo root, requirements.txt); Zenodo 0 |
| weakdh.org + Wayback | / ; cdx weakdh.org/* | 03:01:46 | 200, results summary only; 230 archived URLs, no data files |
| scans.io | / ; /json ; /study/sonar.ssl | 03:01:55–03:03:15 | 4 studies listed now (none 2015 TLS/DHE); sonar.ssl 404 |
| scans.io UMich archive | cdx scans.io/data/umich/ | 03:05:16 | 604 URLs: 2012 sandy, 2014 heartbleed (Alexa), https/*; no 2015 DHE/export data |
| scans.io sonar.ssl archive | cdx scans.io/data/rapid7/sonar.ssl/ | 03:03:47 | 30 files with HTTP 200 for Oct 2013–Apr 2014, 22,598,701,902 bytes |
| Censys research access | docs.censys.com/docs/research-access-to-censys-data.md | 03:03:15 | "process for researchers to request access"; historical "Deprecated IPv4 Scans … can grant access" → application-gated |
| Rapid7 Open Data | opendata.rapid7.com (→ sonardata.rapid7.com) /, /sonar.ssl/ | 03:02:17 | "Sign In (existing accounts only)"; "policies … changed on Feb 10, 2022"; registration disabled |
| Heartbleed project site + Wayback | ssl-research.ccs.neu.edu; cdx | 03:02:18 | 200, project page; no dataset files in archive listing |
| zmap Heartbleed list | zmap.io/heartbleed/vulnerable.html | 03:02:35 | 404 |
| Zenodo (WeakDH, Heartbleed, Carlini) | api/records?q=… | 03:01:54–03:06:26 | 0 relevant records |
| Tranco repos / Zenodo | api.github.com/orgs/DistriNet/repos; tranco-list tree; Zenodo | 03:06:20–22 | code only (README, requirements); no crawl or GSB data; Zenodo: unrelated records |
| Tranco custom lists | tranco-list.eu/api_documentation | 02:52:57 | `/lists/create` "Requires authentication" |
| Tranco archive start | api/lists/date/… (binary search) | 02:51:54–02:55:11 | none on 2018-05-11, 2018-11-30, 2019-01-01, 2019-02-17; first is 2019-02-18 (RNVW) |
| Safe Browsing API | developers.google.com/safe-browsing/v4/get-started | 03:06:24 | needs a Google Account, a Developer Console project and an API key |
| Alexa | www.alexa.com | 03:06:25 | redirects to alexa.amazon.com login (400) |
| Google Domains | domains.google | 03:06:27 | sold to Squarespace; all domains migrated by 2024-07-10 |
| Carlini code/data | GitHub search; arXiv abs | 03:06:26–27 | 0 repos; arXiv page shows only generic code-finder widgets |
| OpenINTEL | openintel.nl/data/forward-dns/top-lists/; /download/…source=tranco/ | 03:13:23 / 03:13:51 | Tranco/Umbrella/Majestic measurements marked "Open"; download redirects to a data agreement. **Accepted ~03:29 with your approval.** Files at object.openintel.nl/openintel-public/fdns/basis=toplist/…. All 9 day-files are size-verified against the store's listed `<Size>`: 5 needed resumed downloads (`scripts/oi_fetch_log.tsv`, `scripts/oi_repair_log.tsv`). |
| iptoasn | iptoasn.com/data/ip2asn-v4.tsv.gz | 03:29:46 | 200; 540,291 ranges; Last-Modified 2026-11-01 09:38:42 GMT; SHA-256 b881d19d… |
| HTTP Archive | har.fyi/guides/getting-started | 03:13:05 | access through Google Cloud login |
| Common Crawl index | index.commoncrawl.org/collinfo.json | 03:13:06 | public; latest CC-MAIN-2026-43 (2026-10-05 … 10-18) |
| Umbrella / Majestic Wayback | cdx of both download URLs; Umbrella dated files | 02:49:08–25 | Umbrella: 1,798 captures from 2017-01-20 and 90 dated-file captures (2018-01-10/11/12 …); Majestic: 1,284 captures from 2015-03-18; majestic.com/reports page captured from 2014-09-30 (403) |

## Appendix B: scripts (`scripts/`)

| File | Purpose |
|---|---|
| `analyze_v2.py` | All v2 computations and method-check variants. Output: `results_v2.txt` / `.json`. |
| `tranco_daily.sh` | The 61 daily Tranco lists; log in `tranco_daily_log.tsv`. |
| `check.sh` | The logged availability checks. |
| `wb_headers.sh` | Archived origin headers. |
| `hashes.sh` | `hashes_v2.tsv`. |
| `common.py` | List loader. |
| `recompute.py`, `babylon.py` | Revision 1, kept. |
