# Crypto Report

🇮🇹 [Leggi in italiano](README.it.md)

A Python script that automatically fetches and analyzes data for the top 100 cryptocurrencies via the CoinMarketCap API. It generates a JSON report once every 24 hours.

## Features
- Connects to the CoinMarketCap API for real-time market data
- Identifies the coin with the highest 24h trading volume
- Ranks the top 10 gainers and top 10 losers by 24h percentage change
- Calculates the cost of buying one unit of each of the top 20 coins
- Calculates the cost of buying one unit of each coin above a volume threshold
- Simulates the daily profit/loss percentage from holding one unit of each top-20 coin
- Automatically saves a dated JSON report

## Tech Stack
- Python 3
- `requests` — REST API calls
- `python-dotenv` — loading the API key from a local `.env` file
- CoinMarketCap Pro API

## Setup

1. Clone the repository and install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Get a free API key from [CoinMarketCap](https://coinmarketcap.com/api/).
3. Copy `.env.example` to `.env` and add your key:
   ```bash
   cp .env.example .env
   ```
   ```
   CMC_API_KEY=your_api_key_here
   ```
4. Run the script:
   ```bash
   python crypto_report.py
   ```

The script runs continuously, generating a new report in the `reports/` folder every 24 hours (e.g. `reports/report_2026-07-04.json`).

## Security Note

The API key is **never** hardcoded in the script — it's loaded from a local `.env` file, which is excluded from version control via `.gitignore`. Never commit your real API key to a public repository.

## Purpose

Personal project built to practice working with financial/market APIs in Python and automating basic market-data analysis.
