import pandas as pd
import numpy as np
import os
import time
import dotenv
import ast
from sqlalchemy.sql import text
from datetime import datetime, timedelta
from typing import Dict, List, Union
from sqlalchemy import create_engine, Engine

# Create an SQLite database
db_engine = create_engine("sqlite:///munder_difflin.db")

# List containing the different kinds of papers 
paper_supplies = [
    # Paper Types (priced per sheet unless specified)
    {"item_name": "A4 paper",                         "category": "paper",        "unit_price": 0.05},
    {"item_name": "Letter-sized paper",              "category": "paper",        "unit_price": 0.06},
    {"item_name": "Cardstock",                        "category": "paper",        "unit_price": 0.15},
    {"item_name": "Colored paper",                    "category": "paper",        "unit_price": 0.10},
    {"item_name": "Glossy paper",                     "category": "paper",        "unit_price": 0.20},
    {"item_name": "Matte paper",                      "category": "paper",        "unit_price": 0.18},
    {"item_name": "Recycled paper",                   "category": "paper",        "unit_price": 0.08},
    {"item_name": "Eco-friendly paper",               "category": "paper",        "unit_price": 0.12},
    {"item_name": "Poster paper",                     "category": "paper",        "unit_price": 0.25},
    {"item_name": "Banner paper",                     "category": "paper",        "unit_price": 0.30},
    {"item_name": "Kraft paper",                      "category": "paper",        "unit_price": 0.10},
    {"item_name": "Construction paper",               "category": "paper",        "unit_price": 0.07},
    {"item_name": "Wrapping paper",                   "category": "paper",        "unit_price": 0.15},
    {"item_name": "Glitter paper",                    "category": "paper",        "unit_price": 0.22},
    {"item_name": "Decorative paper",                 "category": "paper",        "unit_price": 0.18},
    {"item_name": "Letterhead paper",                 "category": "paper",        "unit_price": 0.12},
    {"item_name": "Legal-size paper",                 "category": "paper",        "unit_price": 0.08},
    {"item_name": "Crepe paper",                      "category": "paper",        "unit_price": 0.05},
    {"item_name": "Photo paper",                      "category": "paper",        "unit_price": 0.25},
    {"item_name": "Uncoated paper",                   "category": "paper",        "unit_price": 0.06},
    {"item_name": "Butcher paper",                    "category": "paper",        "unit_price": 0.10},
    {"item_name": "Heavyweight paper",                "category": "paper",        "unit_price": 0.20},
    {"item_name": "Standard copy paper",              "category": "paper",        "unit_price": 0.04},
    {"item_name": "Bright-colored paper",             "category": "paper",        "unit_price": 0.12},
    {"item_name": "Patterned paper",                  "category": "paper",        "unit_price": 0.15},

    # Product Types (priced per unit)
    {"item_name": "Paper plates",                     "category": "product",      "unit_price": 0.10},  # per plate
    {"item_name": "Paper cups",                       "category": "product",      "unit_price": 0.08},  # per cup
    {"item_name": "Paper napkins",                    "category": "product",      "unit_price": 0.02},  # per napkin
    {"item_name": "Disposable cups",                  "category": "product",      "unit_price": 0.10},  # per cup
    {"item_name": "Table covers",                     "category": "product",      "unit_price": 1.50},  # per cover
    {"item_name": "Envelopes",                        "category": "product",      "unit_price": 0.05},  # per envelope
    {"item_name": "Sticky notes",                     "category": "product",      "unit_price": 0.03},  # per sheet
    {"item_name": "Notepads",                         "category": "product",      "unit_price": 2.00},  # per pad
    {"item_name": "Invitation cards",                 "category": "product",      "unit_price": 0.50},  # per card
    {"item_name": "Flyers",                           "category": "product",      "unit_price": 0.15},  # per flyer
    {"item_name": "Party streamers",                  "category": "product",      "unit_price": 0.05},  # per roll
    {"item_name": "Decorative adhesive tape (washi tape)", "category": "product", "unit_price": 0.20},  # per roll
    {"item_name": "Paper party bags",                 "category": "product",      "unit_price": 0.25},  # per bag
    {"item_name": "Name tags with lanyards",          "category": "product",      "unit_price": 0.75},  # per tag
    {"item_name": "Presentation folders",             "category": "product",      "unit_price": 0.50},  # per folder

    # Large-format items (priced per unit)
    {"item_name": "Large poster paper (24x36 inches)", "category": "large_format", "unit_price": 1.00},
    {"item_name": "Rolls of banner paper (36-inch width)", "category": "large_format", "unit_price": 2.50},

    # Specialty papers
    {"item_name": "100 lb cover stock",               "category": "specialty",    "unit_price": 0.50},
    {"item_name": "80 lb text paper",                 "category": "specialty",    "unit_price": 0.40},
    {"item_name": "250 gsm cardstock",                "category": "specialty",    "unit_price": 0.30},
    {"item_name": "220 gsm poster paper",             "category": "specialty",    "unit_price": 0.35},
]

# Given below are some utility functions you can use to implement your multi-agent system

