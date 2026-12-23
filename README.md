# İlanPazar — İlan / Classifieds Platformu (Demo MVP)

Türkçe, tam çalışan bir ilan sitesi: ilan ver, kategori/filtre ile ara, ilan detayı, üyelik,
favoriler, mesajlaşma, mağaza vitrini ve yönetim paneli. Flask + SQLite + Pillow ile yazıldı;
harici bir servise ihtiyaç duymaz.

> **Marka adı geçicidir.** `config.py` içindeki `SITE_NAME` (ve isterseniz `SITE_TAGLINE`,
> `SITE_DESCRIPTION`, `SUPPORT_EMAIL`) değerlerini değiştirip uygulamayı yeniden başlatmanız yeterli.
> Logo harf simgesi de `SITE_NAME`'in ilk harfinden üretilir.

## Kurulum ve çalıştırma

```powershell
cd ilanpazar
.\.venv\Scripts\python.exe run.py
```

- İlk çalıştırmada veritabanı yoksa otomatik olarak oluşturulur, şema + 81 il / 279 ilçe +
  78 kategori + 261 özellik + demo kullanıcı/ilan/görseller yüklenir.
- Tarayıcı `http://127.0.0.1:5000` adresinde açılır.
- `python run.py --no-browser` tarayıcı açmadan başlatır, `--debug` hata ayıklama modunu açar.
- `python run.py seed` veritabanını ve demo görselleri sıfırdan üretir (**tüm veriler silinir**).
- Farklı port: `set ILANPAZAR_PORT=5050` (PowerShell) veya `--port 5050`.

Sıfırdan kurulum (venv yoksa):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py seed
.\.venv\Scripts\python.exe run.py
```

Testler:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Yayınlama

### GitHub Pages (statik HTML sürümü)

Depo: `https://github.com/muratelenza-cmd/ilanpazar` · Canlı adres: **`https://muratelenza-cmd.github.io/ilanpazar/`**

Sitenin tamamen statik bir kopyası `docs/` klasöründe HTML olarak durur ve GitHub Pages ile yayınlanır
(Settings → Pages → Deploy from a branch → `main` / `/docs`). Arama, favoriler ve demo giriş tarayıcıda
çalışır; sunucu gerektiren işlemler (ilan verme, kayıt, mesaj gönderme) statik sürümde kaydedilmez.

`docs/` klasörünü yeniden üretmek için (Flask uygulaması ve demo verisi hazırken):

```powershell
.\.venv\Scripts\python.exe tools\build_static_site.py
```

Komut her sayfayı gerçek uygulamadan dışa aktarır, bağlantıları göreli yollara çevirir ve `docs/` içine yazar.
Değişiklikleri commit edip push etmeniz yayına yansıtır (Pages 1-2 dakikada güncellenir).

### Render (tam çalışan Flask sürümü, ücretsiz)

Statik sürümün aksine gerçek veritabanına yazan tam sürüm için:

