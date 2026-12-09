(function () {
  const form = document.getElementById("login-form");
  const emailIn = document.getElementById("email");
  const passIn = document.getElementById("password");
  const errBox = document.getElementById("login-err");
  const btn = document.getElementById("login-btn");

  if (form) {
    form.addEventListener("submit", async function (e) {
      e.preventDefault();
      errBox.classList.add("hidden");
      btn.disabled = true;

      try {
        const resp = await fetch("/giris", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email: emailIn.value.trim(), password: passIn.value }),
        });
        const data = await resp.json();
        if (!resp.ok || !data.ok) {
          errBox.textContent = data.message || "Giriş yapılamadı.";
          errBox.classList.remove("hidden");
          return;
        }
        window.location.href = data.redirect || "/magaza";
      } catch (err) {
        errBox.textContent = "Bağlantı hatası oluştu.";
        errBox.classList.remove("hidden");
      } finally {
        btn.disabled = false;
      }
    });
  }
})();
