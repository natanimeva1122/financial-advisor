import io
import pandas as pd
import pdfplumber
from datetime import date

# Different banks use different column names — map them all to our standard names
COLUMN_ALIASES = {
    "date": ["Date", "Transaction Date", "Posted Date", "VALUE DATE", "Trans Date"],
    "description": ["Description", "Merchant", "Payee", "Details", "Memo", "Narrative"],
    "amount": ["Amount", "Debit", "Credit", "Transaction Amount", "Value"],
}


def normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Rename any recognised column alias to our standard name."""
    rename_map = {}
    for target, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in df.columns:
                rename_map[alias] = target
                break
    return df.rename(columns=rename_map)


def clean_amount(series: pd.Series) -> pd.Series:
    """Strip currency symbols and commas, then coerce to float."""
    return pd.to_numeric(
        series.astype(str)
            .str.replace(",", "", regex=False)
            .str.replace("$", "", regex=False)
            .str.replace("£", "", regex=False)
            .str.replace("€", "", regex=False)
            .str.strip(),
        errors="coerce",
    )


def parse_csv(file_bytes: bytes) -> list[dict]:
    """Parse a CSV bank statement into a list of transaction dicts."""
    df = pd.read_csv(io.BytesIO(file_bytes))
    df = normalise_columns(df)

    if "date" not in df.columns or "amount" not in df.columns:
        raise ValueError("Could not find required columns (date, amount) in CSV")

    df["date"] = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
    df["amount"] = clean_amount(df["amount"])
    df = df.dropna(subset=["date", "amount"])

    # description may be missing — default to empty string
    if "description" not in df.columns:
        df["description"] = ""

    return df[["date", "description", "amount"]].assign(
        date=lambda x: x["date"].dt.date
    ).to_dict(orient="records")


def parse_pdf(file_bytes: bytes) -> list[dict]:
    """Extract transaction tables from a PDF bank statement."""
    rows = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                if not table or len(table) < 2:
                    continue
                # First row is usually the header
                df = pd.DataFrame(table[1:], columns=table[0])
                df = normalise_columns(df)
                if "date" not in df.columns or "amount" not in df.columns:
                    continue
                df["date"] = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
                df["amount"] = clean_amount(df["amount"])
                df = df.dropna(subset=["date", "amount"])
                if "description" not in df.columns:
                    df["description"] = ""
                rows.extend(
                    df[["date", "description", "amount"]].assign(
                        date=lambda x: x["date"].dt.date
                    ).to_dict(orient="records")
                )
    return rows


def generate_sample_transactions() -> list[dict]:
    """Return 30 realistic sample transactions for the demo account."""
    from datetime import date, timedelta
    import random

    samples = [
        ("RENT PAYMENT - LANDLORD INC", -1200, "Rent"),
        ("WHOLE FOODS MARKET #421", -87.43, "Food"),
        ("NETFLIX.COM", -22.99, "Subscriptions"),
        ("UBER TRIP", -18.50, "Transport"),
        ("SALARY DEPOSIT - TECHCORP", 4500, "Income"),
        ("AMAZON PURCHASE", -289.95, "Shopping"),
        ("STARBUCKS #1043", -7.80, "Food"),
        ("SPOTIFY PREMIUM", -11.99, "Subscriptions"),
        ("UBER EATS ORDER", -34.20, "Food"),
        ("CVS PHARMACY #881", -23.45, "Health"),
        ("MCDONALDS #0204", -12.30, "Food"),
        ("WHOLE FOODS MARKET #422", -64.11, "Food"),
        ("LYFT RIDE", -22.10, "Transport"),
        ("ZARA ONLINE STORE", -78.00, "Shopping"),
        ("AMAZON PRIME ANNUAL", -139.00, "Subscriptions"),
        ("ELECTRIC BILL - EVERSOURCE", -94.20, "Utilities"),
        ("STARBUCKS #2210", -6.50, "Food"),
        ("GOOGLE ONE STORAGE", -2.99, "Subscriptions"),
        ("TRADER JOES #089", -54.30, "Food"),
        ("UBER TRIP #3", -31.00, "Transport"),
        ("TARGET STORE #0492", -112.40, "Shopping"),
        ("DOCTOR VISIT COPAY", -40.00, "Health"),
        ("MYSTERY CHARGE XZ99", -499.00, "Other"),  # anomaly
        ("DUPLICATE CHARGE - NETFLIX", -22.99, "Subscriptions"),  # anomaly
        ("CHIPOTLE MEXICAN GRILL", -14.75, "Food"),
        ("GAS STATION - SHELL", -62.00, "Transport"),
        ("APPLE.COM/BILL", -14.99, "Subscriptions"),
        ("INTERNET BILL - COMCAST", -79.99, "Utilities"),
        ("PHARMACY - WALGREENS", -18.90, "Health"),
        ("FREELANCE PAYMENT", 850.00, "Income"),
    ]

    base = date.today().replace(day=1)
    result = []
    for i, (desc, amt, _) in enumerate(samples):
        result.append({
            "date": base + timedelta(days=i),
            "description": desc,
            "amount": amt,
        })
    return result
