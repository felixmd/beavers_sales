import json
import pandas as pd
import numpy as np
import os
import time
import dotenv
import ast
import mermaid as md
from mermaid.graph import Graph
from sqlalchemy.sql import text
from datetime import datetime, timedelta
from typing import Dict, List, Union
from sqlalchemy import create_engine, Engine
from smolagents import tool, CodeAgent, ToolCallingAgent, LiteLLMModel 
from openai import OpenAI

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

def generate_mermaid_individual():
    return """
flowchart LR
    C([Customer Request]) --> O[Orchestrator]
    O --> R([Response])
    
    O --> INV
    O --> QUO
    O --> SAL
    
    subgraph INV[Inventory Agent]
        direction TB
        I1[check_stock_level]
        I2[check_all_inventory]
        I3[check_supplier_delivery_date]
    end
    
    subgraph QUO[Quoting Agent]
        direction TB
        Q1[search_quotes]
        Q2[generate_quote]
    end
    
    subgraph SAL[Sales Agent]
        direction TB
        S1[record_transaction]
        S2[check_cash_balance]
        S3[get_financial_report]
        S4[fulfill_order]
    end

    INV --> DB[(Database)]
    QUO --> DB
    SAL --> DB
    
    style INV fill:#ffffcc
    style QUO fill:#ccffcc
    style SAL fill:#ffcccc
    style O fill:#cce5ff
"""










# Given below are some utility functions you can use to implement your multi-agent system

def generate_sample_inventory(paper_supplies: list, coverage: float = 0.8, seed: int = 137) -> pd.DataFrame:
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


# Set up and load your env parameters and instantiate your model.
dotenv.load_dotenv()

model = LiteLLMModel(
    model_id="gpt-4o-mini", 
    api_key=os.getenv("LLM_API_KEY")
)



"""Set up tools for your agents to use, these should be methods that combine the database functions above
 and apply criteria to them to ensure that the flow of the system is correct."""


# Tools for inventory agent
@tool
def generate_quote(items: str, as_of_date: str) -> str:
    """
    Tool for Quoting Agent: Generate a quote for requested items with pricing and bulk discounts.

    Args:
        items (str): A JSON string representing a list of items to quote. Each item must have 'item_name' (str) and 'quantity' (int) keys.
            Example: '[{"item_name": "A4 paper", "quantity": 500}, {"item_name": "Cardstock", "quantity": 200}]'
        as_of_date (str): The date for the quote in ISO format (YYYY-MM-DD).

    Returns:
        str: A formatted quote with line items, subtotal, any discounts applied, and final total.
    """
    # Parse items from JSON string
    try:
        if isinstance(items, str):
            items = json.loads(items)
        if isinstance(items, dict):
            items = [items]
    except (json.JSONDecodeError, TypeError) as e:
        return f"Error: Could not parse items. Please provide a valid JSON string like '[{{\"item_name\": \"A4 paper\", \"quantity\": 500}}]'. Error: {e}"
    
    # Load inventory with prices
    inventory_df = pd.read_sql("SELECT item_name, unit_price FROM inventory", db_engine)
    price_lookup = dict(zip(inventory_df["item_name"], inventory_df["unit_price"]))
    
    # Get current stock levels
    current_inventory = get_all_inventory(as_of_date)
    
    quote_lines = [f"Quote generated on {as_of_date}:", ""]
    subtotal = 0.0
    unavailable_items = []
    
    for item in items:
        item_name = item.get("item_name")
        quantity = item.get("quantity", 0)
        
        # Check if item exists in our catalog
        if item_name not in price_lookup:
            unavailable_items.append(f"{item_name} (not in catalog)")
            continue
        
        # Check stock availability
        available_stock = current_inventory.get(item_name, 0)
        if available_stock < quantity:
            unavailable_items.append(f"{item_name} (requested: {quantity}, available: {available_stock})")
            continue
        
        # Calculate line item
        unit_price = price_lookup[item_name]
        line_total = unit_price * quantity
        subtotal += line_total
        quote_lines.append(f"- {item_name}: {quantity} units @ ${unit_price:.2f} = ${line_total:.2f}")
    
    quote_lines.append("")
    quote_lines.append(f"Subtotal: ${subtotal:.2f}")
    
    # Apply bulk discount (10% off orders over $100)
    discount = 0.0
    if subtotal > 100:
        discount = subtotal * 0.10
        quote_lines.append(f"Bulk Discount (10%): -${discount:.2f}")
    
    final_total = subtotal - discount
    quote_lines.append(f"Total: ${final_total:.2f}")
    
    # Note any unavailable items
    if unavailable_items:
        quote_lines.append("")
        quote_lines.append("Items not available:")
        for item in unavailable_items:
            quote_lines.append(f"  - {item}")
    
    return "\n".join(quote_lines)