def generate_sample_inventory(paper_supplies: list, coverage: float = 0.4, seed: int = 137) -> pd.DataFrame:
    """
    Generate inventory for exactly a specified percentage of items from the full paper supply list.

    This function randomly selects exactly `coverage` × N items from the `paper_supplies` list,
    and assigns each selected item:
    - a random stock quantity between 200 and 800,
    - a minimum stock level between 50 and 150.

    The random seed ensures reproducibility of selection and stock levels.

    Args:
        paper_supplies (list): A list of dictionaries, each representing a paper item with
                               keys 'item_name', 'category', and 'unit_price'.
        coverage (float, optional): Fraction of items to include in the inventory (default is 0.4, or 40%).
        seed (int, optional): Random seed for reproducibility (default is 137).

    Returns:
        pd.DataFrame: A DataFrame with the selected items and assigned inventory values, including:
                      - item_name
                      - category
                      - unit_price
                      - current_stock
                      - min_stock_level
    """
    # Ensure reproducible random output
    np.random.seed(seed)

    # Calculate number of items to include based on coverage
    num_items = int(len(paper_supplies) * coverage)

    # Randomly select item indices without replacement
    selected_indices = np.random.choice(
        range(len(paper_supplies)),
        size=num_items,
        replace=False
    )

    # Extract selected items from paper_supplies list
    selected_items = [paper_supplies[i] for i in selected_indices]

    # Construct inventory records
    inventory = []
    for item in selected_items:
        inventory.append({
            "item_name": item["item_name"],
            "category": item["category"],
            "unit_price": item["unit_price"],
            "current_stock": np.random.randint(200, 800),  # Realistic stock range
            "min_stock_level": np.random.randint(50, 150)  # Reasonable threshold for reordering
        })

    # Return inventory as a pandas DataFrame
    return pd.DataFrame(inventory)

def init_database(db_engine: Engine, seed: int = 137) -> Engine:    
    """
    Set up the Munder Difflin database with all required tables and initial records.

    This function performs the following tasks:
    - Creates the 'transactions' table for logging stock orders and sales
    - Loads customer inquiries from 'quote_requests.csv' into a 'quote_requests' table
    - Loads previous quotes from 'quotes.csv' into a 'quotes' table, extracting useful metadata
    - Generates a random subset of paper inventory using `generate_sample_inventory`
    - Inserts initial financial records including available cash and starting stock levels

    Args:
        db_engine (Engine): A SQLAlchemy engine connected to the SQLite database.
        seed (int, optional): A random seed used to control reproducibility of inventory stock levels.
                              Default is 137.

    Returns:
        Engine: The same SQLAlchemy engine, after initializing all necessary tables and records.

    Raises:
        Exception: If an error occurs during setup, the exception is printed and raised.
    """
    try:
        # ----------------------------
        # 1. Create an empty 'transactions' table schema
        # ----------------------------
        transactions_schema = pd.DataFrame({
            "id": [],
            "item_name": [],
            "transaction_type": [],  # 'stock_orders' or 'sales'
            "units": [],             # Quantity involved
            "price": [],             # Total price for the transaction
            "transaction_date": [],  # ISO-formatted date
        })
        transactions_schema.to_sql("transactions", db_engine, if_exists="replace", index=False)

        # Set a consistent starting date
        initial_date = datetime(2025, 1, 1).isoformat()

        # ----------------------------
        # 2. Load and initialize 'quote_requests' table
        # ----------------------------
        quote_requests_df = pd.read_csv("quote_requests.csv")
        quote_requests_df["id"] = range(1, len(quote_requests_df) + 1)
        quote_requests_df.to_sql("quote_requests", db_engine, if_exists="replace", index=False)

        # ----------------------------
        # 3. Load and transform 'quotes' table
        # ----------------------------
        quotes_df = pd.read_csv("quotes.csv")
        quotes_df["request_id"] = range(1, len(quotes_df) + 1)
        quotes_df["order_date"] = initial_date

        # Unpack metadata fields (job_type, order_size, event_type) if present
        if "request_metadata" in quotes_df.columns:
            quotes_df["request_metadata"] = quotes_df["request_metadata"].apply(
                lambda x: ast.literal_eval(x) if isinstance(x, str) else x
            )
            quotes_df["job_type"] = quotes_df["request_metadata"].apply(lambda x: x.get("job_type", ""))
            quotes_df["order_size"] = quotes_df["request_metadata"].apply(lambda x: x.get("order_size", ""))
            quotes_df["event_type"] = quotes_df["request_metadata"].apply(lambda x: x.get("event_type", ""))

        # Retain only relevant columns
        quotes_df = quotes_df[[
            "request_id",
            "total_amount",
            "quote_explanation",
            "order_date",
            "job_type",
            "order_size",
            "event_type"
        ]]
        quotes_df.to_sql("quotes", db_engine, if_exists="replace", index=False)

        # ----------------------------
        # 4. Generate inventory and seed stock
        # ----------------------------
        inventory_df = generate_sample_inventory(paper_supplies, seed=seed)

        # Seed initial transactions
        initial_transactions = []

        # Add a starting cash balance via a dummy sales transaction
        initial_transactions.append({
            "item_name": None,
            "transaction_type": "sales",
            "units": None,
            "price": 50000.0,
            "transaction_date": initial_date,
        })

        # Add one stock order transaction per inventory item
        for _, item in inventory_df.iterrows():
            initial_transactions.append({
                "item_name": item["item_name"],
                "transaction_type": "stock_orders",
                "units": item["current_stock"],
                "price": item["current_stock"] * item["unit_price"],
                "transaction_date": initial_date,
            })

        # Commit transactions to database
        pd.DataFrame(initial_transactions).to_sql("transactions", db_engine, if_exists="append", index=False)

        # Save the inventory reference table
        inventory_df.to_sql("inventory", db_engine, if_exists="replace", index=False)

        return db_engine

    except Exception as e:
        print(f"Error initializing database: {e}")
        raise

def create_transaction(
    item_name: str,
    transaction_type: str,
    quantity: int,
    price: float,
    date: Union[str, datetime],
) -> int:
    """
    This function records a transaction of type 'stock_orders' or 'sales' with a specified
    item name, quantity, total price, and transaction date into the 'transactions' table of the database.

    Args:
        item_name (str): The name of the item involved in the transaction.
        transaction_type (str): Either 'stock_orders' or 'sales'.
        quantity (int): Number of units involved in the transaction.
        price (float): Total price of the transaction.
        date (str or datetime): Date of the transaction in ISO 8601 format.

    Returns:
        int: The ID of the newly inserted transaction.

    Raises:
        ValueError: If `transaction_type` is not 'stock_orders' or 'sales'.
        Exception: For other database or execution errors.
    """
    try:
        # Convert datetime to ISO string if necessary
        date_str = date.isoformat() if isinstance(date, datetime) else date

        # Validate transaction type
        if transaction_type not in {"stock_orders", "sales"}:
            raise ValueError("Transaction type must be 'stock_orders' or 'sales'")

        # Prepare transaction record as a single-row DataFrame
        transaction = pd.DataFrame([{
            "item_name": item_name,
            "transaction_type": transaction_type,
            "units": quantity,
            "price": price,
            "transaction_date": date_str,
        }])

        # Insert the record into the database
        transaction.to_sql("transactions", db_engine, if_exists="append", index=False)

        # Fetch and return the ID of the inserted row
        result = pd.read_sql("SELECT last_insert_rowid() as id", db_engine)
        return int(result.iloc[0]["id"])

    except Exception as e:
        print(f"Error creating transaction: {e}")
        raise

