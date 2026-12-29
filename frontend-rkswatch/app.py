from flask import Flask, render_template, abort
from config import Config
from data import (
    CATEGORIES,
    PRODUCTS,
    CART_ITEMS,
    CUSTOMER_ORDERS,
    WISHLIST_ITEMS,
    FAQS,
    ADMIN_PRODUCTS,
    ADMIN_ORDERS_RECENT,
    ADMIN_ORDERS_ALL,
    ADMIN_REVIEWS,
    ADMIN_USERS,
    ADMIN_TRANSACTIONS,
    ADMIN_DAILY_REVENUE,
    ADMIN_CATEGORY_SHARE,
)

app = Flask(__name__)
app.config.from_object(Config)


@app.context_processor
def inject_globals():
    return {
        "site_name": app.config["SITE_NAME"],
        "hotline": app.config["HOTLINE"],
        "nav_categories": CATEGORIES,
        "wishlist_count": len(WISHLIST_ITEMS),
        "cart_count": len(CART_ITEMS),
        "products_count": len(PRODUCTS),
    }


# ---------------------------------------------------------------------------
# Storefront & Customer Routes
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    featured = [p for p in PRODUCTS if p.get("featured")]
    newest = [p for p in PRODUCTS if p.get("is_new")]
    bestsellers = sorted(
        [p for p in PRODUCTS if p.get("best_seller_rank")],
        key=lambda x: x["best_seller_rank"],
    )
    return render_template(
        "index.html",
        active_nav="home",
        categories=CATEGORIES,
        featured_products=featured,
        newest_products=newest,
        bestseller_products=bestsellers,
    )


@app.route("/produk")
def catalog():
    return render_template(
        "pages/catalog.html",
        active_nav="catalog",
        categories=CATEGORIES,
        products=PRODUCTS,
    )


@app.route("/produk/<slug>")
def product_detail(slug):
    product = next((p for p in PRODUCTS if p["slug"] == slug), None)
    if not product:
        abort(404)
    related = [p for p in PRODUCTS if p["slug"] != slug][:3]
    raw_gallery = product.get("gallery")
    if raw_gallery:
        gallery = raw_gallery
    else:
        gallery = [
            {"src": product["image"], "label": "Utama"},
            {"src": "smartwatch-premium/elite-x/saddle-brown/front.jpg", "label": "Tampilan 2"},
            {"src": "smartwatch-olahraga/apex-x1/arctic-lime/front.jpg", "label": "Tampilan 3"},
        ]
    return render_template(
        "pages/product_detail.html",
        active_nav="catalog",
        product=product,
        related_products=related,
        gallery=gallery,
    )


@app.route("/kategori")
def categories():
    return render_template(
        "pages/categories.html",
        active_nav="categories",
        categories=CATEGORIES,
    )


@app.route("/keranjang")
def cart():
    subtotal = sum(i["price"] * i["qty"] for i in CART_ITEMS)
    recommendations = [
        {"name": "RKSWATCH Active S1 Midnight Black", "price_fmt": "Rp 1.899.000", "old_price": "Rp 2.099.000", "image": "smartwatch-harian/matte-graphite-black/front.jpg", "slug": "smartvyn-active-s1"},
        {"name": "RKSWATCH Stride X1 Performance Orange", "price_fmt": "Rp 2.699.000", "old_price": None, "image": "smartwatch-olahraga/stride-x1/performance-orange/front.jpg", "slug": "rkswatch-stride-x1"},
        {"name": "RKSWATCH Tactical Trail", "price_fmt": "Rp 2.899.000", "old_price": None, "image": "smartwatch-olahraga/tactical/matte-graphite-black/front.jpg", "slug": "smartvyn-fit-pro-trail"},
        {"name": "RKSWATCH Elite X Espresso Black", "price_fmt": "Rp 4.299.000", "old_price": None, "image": "smartwatch-premium/elite-x/espresso-black/front.jpg", "slug": "smartvyn-elite-x"},
    ]
    return render_template(
        "pages/cart.html",
        active_nav="",
        cart_items=CART_ITEMS,
        subtotal=subtotal,
        recommendations=recommendations,
    )


