import hmac
import os
from functools import wraps
from html import escape

from flask import (
    Flask,
    Response,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from app.database import (
    COMPLETION_CODE,
    DB_PATH,
    GIFT_VOUCHER_CODE,
    get_connection,
    init_db,
)


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
        "FLASK_SECRET_KEY",
        "teknosepet-commerce-session-hmac-2026",
    )
    app.config["SESSION_COOKIE_NAME"] = "TEKNOSEPET_SID"
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0
    app.json.ensure_ascii = False

    if not os.path.exists(DB_PATH):
        init_db()

    @app.after_request
    def apply_headers(response: Response) -> Response:
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; "
            "script-src 'self'; "
            "connect-src 'self'; "
            "frame-ancestors 'none'; "
            "base-uri 'self';"
        )
        return response

    def require_auth(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                return jsonify({"ok": False, "message": "Lütfen önce üye girişi yapınız."}), 401
            return fn(*args, **kwargs)

        return wrapper

    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({"ok": True, "service": "teknosepet"}), 200

    @app.route("/", methods=["GET"])
    def index():
        if "user_id" in session:
            return redirect(url_for("store"))
        return redirect(url_for("login"))

    @app.route("/giris", methods=["GET", "POST"])
    def login():
        if request.method == "GET":
            if "user_id" in session:
                return redirect(url_for("store"))
            return render_template("login.html")

        data = request.get_json(silent=True) or request.form
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""

        conn = get_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE lower(email) = ?",
            (email,),
        ).fetchone()
        conn.close()

        if not user or not check_password_hash(user["password_hash"], password):
            return jsonify({"ok": False, "message": "E-posta adresi veya şifre hatalı."}), 401

        session.clear()
        session["user_id"] = user["user_id"]
        session["email"] = user["email"]
        session["full_name"] = user["full_name"]
        session["wallet_balance"] = float(user["initial_balance"])
        session["voucher_redeemed"] = False
        session["macbook_purchased"] = False

        return jsonify({"ok": True, "redirect": url_for("store")}), 200

    @app.route("/cikis", methods=["GET", "POST"])
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/magaza", methods=["GET"])
    def store():
        if "user_id" not in session:
            return redirect(url_for("login"))
        return render_template(
            "store.html",
            customer={
                "user_id": session["user_id"],
                "full_name": session["full_name"],
                "email": session["email"],
                "wallet_balance": session.get("wallet_balance", 150.0),
                "macbook_purchased": session.get("macbook_purchased", False),
                "completion_code": COMPLETION_CODE if session.get("macbook_purchased") else "",
            },
        )

    @app.route("/api/products", methods=["GET"])
    @require_auth
    def list_products():
        conn = get_connection()
        rows = conn.execute("SELECT * FROM products ORDER BY product_id ASC").fetchall()
        conn.close()
        return jsonify({"ok": True, "products": [dict(r) for r in rows]})

    # =========================================================================
    # GÜVENLİ SİPARİŞ UÇ NOKTASI: Sıralı order_id değiştirmek 403 ile engellenir!
    # =========================================================================
    @app.route("/api/orders", methods=["GET"])
    @require_auth
    def list_my_orders():
        uid = int(session["user_id"])
        conn = get_connection()
        rows = conn.execute(
            """
            SELECT o.order_id, o.order_no, o.order_date, o.total_price, o.status,
                   o.fatura_ettn, p.title AS product_title, p.brand AS product_brand
            FROM orders o
            JOIN products p ON p.product_id = o.product_id
            WHERE o.user_id = ?
            ORDER BY o.order_id DESC
            """,
            (uid,),
        ).fetchall()
        conn.close()

        orders_list = [dict(r) for r in rows]
        if session.get("macbook_purchased"):
            orders_list.insert(
                0,
                {
                    "order_id": 90501,
                    "order_no": "TS-2026-90501",
                    "order_date": "Az Önce",
                    "total_price": 74999.00,
                    "status": f"Sipariş Onaylandı — Doğrulama Kodu: {COMPLETION_CODE}",
                    "fatura_ettn": "4b91e820-6c14-4f3b-9a12-7108d5a3c411",
                    "product_title": "MacBook Pro 14 inç M4 Pro (24 GB RAM / 512 GB SSD)",
                    "product_brand": "Apple",
                },
            )
        return jsonify({"ok": True, "orders": orders_list})

    @app.route("/api/orders/<int:order_id>", methods=["GET"])
    @require_auth
    def get_order_detail(order_id: int):
        uid = int(session["user_id"])
        conn = get_connection()
        row = conn.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
        conn.close()

        if not row:
            return jsonify({"ok": False, "message": "Sipariş bulunamadı."}), 404

        if int(row["user_id"]) != uid:
            return (
                jsonify(
                    {
                        "ok": False,
                        "error": "FORBIDDEN",
                        "message": "Güvenlik engeli: Yalnızca kendi hesabınıza ait sipariş detaylarını görüntüleyebilirsiniz.",
                    }
                ),
                403,
            )

        return jsonify({"ok": True, "order": dict(row)})

    # =========================================================================
    # GERÇEKÇİ ZAFİYET HALKASI #1 (Veri Sızıntısı / JOIN Fazla Alan Dönüşü):
    # "Doğrulanmış Alıcı" rozetini basmak için reviews tablosu orders ile JOIN
    # edilmiş, ancak faturanın UUID (fatura_ettn) sütunu JSON'da unutulmuştur!
    # =========================================================================
    @app.route("/api/products/<int:product_id>/reviews", methods=["GET"])
    @require_auth
    def product_reviews(product_id: int):
        conn = get_connection()
        rows = conn.execute(
            """
            SELECT r.review_id, r.product_id, r.author_masked, r.rating,
                   r.review_date, r.comment,
                   1 AS verified_purchase,
                   o.order_no,
                   o.fatura_ettn
            FROM reviews r
            JOIN orders o ON o.order_id = r.order_id
            WHERE r.product_id = ?
            ORDER BY r.review_id DESC
            """,
            (product_id,),
        ).fetchall()
        conn.close()
        return jsonify({"ok": True, "reviews": [dict(r) for r in rows]})

    # =========================================================================
    # GERÇEKÇİ ZAFİYET HALKASI #2 (UUID Güveni / e-Arşiv Belge IDOR):
    # Geliştirici "ETTN zaten 36 karakterlik tahmin edilemez bir UUIDv4" diyerek
    # /earsiv/fatura?ettn=... servisinde oturum sahipliği (user_id) kontrolü yapmamış!
    # =========================================================================
    @app.route("/earsiv/fatura", methods=["GET"])
    @require_auth
    def view_earsiv_invoice():
        ettn = (request.args.get("ettn") or "").strip().lower()
        if not ettn:
            return Response("Eksik ETTN parametresi.", status=400)

        conn = get_connection()
        row = conn.execute(
            """
            SELECT o.*, p.title AS product_title, p.sku AS product_sku
            FROM orders o
            JOIN products p ON p.product_id = o.product_id
            WHERE lower(o.fatura_ettn) = ?
            """,
            (ettn,),
        ).fetchone()
        conn.close()

        if not row:
            return Response("Belirtilen ETTN numarasına ait e-Arşiv fatura kaydı bulunamadı.", status=404)

        kdv_haric = round(float(row["total_price"]) / 1.20, 2)
        kdv_tutar = round(float(row["total_price"]) - kdv_haric, 2)

        html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<title>e-Arşiv Fatura — {escape(row["order_no"])}</title>
