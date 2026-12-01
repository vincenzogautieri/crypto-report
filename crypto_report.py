"""Crypto market snapshot — educational research, not a trading strategy."""
import argparse
import json
import logging
import math
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import requests
from dotenv import load_dotenv

URL = 'https://pro-api.coinmarketcap.com/v3/cryptocurrency/listings/latest'
KEYLESS_URL = 'https://pro-api.coinmarketcap.com/public-api/v3/cryptocurrency/listings/latest'


def fetch_latest(api_key=None, keyless=False):
    if not keyless and not api_key:
        raise ValueError('CMC_API_KEY is required for authenticated mode')
    headers = {'Accept': 'application/json'}
    if not keyless:
        headers['X-CMC_PRO_API_KEY'] = api_key
    response = requests.get(KEYLESS_URL if keyless else URL,
                            params={'start': 1, 'limit': 100, 'convert': 'USD', 'sort': 'market_cap'},
                            headers=headers, timeout=(5, 30))
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict):
        raise ValueError('Unexpected API response')
    status = payload.get('status') or {}
    if not isinstance(status, dict):
        raise ValueError('Unexpected API status format')
    code = status.get('error_code', 0)
    if code not in (0, '0', None) or isinstance(code, bool):
        safe_code = str(code) if isinstance(code, (int, str)) and str(code).isascii() and str(code).isdigit() and len(str(code)) <= 10 else 'unknown'
        raise ValueError(f'CoinMarketCap error code {safe_code}')
    if not isinstance(payload.get('data'), list):
        raise ValueError('Unexpected API data format (expected list)')
    return payload['data']


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError('Invalid numeric field')
    return float(value)


def normalize(rows):
    valid, skipped = [], 0
    seen = set()
    for row in rows:
        try:
            quotes = row['quote']
            if isinstance(quotes, list):
                usd = [item for item in quotes if isinstance(item, dict) and item.get('symbol') == 'USD']
                if len(usd) != 1:
                    raise ValueError('Missing or ambiguous USD quote')
                q = usd[0]
            elif isinstance(quotes, dict):
                q = quotes['USD']
            else:
                raise ValueError('Invalid quote format')
            rank, price, volume, change = map(number, (row['cmc_rank'], q['price'], q['volume_24h'], q['percent_change_24h']))
            asset_id = row['id']
            if not isinstance(asset_id, int) or isinstance(asset_id, bool) or asset_id <= 0 or asset_id in seen:
                raise ValueError('Invalid or duplicate ID')
            if rank < 1 or not rank.is_integer() or price <= 0 or volume < 0 or change <= -100:
                raise ValueError('Invalid market fields')
            name, symbol = row['name'], row['symbol']
            if not isinstance(name, str) or not isinstance(symbol, str) or not name.strip() or not symbol.strip():
                raise ValueError('Invalid identity')
            previous = price / (1 + change / 100)
            if not math.isfinite(previous) or previous <= 0:
                raise ValueError('Invalid previous price')
            valid.append({'id': asset_id, 'rank': int(rank), 'name': name, 'symbol': symbol,
                          'price_usd': price, 'volume_24h_usd': volume, 'change_24h_pct': change,
                          'estimated_previous_price_usd': previous})
            seen.add(asset_id)
        except (KeyError, TypeError, ValueError, OverflowError, ZeroDivisionError):
            skipped += 1
    return sorted(valid, key=lambda x: (x['rank'], x['id'])), skipped


