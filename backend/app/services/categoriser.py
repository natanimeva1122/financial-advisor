"""
Transaction categorisation using TF-IDF + Logistic Regression.
Trained on merchant name keywords — no GPU required.
"""
import os
import joblib
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

MODEL_PATH = Path(__file__).parent / "categoriser.pkl"

CATEGORIES = [
    "Food", "Transport", "Rent", "Utilities", "Entertainment",
    "Health", "Shopping", "Subscriptions", "Income", "Other"
]

# Training data — merchant name → category
# Add more examples for better accuracy
TRAINING_DATA = [
    # Food
    ("WHOLE FOODS", "Food"), ("TRADER JOES", "Food"), ("KROGER", "Food"),
    ("SAFEWAY", "Food"), ("STARBUCKS", "Food"), ("MCDONALDS", "Food"),
    ("SUBWAY", "Food"), ("CHIPOTLE", "Food"), ("DOMINOS", "Food"),
    ("PIZZA HUT", "Food"), ("KFC", "Food"), ("BURGER KING", "Food"),
    ("PANERA", "Food"), ("DUNKIN", "Food"), ("CHICK FIL A", "Food"),
    ("UBER EATS", "Food"), ("DOORDASH", "Food"), ("GRUBHUB", "Food"),
    ("INSTACART", "Food"), ("WEGMANS", "Food"), ("ALDI", "Food"),
    ("WALMART GROCERY", "Food"), ("COSTCO FOOD", "Food"),

    # Transport
    ("UBER", "Transport"), ("LYFT", "Transport"), ("BOLT", "Transport"),
    ("GAS STATION", "Transport"), ("SHELL", "Transport"), ("EXXON", "Transport"),
    ("BP GAS", "Transport"), ("CHEVRON", "Transport"), ("SUNOCO", "Transport"),
    ("MTA", "Transport"), ("METRO", "Transport"), ("BUS TICKET", "Transport"),
    ("AMTRAK", "Transport"), ("PARKING", "Transport"), ("TOLLS", "Transport"),

    # Rent / Housing
    ("RENT PAYMENT", "Rent"), ("LANDLORD", "Rent"), ("APARTMENT", "Rent"),
    ("PROPERTY MANAGEMENT", "Rent"), ("LEASE PAYMENT", "Rent"),

    # Utilities
    ("ELECTRIC BILL", "Utilities"), ("GAS BILL", "Utilities"),
    ("WATER BILL", "Utilities"), ("EVERSOURCE", "Utilities"),
    ("COMCAST", "Utilities"), ("AT&T", "Utilities"), ("VERIZON", "Utilities"),
    ("INTERNET BILL", "Utilities"), ("SPECTRUM", "Utilities"),
    ("PG&E", "Utilities"), ("CON EDISON", "Utilities"),

    # Subscriptions
    ("NETFLIX", "Subscriptions"), ("SPOTIFY", "Subscriptions"),
    ("AMAZON PRIME", "Subscriptions"), ("DISNEY PLUS", "Subscriptions"),
    ("HULU", "Subscriptions"), ("HBO MAX", "Subscriptions"),
    ("APPLE", "Subscriptions"), ("GOOGLE ONE", "Subscriptions"),
    ("YOUTUBE PREMIUM", "Subscriptions"), ("MICROSOFT 365", "Subscriptions"),
    ("DROPBOX", "Subscriptions"), ("ADOBE", "Subscriptions"),

    # Shopping
    ("AMAZON", "Shopping"), ("WALMART", "Shopping"), ("TARGET", "Shopping"),
    ("ZARA", "Shopping"), ("H&M", "Shopping"), ("NIKE", "Shopping"),
    ("ADIDAS", "Shopping"), ("UNIQLO", "Shopping"), ("SHEIN", "Shopping"),
    ("EBAY", "Shopping"), ("ETSY", "Shopping"), ("BEST BUY", "Shopping"),
    ("HOME DEPOT", "Shopping"), ("IKEA", "Shopping"), ("COSTCO", "Shopping"),

    # Health
    ("PHARMACY", "Health"), ("WALGREENS", "Health"), ("CVS", "Health"),
    ("DOCTOR", "Health"), ("HOSPITAL", "Health"), ("DENTAL", "Health"),
    ("GYM", "Health"), ("FITNESS", "Health"), ("MEDICAL", "Health"),
    ("URGENT CARE", "Health"), ("OPTOMETRIST", "Health"),

    # Entertainment
    ("CINEMA", "Entertainment"), ("MOVIE", "Entertainment"),
    ("CONCERT", "Entertainment"), ("TICKETMASTER", "Entertainment"),
    ("STEAM", "Entertainment"), ("PLAYSTATION", "Entertainment"),
    ("XBOX", "Entertainment"), ("NINTENDO", "Entertainment"),

    # Income
    ("SALARY", "Income"), ("PAYROLL", "Income"), ("DIRECT DEPOSIT", "Income"),
    ("FREELANCE", "Income"), ("PAYMENT RECEIVED", "Income"),
    ("REFUND", "Income"), ("TRANSFER IN", "Income"),

    # Other
    ("MYSTERY CHARGE", "Other"), ("UNKNOWN", "Other"), ("MISC", "Other"),
]


def train_model() -> Pipeline:
    descriptions, labels = zip(*TRAINING_DATA)
    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True, max_features=5000)),
        ("clf", LogisticRegression(max_iter=1000, C=5.0)),
    ])
    model.fit(descriptions, labels)
    joblib.dump(model, MODEL_PATH)
    return model


def _load_model() -> Pipeline:
    if not MODEL_PATH.exists():
        return train_model()
    return joblib.load(MODEL_PATH)


def predict_category(description: str) -> str:
    """Predict a category for a transaction description."""
    model = _load_model()
    return model.predict([description.upper()])[0]


def predict_batch(descriptions: list[str]) -> list[str]:
    """Predict categories for a list of descriptions at once (faster)."""
    model = _load_model()
    return list(model.predict([d.upper() for d in descriptions]))


# Train on import so the model is ready immediately
if not MODEL_PATH.exists():
    train_model()