def get_all_inventory(as_of_date: str) -> Dict[str, int]:
    """
    Retrieve a snapshot of available inventory as of a specific date.

    This function calculates the net quantity of each item by summing 
    all stock orders and subtracting all sales up to and including the given date.

    Only items with positive stock are included in the result.

    Args:
        as_of_date (str): ISO-formatted date string (YYYY-MM-DD) representing the inventory cutoff.

    Returns:
        Dict[str, int]: A dictionary mapping item names to their current stock levels.
    """
    # SQL query to compute stock levels per item as of the given date
    query = """
        SELECT
            item_name,
            SUM(CASE
                WHEN transaction_type = 'stock_orders' THEN units
                WHEN transaction_type = 'sales' THEN -units
                ELSE 0
            END) as stock
        FROM transactions
        WHERE item_name IS NOT NULL
        AND transaction_date <= :as_of_date
        GROUP BY item_name
        HAVING stock > 0
    """

    # Execute the query with the date parameter
    result = pd.read_sql(query, db_engine, params={"as_of_date": as_of_date})

    # Convert the result into a dictionary {item_name: stock}
    return dict(zip(result["item_name"], result["stock"]))

def get_stock_level(item_name: str, as_of_date: Union[str, datetime]) -> pd.DataFrame:
    """
    Retrieve the stock level of a specific item as of a given date.

    This function calculates the net stock by summing all 'stock_orders' and 
    subtracting all 'sales' transactions for the specified item up to the given date.

    Args:
        item_name (str): The name of the item to look up.
        as_of_date (str or datetime): The cutoff date (inclusive) for calculating stock.

    Returns:
        pd.DataFrame: A single-row DataFrame with columns 'item_name' and 'current_stock'.
    """
    # Convert date to ISO string format if it's a datetime object
    if isinstance(as_of_date, datetime):
        as_of_date = as_of_date.isoformat()

    # SQL query to compute net stock level for the item
    stock_query = """
        SELECT
            item_name,
            COALESCE(SUM(CASE
                WHEN transaction_type = 'stock_orders' THEN units
                WHEN transaction_type = 'sales' THEN -units
                ELSE 0
            END), 0) AS current_stock
        FROM transactions
        WHERE item_name = :item_name
        AND transaction_date <= :as_of_date
    """

    # Execute query and return result as a DataFrame
    return pd.read_sql(
        stock_query,
        db_engine,
        params={"item_name": item_name, "as_of_date": as_of_date},
    )

def get_supplier_delivery_date(input_date_str: str, quantity: int) -> str:
    """
    Estimate the supplier delivery date based on the requested order quantity and a starting date.

    Delivery lead time increases with order size:
        - ≤10 units: same day
        - 11–100 units: 1 day
        - 101–1000 units: 4 days
        - >1000 units: 7 days

    Args:
        input_date_str (str): The starting date in ISO format (YYYY-MM-DD).
        quantity (int): The number of units in the order.

    Returns:
        str: Estimated delivery date in ISO format (YYYY-MM-DD).
    """
    # Debug log (comment out in production if needed)
    print(f"FUNC (get_supplier_delivery_date): Calculating for qty {quantity} from date string '{input_date_str}'")

    # Attempt to parse the input date
    try:
        input_date_dt = datetime.fromisoformat(input_date_str.split("T")[0])
    except (ValueError, TypeError):
        # Fallback to current date on format error
        print(f"WARN (get_supplier_delivery_date): Invalid date format '{input_date_str}', using today as base.")
        input_date_dt = datetime.now()

    # Determine delivery delay based on quantity
    if quantity <= 10:
        days = 0
    elif quantity <= 100:
        days = 1
    elif quantity <= 1000:
        days = 4
    else:
        days = 7

    # Add delivery days to the starting date
    delivery_date_dt = input_date_dt + timedelta(days=days)

    # Return formatted delivery date
    return delivery_date_dt.strftime("%Y-%m-%d")

def get_cash_balance(as_of_date: Union[str, datetime]) -> float:
    """
    Calculate the current cash balance as of a specified date.

    The balance is computed by subtracting total stock purchase costs ('stock_orders')
    from total revenue ('sales') recorded in the transactions table up to the given date.

    Args:
        as_of_date (str or datetime): The cutoff date (inclusive) in ISO format or as a datetime object.

    Returns:
        float: Net cash balance as of the given date. Returns 0.0 if no transactions exist or an error occurs.
    """
    try:
        # Convert date to ISO format if it's a datetime object
        if isinstance(as_of_date, datetime):
            as_of_date = as_of_date.isoformat()

        # Query all transactions on or before the specified date
        transactions = pd.read_sql(
            "SELECT * FROM transactions WHERE transaction_date <= :as_of_date",
            db_engine,
            params={"as_of_date": as_of_date},
        )

        # Compute the difference between sales and stock purchases
        if not transactions.empty:
            total_sales = transactions.loc[transactions["transaction_type"] == "sales", "price"].sum()
            total_purchases = transactions.loc[transactions["transaction_type"] == "stock_orders", "price"].sum()
            return float(total_sales - total_purchases)

        return 0.0

    except Exception as e:
        print(f"Error getting cash balance: {e}")
        return 0.0


