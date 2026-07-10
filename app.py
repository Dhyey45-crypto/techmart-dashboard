"""
TechMart — Live Dual-Panel Retail Dashboard
=============================================
LEFT  half : Live editable inventory dashboard (Plotly analytics + sentiment).
RIGHT half : Amazon-inspired storefront that reads the SAME session_state data,
             so edits on the left update prices/stock/discounts on the right
             instantly, with a full cart -> checkout -> quick-commerce
             order-tracking journey.

Run:  streamlit run app.py
"""
import copy
import time
import random

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit.components.v1 as components

from data.products import INITIAL_PRODUCTS
from utils.sentiment import analyze_review
from utils.data_manager import (
    get_product, discounted_price, add_to_cart, remove_from_cart,
    update_cart_qty, cart_items_detailed, cart_subtotal, cart_count,
    place_order, order_stage, ORDER_STAGES,
)
from utils.components import (
    countdown_timer_html, confetti_and_crackers_html, spin_wheel_html,
    sound_ping_html, ad_banner_html, scroll_to_html,
)

# ----------------------------------------------------------------------
# PAGE CONFIG + THEME
# ----------------------------------------------------------------------
st.set_page_config(page_title="TechMart — Electronics", page_icon="🛒", layout="wide")

with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ----------------------------------------------------------------------
# SESSION STATE INIT
# ----------------------------------------------------------------------
def init_state():
    defaults = {
        "products": copy.deepcopy(INITIAL_PRODUCTS),
        "cart": {},
        "orders": [],
        "page": "store",              # store | cart | checkout | confirmation
        "focus_pid": None,
        "slide_idx": {},
        "deal_end_ts": int((time.time() + 3 * 3600) * 1000),
        "last_added": None,
        "last_added_time": 0,
        "seed_reviews": {},
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()

IMG_BASE = "https://picsum.photos/seed"


def product_image_url(seed: str, idx: int, w=520, h=380):
    return f"{IMG_BASE}/{seed}{idx}/{w}/{h}"


SAMPLE_VIDEO_URL = "https://www.w3schools.com/html/mov_bbb.mp4"
ADD_SOUND_URL = "https://actions.google.com/sounds/v1/cartoon/pop.ogg"
ORDER_SOUND_URL = "https://actions.google.com/sounds/v1/cartoon/clang_and_wobble.ogg"

# ----------------------------------------------------------------------
# TOP NAVBAR
# ----------------------------------------------------------------------
st.markdown(
    f"""
    <div class="tm-navbar">
        <div class="tm-logo">Tech<span>Mart</span> 🛒</div>
        <div>Deliver to <b>Jaipur, 302001</b></div>
        <div>🛒 Cart <span class="tm-cart-badge">{cart_count()}</span></div>
    </div>
    <div class="tm-substrip">
        <span>🖥️ Electronics</span><span>📱 Mobiles</span><span>🎧 Audio</span>
        <span>🏠 Home Appliances</span><span>🎮 Gaming</span><span>📷 Cameras</span>
        <span>🔥 Today's Deals</span>
    </div>
    """,
    unsafe_allow_html=True,
)

components.html(countdown_timer_html(st.session_state.deal_end_ts), height=52)
st.markdown(ad_banner_html(), unsafe_allow_html=True)

# ----------------------------------------------------------------------
# TWO EQUAL HALVES
# ----------------------------------------------------------------------
left_col, right_col = st.columns([1, 1], gap="medium")

# ========================================================================
# LEFT HALF — LIVE DASHBOARD
# ========================================================================
with left_col:
    st.markdown('<div class="tm-section-title">📊 Live Inventory Dashboard</div>', unsafe_allow_html=True)
    st.caption("Edit price / quantity / discount below — the storefront on the right updates instantly.")

    products = st.session_state.products
    df_all = pd.DataFrame(products)

    # ---- Sliders (dynamic filters that drive the right side too) ----
    with st.container():
        st.markdown('<div class="tm-dash-card">', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            min_p, max_p = int(df_all["price"].min()), int(df_all["price"].max())
            price_range = st.slider("💰 Store price filter (₹)", min_p, max_p, (min_p, max_p), key="price_slider")
        with c2:
            stock_threshold = st.slider("⚠️ Low-stock alert threshold", 0, 20, 5, key="stock_slider")
        st.markdown("</div>", unsafe_allow_html=True)

    # ---- Click-to-focus product table ----
    st.markdown('<div class="tm-dash-card">', unsafe_allow_html=True)
    st.markdown("**🔍 Click a row to open that product's box on the right →**")
    display_df = df_all[["id", "name", "qty", "price", "discount"]].rename(
        columns={"id": "ID", "name": "Product", "qty": "Qty", "price": "Price (₹)", "discount": "Disc %"}
    )
    try:
        event = st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            on_select="rerun",
            selection_mode="single-row",
            key="product_table",
        )
        rows = event.selection.rows if hasattr(event, "selection") else []
        if rows:
            st.session_state.focus_pid = display_df.iloc[rows[0]]["ID"]
            st.session_state.page = "store"
    except TypeError:
        # Older Streamlit without on_select support — fall back to a selector.
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        chosen = st.selectbox(
            "Focus product (upgrade Streamlit ≥1.35 for click-to-select)",
            options=display_df["ID"], format_func=lambda x: get_product(x)["name"],
        )
        if st.button("🔎 Open this product on the right"):
            st.session_state.focus_pid = chosen
            st.session_state.page = "store"
    st.markdown("</div>", unsafe_allow_html=True)

    # ---- Editable inventory table ----
    with st.expander("✏️ Edit inventory (price / qty / discount) — live-syncs to storefront", expanded=False):
        edit_df = df_all[["id", "name", "qty", "price", "discount"]].rename(
            columns={"id": "ID", "name": "Product", "qty": "Qty", "price": "Price (₹)", "discount": "Disc %"}
        )
        edited = st.data_editor(
            edit_df,
            use_container_width=True,
            hide_index=True,
            disabled=["ID", "Product"],
            key="product_editor",
            column_config={
                "Qty": st.column_config.NumberColumn(min_value=0, step=1),
                "Price (₹)": st.column_config.NumberColumn(min_value=0, step=50),
                "Disc %": st.column_config.NumberColumn(min_value=0, max_value=80, step=1),
            },
        )
        for _, row in edited.iterrows():
            p = get_product(row["ID"])
            if p:
                p["qty"] = int(row["Qty"])
                p["price"] = float(row["Price (₹)"])
                p["discount"] = float(row["Disc %"])

    # ---- Plotly analytics ----
    df_live = pd.DataFrame(st.session_state.products)
    df_live["final_price"] = df_live.apply(lambda r: discounted_price(r), axis=1)
    df_live["revenue_potential"] = df_live["final_price"] * df_live["qty"]

    st.markdown('<div class="tm-dash-card">', unsafe_allow_html=True)
    tab1, tab2, tab3 = st.tabs(["📦 Stock Levels", "💵 Revenue Potential", "🏷️ Discount Mix"])
    with tab1:
        colors = ["#CC0C39" if q <= stock_threshold else "#146eb4" for q in df_live["qty"]]
        fig = go.Figure(go.Bar(x=df_live["name"], y=df_live["qty"], marker_color=colors))
        fig.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=90), yaxis_title="Units in stock")
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)
        low_stock = df_live[df_live["qty"] <= stock_threshold]["name"].tolist()
        if low_stock:
            st.warning("⚠️ Low / out of stock: " + ", ".join(low_stock))
    with tab2:
        fig2 = px.bar(df_live, x="name", y="revenue_potential", color="category",
                       labels={"revenue_potential": "Revenue potential (₹)", "name": ""})
        fig2.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=90))
        fig2.update_xaxes(tickangle=45)
        st.plotly_chart(fig2, use_container_width=True)
    with tab3:
        fig3 = px.pie(df_live, names="name", values="discount", hole=0.45)
        fig3.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig3, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # ---- Sentiment analysis (TextBlob) on selected product's reviews ----
    st.markdown('<div class="tm-dash-card">', unsafe_allow_html=True)
    st.markdown("**🧠 Customer Review Sentiment (TextBlob)**")
    focus_pid = st.session_state.focus_pid or df_live.iloc[0]["id"]
    focus_product = get_product(focus_pid)
    st.caption(f"Currently analyzing reviews for: **{focus_product['name']}**")
    review_text = st.text_area(
        "Paste or write a customer review to analyze:",
        placeholder="e.g. Amazing sound quality but battery drains fast...",
        key="review_input",
    )
    if review_text:
        result = analyze_review(review_text)
        g1, g2 = st.columns([1, 1])
        with g1:
            gauge = go.Figure(go.Indicator(
                mode="gauge+number", value=result["polarity"],
                domain={"x": [0, 1], "y": [0, 1]},
                gauge={"axis": {"range": [-1, 1]},
                       "bar": {"color": "#FF9900"},
                       "steps": [
                           {"range": [-1, -0.05], "color": "#f8d7da"},
                           {"range": [-0.05, 0.05], "color": "#eee"},
                           {"range": [0.05, 1], "color": "#d4edda"},
                       ]},
                title={"text": "Polarity"},
            ))
            gauge.update_layout(height=220, margin=dict(l=10, r=10, t=40, b=10))
            st.plotly_chart(gauge, use_container_width=True)
        with g2:
            st.metric("Sentiment", f"{result['emoji']} {result['label']}")
            st.metric("Subjectivity", result["subjectivity"])
    st.markdown("</div>", unsafe_allow_html=True)