@app.route("/checkout")
def checkout():
    subtotal = sum(i["price"] * i["qty"] for i in CART_ITEMS)
    return render_template(
        "pages/checkout.html",
        active_nav="",
        cart_items=CART_ITEMS,
        subtotal=subtotal,
    )


@app.route("/konfirmasi-pesanan")
def order_confirmation():
    subtotal = sum(i["price"] * i["qty"] for i in CART_ITEMS)
    return render_template(
        "pages/order_confirmation.html",
        active_nav="",
        cart_items=CART_ITEMS,
        subtotal=subtotal,
    )


@app.route("/tentang")
def about():
    return render_template("pages/about.html", active_nav="about")


@app.route("/bantuan")
def support():
    return render_template("pages/support.html", active_nav="support", faqs=FAQS)


@app.route("/masuk")
@app.route("/login")
def login():
    return render_template("pages/auth.html", default_tab="login")


@app.route("/daftar")
@app.route("/register")
def register():
    return render_template("pages/auth.html", default_tab="register")


@app.route("/akun")
def account_orders():
    return render_template(
        "pages/account_orders.html",
        active_nav="",
        active_account_tab="orders",
        orders=CUSTOMER_ORDERS,
    )


@app.route("/akun/profil")
def profile():
    return render_template(
        "pages/profile.html",
        active_nav="",
        active_account_tab="profile",
    )


@app.route("/akun/wishlist")
def wishlist():
    suggestions = [p for p in PRODUCTS if p["slug"] in ("smartvyn-active-s1", "smartvyn-band-lite")]
    return render_template(
        "pages/wishlist.html",
        active_nav="",
        active_account_tab="wishlist",
        wishlist_items=WISHLIST_ITEMS,
        suggestions=suggestions,
    )


# ---------------------------------------------------------------------------
# Admin Panel Routes
# ---------------------------------------------------------------------------
@app.route("/admin")
def admin_dashboard():
    top_products = [
        {"name": "RKSWATCH Active S1", "sold": "14 terjual", "revenue": "Rp 16.786.000", "image": "smartwatch-harian/silver-mist/front.jpg"},
        {"name": "RKSWATCH Fit Pro", "sold": "11 terjual", "revenue": "Rp 27.489.000", "image": "smartwatch-olahraga/apex-x1/arctic-lime/front.jpg"},
        {"name": "RKSWATCH Elite X", "sold": "6 terjual", "revenue": "Rp 25.794.000", "image": "smartwatch-premium/elite-x/saddle-brown/front.jpg"},
    ]
    return render_template(
        "pages/admin/dashboard.html",
        active_admin="dashboard",
        search_placeholder="Cari produk, ID pesanan, atau pelanggan...",
        top_products=top_products,
        recent_orders=ADMIN_ORDERS_RECENT,
    )


@app.route("/admin/produk")
def admin_products():
    return render_template(
        "pages/admin/products.html",
        active_admin="products",
        search_placeholder="Cari nama produk atau SKU...",
        products=ADMIN_PRODUCTS,
    )


@app.route("/admin/pesanan")
def admin_orders():
    return render_template(
        "pages/admin/orders.html",
        active_admin="orders",
        search_placeholder="Cari ID pesanan atau nama pelanggan...",
        orders=ADMIN_ORDERS_ALL,
    )


@app.route("/admin/ulasan")
def admin_reviews():
    return render_template(
        "pages/admin/reviews.html",
        active_admin="reviews",
        search_placeholder="Cari ulasan berdasarkan produk atau nama pembeli...",
        reviews=ADMIN_REVIEWS,
    )


@app.route("/admin/laporan")
def admin_reports():
    return render_template(
        "pages/admin/reports.html",
        active_admin="reports",
        search_placeholder="Cari transaksi atau ID laporan...",
        transactions=ADMIN_TRANSACTIONS,
        daily_revenue=ADMIN_DAILY_REVENUE,
        category_share=ADMIN_CATEGORY_SHARE,
    )


@app.route("/admin/pengguna")
def admin_users():
    return render_template(
        "pages/admin/users.html",
        active_admin="users",
        search_placeholder="Cari nama atau email pengguna...",
        users=ADMIN_USERS,
    )


@app.route("/admin/pengaturan")
def admin_settings():
    return render_template(
        "pages/admin/settings.html",
        active_admin="settings",
        topbar_title="Pengaturan & Keamanan",
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
