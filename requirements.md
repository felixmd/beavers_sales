# Beaver's Choice Paper Company - Multi-Agent System

## System Overview

A multi-agent system for inventory management, quoting, and sales operations built using `smolagents`. The system uses an orchestrator pattern where a central agent routes customer requests to specialized worker agents.

### Architecture

Customer Request → Orchestrator → [Inventory Agent | Quoting Agent | Sales Agent] → Database → Response

**Agents:**
- **Orchestrator**: Routes requests to appropriate worker agents
- **Inventory Agent**: Handles stock queries and delivery estimates
- **Quoting Agent**: Generates price quotes with bulk discounts
- **Sales Agent**: Processes customer orders and manages financial operations

---

## Database Schema

**SQLite database: `munder_difflin.db`**

### Tables

#### `inventory`
| Column | Type | Description |
|--------|------|-------------|
| item_name | TEXT | Name of the paper product |
| category | TEXT | Category (paper, product, large_format, specialty) |
| unit_price | REAL | Price per unit |
| current_stock | INTEGER | Initial stock quantity |
| min_stock_level | INTEGER | Reorder threshold |

#### `transactions`
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-generated transaction ID |
| item_name | TEXT | Item involved in transaction |
| transaction_type | TEXT | 'stock_orders' or 'sales' |
| units | INTEGER | Quantity |
| price | REAL | Total transaction value |
| transaction_date | TEXT | ISO format date |

#### `quotes`
| Column | Type | Description |
|--------|------|-------------|
| request_id | INTEGER | Reference to quote_requests |
| total_amount | REAL | Quoted price |
| quote_explanation | TEXT | Pricing rationale |
| order_date | TEXT | Date of quote |
| job_type | TEXT | Customer role |
| order_size | TEXT | small/medium/large |
| event_type | TEXT | Type of event |

#### `quote_requests`
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Request ID |
| mood | TEXT | Customer mood |
| job | TEXT | Customer job title |
| need_size | TEXT | Order size |
| event | TEXT | Event type |
| response | TEXT | Original request text |

---

## Agents & Tools

### Inventory Agent
| Tool | Description |
|------|-------------|
| `check_stock_level(item_name, as_of_date)` | Check stock for a specific item |
| `check_all_inventory(as_of_date)` | List all items in stock |
| `check_supplier_delivery_date(input_date, quantity)` | Estimate delivery lead time |

### Quoting Agent
| Tool | Description |
|------|-------------|
| `search_quotes(search_terms, limit)` | Search historical quotes |
| `generate_quote(items, as_of_date)` | Generate quote with bulk discounts |
| `check_stock_level(item_name, as_of_date)` | Verify item availability |
| `check_all_inventory(as_of_date)` | View current inventory |

### Sales Agent
| Tool | Description |
|------|-------------|
| `fulfill_order(items, as_of_date)` | Process customer sale (increases cash) |
| `record_transaction(item_name, transaction_type, quantity, price, date)` | Log stock orders or sales |
| `check_cash_balance(as_of_date)` | Get current cash balance |
| `get_financial_report(as_of_date)` | Generate full financial report |

---

## API/Usage

### Environment Setup
pip install smolagents pandas numpy sqlalchemy mermaid-py python-dotenv

### Initialize database
init_database(db_engine, seed=137)

### Process a request
response = orchestrator_agent.run("What is the current stock of A4 paper? (Date of request: 2025-04-01)") print(response)


