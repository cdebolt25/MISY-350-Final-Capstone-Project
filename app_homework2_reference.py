"""
Smart Coffee Kiosk - Streamlit Dashboard
CRUD operations on inventory and orders with JSON persistence.
"""
 
## Import libraries
import json
import uuid
from pathlib import Path
import streamlit as st

## Data paths
BASE_DIR = Path(__file__).parent
INVENTORY_FILE = BASE_DIR / "inventory.json"
ORDERS_FILE = BASE_DIR / "orders.json"

## Load inventory
if INVENTORY_FILE.exists():
    with open(INVENTORY_FILE, "r", encoding="utf-8") as f:
        inventory = json.load(f)
else:
    inventory = []

## Load orders
if ORDERS_FILE.exists():
    with open(ORDERS_FILE, "r", encoding="utf-8") as f:
        orders = json.load(f)
else:
    orders = []


def save_inventory():
    """Write current inventory to JSON."""
    with open(INVENTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(inventory, f, indent=4)


def save_orders():
    """Write current orders to JSON."""
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, indent=4)


## Page config
st.set_page_config(page_title="Smart Coffee Kiosk", layout="wide")
st.title("Smart Coffee Kiosk")
st.markdown("Track inventory, place orders, and manage stock.")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(
    ["Place Order", "View Inventory", "Restock", "Manage Orders"]
)

## TAB 1: Place Order 
with tab1:
    st.header("Place Order")
    if not inventory:
        st.warning("No items in inventory. Add items first.")
    else:
        item_names = [item["name"] for item in inventory]
        selected_name = st.selectbox("Select Item", item_names)
        quantity = st.number_input("Quantity", min_value=1, value=1, step=1)
        customer_name = st.text_input("Customer Name", placeholder="Enter name")

        if st.button("Place Order"):
            if not customer_name.strip():
                st.error("Please enter a customer name.")
            else:
                item = next((i for i in inventory if i["name"] == selected_name), None)
                if item is None:
                    st.error("Item not found.")
                elif item["stock"] < quantity:
                    st.error("Out of Stock")
                else:
                    item["stock"] -= quantity
                    total = round(item["price"] * quantity, 2)
                    order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"

                    order_record = {
                        "order_id": order_id,
                        "customer": customer_name.strip(),
                        "item": selected_name,
                        "item_id": item["id"],
                        "quantity": quantity,
                        "total": total,
                        "status": "Placed",
                    }
                    orders.append(order_record)
                    save_inventory()
                    save_orders()

                    st.success("Order Placed!")
                    with st.expander("Receipt", expanded=True):
                        st.write(f"**Order ID:** {order_record['order_id']}")
                        st.write(f"**Item:** {order_record['item']}")
                        st.write(f"**Customer:** {order_record['customer']}")
                        st.write(f"**Quantity:** {order_record['quantity']}")
                        st.write(f"**Total:** ${order_record['total']:.2f}")
                        st.write(f"**Status:** {order_record['status']}")

## TAB 2: View & Search Inventory
with tab2:
    st.header("View & Search Inventory")
    search = st.text_input("Search by name", placeholder="Filter items...")
    filtered = (
        [i for i in inventory if search.lower() in i["name"].lower()]
        if search.strip()
        else inventory
    )
    total_stock = sum(i["stock"] for i in inventory)
    st.metric("Total Items in Stock", total_stock)

    if not filtered:
        st.info("No items match your search.")
    else:
        LOW_STOCK = 10
        for item in filtered:
            low = item["stock"] < LOW_STOCK
            if low:
                st.markdown(
                    f"**{item['name']}** — ${item['price']:.2f} — "
                    f":red[**{item['stock']} in stock**] (low stock)"
                )
            else:
                st.markdown(
                    f"• **{item['name']}** — ${item['price']:.2f} — {item['stock']} in stock"
                )

## TAB 3: Restock 
with tab3:
    st.header("Restock")
    if not inventory:
        st.warning("No items in inventory.")
    else:
        item_names = [item["name"] for item in inventory]
        restock_name = st.selectbox("Select item to restock", item_names)
        add_amount = st.number_input(
            "Amount to add",
            min_value=1,
            value=10,
            step=1,
            help="Enter how many units to add to current stock.",
        )

        if st.button("Update Stock"):
            item = next((i for i in inventory if i["name"] == restock_name), None)
            if item is not None:
                item["stock"] += add_amount
                save_inventory()
                st.success(f"Stock updated. **{restock_name}** now has {item['stock']} in stock.")

## TAB 4: Manage Orders
with tab4:
    st.header("Manage Orders")
    active_orders = [o for o in orders if o.get("status") == "Placed"]
    if not active_orders:
        st.info("No active orders to manage.")
    else:
        options = [
            f"{o['order_id']} — {o['customer']} — {o['item']} x{o['quantity']} (${o['total']:.2f})"
            for o in active_orders
        ]
        selected_idx = st.selectbox(
            "Select order to cancel",
            range(len(options)),
            format_func=lambda i: options[i],
        )

        if st.button("Cancel Order"):
            order = active_orders[selected_idx]
            order["status"] = "Cancelled"
            item = next((i for i in inventory if i["id"] == order["item_id"]), None)
            if item is not None:
                item["stock"] += order["quantity"]
            save_inventory()
            save_orders()
            st.success("Order Cancelled and Stock Refunded.")

        st.subheader("Active orders")
        for o in active_orders:
            st.write(f"- **{o['order_id']}** — {o['customer']}: {o['item']} x{o['quantity']} — ${o['total']:.2f}")
