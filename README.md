# PDF Reader Agent

A simple Python agent that reads text from PDF files using `pypdf`.

## Setup

```bash
python -m pip install -r requirements.txt
```

## Usage

```bash
python pdf_reader_agent.py path/to/document.pdf
```

Options:

- `--metadata`: print PDF metadata only
- `--pages 1,3-4`: read only selected pages
- `--quiet`: suppress informational output and print only extracted text

---

# Zerodha Kite Cloud Trading Bot

A cloud-friendly Python trading bot for Zerodha Kite Connect built for Google Cloud Run.

## Features

- Connects to Zerodha Kite Connect using environment-configured API credentials
- Includes a sample quantitative moving-average crossover strategy
- Converts signals into live market orders for Indian stocks
- Enforces position sizing, stop-loss, and take-profit management
- Provides a simple console dashboard via process logs
- Deployable to GCP Cloud Run with a Docker container

## Install

```bash
python -m pip install -r requirements.txt
```

## Local configuration

Copy the example environment file and set your values:

```bash
cp kite_bot_config.example.env .env
```

Then export the values for local testing or use a tool like `direnv`.

## Required environment variables

- `KITE_API_KEY`
- `KITE_API_SECRET`
- `KITE_ACCESS_TOKEN`
- `KITE_USER_ID`
- `TRADING_SYMBOL`
- `TRADING_EXCHANGE`
- `GCP_PROJECT`

Optional customization:

- `TRADING_INSTRUMENT_TOKEN`
- `RISK_PER_TRADE`
- `MAX_POSITION_SIZE`
- `STOP_LOSS_PERCENT`
- `TAKE_PROFIT_PERCENT`
- `RUN_INTERVAL_SECONDS`
- `LOG_LEVEL`

## Run locally

```bash
python main.py
```

## Build Docker image

```bash
docker build -t kite-trading-bot .
```

## Deploy to GCP Cloud Run

1. Configure GCP Project and enable required APIs.
2. Create secrets in Secret Manager for Kite credentials.
3. Run `bash gcp/deploy.sh`.

## GCP deployment notes

- The deployment script uses Cloud Build to build the container image
- Secrets are wired into Cloud Run via `--set-secrets`
- Logs and the console dashboard output are available in Cloud Run logs

## Handover notes

- Use `gcloud logs read` or Cloud Run logs viewer to monitor the bot
- Refresh `KITE_ACCESS_TOKEN` as required by Zerodha Kite Connect
- The sample strategy is intentionally simple; extend `strategy.py` for real production logic
