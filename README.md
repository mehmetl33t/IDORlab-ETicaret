# TeknoSepet — Uygulamalı E-Ticaret OWASP A01 Eğitim Laboratuvarı

Siber güvenlik sunumları ve uygulamalı eğitim atölyeleri için hazırlanmış, Docker tabanlı e-ticaret **Bozuk Erişim Kontrolü (Broken Access Control / IDOR)** laboratuvarıdır.

Git kullanmıyorsanız hazır paketi doğrudan [buradan ZIP olarak indirebilirsiniz](https://github.com/mehmetl33t/IDORlab-ETicaret/releases/latest/download/IDORlab-ETicaret.zip).

---

## Kurulum ve Çalıştırma

Bilgisayarınızda Python, veritabanı veya ek bir kurulum gerekmez; yalnızca **Docker** yüklü olması yeterlidir. Başlatıcı, Docker kapalıysa otomatik olarak açar, laboratuvarı başlatır ve tarayıcınızı açar.

1. İndirdiğiniz ZIP arşivini bir klasöre çıkartın.
2. **Windows:** `baslat_windows.bat` dosyasına çift tıklayın.
3. **Linux / macOS:** Klasörde terminal açıp tek komutla başlatın:

```bash
./baslat_mac_linux.sh
```

> İzin hatası alırsanız `bash baslat_mac_linux.sh` veya doğrudan `docker compose up -d --build` komutunu kullanabilirsiniz.

Hazır olduğunda tarayıcınız otomatik olarak `http://localhost:8081` adresinde açılır. Laboratuvarı durdurmak için:

```bash
docker compose down
```

---

## Katılımcı Başlangıç Bilgileri
- **E-Posta:** `deniz.yilmaz@mail.com`
- **Şifre:** `Deniz2026!`
- **Başlangıç Cüzdan Bakiyesi:** `150,00 TL`
- **Hedef:** Uygulamadaki erişim kontrolü zafiyetini tespit ederek mağazadaki `74.999,00 TL` değerindeki **MacBook Pro 14" M4 Pro** ürününü satın almak ve sipariş doğrulama kodunu elde etmek.