1. [dashboard.render.com](https://dashboard.render.com) adresine GitHub hesabıyla giriş yapın.
2. **New + → Blueprint** seçin, `ilanpazar` deposunu bağlayın; Render kökteki `render.yaml` dosyasını okur.
3. **Apply** → yayın başlar. Adres `https://ilanpazar.onrender.com` olur (ad alınmışsa Render farklı bir alt alan adı verir).

Notlar:
- `render.yaml`: Python 3.12.8, `pip install -r requirements.txt`, `gunicorn ... wsgi:app`, plan **free**, bölge **frankfurt**.
- `ILANPAZAR_AUTO_SEED=1`: ücretsiz planda disk sıfırlandığında açılışta demo görseller `bootstrap/seed_images.zip`
  paketinden çıkarılır, veritabanı taze tarihlerle yeniden kurulur (birkaç saniye).
- Ücretsiz planda 15 dk trafik olmazsa servis uyur; sonraki ilk açılış ~1 dk sürebilir. Uyurken / yeniden
  başlarken kullanıcıların eklediği ilanlar, yükledikleri fotoğraflar ve diğer değişiklikler silinir (disk
  kalıcı değildir). Kalıcı veri için ücretli disk veya harici veritabanı gerekir.
- `SECRET_KEY` Render tarafından rastgele üretilir.
- Demo verilerini değiştirdikten sonra `.\.venv\Scripts\python.exe tools\build_seed_images.py` çalıştırıp
  `bootstrap/seed_images.zip` dosyasını güncelleyin ve push edin.

## Demo hesaplar

| Rol | E-posta | Şifre |
| --- | --- | --- |
| Yönetici | `admin@ilanpazar.demo` | `admin1234` |
| Bireysel kullanıcı | `demo@ilanpazar.demo` | `demo1234` |
| Mağaza (Boğaz Otomotiv) | `bogaz@ilanpazar.demo` | `store1234` |
| Mağaza (Marmara Emlak) | `marmara@ilanpazar.demo` | `store1234` |
| Mağaza (TeknoPlus) | `tekno@ilanpazar.demo` | `store1234` |
| Mağaza (Ege Yapı Market) | `ege@ilanpazar.demo` | `store1234` |
| Askıya alınmış kullanıcı | `deneme@ilanpazar.demo` | `demo1234` (giriş engellenir) |

Diğer demo kullanıcıların şifresi `demo1234`'tür. Giriş sayfasında demo hesaplar kutusu vardır.

## Özellikler

**Genel**
- Ana sayfa: öne çıkan (vitrin) ilanlar, acil ilanlar, kategoriler, mağazalar, yeni ilanlar.
- Arama (`/ara`): başlık + açıklamada Türkçe karakter katlamalı kelime arama, kategori (alt
  kategoriler dâhil), il/ilçe, fiyat aralığı, kategoriye özel dinamik özellik filtreleri
  (seçim ve sayı aralığı), sıralama, sayfalama, aktif filtre çipleri.
- İlan detayı: çoklu fotoğraf galerisi, özellik tablosu, satıcı kartı, üyelere telefon gösterme,
  favori, mesaj gönderme, şikayet etme, benzer ilanlar, güvenli alışveriş ipuçları.
- Mağaza vitrinleri: logo, afiş, açıklama, telefon, ilan listesi ve istatistikler.

**Üyelik ve hesap**
- Kayıt, giriş, çıkış; CSRF koruması; askıya alınan hesaplar giriş yapamaz.
- Hesabım paneli: istatistikler, son ilanlar, son mesajlar.
- İlanlarım: durum sekmeleri, düzenleme, satıldı işaretleme, yayından kaldırma / yeniden yayınlama,
  Vitrin ve Acil paketleri (demo ödeme), silme.
- Favorilerim, Mesajlarım (yazışma ekranı, okunmamış sayacı), Kayıtlı Aramalarım.
- Profil bilgileri ve şifre değiştirme; mağaza vitrini açma/düzenleme (logo + afiş yükleme).

**İlan verme**
- Kategori seçici → yaprak kategoriye özel form.
- Başlık, açıklama, fiyat (binlik ayırıcı / virgül destekli), karmaşık olmayan doğrulamalar.
- 1–8 fotoğraf: JPG/PNG/WEBP, en az 200×150, en fazla 6 MB; sunucuda 1280×960'a küçültülür,
  480×360 küçük resim üretilir. Tarayıcıda sürükle-bırak ve önizleme.
- Düzenlemede mevcut fotoğrafları kaldırma, yenisini ekleme.

**Yönetim paneli (`/admin`)**
- Genel bakış: üye, ilan, vitrin, şikayet, mesaj, görüntülenme istatistikleri, son ilanlar/üyeler,
  kategori dağılımı.
- İlan yönetimi: durum sekmeleri, arama, vitrine alma/çıkarma, acil ekleme/kaldırma, yayından kaldırma,
  reddetme, yayına alma, silme, düzenleme.
- Kullanıcı yönetimi: rol sekmeleri, arama, askıya alma/kaldırma, yönetici yapma/yetki alma,
  mağaza vitrini kapatma.
- Şikayetler: açık şikayetleri kapatma, ilanı yayından kaldırma veya silme.
- Kategoriler: yayına alma/kapatma, alt kategori ekleme.

## Güvenlik notları

- Şifreler `werkzeug` PBKDF2 özetiyle saklanır; oturum çerezi `HttpOnly` + `SameSite=Lax`.
- Tüm POST formları ve JSON uçları CSRF belirteci doğrular (`_csrf` alanı veya `X-CSRF-Token` başlığı).
- `SECRET_KEY`: `SECRET_KEY` ortam değişkeni yoksa `instance/secret_key` dosyasında üretilip saklanır.
- Sahiplik kontrolleri: ilan düzenleme/silme/durum değiştirme yalnızca ilan sahibine (silme ayrıca
  yöneticiye) açıktır; başkası 403 alır.
- Yüklenen dosyalar Pillow ile yeniden kodlanır (dosya adı ve içerik güvenilmez).
- `next` yönlendirmeleri yalnızca site içi yollara izin verir.

## Proje yapısı

```
ilanpazar/
├─ config.py              # marka, yollar, limitler, paket fiyatları, HOST/PORT
├─ run.py / wsgi.py       # başlatıcı ve WSGI girişi (Render: gunicorn wsgi:app)
├─ render.yaml            # Render Blueprint (ücretsiz web servisi)
├─ requirements.txt
├─ bootstrap/
│  └─ seed_images.zip     # hazır demo görselleri (Render'da anında kurulum için)
├─ tools/
│  ├─ build_seed_images.py  # seed görsellerini yeniden paketler
│  └─ build_static_site.py  # GitHub Pages için docs/ (statik HTML) üretir
├─ docs/                  # GitHub Pages'te yayınlanan statik site (build_static_site.py üretir)
├─ app/
│  ├─ __init__.py         # app factory, Jinja filtreleri, CSRF, hata sayfaları
│  ├─ schema.sql          # tablolar + indeksler
│  ├─ db.py               # sqlite3 bağlantı yardımcıları
│  ├─ security.py         # CSRF, login_required, admin_required, safe_next_url
│  ├─ utils.py            # metin, tarih, fiyat, telefon, görsel işleme
│  ├─ catalog.py          # kategori/konum önbelleği, ilan kartı sorgusu
│  ├─ main.py             # ana sayfa, arama, detay, mağazalar, API
│  ├─ auth.py             # kayıt, giriş, çıkış
│  ├─ listings.py         # ilan ver/düzenle/durum/sil/öne çıkar/mesaj
│  ├─ account.py          # hesabım, favoriler, mesajlar, aramalar, profil, mağaza
│  ├─ admin.py            # yönetim paneli
│  ├─ seed_data.py / seed_listings.py / seed.py   # demo verisi + Pillow görselleri + oto kurulum
│  ├─ fonts/              # depoya eklenen Inter Bold (SIL OFL) - sunucuda seed görselleri için
│  ├─ templates/          # Jinja şablonları
│  └─ static/
│     ├─ css/style.css    # tek stil dosyası (lacivert + amber, duyarlı)
│     ├─ js/app.js        # favori, telefon, galeri, ilçe, fotoğraf önizleme, sayaçlar
│     └─ uploads/         # yüklenen ve üretilen görseller
├─ instance/              # SQLite veritabanı ve secret_key (çalışma zamanında oluşur)
└─ tests/test_app.py      # pytest uçtan uca testler
```

## Marka değiştirme

1. `config.py` içinde `SITE_NAME = "YeniMarka"` yapın (isterseniz `SITE_TAGLINE` ve
   `SITE_DESCRIPTION` metinlerini de güncelleyin).
2. Uygulamayı yeniden başlatın. Şablonlarda marka adı her yerde `{{ site.name }}` üzerinden gelir.
3. Demo görsellerindeki eski yazılar için `.\.venv\Scripts\python.exe tools\build_seed_images.py`
   çalıştırın (veritabanı sıfırlanmaz, yalnızca `bootstrap/seed_images.zip` yenilenir) ve commit/push edin.
   Yerel veritabanındaki görselleri de yenilemek isterseniz `python run.py seed` çalıştırın (tüm veriler sıfırlanır).