@tool
def check_stock_level(item_name: str, as_of_date: str) -> str:
    """
    Tool for Inventory Agent: Check the stock level of a specific item as of a given date.

    Args:
        item_name (str): The name of the item to check.
        as_of_date (str): The date (inclusive) for which to check stock, in ISO format (YYYY-MM-DD).

    Returns:
        str: A message indicating the current stock level of the item as of the specified date.
    """
    stock_info = get_stock_level(item_name, as_of_date)
    if not stock_info.empty:
        current_stock = stock_info["current_stock"].iloc[0]
        if current_stock == 0:
            return f"'{item_name}' is not in inventory or has zero stock as of {as_of_date}."
        return f"As of {as_of_date}, there are {current_stock} units of '{item_name}' in stock."
    else:
        return f"No stock information found for '{item_name}' as of {as_of_date}."

@tool
def check_all_inventory(as_of_date: str) -> str:
    """
    Tool for Inventory Agent: Check the stock levels of all items as of a given date.

    Args:
        as_of_date (str): The date (inclusive) for which to check inventory, in ISO format (YYYY-MM-DD).
    Returns:
        str: A summary of all items currently in stock with their quantities as of the specified date.
    """
    inventory = get_all_inventory(as_of_date)
    if inventory:
        summary_lines = [f"As of {as_of_date}, the following items are in stock:"]
        for item, stock in inventory.items():
            summary_lines.append(f"- {item}: {stock} units")
        return "\n".join(summary_lines)
    else:
        return f"No items are currently in stock as of {as_of_date}."

@tool
def check_supplier_delivery_date(input_date: str, quantity: int) -> str:
    """
    Tool for Inventory Agent: Estimate the supplier delivery date based on the requested order quantity and a starting date.

    Delivery lead time increases with order size:
        - ≤10 units: same day
        - 11–100 units: 1 day
        - 101–1000 units: 4 days
        - >1000 units: 7 days

    Args:
        input_date (str): The starting date in ISO format (YYYY-MM-DD).
        quantity (int): The number of units in the order.

    Returns:
        str: Estimated delivery date in ISO format (YYYY-MM-DD).
    """
    delivery_date = get_supplier_delivery_date(input_date, quantity)
    return f"Estimated delivery date for an order of {quantity} units placed on {input_date} is {delivery_date}."   

# Tools for quoting agent
@tool
def search_quotes(search_terms: str, limit: int = 5) -> str:
    """
    Tool for Quoting Agent: Search historical quotes based on provided search terms.

    This function looks for matches in both the original customer request and the quote explanation.
    Results are sorted by most recent order date and limited by the `limit` parameter.

    Args:
        search_terms (str): Comma-separated search terms to match against customer requests and explanations.
            Example: 'glossy paper, cardstock, ceremony'
        limit (int, optional): Maximum number of quote records to return. Default is 5.

    Returns:
        str: A formatted string listing matching quotes with their details.
    """
    # Parse comma-separated string into list
    if isinstance(search_terms, str):
        search_terms = [t.strip() for t in search_terms.split(',') if t.strip()]
    matching_quotes = search_quote_history(search_terms, limit)
    matching_quotes = [q for q in matching_quotes if q['total_amount'] != -1]
    if matching_quotes:
        response_lines = ["Matching quotes found:"]
        for quote in matching_quotes:
            response_lines.append(
                f"- Request: {quote['original_request']}\n"
                f"  Quote Explanation: {quote['quote_explanation']}\n"
                f"  Total Amount: ${quote['total_amount']:.2f}\n"
                f"  Job Type: {quote['job_type']}, Order Size: {quote['order_size']}, Event Type: {quote['event_type']}\n"
                f"  Order Date: {quote['order_date']}"
            )
        return "\n".join(response_lines)
    else:
        return "No matching quotes found for the given search terms."

# Tools for ordering agent

