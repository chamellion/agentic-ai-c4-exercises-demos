# Reflection Report

## Agent workflow and architecture

The system has four agents, built with smolagents. The workflow diagram is in `agent_workflow_diagram.png`.

- **Orchestrator agent**: the only agent that talks to the customer. It reads the request, pulls out the items, quantities, request date and delivery deadline, and passes tasks to the worker agents in order. It then writes the final reply. It has no tools of its own, so it cannot change data directly.
- **Inventory agent**: owns stock and supplier lead times. It checks stock (`get_stock_level`, `get_all_inventory`), checks delivery time (`get_supplier_delivery_date`), checks cash (`get_cash_balance`) and reorders only the missing quantity (`create_transaction` with `stock_orders`).
- **Quoting agent**: owns pricing. It looks at similar past quotes (`search_quote_history`) and builds a quote that applies bulk discounts to larger lines.
- **Sales fulfilment agent**: owns finishing the order. It records each sale (`create_transaction` with `sales`) and runs a financial report (`generate_financial_report`) as a health check before large orders.

The order is: inventory check, then quote, then sale. I chose this because a quote is only useful if the stock can actually be supplied in time, and a sale should only be recorded once both of those are settled. I kept the responsibilities separate so no tool belongs to more than one agent. For example, only the inventory agent works with supplier delivery times. Four agents were enough, so I stayed under the limit of five.

Stock, cash and deadline rules are enforced inside the tools rather than left to the language model. This keeps the important decisions consistent. A restock is refused if the supplier cannot deliver before the deadline or if it would leave too little cash. A sale is refused if there is not enough stock or the goods would arrive too late.

## Evaluation results

All 20 requests in `quote_requests_sample.csv` were run, and the output is in `test_results.csv`.

Strengths:
- Cash balance changed across the run (11 different values), so sales and restocks were really recorded in the database.
- Several orders were fulfilled in full or in part, for example requests 1, 2, 4, 7, 14 and 18, with a price per line and a bulk discount where it applied.
- Impossible requests were not forced through. Requests 3, 6, 15, 17, 19 and 20 were refused or only partly filled, and the reply explained why (not enough stock, delivery too late for the deadline, or an item the company does not sell).
- The customer reply is built in code from the sales and rejection records, not written freely by the language model. Each total is the sum of the lines actually sold, prices come from the quote, and delivery dates are checked against the deadline before a sale is recorded. Each unsupplied item has a reason. Internal errors are logged and never shown to the customer.

Weaknesses:
- Replies can list many unsupplied items when stock is low, because the sample data has little stock at the start.
- The customer is assumed to accept every quote, so there is no negotiation step.

## Suggestions for improvement

1. **Offer alternatives for out-of-stock items.** When an item is unavailable, the inventory agent could suggest similar items that are in stock, so fewer requests end in a refusal.
2. **Use past quotes to set prices.** Prices currently come from a fixed markup and fixed discount levels. Using the historical quotes to set prices by order size and event type would make quotes more competitive.
3. **Let the customer accept or change the quote.** A customer agent could accept, decline or ask for a different quantity, which would test the system more realistically.