def generate_financial_report(as_of_date: Union[str, datetime]) -> Dict:
    """
    Generate a complete financial report for the company as of a specific date.

    This includes:
    - Cash balance
    - Inventory valuation
    - Combined asset total
    - Itemized inventory breakdown
    - Top 5 best-selling products

    Args:
        as_of_date (str or datetime): The date (inclusive) for which to generate the report.

    Returns:
        Dict: A dictionary containing the financial report fields:
            - 'as_of_date': The date of the report
            - 'cash_balance': Total cash available
            - 'inventory_value': Total value of inventory
            - 'total_assets': Combined cash and inventory value
            - 'inventory_summary': List of items with stock and valuation details
            - 'top_selling_products': List of top 5 products by revenue
    """
    # Normalize date input
    if isinstance(as_of_date, datetime):
        as_of_date = as_of_date.isoformat()

    # Get current cash balance
    cash = get_cash_balance(as_of_date)

    # Get current inventory snapshot
    inventory_df = pd.read_sql("SELECT * FROM inventory", db_engine)
    inventory_value = 0.0
    inventory_summary = []

    # Compute total inventory value and summary by item
    for _, item in inventory_df.iterrows():
        stock_info = get_stock_level(item["item_name"], as_of_date)
        stock = stock_info["current_stock"].iloc[0]
        item_value = stock * item["unit_price"]
        inventory_value += item_value

        inventory_summary.append({
            "item_name": item["item_name"],
            "stock": stock,
            "unit_price": item["unit_price"],
            "value": item_value,
        })

    # Identify top-selling products by revenue
    top_sales_query = """
        SELECT item_name, SUM(units) as total_units, SUM(price) as total_revenue
        FROM transactions
        WHERE transaction_type = 'sales' AND transaction_date <= :date
        GROUP BY item_name
        ORDER BY total_revenue DESC
        LIMIT 5
    """
    top_sales = pd.read_sql(top_sales_query, db_engine, params={"date": as_of_date})
    top_selling_products = top_sales.to_dict(orient="records")

    return {
        "as_of_date": as_of_date,
        "cash_balance": cash,
        "inventory_value": inventory_value,
        "total_assets": cash + inventory_value,
        "inventory_summary": inventory_summary,
        "top_selling_products": top_selling_products,
    }


def search_quote_history(search_terms: List[str], limit: int = 5) -> List[Dict]:
    """
    Retrieve a list of historical quotes that match any of the provided search terms.

    The function searches both the original customer request (from `quote_requests`) and
    the explanation for the quote (from `quotes`) for each keyword. Results are sorted by
    most recent order date and limited by the `limit` parameter.

    Args:
        search_terms (List[str]): List of terms to match against customer requests and explanations.
        limit (int, optional): Maximum number of quote records to return. Default is 5.

    Returns:
        List[Dict]: A list of matching quotes, each represented as a dictionary with fields:
            - original_request
            - total_amount
            - quote_explanation
            - job_type
            - order_size
            - event_type
            - order_date
    """
    conditions = []
    params = {}

    # Build SQL WHERE clause using LIKE filters for each search term
    for i, term in enumerate(search_terms):
        param_name = f"term_{i}"
        conditions.append(
            f"(LOWER(qr.response) LIKE :{param_name} OR "
            f"LOWER(q.quote_explanation) LIKE :{param_name})"
        )
        params[param_name] = f"%{term.lower()}%"

    # Combine conditions; fallback to always-true if no terms provided
    where_clause = " AND ".join(conditions) if conditions else "1=1"

    # Final SQL query to join quotes with quote_requests
    query = f"""
        SELECT
            qr.response AS original_request,
            q.total_amount,
            q.quote_explanation,
            q.job_type,
            q.order_size,
            q.event_type,
            q.order_date
        FROM quotes q
        JOIN quote_requests qr ON q.request_id = qr.id
        WHERE {where_clause}
        ORDER BY q.order_date DESC
        LIMIT {limit}
    """

    # Execute parameterized query
    with db_engine.connect() as conn:
        result = conn.execute(text(query), params)
        return [dict(row._mapping) for row in result]

########################
########################
########################
# YOUR MULTI AGENT STARTS HERE
########################
########################
########################

import json
import re
import difflib

from smolagents import ToolCallingAgent, OpenAIServerModel, tool

dotenv.load_dotenv()

# Exact catalogue names -> unit price (this is also what we pay suppliers per unit)
CATALOG: Dict[str, float] = {p["item_name"]: p["unit_price"] for p in paper_supplies}

SELL_MARKUP = 1.30            # selling price = unit_price * markup, before bulk discount
CASH_RESERVE = 500.0          # never let a restock take cash below this
# (minimum units on a line, discount) - highest matching tier applies
BULK_TIERS = [(1000, 0.15), (500, 0.10), (100, 0.05), (0, 0.0)]

# Record of the request being processed. register_request stores the original, normalised request
# lines; every tool checks its action against them, and the customer reply is built from them
# (requested minus sold), not from the LLM's wording.
order_record = {"text": "", "request": None, "quoted": {}, "sold": {}, "reasons": {}}


def _reset_order_record() -> None:
    order_record.update(request=None, quoted={}, sold={}, reasons={})


def _active_request() -> dict:
    """Return the registered request or raise if the orchestrator has not registered one yet."""
    if order_record["request"] is None:
        raise ValueError("No request registered yet. The orchestrator must call register_request first.")
    return order_record["request"]


def _note_reason(item: str, reason: str, overwrite: bool = False) -> None:
    """Remember why a requested item (or part of it) could not be supplied."""
    request = order_record["request"]
    if request and item in request["lines"] and (overwrite or item not in order_record["reasons"]):
        order_record["reasons"][item] = reason


def build_model() -> OpenAIServerModel:
    """Create the LLM client (OpenAI-compatible Vocareum proxy)."""
    return OpenAIServerModel(
        model_id="gpt-4o-mini",
        api_base="https://openai.vocareum.com/v1",
        api_key=os.getenv("UDACITY_OPENAI_API_KEY"),
    )


