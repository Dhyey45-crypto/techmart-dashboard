"""
Cart, pricing and order-tracking helpers. All functions operate on
st.session_state so both halves of the app always read the same live data.
"""
import time
import random
import streamlit as st


def get_product(pid: str):
    for p in st.session_state.products:
        if p["id"] == pid:
            return p
    return None


def discounted_price(product: dict) -> float:
    return round(product["price"] * (1 - product["discount"] / 100), 2)


def add_to_cart(pid: str, qty: int = 1):
    product = get_product(pid)
    if not product or product["qty"] <= 0:
        return False
    qty = min(qty, product["qty"])
    st.session_state.cart[pid] = st.session_state.cart.get(pid, 0) + qty
    st.session_state.last_added = pid
    st.session_state.last_added_time = time.time()
    return True


def remove_from_cart(pid: str):
    if pid in st.session_state.cart:
        del st.session_state.cart[pid]


def update_cart_qty(pid: str, qty: int):
    if qty <= 0:
        remove_from_cart(pid)
    else:
        st.session_state.cart[pid] = qty


def cart_items_detailed():
    items = []
    for pid, qty in st.session_state.cart.items():
        product = get_product(pid)
        if product:
            items.append({
                "id": pid,
                "name": product["name"],
                "qty": qty,
                "unit_price": discounted_price(product),
                "line_total": round(discounted_price(product) * qty, 2),
                "img_seed": product["img_seed"],
            })
    return items


def cart_subtotal():
    return round(sum(i["line_total"] for i in cart_items_detailed()), 2)


def cart_count():
    return sum(st.session_state.cart.values())


def place_order(address: str):
    order_id = "TM" + str(random.randint(100000, 999999))
    order = {
        "order_id": order_id,
        "items": cart_items_detailed(),
        "total": cart_subtotal(),
        "address": address,
        "placed_at": time.time(),
        "eta_minutes": random.choice([10, 15, 20]),
    }
    # Deduct purchased quantity from live inventory — dashboard reflects this instantly.
    for item in order["items"]:
        product = get_product(item["id"])
        if product:
            product["qty"] = max(0, product["qty"] - item["qty"])

    st.session_state.orders.append(order)
    st.session_state.cart = {}
    st.session_state.last_order_id = order_id
    return order


ORDER_STAGES = ["Order Placed", "Packed", "Out for Delivery", "Delivered"]


def order_stage(order: dict) -> int:
    """Quick-commerce style live stage based on elapsed real time since placing the order."""
    elapsed_min = (time.time() - order["placed_at"]) / 60
    eta = order["eta_minutes"]
    if elapsed_min >= eta:
        return 3
    elif elapsed_min >= eta * 0.66:
        return 2
    elif elapsed_min >= eta * 0.25:
        return 1
    return 0
