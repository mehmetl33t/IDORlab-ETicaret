# TeknoSepet — Uygulamalı E-Ticaret OWASP A01 Eğitim Laboratuvarı

Siber güvenlik sunumları ve uygulamalı eğitim atölyeleri için hazırlanmış, Docker tabanlı e-ticaret **Bozuk Erişim Kontrolü (Broken Access Control / IDOR)** laboratuvarıdır.

---

## Kurulum ve Çalıştırma

### Docker ile (Önerilen)
```bash
docker compose up -d --build
```
Uygulama varsayılan olarak `http://localhost:8081` adresinde çalışır.

### Python ile Doğrudan Çalıştırma
Windows üzerinde `baslat.bat` dosyasına çift tıklayabilir veya terminalden şu komutları çalıştırabilirsiniz:

```powershell
pip install -r requirements.txt
python -m app.database
$env:PORT=8081; python -m app.server
```

---

## Katılımcı Başlangıç Bilgileri
- **E-Posta:** `deniz.yilmaz@mail.com`
- **Şifre:** `Deniz2026!`
- **Başlangıç Cüzdan Bakiyesi:** `150,00 TL`
- **Hedef:** Uygulamadaki erişim kontrolü zafiyetini tespit ederek mağazadaki `74.999,00 TL` değerindeki **MacBook Pro 14" M4 Pro** ürününü satın almak ve sipariş doğrulama kodunu elde etmek.
