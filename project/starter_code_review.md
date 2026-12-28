# Step 2: Starter Code Review (`project_starter.py`)

## Function descriptions

| Function | Purpose | Notes / gotchas |
|---|---|---|
| `generate_sample_inventory(paper_supplies, coverage, seed)` | Builds a random subset (~40%) of the paper catalogue with starting stock and unit prices. | Setup only. Seeded, so reproducible. |
| `init_database(db_engine, seed)` | Creates `transactions`, `quote_requests`, `quotes`, `inventory` tables. Seeds $50,000 starting cash (a `sales` row with no item) and one `stock_orders` row per item. | Setup only. Needs the CSVs in the working directory. |
| `create_transaction(item_name, transaction_type, quantity, price, date)` | Inserts a `stock_orders` or `sales` row. Returns the new row id. | No stock or cash validation. Our tools must check first. |
| `get_all_inventory(as_of_date)` | Dict of `{item: stock}` for items with stock > 0 at a date. | Out-of-stock items are omitted. |
| `get_stock_level(item_name, as_of_date)` | One-row DataFrame (`item_name`, `current_stock`) for one item. | Returns 0 for unknown items. Read `["current_stock"].iloc[0]`. |
| `get_supplier_delivery_date(input_date_str, quantity)` | Delivery date: <=10 units same day, <=100 +1 day, <=1000 +4 days, >1000 +7 days. | Pure date maths. Falls back to today on a bad date. |
| `get_cash_balance(as_of_date)` | Sales revenue minus stock purchases up to a date. | Returns 0.0 on error, which can hide failures. |
| `generate_financial_report(as_of_date)` | Cash, inventory value, total assets, per-item summary, top 5 sellers. | Valued from the `inventory` table's unit prices. Slow-ish (one query per item). |
| `search_quote_history(search_terms, limit)` | Past quotes matching terms in the request text or explanation. | Terms are joined with AND, so use 1-3 broad terms. |

## Behaviours that shape the design
- Stock is derived: `sum(stock_orders) - sum(sales)` where `transaction_date <= as_of_date`.
- A restock should be recorded with `transaction_date = delivery date`, so it only counts once delivered.
- A sale can be recorded with a negative result, so the Sales agent must check stock first.
- Cash is checked only if we do it. The Inventory agent must call `get_cash_balance` before reordering.
- The stub has issues to fix: `init_database()` is called without `db_engine`, and `response` is undefined until the system is wired in.

## Helper to agent assignment (every helper used)

| Agent | Tools | Helpers |
|---|---|---|
| Orchestrator | none (routes only) | n/a |
| Inventory | `check_stock`, `list_inventory`, `check_delivery`, `check_cash`, `reorder_stock` | `get_stock_level`, `get_all_inventory`, `get_supplier_delivery_date`, `get_cash_balance`, `create_transaction` (stock_orders) |
| Quoting | `find_past_quotes`, `build_quote` | `search_quote_history` + custom discount logic |
| Sales Fulfilment | `record_sale`, `financial_report` | `create_transaction` (sales), `generate_financial_report` |
| Setup (not an agent) | database init in the test harness | `init_database`, `generate_sample_inventory` |