# ---------------------------------------------------------------------------
# Small internal helpers (not exposed to the agents)
# ---------------------------------------------------------------------------
def _json(obj) -> str:
    return json.dumps(obj, default=lambda o: o.item() if hasattr(o, "item") else str(o))


def _iso(date_value: str) -> str:
    """Normalise any parseable date string to YYYY-MM-DD."""
    return pd.to_datetime(date_value).strftime("%Y-%m-%d")


def _rank_items(description: str) -> list:
    """Score every catalogue item against a free-text description (best first)."""
    wanted = _tokens(description)
    scored = []
    for name, price in CATALOG.items():
        tokens = _tokens(name)
        overlap = len(wanted & tokens) / max(len(wanted | tokens), 1)
        ratio = difflib.SequenceMatcher(None, description.lower(), name.lower()).ratio()
        scored.append({"item_name": name, "unit_price": price, "score": round(0.6 * overlap + 0.4 * ratio, 2)})
    scored.sort(key=lambda r: r["score"], reverse=True)
    return scored


def _resolve_item(item_name: str) -> str:
    """Return the exact catalogue name. Exact (case-insensitive) match first; otherwise accept the
    best fuzzy match only when it is confident and clearly ahead of the runner-up, so that agents
    passing the customer's wording between each other still hit the same catalogue item."""
    for name in CATALOG:
        if name.lower() == item_name.strip().lower():
            return name
    ranked = _rank_items(item_name)
    best, second = ranked[0], ranked[1]
    # A different paper size (e.g. A3 vs A4) is a different product, never a match
    wanted_sizes = set(re.findall(r"\ba\d\b", item_name.lower()))
    best_sizes = set(re.findall(r"\ba\d\b", best["item_name"].lower()))
    if best_sizes and wanted_sizes and not wanted_sizes <= best_sizes:
        raise ValueError(f"'{item_name}' is a different size from our closest item ({best['item_name']}).")
    if best["score"] >= 0.4 and best["score"] - second["score"] >= 0.05:
        return best["item_name"]
    raise ValueError(
        f"'{item_name}' is not a catalogue item (closest: {best['item_name']}, score {best['score']}). "
        "If the company does not sell it, report it as unavailable."
    )


def _stock(item_name: str, date_iso: str) -> int:
    return int(get_stock_level(item_name, date_iso)["current_stock"].iloc[0])


_STOP = {"sheets", "sheet", "of", "the", "a", "an", "in", "for", "and", "assorted",
         "various", "different", "colors", "reams", "ream", "packs", "pack", "rolls"}


def _tokens(text_value: str) -> set:
    words = re.findall(r"[a-z0-9]+", text_value.lower())
    return {w[:-1] if len(w) > 3 and w.endswith("s") else w for w in words if w not in _STOP}


# ---------------------------------------------------------------------------
# Tool for the ORCHESTRATOR agent
# ---------------------------------------------------------------------------
@tool
def register_request(items_json: str, request_date: str, deadline_date: str) -> str:
    """Store the customer's original request. Must be the first tool call for every request.
    Items are matched to the catalogue; items we do not sell are remembered as not available.

    Args:
        items_json: JSON list like [{"item_name": "heavy cardstock", "quantity": 200}] using the customer's
            wording and quantities in units (1 ream = 500 sheets). One entry per requested line.
        request_date: Date of the request, YYYY-MM-DD.
        deadline_date: Customer's required delivery date YYYY-MM-DD, or an empty string if none.

    Returns:
        JSON with the normalised request: exact catalogue names with requested quantities, and not_sold items.
    """
    try:
        lines, unmatched = {}, []
        # Validate against the original request text: quantities must be numbers written in it
        # (or reams x 500) and the request date is read from it, not taken from the LLM.
        text = order_record["text"]
        written = {int(n.replace(",", "")) for n in re.findall(r"\d[\d,]*", text)}
        allowed = written | {n * 500 for n in written}
        found_date = re.search(r"Date of request: (\d{4}-\d{2}-\d{2})", text)
        request_date = found_date.group(1) if found_date else request_date
        for entry in json.loads(items_json):
            wording, qty = str(entry["item_name"]), int(entry["quantity"])
            if text and qty not in allowed:
                return _json({"error": f"Quantity {qty} for '{wording}' does not appear in the customer's request. "
                                       "Use the quantities written in the request (1 ream = 500 sheets)."})
            if qty <= 0:
                continue
            try:
                name = _resolve_item(wording)
                lines[name] = lines.get(name, 0) + qty
            except ValueError:
                unmatched.append(wording)
        request = {"request_date": _iso(request_date),
                   "deadline": _iso(deadline_date) if deadline_date.strip() else "",
                   "lines": lines, "unmatched": unmatched}
        order_record["request"] = request
        return _json({"request_date": request["request_date"], "deadline": request["deadline"],
                      "lines": lines, "not_sold": unmatched})
    except Exception as e:
        return _json({"error": str(e)})


# ---------------------------------------------------------------------------
# Tools for the INVENTORY agent
# ---------------------------------------------------------------------------
@tool
def find_catalog_item(description: str) -> str:
    """Map a customer's wording of a product to the exact catalogue item names.
    Always call this before any other tool when the item name is not already exact.

    Args:
        description: The product as the customer wrote it, e.g. 'heavy cardstock (white)'.

    Returns:
        JSON list of the 5 closest catalogue items with unit_price and a match score (0-1).
        A best score below 0.35 means the item is probably not sold by the company.
    """
    return _json(_rank_items(description)[:5])


@tool
def check_stock(item_name: str, as_of_date: str) -> str:
    """Get the units in stock for ONE item on a date (uses get_stock_level).

    Args:
        item_name: Exact catalogue item name.
        as_of_date: Date to check, YYYY-MM-DD.

    Returns:
        JSON with item_name, as_of_date and in_stock (units), or an error message.
    """
    try:
        name, day = _resolve_item(item_name), _iso(as_of_date)
        return _json({"item_name": name, "as_of_date": day, "in_stock": _stock(name, day)})
    except Exception as e:
        return _json({"error": str(e)})


