# Crypto Report

[![Offline tests](https://github.com/vincenzogautieri/crypto-report/actions/workflows/test.yml/badge.svg)](https://github.com/vincenzogautieri/crypto-report/actions/workflows/test.yml)

**Acquisizione, analisi e reportistica automatizzata dei dati sulle criptovalute con Python e API REST.**

[Read in English](README.md) · [Changelog](CHANGELOG.md)

Progetto didattico e di portfolio che recupera fino a 100 criptovalute da CoinMarketCap, valida i dati di mercato e genera report JSON strutturati. Dimostra competenze di integrazione API, qualità dei dati, calcolo finanziario e automazione, con sviluppo e test assistiti dall'intelligenza artificiale.

## Funzionalità

- Acquisizione delle criptovalute ordinate per capitalizzazione tramite API CoinMarketCap v3 (USD).
- Individuazione del maggiore volume nelle 24 ore e fino a 10 variazioni positive e 10 negative.
- Calcolo del costo di una unità di ciascuno dei primi N asset validi e degli asset sopra una soglia di volume.
- Stima del rendimento a 24 ore del paniere attuale tramite ricostruzione dei prezzi precedenti.
- Validazione dei record, esclusione dei duplicati e dei valori non validi, conteggio degli scarti.
- Modalità offline con 100 asset sintetici, API pubblica senza chiave e API autenticata.
- Report JSON con timestamp UTC univoci; esecuzione singola o ripetuta finché il processo resta attivo.
- Test automatici e workflow GitHub Actions incluso.

## Avvio rapido (anche in GitHub Codespaces)

Python 3.12 è configurato nella CI; Python 3.14 è stato collaudato in Codespaces. La demo non richiede una chiave API.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python crypto_report.py --mode demo
```

Risultato atteso: `valid 100/100 | basket return -19.0346%` (dati sintetici, non rendimento di mercato). Il report è salvato in `reports/`.

## Dati reali

```bash
python crypto_report.py --mode keyless
```

Per l'API autenticata configura `CMC_API_KEY` come secret di Codespaces, variabile d'ambiente oppure in un file `.env` locale copiato da `.env.example`, quindi esegui:

```bash
python crypto_report.py --mode live
```

Non pubblicare mai credenziali. Accesso e quote dipendono dal servizio e dal piano CoinMarketCap. Consulta la [documentazione API](https://coinmarketcap.com/api/documentation/).

### Esempi di configurazione

```bash
python crypto_report.py --mode demo --top-n 10 --volume-threshold 100000000 --output reports
python crypto_report.py --mode demo --interval 86400
python crypto_report.py --help
```

L'intervallo predefinito è zero (esecuzione singola); se diverso da zero deve essere almeno 60 secondi. Codespaces non è un hosting permanente.

## Architettura e metodologia

```text
API CoinMarketCap / dati sintetici
             |
             v
     Validazione e normalizzazione
             |
             v
     Analisi e calcolo finanziario
             |
             v
       Report JSON con timestamp
```

Il paniere contiene una unità di ciascuno dei primi N asset validi ordinati per rank. Prezzo precedente stimato = prezzo attuale / (1 + variazione percentuale a 24h / 100). Rendimento (%) = 100 × (somma prezzi attuali / somma prezzi precedenti stimati − 1).

Non è un backtest storico, un paniere equi-ponderato per capitale, un segnale di trading o un profitto realizzato. Non comprende commissioni, slippage e ribilanciamento. I record esclusi possono modificare la composizione del paniere. Il JSON include fonte, timestamp UTC, conteggi, classifiche, `basket` e `high_volume`.

| File | Funzione |
| --- | --- |
| `crypto_report.py` | CLI, API, validazione, analisi ed esportazione |
| `tests/test_report.py` | Test unitari e integrazioni simulate |
| `.github/workflows/test.yml` | Integrazione continua offline |
| `requirements.txt` | Dipendenze requests e python-dotenv |
| `.env.example` | Modello per le credenziali |

## Collaudo — 1 dicembre 2026

| Verifica | Esito |
| --- | --- |
| 16 test automatici | Superati in GitHub Codespaces (Python 3.14) |
| Demo offline | Superata — 100/100 record sintetici |
| API v3 pubblica reale | Superata — 100/100 record reali accettati |
| API autenticata | Test simulati; collaudo reale da effettuare |
| GitHub Actions | Workflow presente; verificare l'esito nella scheda Actions |

In Codespaces è stato osservato un HTTP 429 temporaneo, seguito da una richiesta pubblica riuscita. Gli errori HTTP vengono segnalati senza registrare credenziali; i tentativi automatici dopo rate limiting non sono ancora implementati. Le dipendenze non sono bloccate a versioni precise e non è stato svolto un audit indipendente di sicurezza.

## Finalità, licenze e sicurezza

Progetto per apprendimento, ricerca e portfolio; non costituisce consulenza finanziaria né un sistema di trading in produzione. I dati reali sono soggetti alle condizioni CoinMarketCap: verificare i diritti prima della ridistribuzione o dell'uso commerciale. Report generati e credenziali locali sono esclusi da Git per impostazione predefinita. Il repository non concede esplicitamente una licenza open source; la visibilità pubblica non implica un diritto illimitato di riutilizzo.