@tool
def fulfill_order(items: str, as_of_date: str) -> str:
    """
    Tool for Sales Agent: Fulfill a customer order by recording sales transactions.

    This checks inventory, calculates pricing with bulk discounts, and records sales.

    Args:
        items (str): A JSON string representing a list of items to sell. Each item must have 'item_name' (str) and 'quantity' (int) keys.
            Example: '[{"item_name": "A4 paper", "quantity": 500}]'
        as_of_date (str): The date for the transaction in ISO format (YYYY-MM-DD).

    Returns:
        str: Confirmation of the sale with itemized details, discounts, and total.
    """
    # Parse items from JSON string
    try:
        if isinstance(items, str):
            items = json.loads(items)
        if isinstance(items, dict):
            items = [items]
    except (json.JSONDecodeError, TypeError) as e:
        return f"Error: Could not parse items. Please provide a valid JSON string like '[{{\"item_name\": \"A4 paper\", \"quantity\": 500}}]'. Error: {e}"
    
    inventory_df = pd.read_sql("SELECT item_name, unit_price FROM inventory", db_engine)
    price_lookup = dict(zip(inventory_df["item_name"], inventory_df["unit_price"]))
    current_inventory = get_all_inventory(as_of_date)
    
    result_lines = [f"Order processed on {as_of_date}:", ""]
    subtotal = 0.0
    failed_items = []
    
    for item in items:
        item_name = item.get("item_name")
        quantity = item.get("quantity", 0)
        
        if item_name not in price_lookup:
            failed_items.append(f"{item_name} (not in catalog)")
            continue
        
        available = current_inventory.get(item_name, 0)
        if available < quantity:
            failed_items.append(f"{item_name} (requested: {quantity}, available: {available})")
            continue
        
        unit_price = price_lookup[item_name]
        line_total = unit_price * quantity
        subtotal += line_total
        
        # Record the sale
        create_transaction(item_name, "sales", quantity, line_total, as_of_date)
        result_lines.append(f"✓ {item_name}: {quantity} units @ ${unit_price:.2f} = ${line_total:.2f}")
    
    # Apply bulk discount
    discount = 0.0
    if subtotal > 100:
        discount = subtotal * 0.10
        result_lines.append(f"\nBulk Discount (10%): -${discount:.2f}")
    
    final_total = subtotal - discount
    result_lines.append(f"Total: ${final_total:.2f}")
    
    if failed_items:
        result_lines.append("\nItems not fulfilled:")
        for item in failed_items:
            result_lines.append(f"  ✗ {item}")
    
    return "\n".join(result_lines)


@tool
def record_transaction(item_name: str, transaction_type: str, quantity: int, price: float, date: str) -> str:
    """
    Tool for Sales Agent: Record a transaction of type 'stock_orders' or 'sales' in the database.

    Args:
        item_name (str): The name of the item involved in the transaction.
        transaction_type (str): Either 'stock_orders' or 'sales'.
        quantity (int): Number of units involved in the transaction.
        price (float): Total price of the transaction.
        date (str): Date of the transaction in ISO 8601 format (YYYY-MM-DD).

    Returns:
        str: A confirmation message indicating that the transaction has been recorded, including the transaction ID.
    """
    try:
        transaction_id = create_transaction(item_name, transaction_type, quantity, price, date)
        return f"Transaction recorded successfully with ID: {transaction_id}."
    except Exception as e:
        return f"Error recording transaction: {e}"
    
@tool
def check_cash_balance(as_of_date: str) -> str:
    """
    Tool for Sales Agent: Check the current cash balance as of a specified date.

    The balance is computed by subtracting total stock purchase costs ('stock_orders')
    from total revenue ('sales') recorded in the transactions table up to the given date.

    Args:
        as_of_date (str): The cutoff date (inclusive) in ISO format (YYYY-MM-DD).

    Returns:
        str: A message indicating the current cash balance as of the given date.
    """
    balance = get_cash_balance(as_of_date)
    return f"As of {as_of_date}, the current cash balance is ${balance:.2f}."

@tool
def get_financial_report(as_of_date: str) -> str:
    """
    Tool for Sales Agent: Generate a complete financial report for the company as of a specific date.

    This includes:
    - Cash balance
    - Inventory valuation
    - Combined asset total
    - Itemized inventory breakdown
    - Top 5 best-selling products

    Args:
        as_of_date (str): The date (inclusive) for which to generate the report, in ISO format (YYYY-MM-DD).
    
    Returns:
        str: A formatted string containing the financial report details.

    """
    report = generate_financial_report(as_of_date)
    report_lines = [
        f"Financial Report as of {report['as_of_date']}:",
        f"Cash Balance: ${report['cash_balance']:.2f}",
        f"Inventory Value: ${report['inventory_value']:.2f}",
        f"Total Assets: ${report['total_assets']:.2f}",
        "Inventory Summary:"
    ]
    for item in report['inventory_summary']:
        report_lines.append(
            f"- {item['item_name']}: {item['stock']} units at ${item['unit_price']:.2f} each, Total Value: ${item['value']:.2f}"
        )
    report_lines.append("Top 5 Best-Selling Products:")
    for product in report['top_selling_products']:
        report_lines.append(
            f"- {product['item_name']}: {product['total_units']} units sold, Total Revenue: ${product['total_revenue']:.2f}"
        )
    return "\n".join(report_lines)

