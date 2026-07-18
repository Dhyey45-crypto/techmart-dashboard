# TechMart — Live Dual-Panel Retail Dashboard
## 🔗 [Launch the Live App](https://techmart-dashboard-7zayj6nwdusrv8xagksep4.streamlit.app/)

An Amazon-inspired electronics storefront split into **two synchronized halves**:

- **Left half — Live Dashboard:** editable inventory table (price / qty / discount),
  Plotly analytics (stock levels, revenue potential, discount mix), a click-to-focus
  product selector, and TextBlob-powered review sentiment analysis.
- **Right half — Storefront:** 15 product boxes with zoomable images, an image
  slider, marketing video, live pricing, out-of-stock flashing, add-to-cart sound +
  balloons, a spin-the-wheel coupon game, rotating ad banners, and a full
  cart → checkout → quick-commerce-style order tracking journey.

Editing a product's price/qty/discount on the **left** instantly updates the
**right**, because both halves read from the same `st.session_state.products`.

---

## 1. Project structure

```
techmart-dashboard/
├── app.py                  # main Streamlit app (entry point)
├── requirements.txt
├── README.md
├── assets/
│   └── style.css            # Amazon-inspired theme
├── data/
│   └── products.py          # seed data for the 15 products
└── utils/
    ├── __init__.py
    ├── components.py        # countdown timer, confetti, spin wheel, sound, ads (HTML/JS)
    ├── data_manager.py       # cart / checkout / order-tracking logic
    └── sentiment.py          # TextBlob review sentiment helper
```

## 2. Setup in VS Code

1. **Open the folder** `techmart-dashboard` in VS Code.
2. **Open a terminal** in VS Code (`` Ctrl+` `` / `` Cmd+` ``).
3. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   ```
   Activate it:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`
4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
5. **Download TextBlob's corpora** (one-time, needed for sentiment analysis):
   ```bash
   python -m textblob.download_corpora
   ```

## 3. Run the app

```bash
streamlit run app.py
```

Streamlit will print a local URL, typically:

```
Local URL: http://localhost:8501
```

It should also open automatically in your browser. If not, paste that URL
into any browser tab.

## 4. How to use it

- **Edit inventory:** expand "✏️ Edit inventory" on the left and change any
  Qty / Price / Discount cell — watch the right-side cards, charts, and
  out-of-stock flags update immediately.
- **Click-to-focus:** click a row in the product table on the left — the
  matching product box on the right gets highlighted and auto-scrolled into
  view. (Requires Streamlit ≥ 1.35; the app falls back to a dropdown selector
  automatically on older versions.)
- **Shop the journey:** Store → Add to Cart (🎈 + sound) → Cart tab → Checkout
  (address + simulated payment) → Confirmation (🎉 confetti + crackers +
  sound) → My Orders (live quick-commerce-style progress bar with ETA).
- **Spin & Win:** scroll down on the right half for a spin-the-wheel coupon
  game.
- **Sentiment tool:** paste any customer review text on the left panel to see
  its live polarity/subjectivity gauge via TextBlob.

## 5. Customizing

- **Products:** edit `data/products.py` to change the default 15 products,
  their category, starting price/qty/discount, description, or badge.
- **Images/Video:** the app uses royalty-free placeholder services
  (`picsum.photos` for images, a public sample `.mp4` for video) so it runs
  out of the box. Swap `product_image_url()` and `SAMPLE_VIDEO_URL` in
  `app.py` for your real product photography/video URLs, or point them at
  local files served from an `assets/` subfolder.
- **Theme colors:** all Amazon-style colors (navy `#131921`, orange `#FF9900`,
  yellow buttons, price-red `#B12704`) live in `assets/style.css`.
- **Deal countdown:** the top flash-sale timer length is set in `app.py` via
  `st.session_state.deal_end_ts` (defaults to 3 hours from app start).

## 6. Notes on "payment gateway"

The checkout form is a **UI simulation only** — it does not process real
payments or store card data anywhere. To go live you'd integrate a real
gateway (e.g., Razorpay/Stripe) server-side; that's intentionally out of
scope here since it requires PCI-compliant handling and API keys.

## 7. Troubleshooting

- **Blank / broken images:** `picsum.photos` requires an internet connection.
  If you're offline, swap in local image paths.
- **`ModuleNotFoundError`:** make sure your virtual environment is activated
  before running `pip install -r requirements.txt`.
- **Click-to-select row doesn't work:** run `pip install --upgrade streamlit`
  to get the `on_select` dataframe API (Streamlit ≥ 1.35).
- **Port already in use:** run `streamlit run app.py --server.port 8502`.
