# Crypto Report

[![Offline tests](https://github.com/vincenzogautieri/crypto-report/actions/workflows/test.yml/badge.svg)](https://github.com/vincenzogautieri/crypto-report/actions/workflows/test.yml)

**Automated cryptocurrency market-data reporting with Python and REST APIs.**

[Leggi in italiano](README.it.md) · [Changelog](CHANGELOG.md)

Crypto Report is an educational and portfolio project that retrieves up to 100 cryptocurrency listings from CoinMarketCap, validates market data and generates structured JSON snapshots. It demonstrates API integration, data quality checks, financial calculations and automated reporting, with AI-assisted development and testing.

## Features

- Retrieve market-cap-ranked listings through CoinMarketCap API v3 (USD).
- Identify the highest 24-hour volume and up to 10 positive and 10 negative movers.
- Calculate the cost of holding one unit of each of the top N valid assets and of assets above a volume threshold.
- Estimate the 24-hour return of the current one-unit basket using reconstructed previous prices.
- Validate records, reject duplicate IDs and invalid values, and count skipped records.
- Run offline with 100 synthetic assets, or use keyless or authenticated API access.
- Save structured JSON reports with unique UTC timestamps; optionally repeat on a schedule while the process runs.
- Run automated tests locally or through the included GitHub Actions workflow.

## Quick start

Python 3.12 is the configured CI target; Python 3.14 was tested in GitHub Codespaces. No API key is required for the default demo.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python crypto_report.py --mode demo
```

Expected demo result: `valid 100/100 | basket return -19.0346%` (synthetic data, not a real market return). Reports are written to `reports/` by default.

### Live data

```bash
python crypto_report.py --mode keyless
```

For authenticated access, set `CMC_API_KEY` privately as a Codespaces secret, an environment variable or in a local `.env` copied from `.env.example`, then run:

```bash
python crypto_report.py --mode live
```

Never commit credentials. Access and quotas depend on CoinMarketCap's service and plan. See [API documentation](https://coinmarketcap.com/api/documentation/).

### CLI examples

```bash
python crypto_report.py --mode demo --top-n 10 --volume-threshold 100000000 --output reports
python crypto_report.py --mode demo --interval 86400
python crypto_report.py --help
```

The default is a single run. A nonzero interval must be at least 60 seconds; continuous execution requires an active process. Codespaces is not permanent hosting.

## Architecture

```text
CoinMarketCap API / synthetic fixture
             |
             v
      Validate & normalize
             |
             v
  Market metrics & basket analysis
             |
             v
      Timestamped JSON report
```

| File | Purpose |
| --- | --- |
| `crypto_report.py` | CLI, API client, validation, analytics and export |
| `tests/test_report.py` | Automated unit and simulated integration tests |
| `.github/workflows/test.yml` | Offline continuous integration |
| `requirements.txt` | Python dependencies: requests and python-dotenv |
| `.env.example` | Credential configuration template |

## Financial methodology

The basket holds one unit of each of the current top N valid assets, sorted by market rank. For each asset, estimated previous price = current price / (1 + 24-hour percentage change / 100). Basket return (%) = 100 × (sum of current prices / sum of estimated previous prices − 1).

This is a retrospective snapshot of today's selected basket, not a historical backtest, equal-dollar portfolio, trading signal or realized profit. Fees, slippage and rebalancing are excluded. Skipped records may change the basket composition. A report contains `source`, `generated_at_utc`, record counts, volume and mover rankings, `basket` and `high_volume` sections.

## Validation — 1 December 2026

| Check | Result |
| --- | --- |
| 16 automated tests | Passed in GitHub Codespaces (Python 3.14) |
| Offline demo | Passed — 100/100 synthetic records |
| Live keyless API v3 | Passed — 100/100 real records accepted |
| Authenticated API mode | Simulated tests; live verification pending |
| GitHub Actions | Workflow included; check the Actions tab for actual run status |

A temporary HTTP 429 was observed in Codespaces before a subsequent successful keyless request. HTTP errors are reported without logging credentials; automatic rate-limit retries are not implemented. Dependency versions are not pinned and no independent security audit has been performed.

## Purpose and data usage

This project is intended for education, research and professional portfolio demonstration. It is not investment advice or a production trading system. Live data is subject to CoinMarketCap terms; check data licensing before redistribution or commercial use. Generated reports and local credentials are excluded from Git by default. No explicit open-source license is granted in this repository; public visibility alone does not grant unrestricted reuse.