@tool
def list_inventory(as_of_date: str) -> str:
    """List every item currently in stock with its units (uses get_all_inventory).
    Useful to suggest alternatives when an item is out of stock.

    Args:
        as_of_date: Date to check, YYYY-MM-DD.

    Returns:
        JSON object mapping item_name to units in stock (zero-stock items are omitted).
    """
    try:
        return _json(get_all_inventory(_iso(as_of_date)))
    except Exception as e:
        return _json({"error": str(e)})


@tool
def check_delivery(order_date: str, quantity: int) -> str:
    """Estimate when a supplier order placed on order_date would arrive
    (uses get_supplier_delivery_date: <=10 units same day, <=100 +1 day, <=1000 +4 days, more +7 days).

    Args:
        order_date: Date the order would be placed, YYYY-MM-DD.
        quantity: Number of units to order.

    Returns:
        JSON with estimated_delivery (YYYY-MM-DD).
    """
    try:
        return _json({"estimated_delivery": get_supplier_delivery_date(_iso(order_date), int(quantity))})
    except Exception as e:
        return _json({"error": str(e)})


@tool
def check_cash(as_of_date: str) -> str:
    """Get the company's cash balance on a date (uses get_cash_balance).
    Check this before approving a large restock.

    Args:
        as_of_date: Date to check, YYYY-MM-DD.

    Returns:
        JSON with cash_balance in dollars.
    """
    try:
        return _json({"cash_balance": round(get_cash_balance(_iso(as_of_date)), 2)})
    except Exception as e:
        return _json({"error": str(e)})


@tool
def reorder_stock(item_name: str, quantity: int) -> str:
    """Buy stock from the supplier (uses create_transaction type 'stock_orders').
    The order is placed on the request date and recorded on the supplier's delivery date, so the stock only
    counts once delivered. Rejected automatically if delivery would miss the customer's deadline or cash
    would fall below the reserve. Only for items in the registered request.

    Args:
        item_name: Exact catalogue item name.
        quantity: Units to buy. Only the shortfall plus a small buffer (this is not the requested quantity).

    Returns:
        JSON with status 'ordered', 'not_needed' or 'rejected', the supplier delivery date and a reason.
    """
    try:
        request = _active_request()
        name, qty = _resolve_item(item_name), int(quantity)
        if name not in request["lines"]:
            return _json({"status": "rejected", "reason": f"{name} is not part of this request."})
        if qty <= 0:
            return _json({"status": "not_needed", "reason": "Quantity is zero: stock is already sufficient, nothing was ordered."})
        eta = get_supplier_delivery_date(request["request_date"], qty)
        if request["deadline"] and eta > request["deadline"]:
            _note_reason(name, f"the earliest delivery we can arrange is {eta}, after your required date of "
                               f"{request['deadline']}.", overwrite=True)
            return _json({"status": "rejected", "delivery_date": eta,
                          "reason": f"Supplier cannot deliver {qty} units before {request['deadline']} (earliest {eta})."})
        cost = round(CATALOG[name] * qty, 2)
        cash = get_cash_balance(eta)
        if cash - cost < CASH_RESERVE:
            _note_reason(name, "we are unable to restock this item at the moment.", overwrite=True)
            return _json({"status": "rejected", "reason": f"Insufficient cash: cost ${cost}, available ${cash:.2f}."})
        create_transaction(name, "stock_orders", qty, cost, eta)
        return _json({"status": "ordered", "item_name": name, "quantity": qty, "cost": cost, "delivery_date": eta})
    except Exception as e:
        return _json({"status": "rejected", "reason": str(e)})


# ---------------------------------------------------------------------------
# Tools for the QUOTING agent
# ---------------------------------------------------------------------------
@tool
def find_past_quotes(search_terms: str) -> str:
    """Look up similar historical quotes for price reference (uses search_quote_history).

    Args:
        search_terms: One to three broad keywords separated by commas, e.g. 'cardstock,ceremony'.
            All terms must match, so keep them few and general.

    Returns:
        JSON list of up to 5 past quotes (request excerpt, total_amount, explanation).
    """
    try:
        terms = [t.strip() for t in search_terms.split(",") if t.strip()]
        rows = search_quote_history(terms, limit=5)
        for r in rows:
            r["original_request"] = str(r["original_request"])[:200]
            r["quote_explanation"] = str(r["quote_explanation"])[:300]
        return _json(rows)
    except Exception as e:
        return _json({"error": str(e)})


@tool
def build_quote(items_json: str) -> str:
    """Price an order with bulk discounts. Prices come from the catalogue unit price with a fixed
    markup; discount per line: 100-499 units 5%, 500-999 units 10%, 1000+ units 15%.
    Only include lines that inventory confirmed can be fulfilled.

    Args:
        items_json: JSON list like [{"item_name": "Cardstock", "quantity": 200}] with exact catalogue names.

    Returns:
        JSON with per-line unit_price, discount, line_total, the order total and a customer-friendly explanation.
    """
    try:
        lines, total = [], 0.0
        requested = _active_request()["lines"]
        for entry in json.loads(items_json):
            name, qty = _resolve_item(entry["item_name"]), int(entry["quantity"])
            if name not in requested or qty > requested[name]:
                raise ValueError(f"{name}: quote at most the requested quantity ({requested.get(name, 0)}).")
            discount = next(d for threshold, d in BULK_TIERS if qty >= threshold)
            unit = round(CATALOG[name] * SELL_MARKUP, 4)
            line_total = round(unit * qty * (1 - discount), 2)
            total += line_total
            lines.append({"item_name": name, "quantity": qty, "unit_price": unit,
                          "bulk_discount": f"{int(discount * 100)}%", "line_total": line_total})
            order_record["quoted"][name] = {"unit_net": line_total / qty, "discount": f"{int(discount * 100)}%"}
        explanation = "; ".join(
            f"{l['quantity']} x {l['item_name']} at ${l['unit_price']:.2f}"
            + (f" with {l['bulk_discount']} bulk discount" if l["bulk_discount"] != "0%" else "")
            + f" = ${l['line_total']:.2f}" for l in lines)
        return _json({"lines": lines, "total": round(total, 2), "explanation": explanation})
    except Exception as e:
        return _json({"error": str(e)})


