<div align="center">

# 💱 Currency Converter

**Two implementations, one idea — from a C console program to an API-connected Python desktop application.**

![C](https://img.shields.io/badge/C-Console-5C6BC0?style=flat-square&logo=c&logoColor=white)
![Python](https://img.shields.io/badge/Python-Tkinter-9575CD?style=flat-square&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-7653A6?style=flat-square&logo=pandas&logoColor=white)
![Tests](https://img.shields.io/badge/Local%20tests-18%20passed-2E7D32?style=flat-square)

[Overview](#overview) · [C version](#c-version) · [Python version](#python-version) · [Testing](#testing)

</div>

## Overview

This repository brings together two academic currency converter projects from Programming in C and Python Programming. The C version demonstrates foundational programming using fixed exchange rates. The Python version extends the same concept with a graphical interface, an exchange-rate API, conversion history, visualization and CSV export.

| Feature | C version | Python version |
|---|---|---|
| Interface | Terminal menu | Tkinter desktop GUI |
| Rates | Fixed educational rates | Latest published API rates or explicit offline demo |
| Currencies | USD, EUR, INR | USD, EUR, GBP, INR |
| History | Terminal output | Pandas DataFrame |
| Visualization | — | Matplotlib conversion-activity chart |
| Export | — | CSV |
| Dependencies | C standard library | Pandas, Matplotlib, Tkinter |

The exchange rates are indicative educational values or published reference data. They are not guaranteed transaction prices, and the application does not execute financial transactions.

## C version

The console-based program demonstrates loops, conditionals, switch-case, constants, standard input/output and basic arithmetic. The original three conversion options remain unchanged:

- USD → INR
- EUR → INR
- INR → USD

The historical fixed rates are **1 USD = 83 INR** and **1 EUR = 90 INR** (sample values from the original assignment, not current rates). Input validation rejects invalid choices, negative/non-finite amounts and non-numeric input. EOF exits cleanly.

### Original project output

<p align="center">
  <img src="docs/screenshots/c-original-output.png" alt="Original C report terminal showing the conversion menu and 100 USD converted to 8300 INR" width="680">
</p>

*Terminal screenshot excerpt from the original project report.*

### Run the C program

Install GCC (for example via MinGW-w64 on Windows or GCC on Linux). From the repository root:

```bash
gcc -std=c11 -Wall -Wextra c/currency_converter.c -o currency_converter
./currency_converter
```

On Windows PowerShell, use:

```powershell
gcc -std=c11 -Wall -Wextra c/currency_converter.c -o currency_converter.exe
.\currency_converter.exe
```

### Verified fixed-rate examples

| Conversion | Input | Expected output | Actual output |
|---|---:|---:|---:|
| USD → INR | 100 USD | 8300.00 INR | 8300.00 INR |
| EUR → INR | 50 EUR | 4500.00 INR | 4500.00 INR |
| INR → USD | 830 INR | 10.00 USD | 10.00 USD |

[View freshly generated console output](docs/example-output/c-run.txt).

## Python version

The smart converter builds on the original Python source with a Tkinter interface, API-backed conversion, currency swapping, session history, and a Matplotlib chart. The packaged version adds clearer validation, network timeout handling, in-memory rate caching, background rate lookup, an explicit offline mode, and CSV export.

### Original academic version — screenshots

<p align="center">
  <img src="docs/screenshots/python-original-conversion.png" alt="Original Tkinter currency converter showing a USD-to-INR conversion" width="830">
</p>

<p align="center">
  <img src="docs/screenshots/python-original-history.png" alt="Original Tkinter currency converter showing the recorded conversion history" width="830">
</p>

*These are authentic screenshots from the original submitted report. [View the original empty GUI.](docs/screenshots/python-original-gui.png) The packaged GUI has a refreshed lavender layout and additional controls, so its appearance differs.*

### Features

- **Currency conversion:** choose an amount, source and target currency.
- **API mode:** fetches the provider's latest published reference rates; no API key needed.
- **Demo mode:** works without Internet using clearly labeled fixed sample rates (USD 83, EUR 90, GBP 105 INR).
- **Swap currencies:** switch the source and target with one click.
- **Conversion history:** tracks amount, pair, result, rate, source mode and timestamps in a Pandas DataFrame.
- **CSV export:** save your session history locally when needed.
- **Conversion activity:** use Matplotlib to compare the number of conversions per currency pair, rather than mixing unlike monetary amounts.

<p align="center">
  <img src="docs/screenshots/python-demo-activity.png" alt="Matplotlib chart of five offline demo conversions: USD to INR twice and three other currency pairs once each" width="680">
</p>

*Freshly generated example chart using five explicit demo conversions; not exchange-rate market data.*

### Run the Python program

Install Python 3.10+ with Tkinter support. Tkinter is generally included in the official Windows Python installer. On Ubuntu/Debian, install `python3-tk` if needed.

From the repository root:

```bash
python -m pip install -r python/requirements.txt
python python/app.py
```

Choose currencies, enter an amount and click **Convert**. Internet access is required for API mode. Select **Offline demo (fixed sample rates)** for offline practice. There is no automatic substitution of sample rates when the API fails.

### Rate data

The original Python source used an older ExchangeRate-API endpoint. The packaged version uses the provider's documented no-key open endpoint:

```text
https://open.er-api.com/v6/latest/USD
```

The API publishes refreshed rates daily, not tick-by-tick trading prices. The application uses the returned update timestamp and caches responses by base currency until the next scheduled update. Only currency codes are sent to the rate endpoint; conversion amounts and history stay on the local machine unless the user exports a file.

[Rates By Exchange Rate API](https://www.exchangerate-api.com) · [API documentation](https://www.exchangerate-api.com/docs/free)

The original implementation uses session-only Pandas history; the broader report discussed database storage, but MongoDB was not present in the supplied Python source. This repository does not claim MongoDB integration. History can be exported manually as CSV.

## Testing

Run the test suite from the repository root with Python dependencies and GCC installed:

```bash
python -m unittest discover -s tests -v
```

**Local result: 18 test methods passed.**

The tests cover all three C conversion examples, invalid inputs, EOF, fixed-rate Python conversions, decimal rounding, same-currency conversion, API response validation, caching, simulated network failure, CSV export, chart rendering and safe GUI import.

Network responses are mocked, and the chart was rendered headlessly. The updated Tkinter window and actual remote API requests were not exercised in the headless verification environment. [View Python demo output](docs/example-output/python-demo.txt).

## Repository structure

```text
currency-converter/
├── c/
│   └── currency_converter.c
├── python/
│   ├── app.py
│   ├── converter.py
│   ├── history.py
│   └── requirements.txt
├── tests/
│   └── test_currency.py
├── docs/
│   ├── example-output/
│   └── screenshots/
├── .gitignore
└── README.md
```

## Academic context

B.Tech Computer Science and Engineering · UPES

The Python coursework was collaborative; this repository is a portfolio presentation of the supplied implementations, not a claim of sole authorship. The original projects demonstrate a progression from procedural C programming to Python GUI development, API integration and data analysis. The repository organizes the supplied source programs, preserves original report screenshots, and incorporates explicitly documented improvements for maintainability and safe input handling.

---

<div align="center">

**Triyasha Varshney**

[GitHub](https://github.com/Triyasha27314)

</div>