# ========================================================================
# RIGHT HALF — AMAZON-INSPIRED STOREFRONT
# ========================================================================
with right_col:
    nav1, nav2, nav3 = st.columns(3)
    with nav1:
        if st.button("🛍️ Store", use_container_width=True):
            st.session_state.page = "store"
    with nav2:
        if st.button(f"🛒 Cart ({cart_count()})", use_container_width=True):
            st.session_state.page = "cart"
    with nav3:
        if st.button(f"📦 My Orders ({len(st.session_state.orders)})", use_container_width=True):
            st.session_state.page = "orders"

    # -------------------- STORE PAGE --------------------
    if st.session_state.page == "store":
        st.markdown('<div class="tm-section-title">🛍️ TechMart Storefront</div>', unsafe_allow_html=True)
        search = st.text_input("🔎 Search TechMart", placeholder="Search earbuds, laptops, TVs...")

        visible = [
            p for p in st.session_state.products
            if price_range[0] <= discounted_price(p) <= price_range[1]
            and (search.lower() in p["name"].lower() or search == "")
        ]

        # Play sound + balloons once right after an add-to-cart action
        if st.session_state.last_added and time.time() - st.session_state.last_added_time < 1.5:
            components.html(sound_ping_html(ADD_SOUND_URL, str(st.session_state.last_added_time)), height=0)
            st.balloons()

        cols = st.columns(2)
        for i, p in enumerate(visible):
            pid = p["id"]
            anchor = f"prod-{pid}"
            highlighted = "tm-highlighted" if pid == st.session_state.focus_pid else ""
            idx = st.session_state.slide_idx.get(pid, 0)

            with cols[i % 2]:
                st.markdown(f'<div id="{anchor}" class="tm-card {highlighted}">', unsafe_allow_html=True)

                if p.get("badge"):
                    st.markdown(f'<span class="tm-badge">{p["badge"]}</span>', unsafe_allow_html=True)

                img_url = product_image_url(p["img_seed"], idx)
                st.markdown(
                    f'<div class="tm-img-wrap"><img src="{img_url}" /></div>',
                    unsafe_allow_html=True,
                )
                pc1, pc2, pc3 = st.columns([1, 2, 1])
                with pc1:
                    if st.button("◀", key=f"prev-{pid}"):
                        st.session_state.slide_idx[pid] = (idx - 1) % 3
                        st.rerun()
                with pc3:
                    if st.button("▶", key=f"next-{pid}"):
                        st.session_state.slide_idx[pid] = (idx + 1) % 3
                        st.rerun()

                with st.expander("🎬 Marketing video"):
                    st.video(SAMPLE_VIDEO_URL)

                st.markdown(f"**{p['name']}**")
                st.markdown(
                    f'<span class="tm-rating">{"★"*int(round(p["rating"]))}{"☆"*(5-int(round(p["rating"])))}</span>'
                    f'<span class="tm-rating-count">{p["rating"]} ({p["reviews"]:,})</span>',
                    unsafe_allow_html=True,
                )
                final_price = discounted_price(p)
                st.markdown(
                    f'<div class="tm-price-row">'
                    f'<span class="tm-price-now">₹{final_price:,.0f}</span>'
                    f'<span class="tm-price-orig">₹{p["price"]:,.0f}</span>'
                    f'<span class="tm-discount-pct">({p["discount"]:.0f}% off)</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                st.caption(p["description"])

                if p["qty"] <= 0:
                    st.markdown('<span class="tm-stock-out">⚡ OUT OF STOCK</span>', unsafe_allow_html=True)
                    st.button("Add to Cart", key=f"add-{pid}", disabled=True, use_container_width=True)
                else:
                    stock_class = "tm-stock-low" if p["qty"] <= stock_threshold else "tm-stock-ok"
                    st.markdown(f'<span class="{stock_class}">In stock — {p["qty"]} left</span>', unsafe_allow_html=True)
                    if st.button("🛒 Add to Cart", key=f"add-{pid}", use_container_width=True):
                        add_to_cart(pid, 1)
                        st.rerun()

                st.markdown("</div>", unsafe_allow_html=True)

        if st.session_state.focus_pid:
            components.html(scroll_to_html(f"prod-{st.session_state.focus_pid}"), height=0)

        st.markdown('<div class="tm-section-title">🎡 Spin & Win</div>', unsafe_allow_html=True)
        components.html(
            spin_wheel_html(["5% OFF", "10% OFF", "FREE DELIVERY", "15% OFF", "TRY AGAIN", "20% OFF"], "main"),
            height=340,
        )

    # -------------------- CART PAGE --------------------
    elif st.session_state.page == "cart":
        st.markdown('<div class="tm-section-title">🛒 Your Cart</div>', unsafe_allow_html=True)
        items = cart_items_detailed()
        if not items:
            st.info("Your cart is empty. Head to the Store tab to add products!")
        else:
            for item in items:
                c1, c2, c3, c4 = st.columns([3, 2, 2, 1])
                c1.markdown(f"**{item['name']}**")
                new_qty = c2.number_input("Qty", min_value=0, value=item["qty"], key=f"qty-{item['id']}")
                c3.markdown(f"₹{item['line_total']:,.0f}")
                if c4.button("❌", key=f"rm-{item['id']}"):
                    remove_from_cart(item["id"])
                    st.rerun()
                if new_qty != item["qty"]:
                    update_cart_qty(item["id"], int(new_qty))
                    st.rerun()

            st.markdown("---")
            st.markdown(f"### Subtotal: ₹{cart_subtotal():,.0f}")
            if st.button("✅ Proceed to Checkout", use_container_width=True):
                st.session_state.page = "checkout"
                st.rerun()

    # -------------------- CHECKOUT PAGE --------------------
    elif st.session_state.page == "checkout":
        st.markdown('<div class="tm-section-title">📦 Checkout</div>', unsafe_allow_html=True)
        items = cart_items_detailed()
        if not items:
            st.info("Your cart is empty.")
        else:
            with st.form("checkout_form"):
                st.markdown("**🚚 Delivery Address**")
                name = st.text_input("Full name")
                address = st.text_area("Address", placeholder="House no, street, city, PIN")
                st.markdown("**💳 Payment (simulation only — no real charge)**")
                pay_method = st.radio("Payment method", ["Card", "UPI", "Cash on Delivery"], horizontal=True)
                if pay_method == "Card":
                    cc1, cc2 = st.columns(2)
                    cc1.text_input("Card number", placeholder="4242 4242 4242 4242")
                    cc2.text_input("Expiry / CVV", placeholder="12/29  •  123")
                elif pay_method == "UPI":
                    st.text_input("UPI ID", placeholder="yourname@upi")

                st.markdown(f"**Order total: ₹{cart_subtotal():,.0f}**")
                submitted = st.form_submit_button("🎉 Place Order", use_container_width=True)

            if submitted:
                if not name or not address:
                    st.error("Please fill in your name and address.")
                else:
                    order = place_order(f"{name}, {address}")
                    st.session_state.page = "confirmation"
                    st.rerun()

    # -------------------- CONFIRMATION / ORDERS PAGE --------------------
    elif st.session_state.page in ("confirmation", "orders"):
        title = "🎉 Order Confirmed!" if st.session_state.page == "confirmation" else "📦 My Orders"
        st.markdown(f'<div class="tm-section-title">{title}</div>', unsafe_allow_html=True)

        if st.session_state.page == "confirmation" and st.session_state.orders:
            components.html(confetti_and_crackers_html(), height=10)
            components.html(sound_ping_html(ORDER_SOUND_URL, str(time.time())), height=0)
            st.success(f"🎊 Order **{st.session_state.last_order_id}** placed successfully! Congratulations! 🎊")

        if not st.session_state.orders:
            st.info("No orders yet — place one from the Cart!")
        else:
            for order in reversed(st.session_state.orders):
                with st.container():
                    st.markdown('<div class="tm-dash-card">', unsafe_allow_html=True)
                    st.markdown(f"**Order {order['order_id']}** — ₹{order['total']:,.0f}")
                    for it in order["items"]:
                        st.caption(f"• {it['name']} × {it['qty']}")

                    stage = order_stage(order)
                    pct = (stage / (len(ORDER_STAGES) - 1)) * 100
                    stages_html = "".join(
                        f'<span class="tm-track-stage {"done" if i <= stage else ""}">{s}</span>'
                        for i, s in enumerate(ORDER_STAGES)
                    )
                    st.markdown(
                        f'{stages_html}<div class="tm-track-line"><div class="tm-track-fill" '
                        f'style="width:{pct}%;"></div></div>',
                        unsafe_allow_html=True,
                    )
                    if stage < 3:
                        st.caption(f"⏱️ Estimated delivery in ~{order['eta_minutes']} minutes (quick-commerce style). "
                                   f"Refresh to update status.")
                    else:
                        st.caption("✅ Delivered — enjoy your new gadget!")
                    st.markdown("</div>", unsafe_allow_html=True)

        if st.button("🔄 Refresh order status"):
            st.rerun()
        if st.button("🛍️ Continue Shopping"):
            st.session_state.page = "store"
            st.rerun()

st.markdown("---")
st.caption("TechMart demo dashboard · Built with Streamlit, Plotly & TextBlob · All payments are simulated.")