# ---------------------------------------------------------------------------
# Tools for the SALES FULFILMENT agent
# ---------------------------------------------------------------------------
@tool
def record_sale(item_name: str, quantity: int, sale_date: str) -> str:
    """Finalise part or all of one requested line: records a sale (uses create_transaction type 'sales').
    The price comes from the quote built for this item. Refuses automatically if the item or quantity was
    not requested, the item was not quoted, stock on sale_date is too low, or sale_date is outside
    request date <= sale_date <= deadline. Call it for every requested line so any refusal reason is recorded.

    Args:
        item_name: Exact catalogue item name.
        quantity: Units to sell (at most the quantity still unsold for this line).
        sale_date: Date the goods are available/shipped (request date, or restock delivery date), YYYY-MM-DD.

    Returns:
        JSON with status 'sold' or 'rejected' and a reason.
    """
    try:
        request = _active_request()
        name, day, qty = _resolve_item(item_name), _iso(sale_date), int(quantity)
        if name not in request["lines"]:
            return _json({"status": "rejected", "reason": f"{name} is not part of this request."})
        remaining = request["lines"][name] - order_record["sold"].get(name, {}).get("quantity", 0)
        if qty <= 0 or qty > remaining:
            return _json({"status": "rejected", "reason": f"Only {remaining} units of {name} remain to be sold."})
        if day < request["request_date"]:
            return _json({"status": "rejected", "reason": f"Sale date {day} is before the request date {request['request_date']}."})
        if request["deadline"] and day > request["deadline"]:
            _note_reason(name, f"it could only be available on {day}, after your required date of {request['deadline']}.")
            return _json({"status": "rejected", "reason": f"Goods available {day}, after the {request['deadline']} deadline."})
        available = _stock(name, day)
        if available < qty:
            _note_reason(name, "this item is currently out of stock." if available <= 0
                         else f"only {available} units are available by {day}.")
            return _json({"status": "rejected", "reason": f"Only {available} units of {name} available on {day}, need {qty}."})
        quote = order_record["quoted"].get(name)
        if quote is None:
            return _json({"status": "rejected", "reason": f"No quote exists for {name}. Get a quote first."})
        price = round(quote["unit_net"] * qty, 2)
        sale_id = create_transaction(name, "sales", qty, price, day)
        sale = order_record["sold"].setdefault(
            name, {"quantity": 0, "price": 0.0, "discount": quote["discount"], "delivery_date": day})
        sale["quantity"] += qty
        sale["price"] = round(sale["price"] + price, 2)
        sale["delivery_date"] = max(sale["delivery_date"], day)
        return _json({"status": "sold", "transaction_id": sale_id, "item_name": name, "quantity": qty,
                      "total_price": price, "delivery_date": day})
    except Exception as e:
        return _json({"status": "rejected", "reason": str(e)})


def build_customer_reply() -> str:
    """Build the customer message from the original request and the verified sales only.
    Each requested line shows what was sold; the unsold remainder (requested - sold) gets a reason."""
    request, sold = order_record["request"], order_record["sold"]
    if request is None:
        return "We were unable to process your request right now. Please contact us and we will help."
    lines = []
    if sold:
        lines.append("Your order has been confirmed:")
        for name, sale in sold.items():
            discount = f", {sale['discount']} bulk discount applied" if sale["discount"] != "0%" else ""
            lines.append(f"- {sale['quantity']} x {name}: ${sale['price']:.2f}{discount}, "
                         f"available by {sale['delivery_date']}")
        lines.append(f"Order total: ${sum(sale['price'] for sale in sold.values()):.2f}")
    unsupplied = []
    for name, requested in request["lines"].items():
        remaining = requested - sold.get(name, {}).get("quantity", 0)
        if remaining > 0:
            reason = order_record["reasons"].get(name, "we could not supply this item by your required date.")
            label = f"remaining {remaining} x {name}" if name in sold else f"{remaining} x {name}"
            unsupplied.append(f"- {label}: {reason}")
    unsupplied += [f"- {wording}: this item is not part of our product range." for wording in request["unmatched"]]
    if unsupplied:
        lines.append("We could not supply the following:" if sold else "Unfortunately we could not supply your order:")
        lines += unsupplied
    return "\n".join(lines) if lines else "We could not find any items to process in your request."


@tool
def financial_report(as_of_date: str) -> str:
    """Company health check before/after large orders (uses generate_financial_report).

    Args:
        as_of_date: Report date, YYYY-MM-DD.

    Returns:
        JSON with cash_balance, inventory_value, total_assets and top_selling_products.
    """
    try:
        r = generate_financial_report(_iso(as_of_date))
        return _json({k: r[k] for k in ("as_of_date", "cash_balance", "inventory_value", "total_assets", "top_selling_products")})
    except Exception as e:
        return _json({"error": str(e)})


