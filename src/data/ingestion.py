"""Download, clean, and save daily stock data in data/."""

from argparse import ArgumentParser
from pathlib import Path
import re  #library used to removes punctuation and spaces from ticker name
import sys #library which gives acess to settings for running python program
from tempfile import NamedTemporaryFile  #library used to create a temporary file

import pandas as pd
import yfinance as yf  #library used to download stock data from Yahoo Finance

if not __package__: #checks wheter you launched ingestion.py directly as a file
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.config import DATA_DIR, OHLCV, TRAINING_LEN

DATASET_DIR = DATA_DIR


def csv_output_path(filename: str) -> Path:
    """Return a CSV path inside the data folder."""
    name = Path(filename) #turns filename into a Path so python can inspect it's parts
    if name.name != filename or name.suffix.lower() != ".csv": #.name takes last part of a path ../data/foo.csv and comapres the file name
        raise ValueError("Provide a CSV filename without a directory")

    destination = DATASET_DIR / name
    if destination.resolve().parent != DATASET_DIR.resolve(): #the destination file must be inside the data folder to prevent python from running commands outside the intended directory  
        raise ValueError("CSV destination must stay inside the data folder")
    return destination


def resolve_ticker(company_or_ticker: str) -> str:
    """Find an unambiguous Yahoo Finance equity ticker."""
    query = company_or_ticker.strip()
    if not query:
        raise ValueError("Enter a company name or ticker")

    quotes = yf.Search(query, max_results=10, news_count=0, lists_count=0).quotes
    equities = [quote for quote in quotes if quote.get("quoteType") == "EQUITY" and quote.get("symbol")]
    for quote in equities:
        if quote["symbol"].casefold() == query.casefold():
            return quote["symbol"]

    normalized = re.sub(r"[^a-z0-9]", "", query.casefold())
    names = {normalized}
    if normalized == "spacex":
        names.add("spaceexplorationtechnologies")
    company_names = {
        name + suffix
        for name in names
        for suffix in ("", "inc", "corp", "corporation", "ltd", "limited", "plc")
    }

    matches = {
        quote["symbol"]
        for quote in equities
        if any(
            re.sub(r"[^a-z0-9]", "", (quote.get(field) or "").casefold()) in company_names
            for field in ("shortname", "longname")
        )
    }
    if len(matches) == 1:
        return matches.pop()

    # Prefer a single ticker without an exchange suffix for a company-name search.
    unqualified = {symbol for symbol in matches if "." not in symbol}
    if len(unqualified) == 1:
        return unqualified.pop()

    if matches:
        choices = ", ".join(sorted(matches))
        raise ValueError(f"Multiple tickers match {query!r}. Enter an exact ticker: {choices}")
    raise ValueError(f"No matching listed stock found for {query!r}")


def download_ohlcv(ticker: str) -> pd.DataFrame:
    """Download daily OHLCV data with enough history for 60 trading days."""
    return yf.download(
        ticker,
        period="6mo",
        interval="1d",
        auto_adjust=False,
        multi_level_index=False,
        progress=False,
    )


def clean_ohlcv(history: pd.DataFrame) -> pd.DataFrame:
    """Clean bars and fill missing values using medians from earlier dates."""
    prices = ["Open", "High", "Low", "Close"]
    bars = history[OHLCV].apply(pd.to_numeric, errors="coerce")
    bars.index = pd.DatetimeIndex(bars.index).tz_localize(None).normalize()
    bars = bars.replace([float("inf"), float("-inf")], float("nan"))
    bars[prices] = bars[prices].where(bars[prices] > 0)
    volume = bars["Volume"]
    bars["Volume"] = volume.where((volume >= 0) & (volume % 1 == 0))

    # Keep observed trading dates with some price data and reject inconsistent prices.
    observed_min = bars[["Open", "Close"]].min(axis=1)
    observed_max = bars[["Open", "Close"]].max(axis=1)
    invalid_range = (
        (bars["Low"] > bars["High"])
        | (observed_min < bars["Low"])
        | (observed_max > bars["High"])
    )
    bars = bars.loc[bars.index.notna() & bars[prices].notna().any(axis=1) & ~invalid_range]
    bars = bars.loc[~bars.index.duplicated(keep="last")].sort_index()

    medians = bars.expanding().median().shift(1)
    medians["Volume"] = medians["Volume"].round()
    filled = bars.fillna(medians)

    # Keep estimated prices consistent with the observed prices for that day.
    for column in ("Open", "Close"):
        estimate = filled[column].clip(lower=bars["Low"], upper=bars["High"])
        filled[column] = bars[column].fillna(estimate)
    low_ceiling = filled[["Open", "Close", "High"]].min(axis=1)
    high_floor = filled[["Open", "Close", "Low"]].max(axis=1)
    filled["Low"] = bars["Low"].fillna(filled["Low"].clip(upper=low_ceiling))
    filled["High"] = bars["High"].fillna(filled["High"].clip(lower=high_floor))
    return filled.dropna()


