# Reflection Report

## Agent workflow and architecture

The system has four agents, built with smolagents. The workflow diagram is in `agent_workflow_diagram.png`.

- **Orchestrator agent**: the only agent that talks to the customer. It reads the request, registers the original request lines (items, quantities, request date and delivery deadline) with its one tool, `register_request`, and passes tasks to the worker agents in order. It cannot change stock or sales data directly, and it does not write the final customer message (the system builds that from the recorded results).
- **Inventory agent**: owns stock and supplier lead times. It checks stock (`get_stock_level`, `get_all_inventory`), checks delivery time (`get_supplier_delivery_date`), checks cash (`get_cash_balance`) and reorders only the missing quantity (`create_transaction` with `stock_orders`).
- **Quoting agent**: owns pricing. It looks at similar past quotes (`search_quote_history`) and builds a quote that applies bulk discounts to larger lines.
- **Sales fulfilment agent**: owns finishing the order. It records each sale (`create_transaction` with `sales`) and runs a financial report (`generate_financial_report`) as a health check before large orders.

The order is: inventory check, then quote, then sale. I chose this because a quote is only useful if the stock can actually be supplied in time, and a sale should only be recorded once both of those are settled. I kept the responsibilities separate so no tool belongs to more than one agent. For example, only the inventory agent works with supplier delivery times. Four agents were enough, so I stayed under the limit of five.

Stock, cash and deadline rules are enforced inside the tools rather than left to the language model. This keeps the important decisions consistent. A restock is refused if the supplier cannot deliver before the deadline or if it would leave too little cash. A sale is refused if there is not enough stock, if it is for an item or quantity the customer did not ask for, or if the availability date is outside the window from the request date to the deadline. The registered request is the reference for all of these checks, so what the customer originally asked for stays fixed while the agents work.

## Evaluation results

All 20 requests in `quote_requests_sample.csv` were run, and the output is in `test_results.csv`.

Strengths:
- Cash balance changed on 12 of the 20 requests, so sales and restocks were really recorded in the database.
- 17 of the 20 requests had a confirmed sale, with a price per line and a bulk discount where it applied. For example, request 6 confirms all 200 cardstock requested.
- Impossible parts of requests were not forced through. Items we do not sell (A3 paper and printer paper in request 3, poster board in request 16) are reported as not sold, and out-of-stock or too-late items get a reason. Three requests (2, 4 and 20) had nothing sold.
- The customer reply is built in code from the sales and rejection records, not written freely by the language model. Each total is the sum of the lines actually sold, prices come from the quote, and quantities are checked against what the customer asked for (sold plus remaining always equals the requested quantity). Each unsupplied item has a reason, and a reason is dropped once a line is fully sold. I checked all 20 replies against their original requests for dates, quantities and totals and found no mismatches. Internal errors are logged and never shown to the customer.

Weaknesses:
- Replies can list many unsupplied items when stock is low, because the sample data has little stock at the start and earlier orders use it up. Some partial orders are small, such as request 10, where only 1 of 300 cardstock could be sold.
- When a line is only partly filled, the reason can be worded oddly, for example "remaining 456 x A4 paper: only 9544 units are available" in request 3. It is accurate but could be clearer.
- Item matching is approximate. A customer's wording is matched to the closest catalogue item, and a wrong match is possible, although different paper sizes (A3 against A4) are now kept apart.
- The customer is assumed to accept every quote, so there is no negotiation step.

## Suggestions for improvement

1. **Offer alternatives for out-of-stock items.** When an item is unavailable, the inventory agent could suggest similar items that are in stock, so fewer requests end in a refusal.
2. **Use past quotes to set prices.** Prices currently come from a fixed markup and fixed discount levels. Using the historical quotes to set prices by order size and event type would make quotes more competitive.
3. **Let the customer accept or change the quote.** A customer agent could accept, decline or ask for a different quantity, which would test the system more realistically.