# Set up your agents and create an orchestration agent that will manage them.

inventory_agent = ToolCallingAgent(
    tools=[check_stock_level, check_all_inventory, check_supplier_delivery_date],
    model=model,
    name="inventory_agent",
    max_steps=10,
    description="Handles inventory queries: checking stock levels for specific items, viewing all current inventory, and estimating supplier delivery dates for reorders."
)

quoting_agent = ToolCallingAgent(
    tools=[search_quotes, check_all_inventory, check_stock_level, generate_quote],
    model=model,
    name="quoting_agent",
    max_steps=10,
    description="""Handles quote generation and pricing inquiries. You have these tools:
- search_quotes: Search past quotes. Pass search_terms as a comma-separated string, e.g. 'glossy paper, ceremony'
- check_all_inventory: View all items in stock. Pass as_of_date as YYYY-MM-DD.
- check_stock_level: Check stock for one item. Pass item_name and as_of_date.
- generate_quote: Generate a priced quote. Pass items as a JSON string, e.g. '[{"item_name": "A4 paper", "quantity": 500}]' and as_of_date as YYYY-MM-DD.

Always call the appropriate tool and return the result. Do not make up prices."""
)


sales_agent = ToolCallingAgent(
    tools=[record_transaction, check_cash_balance, get_financial_report, fulfill_order],
    model=model,
    name="sales_agent",
    max_steps=10,
    description="""Handles sales and financial operations. You have these tools:
- fulfill_order: Complete a customer purchase. Pass items as a JSON string, e.g. '[{"item_name": "Glossy paper", "quantity": 200}]' and as_of_date as YYYY-MM-DD. This records sales and increases cash.
- record_transaction: Record stock orders from suppliers only.
- check_cash_balance: Check cash balance as of a date.
- get_financial_report: Generate a full financial report.

When asked to fulfill an order, immediately call fulfill_order with the items JSON and date. Map customer descriptions to catalog names (e.g. 'A4 glossy paper' -> 'Glossy paper', 'heavy cardstock' -> 'Cardstock', 'colored paper' -> 'Colored paper')."""
)
  



# Create orchestrator agent
orchestrator_agent = ToolCallingAgent(
    tools=[],
    model=model,
    managed_agents=[inventory_agent, quoting_agent, sales_agent],
    max_steps=10,
    instructions="""You are an orchestrator for a paper supply company called Beaver's Choice Paper Company. Route requests as follows:

1. For inventory questions (stock levels, delivery dates) → use inventory_agent
2. For price quotes or quote lookups → use quoting_agent  
3. For completing customer orders / fulfilling purchases → use sales_agent with 'fulfill_order' tool

IMPORTANT: When a customer wants to ORDER or BUY items, always route to sales_agent to use 'fulfill_order'. This records the sale and updates cash balance.
Map customer item descriptions to the closest matching catalog item names (e.g. 'A4 glossy paper' → 'Glossy paper', 'heavy cardstock' → 'Cardstock').
Include the request date when delegating to sub-agents."""
)



# Run your test scenarios by writing them here. Make sure to keep track of them.

def run_test_scenarios():
    
    print("Initializing Database...")
    init_database(db_engine, seed=137)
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

    ############
    ############
    ############
    ############
    # INITIALIZE YOUR MULTI AGENT SYSTEM HERE
    ############
    ############
    ############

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

        ############
        ############
        ############
        # USE YOUR MULTI AGENT SYSTEM TO HANDLE THE REQUEST
        ############
        ############
        ############

        response = orchestrator_agent.run(request_with_date)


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
    #generate archirtecture diagram
    graph = Graph('agent_workflow', generate_mermaid_individual())
    md.Mermaid(graph).to_png('agent_workflow.png')
    #DB Initialization and test scenario execution
    results = run_test_scenarios()