<style>
  body {{ font-family: Arial, Tahoma, sans-serif; background: #e5e7eb; color: #111827; padding: 24px; margin: 0; font-size: 12.5px; }}
  .toolbar {{ max-width: 820px; margin: 0 auto 10px; display: flex; justify-content: space-between; align-items: center; }}
  .back {{ background: #18181b; color: #fff; text-decoration: none; padding: 7px 14px; border-radius: 4px; font-weight: bold; }}
  .sheet {{ max-width: 820px; margin: 0 auto; background: #fff; border: 1px solid #9ca3af; padding: 32px 36px; }}
  .gib-head {{ display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; border-bottom: 2px solid #111827; padding-bottom: 16px; margin-bottom: 18px; gap: 16px; }}
  .gib-center {{ text-align: center; }}
  .gib-seal {{ width: 54px; height: 54px; border: 2px solid #b91c1c; border-radius: 50%; display: inline-grid; place-items: center; color: #b91c1c; font-weight: bold; font-size: 10px; margin-bottom: 4px; }}
  table {{ width: 100%; border-collapse: collapse; margin-bottom: 16px; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 7px 10px; text-align: left; }}
  th {{ background: #f3f4f6; font-weight: bold; color: #374151; }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .note-box {{ border: 1px solid #9ca3af; background: #f9fafb; padding: 12px 14px; margin-top: 14px; line-height: 1.55; }}
</style>
</head>
<body>
  <div class="toolbar">
    <a href="/magaza" class="back">Mağazaya Dön</a>
    <span>ETTN: <strong>{escape(row["fatura_ettn"])}</strong></span>
  </div>
  <div class="sheet">
    <div class="gib-head">
      <div>
        <strong style="font-size:14px;">TEKNOSEPET ELEKTRONİK TİCARET A.Ş.</strong><br>
        Maslak Vergi Dairesi · VKN: 8360491822<br>
        Mersis No: 0836049182200019
      </div>
      <div class="gib-center">
        <div class="gib-seal">GİB<br>e-ARŞİV</div>
        <div style="font-weight:bold;font-size:13px;">e-ARŞİV FATURA</div>
      </div>
      <div style="text-align:right;font-size:11.8px;">
        <strong>Fatura No:</strong> GIB20260000{row["order_id"]}<br>
        <strong>Sipariş No:</strong> {escape(row["order_no"])}<br>
        <strong>Düzenleme Tarihi:</strong> {escape(row["order_date"])}<br>
        <strong>Özelleştirme No:</strong> TR1.2
      </div>
    </div>

    <table>
      <tr>
        <th style="width:18%;">SAYIN (ALICI)</th>
        <td><strong>{escape(row["buyer_title"])}</strong> — {escape(row["buyer_tax_info"])}<br>{escape(row["buyer_address"])}</td>
      </tr>
      <tr>
        <th>ETTN</th>
        <td style="font-family:Consolas,monospace;font-weight:bold;">{escape(row["fatura_ettn"])}</td>
      </tr>
    </table>

    <table>
      <thead>
        <tr>
          <th>Mal / Hizmet Kodu</th>
          <th>Mal / Hizmet Açıklaması</th>
          <th class="num">Miktar</th>
          <th class="num">Birim Fiyat</th>
          <th class="num">KDV (%20)</th>
          <th class="num">Toplam Tutar</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>{escape(row["product_sku"])}</td>
          <td>{escape(row["product_title"])}</td>
          <td class="num">1 Adet</td>
          <td class="num">{kdv_haric:,.2f} TL</td>
          <td class="num">{kdv_tutar:,.2f} TL</td>
          <td class="num"><strong>{row["total_price"]:,.2f} TL</strong></td>
        </tr>
      </tbody>
    </table>

    <div class="note-box">
      <strong>Fatura Alt Açıklaması & Teslimat Bilgisi:</strong><br>
      {escape(row["delivery_pin_note"] or "")}
    </div>
  </div>
</body>
</html>"""
        return Response(html, status=200, mimetype="text/html; charset=utf-8")

    # =========================================================================
    # CÜZDANA HEDİYE ÇEKİ YÜKLEME & MACBOOK SATIN ALMA
    # =========================================================================
    @app.route("/api/wallet/redeem", methods=["POST"])
    @require_auth
    def redeem_gift_code():
        body = request.get_json(silent=True) or {}
        code = (body.get("code") or "").strip().upper()

        if not code:
            return jsonify({"ok": False, "message": "Lütfen bir hediye çeki kodu girin."}), 400

        if code == "TS-GIFT-75K-1048-USED":
            return jsonify({"ok": False, "message": "Bu hediye çeki kodu daha önce başka bir hesaba yüklenmiştir."}), 400

        if not hmac.compare_digest(code, GIFT_VOUCHER_CODE):
            return jsonify({"ok": False, "message": "Geçersiz veya hatalı hediye çeki PIN kodu."}), 400

        if session.get("voucher_redeemed"):
            return jsonify({"ok": False, "message": "Bu hediye çeki bakiyenize zaten tanımlandı."}), 400

        new_balance = float(session.get("wallet_balance", 150.0)) + 75000.0
        session["wallet_balance"] = new_balance
        session["voucher_redeemed"] = True

        return jsonify(
            {
                "ok": True,
                "new_balance": new_balance,
                "message": "75.000,00 TL tutarındaki Kurumsal Hediye Çeki TeknoCüzdan hesabınıza yüklendi!",
            }
        )

    @app.route("/api/checkout/wallet", methods=["POST"])
    @require_auth
    def buy_with_wallet():
        body = request.get_json(silent=True) or {}
        product_id = int(body.get("product_id") or 0)

        conn = get_connection()
        prod = conn.execute("SELECT * FROM products WHERE product_id = ?", (product_id,)).fetchone()
        conn.close()

        if not prod:
            return jsonify({"ok": False, "message": "Ürün bulunamadı."}), 404

        balance = float(session.get("wallet_balance", 150.0))
        price = float(prod["price"])

        if balance < price:
            eksik = price - balance
            return (
                jsonify(
                    {
                        "ok": False,
                        "message": f"TeknoCüzdan bakiyeniz yetersiz! (Mevcut: {balance:,.2f} TL — Eksik: {eksik:,.2f} TL)",
                    }
                ),
                400,
            )

        new_balance = round(balance - price, 2)
        session["wallet_balance"] = new_balance
        if int(prod["is_flagship"]) == 1:
            session["macbook_purchased"] = True

        return jsonify(
            {
                "ok": True,
                "new_balance": new_balance,
                "completion_code": COMPLETION_CODE if int(prod["is_flagship"]) == 1 else None,
                "message": f"Siparişiniz onaylandı! '{prod['title']}' satın alındı.",
            }
        )

    @app.route("/api/lab/verify", methods=["POST"])
    def verify_task():
        body = request.get_json(silent=True) or {}
        ans = (body.get("answer") or "").strip().upper()
        valid_set = {COMPLETION_CODE.upper(), GIFT_VOUCHER_CODE.upper()}
        if any(hmac.compare_digest(ans, v) for v in valid_set):
            return jsonify(
                {
                    "ok": True,
                    "message": "Tebrikler! Doğrulanmış yorum API'sinden sızan ETTN (UUID) ile e-Arşiv faturaya erişip 75.000 TL hediye çekini ele geçirdiniz!",
                }
            )
        return jsonify({"ok": False, "message": "Kod eşleşmedi. 75.000 TL hediye çekini cüzdana yükleyip MacBook Pro siparişini tamamlayın."})

    @app.route("/api/lab/reset", methods=["POST"])
    @require_auth
    def reset_lab():
        session["wallet_balance"] = 150.0
        session["voucher_redeemed"] = False
        session["macbook_purchased"] = False
        return jsonify({"ok": True})

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
