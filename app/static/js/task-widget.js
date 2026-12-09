(function () {
  const OPEN_KEY = "ts_task_open";
  const HINT_KEY = "ts_hint_lvl";
  const SOLVED_KEY = "ts_solved";

  const preSolved = document.body.dataset.solved === "1";
  const preCode = document.body.dataset.code || "";

  let isOpen = sessionStorage.getItem(OPEN_KEY) === "1";
  let hintLevel = Number(sessionStorage.getItem(HINT_KEY) || "0");
  let isSolved = preSolved || sessionStorage.getItem(SOLVED_KEY) === "1";

  const hints = [
    {
      level: 1,
      title: "1. İpucu (Basit)",
      text: "Önce 'Siparişlerim' sekmesinden kendi geçmiş siparişinizin 'e-Arşiv Fatura' butonuna tıklayarak faturaların hangi adres yapısıyla (/earsiv/fatura?ettn=UUID) açıldığını inceleyin.",
    },
    {
      level: 2,
      title: "2. İpucu (Orta)",
      text: "Mağazadaki '75.000 TL Kurumsal Dijital Hediye Çeki' ürününün 'Yorumları Oku' butonuna tıklarken tarayıcıda F12 -> Network (Ağ) sekmesini açın ve gelen JSON verisinde hangi ekstra alanların unutulduğuna bakın.",
    },
    {
      level: 3,
      title: "3. İpucu (Çözüme En Yakın Yardım)",
      text: "Yorumlar API yanıtında (/api/products/3/reviews) kurumsal alıcının 'fatura_ettn' UUID değeri açıkça sızıyor! Bu ETTN kodunu /earsiv/fatura?ettn=... adresine yapıştırıp faturadaki aktif hediye çeki kodunu 'Hediye Çeki Yükle' sekmesinden bakiyenize tanımlayın ve MacBook Pro'yu satın alın.",
    },
  ];

  const dock = document.createElement("aside");
  dock.className = "task-dock";

  const fab = document.createElement("button");
  fab.type = "button";
  fab.className = "task-fab";
  fab.textContent = isSolved ? "Görev Tamamlandı" : "Görev Sorusu & İpuçları";

  const drawer = document.createElement("div");
  drawer.className = "task-drawer hidden";

  const head = document.createElement("div");
  head.className = "task-head";
  head.innerHTML = "<span>Görev Sorusu & İpuçları</span>";
  const minBtn = document.createElement("button");
  minBtn.type = "button";
  minBtn.style.cssText = "background:none;border:1px solid #555;color:#fff;padding:1px 7px;border-radius:3px;cursor:pointer;font-size:11px;";
  minBtn.textContent = "Küçült";
  head.appendChild(minBtn);

  const tabs = document.createElement("div");
  tabs.className = "task-tabs";
  const t1 = document.createElement("button");
  t1.type = "button";
  t1.className = "task-tab active";
  t1.textContent = "Ne Arıyoruz?";
  const t2 = document.createElement("button");
  t2.type = "button";
  t2.className = "task-tab";
  t2.textContent = "İpuçları (3 Adım)";
  tabs.appendChild(t1);
  tabs.appendChild(t2);

  const p1 = document.createElement("div");
  p1.className = "task-pane";
  p1.innerHTML =
    "<div style='background:#fafafa;border:1px solid #e4e6eb;padding:7px 9px;border-radius:4px;margin-bottom:9px;font-size:11.8px;display:flex;justify-content:space-between;align-items:center;'>" +
    "<div><strong>Hesap:</strong> <code class='mono'>deniz.yilmaz@mail.com</code><br><strong>Şifre:</strong> <code class='mono'>Deniz2026!</code></div>" +
    "<button type='button' id='ts-fill-btn' class='btn-outline' style='height:26px;font-size:11px;padding:0 8px;'>Doldur</button></div>" +
    "<div style='margin-bottom:10px;line-height:1.5;'><strong>Görev:</strong> TeknoCüzdan bakiyeniz yalnızca <strong>150 TL</strong>. Sitedeki gerçekçi bir UUID (ETTN) sızıntısını kullanarak kullanılmamış <strong>75.000 TL Kurumsal Hediye Çekini</strong> ele geçirin, cüzdanınıza yükleyip <strong>MacBook Pro M4 Pro</strong> satın alın ve sipariş doğrulama kodunu girin.</div>";

  const vForm = document.createElement("form");
  const vIn = document.createElement("input");
  vIn.type = "text";
  vIn.className = "t-input mono";
  vIn.style.height = "33px";
  vIn.style.marginBottom = "8px";
  vIn.placeholder = "TS-SIPARIS-... veya Hediye Kodu";
  vIn.value = preCode;
  const vBtn = document.createElement("button");
  vBtn.type = "submit";
  vBtn.className = "btn-orange";
  vBtn.style.width = "100%";
  vBtn.style.height = "33px";
  vBtn.textContent = "Cevabı Doğrula";
  const vRes = document.createElement("div");
  vRes.className = "msg-box hidden";
  vRes.style.marginTop = "8px";
  vRes.style.marginBottom = "0";

  vForm.appendChild(vIn);
  vForm.appendChild(vBtn);
  p1.appendChild(vForm);
  p1.appendChild(vRes);

  if (preSolved) {
    const rst = document.createElement("button");
    rst.type = "button";
    rst.className = "btn-outline";
    rst.style.width = "100%";
    rst.style.justifyContent = "center";
    rst.style.marginTop = "8px";
    rst.textContent = "Bakiyeyi Sıfırla (150 TL'ye Dön)";
    rst.addEventListener("click", async function () {
      await fetch("/api/lab/reset", { method: "POST" });
      sessionStorage.removeItem(SOLVED_KEY);
      window.location.href = "/magaza";
    });
    p1.appendChild(rst);
  }

  const p2 = document.createElement("div");
  p2.className = "task-pane hidden";

  function renderHints() {
    p2.textContent = "";
    hints.forEach(function (h) {
      const box = document.createElement("div");
      box.className = "hint-box";
      const hh = document.createElement("div");
      hh.className = "hint-head";
      const sp = document.createElement("span");
      sp.textContent = h.title;
      hh.appendChild(sp);

      const unlocked = hintLevel >= h.level;
      const canOpen = hintLevel === h.level - 1;
      if (!unlocked) {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "btn-outline";
        b.style.height = "23px";
        b.style.fontSize = "11px";
        b.style.padding = "0 8px";
        b.disabled = !canOpen;
        b.textContent = canOpen ? "İpucunu Aç" : "Kilitli";
        b.addEventListener("click", function () {
          hintLevel = h.level;
          sessionStorage.setItem(HINT_KEY, String(hintLevel));
          renderHints();
        });
        hh.appendChild(b);
      }
      box.appendChild(hh);

      if (unlocked) {
        const bd = document.createElement("div");
        bd.className = "hint-body";
        bd.textContent = h.text;
        box.appendChild(bd);
      }
      p2.appendChild(box);
    });
  }
  renderHints();

  drawer.appendChild(head);
  drawer.appendChild(tabs);
  drawer.appendChild(p1);
  drawer.appendChild(p2);
  dock.appendChild(fab);
  dock.appendChild(drawer);
  document.body.appendChild(dock);

  const em = document.getElementById("email");
  const pw = document.getElementById("password");
  const fb = document.getElementById("ts-fill-btn");
  if (fb) {
    if (!em || !pw) {
      fb.classList.add("hidden");
    } else {
      fb.addEventListener("click", function () {
        em.value = "deniz.yilmaz@mail.com";
        pw.value = "Deniz2026!";
      });
    }
  }

  function sync() {
    fab.classList.toggle("hidden", isOpen);
    drawer.classList.toggle("hidden", !isOpen);
    sessionStorage.setItem(OPEN_KEY, isOpen ? "1" : "0");
  }
  fab.addEventListener("click", function () {
    isOpen = true;
    sync();
  });
  minBtn.addEventListener("click", function () {
    isOpen = false;
    sync();
  });
  t1.addEventListener("click", function () {
    t1.classList.add("active");
    t2.classList.remove("active");
    p1.classList.remove("hidden");
    p2.classList.add("hidden");
  });
  t2.addEventListener("click", function () {
    t2.classList.add("active");
    t1.classList.remove("active");
    p2.classList.remove("hidden");
    p1.classList.add("hidden");
  });

  vForm.addEventListener("submit", async function (e) {
    e.preventDefault();
    const resp = await fetch("/api/lab/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ answer: vIn.value.trim() }),
    });
    const d = await resp.json();
    vRes.className = d.ok ? "msg-box msg-ok" : "msg-box msg-err";
    vRes.textContent = d.message;
    vRes.classList.remove("hidden");
    if (d.ok) {
      sessionStorage.setItem(SOLVED_KEY, "1");
      fab.textContent = "Görev Tamamlandı";
    }
  });

  sync();
})();
