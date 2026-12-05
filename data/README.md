# Data README

Describes the raw files in `raw/`. Written from the published dataset descriptions, not from the rows. Raw files are read-only and fingerprinted (SHA-256 in `hillstrom_email.sha256` and `cookie_cats.sha256`). Never edit `raw/`. Write cleaned or transformed data to `derived/`.

Status: column definitions checked on 2026-11-12 against the text of the Hillstrom post and the Cookie Cats description (see "Verification log"). Remaining open points are listed there.

## 1. Hillstrom e-mail experiment

- File: `raw/hillstrom_email.csv`
- Source: Kevin Hillstrom, MineThatData E-Mail Analytics and Data Mining Challenge (2008-03-20). Downloaded from `http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv` with `src/01_download_hillstrom.py`.
- Size: 64,000 customers (one row each), 12 columns, plus a header line.
- Design: customers who bought in the previous 12 months were randomly assigned to one of three groups. One group received an e-mail featuring men's merchandise, one an e-mail featuring women's merchandise, and one received no e-mail. Outcomes were tracked for the following two weeks.
- Licence: none stated in the text of the post (checked 2026-11-12). The post invites public analysis for the challenge. Checked 5 Dec 2026: no licence stated for Hillstrom; the data is not shipped, only summary tables of results.
- Column roles and notes: see `hillstrom_codebook.json`.

| Column | Meaning | Type | Role |
|---|---|---|---|
| recency | Months since last purchase | integer, 1 to 12 | covariate |
| history_segment | Band of spend in the previous year | ordered category (7 bands) | pre-treatment, not used (plan §6); derived from history |
| history | Dollars spent in the previous year | number, USD | covariate |
| mens | 1 if the customer bought men's merchandise in the previous year | 0/1 | covariate |
| womens | 1 if the customer bought women's merchandise in the previous year | 0/1 | covariate |
| zip_code | Area type: Urban, Surburban (sic), Rural | category | pre-treatment, not used (plan §6) |
| newbie | 1 if a new customer in the previous 12 months | 0/1 | covariate |
| channel | Channel of the previous year's purchases: Phone, Web, Multichannel | category | pre-treatment, not used (plan §6) |
| segment | E-mail group: Mens E-Mail, Womens E-Mail, No E-Mail | category | treatment |
| visit | 1 if the customer visited the website in the following two weeks | 0/1 | outcome |
| conversion | 1 if the customer bought in the following two weeks | 0/1 | outcome |
| spend | Dollars spent in the following two weeks | number, USD | outcome |

Notes: the post spells the level "Suburban" but the file has "Surburban" (typo), so filters must match the file. The post names only the three `segment` levels and the zip_code levels. The other category levels and the 7 `history_segment` bands in this table were read from the file, not from the post. `history` and `history_segment` carry the same information. `mens` and `womens` are not exclusive.

## 2. Cookie Cats mobile game A/B test

- File: `raw/cookie_cats.csv`
- Source: Kaggle "Mobile Games A/B Testing" (`https://www.kaggle.com/yufengsui/mobile-games-ab-testing`), originally from a DataCamp project on the game Cookie Cats by Tactile Entertainment. Downloaded from a GitHub mirror (`https://raw.githubusercontent.com/yanny-alt/Cookie-Cats-A-B-Testing-Project/main/data/cookie_cats.csv`) with `src/02_download_cookie_cats.py`. The file's SHA-256 equals the checksum published for the original Kaggle file (checked 2026-11-12), so it is the unmodified original.
- Size: 90,189 players (one row each), 5 columns, plus a header line. Last line has no trailing newline, so `wc -l` reports one fewer than the record count.
- Design: when a player installed the game they were randomly assigned to have the first progress gate at level 30 or at level 40.
- Licence: Unknown (the Kaggle licence field says "Unknown", checked 2026-11-12). The mirror repo is Apache-2.0, which covers its code, not necessarily the data.

| Column | Meaning | Type | Role |
|---|---|---|---|
| userid | Player identifier | integer | identifier |
| version | gate_30 = control group (gate at level 30), gate_40 = group with the moved gate (level 40) | category | treatment |
| sum_gamerounds | Number of game rounds played during the first 14 days after install | integer | outcome |
| retention_1 | Did the player come back and play 1 day after installing | True/False | outcome |
| retention_7 | Did the player come back and play 7 days after installing | True/False | outcome |

## Verification log (2026-11-12)
1. Hillstrom definitions: all 12 columns match the text of the MineThatData post, apart from the Suburban/Surburban spelling noted above. Done.
2. Cookie Cats: `sum_gamerounds` covers the first 14 days after install, and the retention wording matches the Kaggle description. Done.
3. Licences: Hillstrom none stated, Cookie Cats Unknown. Decision (2026-11-12): the CSVs are not shipped in the repo (`data/raw/*.csv` is git-ignored) because the data terms are unclear. The repo keeps the download scripts, the checksums and this README instead.

## How to get the data
From the project root, in order:
1. `python3 src/01_download_hillstrom.py` then `python3 src/02_download_cookie_cats.py`. Both save the file exactly as served and print MATCH or DIFFERENT against the recorded checksum.
2. `shasum -a 256 -c data/hillstrom_email.sha256 data/cookie_cats.sha256` should print OK for both.
3. `chmod -R a-w data/raw` to lock the raw folder.
Checked 2026-11-12: a fresh download of the Hillstrom file has the same SHA-256 as `raw/hillstrom_email.csv`, so the raw file is byte-identical to the source as served.

## Credit
Hillstrom: Kevin Hillstrom, MineThatData. Cookie Cats: Tactile Entertainment, via DataCamp and Kaggle (yufengsui/mobile-games-ab-testing).

## Not allowed before the expectation is written
No rows, no outcome values, no summaries. Row counts, column names and checksums are fine.
