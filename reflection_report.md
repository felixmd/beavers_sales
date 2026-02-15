# Multi-Agent System Reflection Report
## Beaver's Choice Paper Company - Inventory and Quoting System

---

## 1. Agent Workflow Architecture

### Overview

The multi-agent system consists of four agents working together to handle customer inquiries, inventory management, quote generation, and sales fulfillment for a paper supply company.

### Agent Roles and Responsibilities

| Agent | Role | Tools |
|-------|------|-------|
| **Orchestrator** | Routes customer requests to appropriate specialist agents based on request type | N/A (delegates to managed agents) |
| **Inventory Agent** | Handles stock queries, checks availability, estimates supplier delivery dates | `check_stock_level`, `check_all_inventory`, `check_supplier_delivery_date` |
| **Quoting Agent** | Generates price quotes with bulk discounts, searches historical quotes for reference | `search_quotes`, `generate_quote`, `check_all_inventory`, `check_stock_level` |
| **Sales Agent** | Processes customer orders, records transactions, manages financial reporting | `fulfill_order`, `record_transaction`, `check_cash_balance`, `get_financial_report` |

### Design Decisions

1. **Separation of Concerns**: Each agent has a distinct responsibility, preventing overlap and ensuring clear accountability. The Inventory Agent focuses solely on stock data, the Quoting Agent on pricing, and the Sales Agent on transactions.

2. **Orchestrator Pattern**: A central orchestrator routes requests rather than having agents communicate directly. This simplifies the workflow and makes debugging easier.

3. **Tool-Based Architecture**: Each agent accesses the SQLite database through well-defined tools rather than raw SQL. This ensures data integrity and provides a clear audit trail.

4. **Shared Tools**: The Quoting Agent shares `check_stock_level` and `check_all_inventory` with the Inventory Agent because generating accurate quotes requires knowing current availability.

5. **Dedicated `fulfill_order` Tool**: Rather than relying on generic transaction recording, a specialized tool handles customer sales. This ensures sales are recorded correctly (increasing cash) and applies bulk discounts automatically.

---

## 2. Evaluation Results

### Summary of Test Results

The system processed 20 customer requests from `quote_requests_sample.csv`. Key metrics:

- **Starting Cash Balance**: $43,012.41
- **Final Cash Balance**: $44,736.61
- **Net Revenue Generated**: $1,724.20
- **Successful Fulfillments**: 10+ requests (fully or partially)
- **Unfulfilled Requests**: Several (with clear reasons provided)

### Strengths Identified

1. **Accurate Inventory Tracking**: The system correctly tracked stock levels across all transactions. When items were sold, inventory decreased appropriately, and the cash balance increased.

2. **Graceful Handling of Unavailable Items**: When requested items were out of stock or not in catalog, the system provided clear explanations:
   - Request 3: "A4 Paper: Only 272 units available. A3 Paper: Not available in inventory."
   - Request 9: "...unavailability of the following items in our catalog..."

3. **Partial Order Fulfillment**: Rather than rejecting orders entirely, the system fulfilled what it could:
   - Request 2: Successfully fulfilled 500 sheets of colored paper while noting streamers/balloons unavailable
   - Request 7: Fulfilled 500 sheets glossy paper, noted cardstock shortage
   - Request 15: Processed 10,000 A4 sheets and 5,000 A3 sheets with bulk discount

4. **Bulk Discount Application**: Orders over $100 automatically received 10% discount:
   - Request 14: "$200.00 (final charge after a 10% discount: $180.00)"
   - Request 15: "totaling $900.00 after a bulk discount of 10%"

5. **Transparent Pricing**: Responses included itemized costs, making pricing decisions explainable to customers.

### Areas for Improvement

1. **Item Name Matching**: Some requests used different terminology (e.g., "A4 printer paper" vs "A4 paper"), causing catalog mismatches. Fuzzy matching would improve fulfillment rates.

2. **Date Handling**: Some responses referenced incorrect dates (e.g., "October 2023" instead of "April 2025"), indicating the agents occasionally misinterpreted date context.

3. **Proactive Restocking**: The system reacts to shortages but doesn't proactively recommend restocking when inventory falls below minimum levels.

---

## 3. Suggestions for Improvement

### Improvement 1: Fuzzy Item Name Matching

**Problem**: Customer requests often use varied terminology for the same product (e.g., "white printer paper", "A4 paper", "standard copy paper"). The current system requires exact matches.

**Solution**: Implement a fuzzy matching algorithm (e.g., using `fuzzywuzzy` or `rapidfuzz` library) in the inventory lookup tools. When an exact match isn't found, suggest the closest matching items:

Customer: "500 sheets of white printing paper" System: "Did you mean 'A4 paper' or 'Standard copy paper'? Here are available options..."


This would significantly increase successful fulfillment rates.

### Improvement 2: Proactive Inventory Management Agent

**Problem**: The current system only checks inventory when a customer request arrives. It doesn't monitor for low stock or suggest reorders.

**Solution**: Add a fourth worker agent — **Inventory Monitor Agent** — that:
- Periodically checks all items against their `min_stock_level`
- Automatically generates reorder recommendations
- Calculates optimal order quantities based on historical sales velocity
- Alerts when cash balance is insufficient for needed restocks

This would transform the system from reactive to proactive, preventing stockouts before they impact customers.

### Improvement 3: Customer Communication Templates

**Problem**: Response formatting varies between requests, and some responses are overly technical for customer-facing communication.

**Solution**: Create standardized response templates that:
- Always start with order status (fulfilled/partially fulfilled/unable to fulfill)
- Provide clear next steps for the customer
- Hide internal system details (transaction IDs, stock order records)
- Include expected delivery dates prominently

---

## Conclusion

The multi-agent system successfully demonstrates the core capabilities required for inventory management and sales processing. It correctly routes requests, maintains accurate financial records, applies business rules (bulk discounts), and provides transparent explanations for unfulfilled orders. The modular architecture allows for straightforward enhancements, and the identified improvements would further increase customer satisfaction and operational efficiency.
