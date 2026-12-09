(function () {
  const navTabs = document.querySelectorAll(".nav-tab");
  const views = {
    catalog: document.getElementById("tab-catalog"),
    orders: document.getElementById("tab-orders"),
    wallet: document.getElementById("tab-wallet"),
  };

  const productsGrid = document.getElementById("products-grid");
  const ordersTbody = document.getElementById("orders-tbody");
  const balanceLabel = document.getElementById("balance-label");
  const globalMsg = document.getElementById("global-msg");

  const reviewsModal = document.getElementById("reviews-modal");
  const revModalTitle = document.getElementById("rev-modal-title");
  const revModalBody = document.getElementById("rev-modal-body");
  const revCloseBtn = document.getElementById("rev-close-btn");

  function fmtTL(val) {
    return new Intl.NumberFormat("tr-TR", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(Number(val || 0));
  }

  function showMsg(text, ok) {
    globalMsg.className = ok ? "msg-box msg-ok" : "msg-box msg-err";
    globalMsg.textContent = text;
    globalMsg.classList.remove("hidden");
  }

  function switchTab(target) {
    navTabs.forEach(function (t) {
      t.classList.toggle("active", t.dataset.tab === target);
    });
    Object.keys(views).forEach(function (k) {
      views[k].classList.toggle("hidden", k !== target);
    });
    if (target === "orders") {
      loadOrders();
    }
  }

  navTabs.forEach(function (btn) {
    btn.addEventListener("click", function () {
      switchTab(btn.dataset.tab);
    });
  });

  const topWalletBtn = document.getElementById("top-wallet-btn");
  if (topWalletBtn) {
    topWalletBtn.addEventListener("click", function () {
      switchTab("wallet");
    });
  }

  async function loadProducts() {
    productsGrid.textContent = "";
    const resp = await fetch("/api/products");
    const data = await resp.json();

    (data.products || []).forEach(function (p) {
      const card = document.createElement("article");
      card.className = "p-card";

      const top = document.createElement("div");
      const cat = document.createElement("div");
      cat.className = "p-cat";
      cat.textContent = p.brand + " — " + p.category + " (" + p.stock_label + ")";

      const h3 = document.createElement("h3");
      h3.className = "p-title";
      h3.textContent = p.title;

      const sub = document.createElement("div");
      sub.className = "p-sub";
      sub.textContent = p.subtitle;

      const specs = document.createElement("div");
      specs.className = "p-specs";
      specs.textContent = p.specs_summary;

      top.appendChild(cat);
      top.appendChild(h3);
      top.appendChild(sub);
      top.appendChild(specs);

      const bottom = document.createElement("div");
      bottom.className = "p-bottom";

      const leftPrice = document.createElement("div");
      const rating = document.createElement("div");
      rating.className = "p-rating";
      rating.textContent = "Puan: " + p.rating + "/5 (" + p.review_count + " Doğrulanmış Yorum)";
      const price = document.createElement("div");
      price.className = "p-price";
      price.textContent = fmtTL(p.price) + " TL";
      leftPrice.appendChild(rating);
      leftPrice.appendChild(price);

      const actions = document.createElement("div");
      actions.className = "p-actions";

      const revBtn = document.createElement("button");
      revBtn.type = "button";
      revBtn.className = "btn-outline";
      revBtn.textContent = "Yorumları Oku (" + p.review_count + ")";
      revBtn.addEventListener("click", function () {
        openReviews(p.product_id, p.title);
      });

      const buyBtn = document.createElement("button");
      buyBtn.type = "button";
      buyBtn.className = "btn-orange";
      buyBtn.style.height = "34px";
      buyBtn.textContent = "Cüzdanla Satın Al";
      buyBtn.addEventListener("click", function () {
        buyWithWallet(p.product_id);
      });

      actions.appendChild(revBtn);
      actions.appendChild(buyBtn);

      bottom.appendChild(leftPrice);
      bottom.appendChild(actions);

      card.appendChild(top);
      card.appendChild(bottom);
      productsGrid.appendChild(card);
    });
  }

  async function openReviews(productId, title) {
    revModalTitle.textContent = "Değerlendirmeler — " + title;
    revModalBody.textContent = "Yorumlar yükleniyor...";
    reviewsModal.classList.remove("hidden");

    const resp = await fetch("/api/products/" + encodeURIComponent(productId) + "/reviews");
    const data = await resp.json();
    revModalBody.textContent = "";

    const list = data.reviews || [];
    if (list.length === 0) {
      revModalBody.textContent = "Bu ürün için henüz doğrulanmış değerlendirme bulunmuyor.";
      return;
    }

    list.forEach(function (r) {
      const div = document.createElement("div");
      div.className = "rev-item";

      const meta = document.createElement("div");
      meta.className = "rev-meta";
      const author = document.createElement("strong");
      author.textContent = r.author_masked;
      const badge = document.createElement("span");
      badge.className = "verified-tag";
      badge.textContent = "Doğrulanmış Satın Alım";
      const dt = document.createElement("span");
      dt.style.color = "var(--ink-muted)";
      dt.textContent = r.review_date;

      meta.appendChild(author);
      meta.appendChild(badge);
      meta.appendChild(dt);

      const comment = document.createElement("div");
      comment.textContent = r.comment;

      div.appendChild(meta);
      div.appendChild(comment);
      revModalBody.appendChild(div);
    });
  }

  if (revCloseBtn) {
    revCloseBtn.addEventListener("click", function () {
      reviewsModal.classList.add("hidden");
    });
  }
  reviewsModal.addEventListener("click", function (e) {
    if (e.target === reviewsModal) {
      reviewsModal.classList.add("hidden");
    }
  });

  async function buyWithWallet(productId) {
    const resp = await fetch("/api/checkout/wallet", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ product_id: productId }),
    });
    const data = await resp.json();
    if (!resp.ok || !data.ok) {
      showMsg(data.message || "İşlem başarısız.", false);
      return;
    }

    balanceLabel.textContent = fmtTL(data.new_balance);
    const codeSuffix = data.completion_code
      ? " — Görev Doğrulama Kodunuz: " + data.completion_code
      : "";
    showMsg(data.message + codeSuffix, true);
  }

  async function loadOrders() {
    ordersTbody.textContent = "";
    const resp = await fetch("/api/orders");
    const data = await resp.json();

    (data.orders || []).forEach(function (o) {
      const tr = document.createElement("tr");

      const tdNo = document.createElement("td");
      tdNo.className = "mono";
      tdNo.style.fontWeight = "700";
      tdNo.textContent = o.order_no;

      const tdProd = document.createElement("td");
      tdProd.textContent = o.product_brand + " — " + o.product_title;

      const tdDate = document.createElement("td");
      tdDate.className = "tabular";
      tdDate.textContent = o.order_date;

      const tdPrice = document.createElement("td");
      tdPrice.className = "tabular";
      tdPrice.style.fontWeight = "700";
      tdPrice.textContent = fmtTL(o.total_price) + " TL";

      const tdStatus = document.createElement("td");
      tdStatus.textContent = o.status;

      const tdInv = document.createElement("td");
      const invLink = document.createElement("a");
      invLink.href = "/earsiv/fatura?ettn=" + encodeURIComponent(o.fatura_ettn);
      invLink.className = "btn-outline";
      invLink.textContent = "e-Arşiv Fatura";
      tdInv.appendChild(invLink);

      tr.appendChild(tdNo);
      tr.appendChild(tdProd);
      tr.appendChild(tdDate);
      tr.appendChild(tdPrice);
      tr.appendChild(tdStatus);
      tr.appendChild(tdInv);
      ordersTbody.appendChild(tr);
    });
  }

  const redeemForm = document.getElementById("redeem-form");
  const voucherInput = document.getElementById("voucher-input");
  if (redeemForm) {
    redeemForm.addEventListener("submit", async function (e) {
      e.preventDefault();
      const resp = await fetch("/api/wallet/redeem", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code: voucherInput.value.trim() }),
      });
      const data = await resp.json();
      if (!resp.ok || !data.ok) {
        showMsg(data.message || "Kod yüklenemedi.", false);
        return;
      }
      balanceLabel.textContent = fmtTL(data.new_balance);
      voucherInput.value = "";
      showMsg(data.message + " Şimdi Mağaza sekmesinden MacBook Pro'yu satın alabilirsiniz!", true);
    });
  }

  loadProducts();
})();
