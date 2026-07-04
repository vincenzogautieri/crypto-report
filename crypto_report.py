import os
import json
import time
from datetime import datetime

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get("CMC_API_KEY")
if not API_KEY:
    raise RuntimeError(
        "CMC_API_KEY not found. Create a .env file (see .env.example) "
        "with your CoinMarketCap API key before running this script."
    )

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")
TOP_N_FOR_COST_SIMULATION = 20
VOLUME_THRESHOLD_USD = 76_000_000
RUN_INTERVAL_SECONDS = 24 * 60 * 60


class CoinMarketCapClient:
    """Thin wrapper around the CoinMarketCap 'listings/latest' endpoint."""

    def __init__(self, api_key: str):
        self.url = "https://pro-api.coinmarketcap.com/v1/cryptocurrency/listings/latest"
        self.params = {"start": "1", "limit": "100", "convert": "USD"}
        self.headers = {
            "Accepts": "application/json",
            "X-CMC_PRO_API_KEY": api_key,
        }

    def fetch_latest_listings(self):
        response = requests.get(url=self.url, params=self.params, headers=self.headers)
        response.raise_for_status()
        return response.json()["data"]


def build_report(currencies):
    report = {
        "highest_volume": [],
        "top_gainers": [],
        "top_losers": [],
        "cost_top_20": [],
        "cost_high_volume": [],
        "daily_profit_loss_pct": [],
    }

    # 1. Currency with the highest 24h trading volume
    top_by_volume = max(currencies, key=lambda c: c["quote"]["USD"]["volume_24h"])
    msg = (
        f"Highest 24h trading volume: {top_by_volume['name']} "
        f"({top_by_volume['symbol']}) — ${top_by_volume['quote']['USD']['volume_24h']:.2f}"
    )
    print(msg)
    report["highest_volume"].append(msg)

    # 2. Top 10 gainers and top 10 losers by 24h percentage change
    sorted_by_change = sorted(
        currencies, key=lambda c: c["quote"]["USD"]["percent_change_24h"], reverse=True
    )
    print("\nTop gainers (24h):")
    for currency in sorted_by_change[:10]:
        line = (
            f"{currency['name']} ({currency['symbol']}): "
            f"{currency['quote']['USD']['percent_change_24h']:.2f}%"
        )
        print(line)
        report["top_gainers"].append(line)

    print("\nTop losers (24h):")
    for currency in sorted_by_change[-10:]:
        line = (
            f"{currency['name']} ({currency['symbol']}): "
            f"{currency['quote']['USD']['percent_change_24h']:.2f}%"
        )
        print(line)
        report["top_losers"].append(line)

    # 3. Cost of buying one unit of each of the top N currencies by market rank
    top_n_prices = [c["quote"]["USD"]["price"] for c in currencies[:TOP_N_FOR_COST_SIMULATION]]
    total_cost = sum(top_n_prices)
    msg = f"Cost to buy 1 unit of each of the top {TOP_N_FOR_COST_SIMULATION} coins: ${total_cost:.2f}"
    print(f"\n{msg}")
    report["cost_top_20"].append(msg)

    # 4. Cost of buying one unit of each currency above a volume threshold
    high_volume_prices = [
        c["quote"]["USD"]["price"]
        for c in currencies
        if c["quote"]["USD"]["volume_24h"] > VOLUME_THRESHOLD_USD
    ]
    total_high_volume_cost = sum(high_volume_prices)
    msg = (
        f"Cost to buy 1 unit of each coin with 24h volume above "
        f"${VOLUME_THRESHOLD_USD:,.0f}: ${total_high_volume_cost:.2f}"
    )
    print(msg)
    report["cost_high_volume"].append(msg)

    # 5. Simulated daily profit/loss % from holding 1 unit of each top-N coin
    top_n = currencies[:TOP_N_FOR_COST_SIMULATION]
    prices = [c["quote"]["USD"]["price"] for c in top_n]
    changes = [
        c["quote"]["USD"]["price"] * c["quote"]["USD"]["percent_change_24h"] / 100
        for c in top_n
    ]
    profit_pct = (sum(changes) / sum(prices)) * 100
    msg = (
        f"Simulated daily P/L holding 1 unit of each of the top "
        f"{TOP_N_FOR_COST_SIMULATION} coins: {profit_pct:.4f}%"
    )
    print(msg)
    report["daily_profit_loss_pct"].append(msg)

    return report


def save_report(report):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filename = f"report_{datetime.today().strftime('%Y-%m-%d')}.json"
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, "w") as file:
        json.dump(report, file, indent=4)
    print(f"\nReport saved to: {filepath}")


def main():
    client = CoinMarketCapClient(API_KEY)
    while True:
        currencies = client.fetch_latest_listings()
        report = build_report(currencies)
        save_report(report)
        time.sleep(RUN_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
