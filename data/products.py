"""
Initial seed data for the 15 electronics products.
This is the SINGLE SOURCE OF TRUTH — both the left dashboard and the
right storefront read/write from st.session_state.products, which is
initialized from this list. Edit prices/qty/discount here for defaults,
or edit live in the app itself.
"""

INITIAL_PRODUCTS = [
    {
        "id": "P001", "name": "SonicWave Pro Wireless Earbuds", "category": "Audio",
        "price": 4999, "qty": 42, "discount": 20, "rating": 4.3, "reviews": 1284,
        "description": "Active noise cancellation, 30-hr battery life, IPX5 sweat resistance.",
        "img_seed": "earbuds", "badge": "Best Seller",
    },
    {
        "id": "P002", "name": "PulseFit Smartwatch Series 5", "category": "Wearables",
        "price": 8999, "qty": 15, "discount": 15, "rating": 4.5, "reviews": 2310,
        "description": "AMOLED display, SpO2 monitor, 7-day battery, 100+ workout modes.",
        "img_seed": "smartwatch", "badge": "Amazon's Choice",
    },
    {
        "id": "P003", "name": "BoomBox Ultra Bluetooth Speaker", "category": "Audio",
        "price": 3499, "qty": 0, "discount": 10, "rating": 4.1, "reviews": 897,
        "description": "360-degree sound, 24-hr playtime, IP67 waterproof, party lights.",
        "img_seed": "speaker", "badge": None,
    },
    {
        "id": "P004", "name": "VividView 55-inch 4K Smart TV", "category": "Television",
        "price": 42999, "qty": 8, "discount": 25, "rating": 4.6, "reviews": 3421,
        "description": "HDR10+, Dolby Vision, built-in streaming apps, voice remote.",
        "img_seed": "tv", "badge": "Deal of the Day",
    },
    {
        "id": "P005", "name": "AeroBook 14 Ultrabook Laptop", "category": "Computers",
        "price": 54999, "qty": 5, "discount": 12, "rating": 4.4, "reviews": 1567,
        "description": "Intel i5, 16GB RAM, 512GB SSD, 14-inch FHD display, 1.2kg.",
        "img_seed": "laptop", "badge": None,
    },
    {
        "id": "P006", "name": "NovaX Flagship Smartphone", "category": "Mobiles",
        "price": 32999, "qty": 27, "discount": 18, "rating": 4.5, "reviews": 5602,
        "description": "6.7-inch AMOLED, 108MP camera, 5000mAh battery, 5G ready.",
        "img_seed": "smartphone", "badge": "Best Seller",
    },
    {
        "id": "P007", "name": "GameSphere X Console", "category": "Gaming",
        "price": 39999, "qty": 3, "discount": 8, "rating": 4.7, "reviews": 2890,
        "description": "4K gaming @ 120fps, 1TB SSD, ray tracing, includes one controller.",
        "img_seed": "console", "badge": "Trending",
    },
    {
        "id": "P008", "name": "ClickShot DSLR Camera Kit", "category": "Cameras",
        "price": 47999, "qty": 6, "discount": 14, "rating": 4.4, "reviews": 743,
        "description": "24.2MP APS-C sensor, 4K video, dual lens kit, WiFi transfer.",
        "img_seed": "camera", "badge": None,
    },
    {
        "id": "P009", "name": "CinemaBar 5.1 Home Theater", "category": "Audio",
        "price": 15999, "qty": 11, "discount": 22, "rating": 4.2, "reviews": 612,
        "description": "5.1 channel surround sound, wireless subwoofer, HDMI ARC.",
        "img_seed": "hometheater", "badge": None,
    },
    {
        "id": "P010", "name": "PureAir Smart Purifier", "category": "Home Appliances",
        "price": 6999, "qty": 0, "discount": 10, "rating": 4.0, "reviews": 455,
        "description": "HEPA H13 filter, covers 500 sq ft, app-controlled, silent mode.",
        "img_seed": "purifier", "badge": None,
    },
    {
        "id": "P011", "name": "FrostZone Double-Door Smart Fridge", "category": "Home Appliances",
        "price": 38999, "qty": 4, "discount": 16, "rating": 4.3, "reviews": 389,
        "description": "254L capacity, inverter compressor, WiFi diagnostics, frost-free.",
        "img_seed": "fridge", "badge": None,
    },
    {
        "id": "P012", "name": "QuickHeat Convection Microwave", "category": "Home Appliances",
        "price": 8499, "qty": 19, "discount": 20, "rating": 4.1, "reviews": 921,
        "description": "28L capacity, convection + grill + microwave, auto-cook menus.",
        "img_seed": "microwave", "badge": None,
    },
    {
        "id": "P013", "name": "SpinMax 7kg Washing Machine", "category": "Home Appliances",
        "price": 21999, "qty": 2, "discount": 13, "rating": 4.2, "reviews": 674,
        "description": "Fully automatic front load, 1200 RPM, 12 wash programs, inverter motor.",
        "img_seed": "washer", "badge": None,
    },
    {
        "id": "P014", "name": "NetEdge WiFi 6 Router", "category": "Networking",
        "price": 3999, "qty": 33, "discount": 30, "rating": 4.5, "reviews": 1893,
        "description": "WiFi 6, dual-band, covers 2500 sq ft, parental controls, mesh-ready.",
        "img_seed": "router", "badge": "Deal of the Day",
    },
    {
        "id": "P015", "name": "ChargeUp 20000mAh Power Bank", "category": "Accessories",
        "price": 1999, "qty": 58, "discount": 25, "rating": 4.4, "reviews": 4210,
        "description": "65W fast charging, dual USB-C, digital display, airline safe.",
        "img_seed": "powerbank", "badge": "Best Seller",
    },
]
