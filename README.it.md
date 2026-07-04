# Crypto Report

🇬🇧 [Read in English](README.md)

Script Python per il recupero automatico e l'analisi dei dati delle top 100 criptovalute tramite API CoinMarketCap. Il report viene generato e salvato ogni 24 ore in formato JSON.

## Funzionalità
- Connessione all'API CoinMarketCap (dati in tempo reale)
- Identificazione della crypto con volume maggiore nelle ultime 24h
- Classifica delle top 10 migliori e peggiori per variazione %
- Calcolo del costo per acquistare una unità di ciascuna delle prime 20 crypto
- Calcolo del costo per acquistare una unità di ogni crypto sopra una soglia di volume
- Simulazione della percentuale di guadagno/perdita giornaliera
- Salvataggio automatico del report in formato JSON con data

## Tecnologie utilizzate
- Python 3
- `requests` — chiamate API REST
- `python-dotenv` — caricamento della chiave API da un file `.env` locale
- CoinMarketCap Pro API

## Configurazione

1. Clona il repository e installa le dipendenze:
   ```bash
   pip install -r requirements.txt
   ```
2. Ottieni una chiave API gratuita da [CoinMarketCap](https://coinmarketcap.com/api/).
3. Copia `.env.example` in `.env` e inserisci la tua chiave:
   ```bash
   cp .env.example .env
   ```
   ```
   CMC_API_KEY=la_tua_chiave_api
   ```
4. Avvia lo script:
   ```bash
   python crypto_report.py
   ```

Lo script resta in esecuzione continua, generando un nuovo report nella cartella `reports/` ogni 24 ore (es. `reports/report_2026-07-04.json`).

## Nota di sicurezza

La chiave API **non è mai** scritta direttamente nel codice: viene caricata da un file `.env` locale, escluso dal controllo di versione tramite `.gitignore`. Non caricare mai la tua chiave API reale su un repository pubblico.

## Scopo

Progetto personale realizzato per approfondire l'uso di API finanziarie in Python e l'analisi automatizzata di dati di mercato.
