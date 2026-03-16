import streamlit as st
import json
from pathlib import Path
from datetime import datetime
import uuid
import time

st.set_page_config(page_title="Smart Coffee Kiosk Application", layout="centered")

st.title("Smart Coffee Kiosk Application")

if "order" not in st.session_state:
    st.session_state["order"] = [
        {"order_id" : "order_101", "item_id" : 2, "quantity" : 2, "status" : "placed", "total": 8.50, "customer" : "Jerry", "item" : "Latte"},
        {"order_id" : "order_102", "item_id" : 3, "quantity" : 1, "status" : "placed", "total": 3.75, "customer" : "Sasha", "item" : "Cold Brew"}
    ]

if "next_order_id_number" not in st.session_state:
    st.session_state["next_order_id_number"] = 103

json_file = Path("inventory.json")
if json_file.exists():
    with open(json_file, "r") as f:
        inventory = json.load(f)
else:
# Default data if file doesn't exist
    inventory = []

tab1, tab2, tab3, tab4 = st.tabs(["Place Order", "View & Search Inventory", "Restock", "Manage Orders"])

with tab1:
    st.markdown("### Place your order!")
    item_names = []
    for item in inventory:
        item_names.append(item["name"])

    selected_item = st.selectbox("Select item", item_names)
    quantity = st.number_input("Please select quantity",step=1)
    customer_name = st.text_input("Please enter your name:",placeholder="Jane Doe")
    place_order_btn = st.button("Place Order", use_container_width=True)

    if place_order_btn:
        with st.spinner("Placing order..."):
            time.sleep(5)

            selected_inventory_item = None

            for item in inventory:
                if item["name"] == selected_item:
                    selected_inventory_item = item
                    break

            if selected_inventory_item["stock"] >= quantity:
                selected_inventory_item["stock"] = selected_inventory_item["stock"] - quantity
                total_price = selected_inventory_item["price"] * quantity

                new_order_id = "order_" + str(st.session_state["next_order_id_number"])
                st.session_state["next_order_id_number"] += 1

                order_dictionary = {
                    "order_id": new_order_id,
                    "customer": customer_name,
                    "item": selected_item,
                    "quantity": quantity,
                    "total": total_price,
                    "status": "Placed"
                }

                st.session_state['order'].append(order_dictionary)

                with open(json_file, "w") as f:
                    json.dump(inventory, f, indent=4)

                st.success("Order Placed!")

                with st.expander("Order Receipt", expanded=True):
                    st.markdown(f"Order ID: {order_dictionary['order_id']}")
                    st.markdown(f"Customer: {customer_name}")
                    st.markdown(f"Item: {selected_item}")
                    st.markdown(f"Quantity: {quantity}")
                    st.markdown(f"Total: ${total_price:.2f}")
                    st.markdown(f"Status: {order_dictionary['status']}")

            else:
                st.error("Out of Stock")

with tab2:

    st.markdown("### Inventory Overview")
    st.dataframe(inventory)

    total_stock = sum(item["stock"] for item in inventory)
    st.write("Total Items in Stock", total_stock)
    
    search = st.text_input("Search items by name")

    filtered_inventory = []

    for item in inventory:
        if search.lower() in item["name"].lower():
            filtered_inventory.append(item)

    if search:
        st.dataframe(filtered_inventory)
    else:
        st.dataframe(inventory)

with tab3:
    st.markdown("### Restock Items")
    restock = st.selectbox("Select item to restock", item_names)
    quantityrestock = st.number_input("Please enter new amount",step=1)

    if st.button("Restock Item"):
        with st.spinner(f"Updating stock for {restock}..."):
            time.sleep(2)
            update = False
            for item in inventory:
                if restock == item["name"]:
                    item["stock"] = quantityrestock
                    update = True

            if update:
                with open(json_file, "w") as f:
                    json.dump(inventory, f, indent=4)
                    st.success("Item Restocked!")

            else:
                st.error("Restock request was not processed")

    st.dataframe(inventory)

with tab4:
    st.markdown("### Manage Orders")
    st.dataframe(st.session_state['order'])

    cancel = st.selectbox("Select active order", [o["order_id"] for o in st.session_state['order']])

    if st.button("Cancel Order"):
        with st.spinner("Processing cancellation..."):
            time.sleep(3)
            for item in st.session_state['order']:
                if item["order_id"] == cancel:
                    
                    for asset in inventory:
                        if asset["name"] == item["item"]:
                            asset["stock"] += item["quantity"]

                    item['status'] = "cancelled"
                    with open(json_file, "w") as f:
                        json.dump(inventory, f, indent=4)

                    st.success("Order Cancelled and Stock Refunded")

        st.markdown('### Current Orders')
        st.dataframe(st.session_state["order"])

            