def build_report(rows, *, top_n=20, volume_threshold=76_000_000, source='fixture'):
    if top_n < 1 or not math.isfinite(volume_threshold) or volume_threshold < 0:
        raise ValueError('Invalid configuration')
    assets, skipped = normalize(rows)
    if not assets:
        raise ValueError('No valid assets in response')
    top = assets[:top_n]
    current = math.fsum(a['price_usd'] for a in top)
    previous = math.fsum(a['estimated_previous_price_usd'] for a in top)
    high = [a for a in assets if a['volume_24h_usd'] > volume_threshold]
    return {'source': source, 'generated_at_utc': datetime.now(timezone.utc).isoformat(),
            'received_count': len(rows), 'valid_count': len(assets), 'skipped_count': skipped,
            'highest_volume': max(assets, key=lambda a: a['volume_24h_usd']),
            'top_gainers': sorted((a for a in assets if a['change_24h_pct'] > 0), key=lambda a: -a['change_24h_pct'])[:10],
            'top_losers': sorted((a for a in assets if a['change_24h_pct'] < 0), key=lambda a: a['change_24h_pct'])[:10],
            'basket': {'requested_count': top_n, 'actual_count': len(top), 'members': top,
                       'current_value_usd': current, 'estimated_previous_value_usd': previous,
                       'return_24h_pct': (current / previous - 1) * 100,
                       'method': 'one unit per current top-ranked valid asset; not a historical backtest; no costs'},
            'high_volume': {'threshold_usd_exclusive': volume_threshold, 'count': len(high),
                            'one_unit_each_cost_usd': math.fsum(a['price_usd'] for a in high)}}


def fixture():
    return [{'id': i, 'cmc_rank': i, 'name': f'Synthetic asset {i}', 'symbol': f'DEMO{i}',
             'quote': {'USD': {'price': 10+i, 'volume_24h': 80_000_000+i*1000,
                               'percent_change_24h': (i-50)/2}}} for i in range(1,101)]


def save_report(report, directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    stem = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ') + '_' + uuid4().hex[:8]
    path = directory / f'report_{stem}.json'
    with path.open('x', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False, allow_nan=False)
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['demo','live','keyless'], default='demo')
    parser.add_argument('--output', type=Path, default=Path('reports'))
    parser.add_argument('--top-n', type=int, default=20)
    parser.add_argument('--volume-threshold', type=float, default=76_000_000)
    parser.add_argument('--interval', type=int, default=0, help='Seconds between runs; 0 = once, minimum 60 otherwise')
    args = parser.parse_args(argv)
    if args.top_n < 1 or not math.isfinite(args.volume_threshold) or args.volume_threshold < 0 or (args.interval != 0 and args.interval < 60):
        parser.error('Invalid top-n, volume threshold or interval')
    load_dotenv()
    logging.basicConfig(level=logging.INFO, format='%(levelname)s %(message)s')
    if args.mode == 'live' and not os.getenv('CMC_API_KEY'):
        parser.error('Set CMC_API_KEY in environment or .env for live mode')
    while True:
        try:
            rows = fixture() if args.mode == 'demo' else fetch_latest(os.getenv('CMC_API_KEY'), args.mode == 'keyless')
            report = build_report(rows, top_n=args.top_n, volume_threshold=args.volume_threshold, source=args.mode)
            path = save_report(report, args.output)
            logging.info('Saved %s | valid %d/%d | basket return %.4f%%', path, report['valid_count'], report['received_count'], report['basket']['return_24h_pct'])
        except (requests.RequestException, ValueError, OSError, OverflowError) as exc:
            # Report only safe diagnostics, never headers, URLs or response bodies.
            if isinstance(exc, requests.HTTPError):
                status_code = exc.response.status_code if exc.response is not None else 'unknown'
                logging.error('CoinMarketCap HTTP error: %s', status_code)
            elif isinstance(exc, requests.RequestException):
                logging.error('CoinMarketCap request failed: %s', type(exc).__name__)
            elif isinstance(exc, ValueError):
                logging.error('Invalid data or configuration: %s', str(exc) if str(exc).startswith(('CoinMarketCap error code ', 'Unexpected API ', 'No valid assets ', 'Invalid configuration')) else type(exc).__name__)
            else:
                logging.error('Report failed: %s', type(exc).__name__)
            if not args.interval:
                return 1
        if not args.interval:
            return 0
        time.sleep(args.interval)


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(130)