def calculate_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """Calculate Wilder's RSI from closing prices in trading-date order."""
    if period < 1:
        raise ValueError("RSI period must be at least one")

    rsi = pd.Series(float("nan"), index=close.index, dtype="float64")
    if len(close) <= period:
        return rsi

    change = close.diff()
    gains = change.clip(lower=0)
    losses = (-change).clip(lower=0)
    average_gain = gains.iloc[1:period + 1].mean()
    average_loss = losses.iloc[1:period + 1].mean()

    for row in range(period, len(close)):
        if row > period:
            average_gain = (average_gain * (period - 1) + gains.iat[row]) / period
            average_loss = (average_loss * (period - 1) + losses.iat[row]) / period
        total = average_gain + average_loss
        rsi.iat[row] = 50.0 if total == 0 else 100.0 * average_gain / total

    return rsi


def calculate_macd(close: pd.Series) -> pd.Series:
    """Return the 12-period EMA minus the 26-period EMA of closing prices."""
    fast_ema = close.ewm(span=12, adjust=False).mean()
    slow_ema = close.ewm(span=26, adjust=False).mean()
    return fast_ema - slow_ema


def preprocess_ohlcv(history: pd.DataFrame) -> pd.DataFrame:
    """Clean daily bars and calculate MACD and RSI."""
    bars = clean_ohlcv(history)
    close = bars["Close"]
    bars["MACD"] = calculate_macd(close)
    # Use a neutral RSI until enough price changes are available.
    bars["RSI_14"] = calculate_rsi(close).fillna(50.0)
    return bars


def save_dataset(dataset: pd.DataFrame, output_csv: Path) -> None:
    """Save numbered rows with two-decimal prices and whole-share volumes."""
    formatted = dataset.astype({
        column: "int64" if column == "Volume" else "float64"
        for column in dataset.columns
    }).reset_index(names="Date")
    formatted.insert(0, "Index", range(1, len(formatted) + 1))
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    # Save the merged history only after the full CSV has been written.
    temporary_path = None
    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=output_csv.parent,
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            formatted.to_csv(
                temporary_file, index=False, date_format="%Y-%m-%d", float_format="%.2f",
            )
        temporary_path.replace(output_csv)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def ingest_stock(company: str) -> tuple[str, Path, int]:
    """Resolve a ticker, download daily OHLCV bars, and save the CSV dataset."""
    ticker = resolve_ticker(company)
    history = download_ohlcv(ticker)
    if history.empty:
        raise RuntimeError("insufficient data")
    downloaded = clean_ohlcv(history).tail(TRAINING_LEN)
    if len(downloaded) < TRAINING_LEN:
        raise RuntimeError("insufficient data")

    output_csv = csv_output_path(f"{ticker}.csv")
    history_csv = output_csv
    if ticker == "AAPL" and not output_csv.exists():
        history_csv = csv_output_path("aapl_ohlcv.csv")

    if history_csv.exists():
        existing = pd.read_csv(history_csv, index_col="Date")
        existing.index = pd.to_datetime(existing.index, format="%Y-%m-%d")
        new_rows = downloaded.loc[~downloaded.index.isin(existing.index)]
        downloaded = pd.concat([existing[OHLCV], new_rows])

    dataset = preprocess_ohlcv(downloaded)
    save_dataset(dataset, output_csv)
    return ticker, output_csv, len(dataset)


def main(argv: list[str] | None = None) -> None:
    parser = ArgumentParser(description="Download daily prices by company name or ticker.")
    parser.add_argument("company", nargs="?", help="Company name or ticker")
    args = parser.parse_args(argv)

    company = args.company
    if company is None:
        company = input("Which stock you want to check: ")

    try:
        ticker, output_csv, row_count = ingest_stock(company)
    except (ValueError, RuntimeError) as error:
        raise SystemExit(str(error)) from error

    print(f"Saved {row_count} daily {ticker} rows to {output_csv}")


if __name__ == "__main__":
    main()