# ---------------------------------------------------------------------------
# Agents
# ---------------------------------------------------------------------------
def build_agents(model) -> ToolCallingAgent:
    inventory_agent = ToolCallingAgent(
        name="inventory_agent",
        description=(
            "Owns stock levels and supplier lead times. Give it the registered request lines (exact names, "
            "requested quantities) and the request date. It checks stock and reorders only the shortfall when the "
            "supplier can meet the deadline and cash allows. Reports per item: can_fulfil, available date, or the reason it cannot."
        ),
        tools=[find_catalog_item, check_stock, list_inventory, check_delivery, check_cash, reorder_stock],
        model=model,
        max_steps=14,
        verbosity_level=0,
        instructions=(
            "You are the inventory manager. For each requested line (exact catalogue name): 1) check_stock on the "
            "request date. 2) If stock is short, call reorder_stock with only the shortfall (plus at most 10% buffer); "
            "the requested quantity and the reorder quantity are different numbers. Never reorder when stock is enough. "
            "If reorder is rejected, report the reason. Final answer: one line per item with exact catalogue name, "
            "requested quantity, can_fulfil yes/no, date goods are available (request date if already in stock, else the "
            "supplier delivery date), and units available on the request date if it cannot be fully supplied."
        ),
    )
    quoting_agent = ToolCallingAgent(
        name="quoting_agent",
        description=(
            "Owns pricing. Give it ONLY the fulfillable lines (exact catalogue names and quantities) and the customer "
            "context. It checks similar past quotes and returns a quote with bulk discounts, per-line and total."
        ),
        tools=[find_past_quotes, build_quote],
        model=model,
        max_steps=8,
        verbosity_level=0,
        instructions=(
            "You are the pricing specialist. Optionally call find_past_quotes with 1-3 broad keywords for context, "
            "then call build_quote with the given lines. Return the totals and explanation exactly as build_quote "
            "gives them; never invent prices."
        ),
    )
    sales_agent = ToolCallingAgent(
        name="sales_fulfilment_agent",
        description=(
            "Owns finalising accepted orders. Give it every requested line (exact name, requested quantity, "
            "date goods are available). It records the sale if the request, stock and dates allow, and can run a "
            "financial health report."
        ),
        tools=[record_sale, financial_report],
        model=model,
        max_steps=10,
        verbosity_level=0,
        instructions=(
            "You finalise orders. Call record_sale for EVERY requested line with the requested quantity and the date the "
            "goods are available; the price comes from the quote automatically. If it is rejected because only N units are "
            "available, call it again with N. "
            "For orders with total over $1,000 call financial_report first. Report each line as sold or rejected with the reason."
        ),
    )
    orchestrator = ToolCallingAgent(
        name="orchestrator",
        tools=[register_request],
        managed_agents=[inventory_agent, quoting_agent, sales_agent],
        model=model,
        max_steps=15,
        verbosity_level=0,
        instructions=(
            "You are the customer-facing orchestrator for Beaver's Choice Paper Company. Workflow for every request: "
            "1) Call register_request FIRST with every requested line in the customer's wording, quantities in units "
            "(copy the number written in the request, e.g. '500 sheets' is 500, never 1; 1 ream = 500 sheets), the "
            "request date and the delivery deadline. Use the exact names and quantities it "
            "returns for every later task. "
            "2) Ask inventory_agent about ALL registered lines (pass the request date). "
            "3) Ask quoting_agent to price the lines inventory says can be fulfilled, in full or in part. "
            "4) Treat the customer as accepting the quote and ask sales_fulfilment_agent to record EVERY registered line "
            "(even ones inventory said are impossible, so the reason is recorded), passing the availability date. "
            "5) Finish with a one-line status. The customer message is generated by the system from the recorded "
            "results, so do not write it yourself. "
            "Always include dates in every task you delegate."
        ),
    )
    return orchestrator


# Run your test scenarios by writing them here. Make sure to keep track of them.

def run_test_scenarios():

    print("Initializing Database...")
    init_database(db_engine)
    try:
        quote_requests_sample = pd.read_csv("quote_requests_sample.csv")
        quote_requests_sample["request_date"] = pd.to_datetime(
            quote_requests_sample["request_date"], format="%m/%d/%y", errors="coerce"
        )
        quote_requests_sample.dropna(subset=["request_date"], inplace=True)
        quote_requests_sample = quote_requests_sample.sort_values("request_date")
    except Exception as e:
        print(f"FATAL: Error loading test data: {e}")
        return

    # Get initial state
    initial_date = quote_requests_sample["request_date"].min().strftime("%Y-%m-%d")
    report = generate_financial_report(initial_date)
    current_cash = report["cash_balance"]
    current_inventory = report["inventory_value"]

    orchestrator = build_agents(build_model())

    results = []
    for idx, row in quote_requests_sample.iterrows():
        request_date = row["request_date"].strftime("%Y-%m-%d")

        print(f"\n=== Request {idx+1} ===")
        print(f"Context: {row['job']} organizing {row['event']}")
        print(f"Request Date: {request_date}")
        print(f"Cash Balance: ${current_cash:.2f}")
        print(f"Inventory Value: ${current_inventory:.2f}")

        # Process request
        request_with_date = f"{row['request']} (Date of request: {request_date})"

        _reset_order_record()
        order_record["text"] = request_with_date
        try:
            status = orchestrator.run(request_with_date)
            print(f"Agent status (internal log): {status}")
        except Exception as e:
            print(f"Internal error (logged, not shown to customer): {e}")
        # Customer reply is built from verified records, never from the LLM's own wording
        response = build_customer_reply()

        # Update state
        report = generate_financial_report(request_date)
        current_cash = report["cash_balance"]
        current_inventory = report["inventory_value"]

        print(f"Response: {response}")
        print(f"Updated Cash: ${current_cash:.2f}")
        print(f"Updated Inventory: ${current_inventory:.2f}")

        results.append(
            {
                "request_id": idx + 1,
                "request_date": request_date,
                "cash_balance": current_cash,
                "inventory_value": current_inventory,
                "response": response,
            }
        )

        time.sleep(1)

    # Final report
    final_date = quote_requests_sample["request_date"].max().strftime("%Y-%m-%d")
    final_report = generate_financial_report(final_date)
    print("\n===== FINAL FINANCIAL REPORT =====")
    print(f"Final Cash: ${final_report['cash_balance']:.2f}")
    print(f"Final Inventory: ${final_report['inventory_value']:.2f}")

    # Save results
    pd.DataFrame(results).to_csv("test_results.csv", index=False)
    return results


if __name__ == "__main__":
    results = run_test_scenarios()
