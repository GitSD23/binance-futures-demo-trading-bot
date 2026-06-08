# Binance Futures Demo Trading Bot

This is a small Python CLI project for placing orders on Binance Futures demo/testnet. It supports market and limit orders for USDT-M futures pairs such as `BTCUSDT`.

I used direct REST API calls instead of an SDK so the request signing, logging, and error handling are visible in the code.

## What it supports

- Market orders
- Limit orders
- Buy and sell sides
- CLI input validation
- Signed Binance Futures API requests
- Request, response, and error logging

## Folder structure

```text
bot/
  client.py
  orders.py
  validators.py
  logging_config.py
cli.py
requirements.txt
.env.example
README.md
```

## Setup

Create API credentials from Binance demo trading API management.

The Futures demo endpoint used by this project is:

```text
https://demo-fapi.binance.com
```

Set the credentials in your terminal before running the bot.

PowerShell:

```powershell
$env:BINANCE_API_KEY="your_api_key"
$env:BINANCE_API_SECRET="your_secret_key"
$env:BINANCE_BASE_URL="https://demo-fapi.binance.com"
```

CMD:

```cmd
set BINANCE_API_KEY=your_api_key
set BINANCE_API_SECRET=your_secret_key
set BINANCE_BASE_URL=https://demo-fapi.binance.com
```

No extra Python packages are needed. The project uses the Python standard library.

## Commands

Market buy:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Market sell:

```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

Limit buy:

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 65000
```

Limit sell:

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 75000
```

## Example output

```text
Order request summary
---------------------
symbol: BTCUSDT
side: BUY
type: MARKET
quantity: 0.001

Order response details
----------------------
orderId: 14486197516
status: FILLED
executedQty: 0.0010
clientOrderId: ...

Success: order submitted to Binance Futures Testnet.
```

## Logs

Logs are saved in:

```text
logs/trading_bot.log
```

The log contains the API request details, Binance response, and errors if something fails.

For this assignment I ran:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 65000
```

## Notes

- This project is for Binance demo/testnet only.
- API keys are read from environment variables.
- Limit orders use `GTC` as `timeInForce`.
- Symbol filters such as minimum quantity and tick size are handled by Binance. If the input does not match Binance rules, the API error is printed and logged.

