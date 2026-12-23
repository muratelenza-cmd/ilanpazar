"""Demo ilanları. L() kısaltması: kategori slug'ı, kullanıcı anahtarı, başlık, fiyat, il, ilçe, özellikler, açıklama."""


def L(cat, user, title, price, city, district, attrs, desc, *, vitrin=False, acil=False, hours=24,
      status="active"):
    return {
        "cat": cat, "user": user, "title": title, "price": price, "city": city, "district": district,
        "attrs": attrs, "desc": desc, "vitrin": vitrin, "acil": acil, "hours": hours, "status": status,
    }


LISTINGS = [
    # ============================== OTOMOBİL ==============================
    L("otomobil", "bogaz", "2021 BMW 320i M Sport — Hatasız, Boyasız, Takasa Uygun", 2485000,
      "İstanbul", "Ümraniye",
      {"marka": "BMW", "yil": 2021, "km": 38500, "yakit": "Benzin", "vites": "Otomatik",
       "kasa_tipi": "Sedan", "renk": "Beyaz", "takas": "Evet"},
      "M Sport paket, cam tavan, Harman Kardon ses sistemi, 360° kamera ve adaptif hız sabitleyici mevcut. "
      "Aracımızın tüm bakımları yetkili serviste yapılmıştır, ekspertiz raporu mevcuttur. "
      "Showroom'umuzda önceden randevu ile inceleyebilirsiniz.",
      vitrin=True, hours=5),
    L("otomobil", "bogaz", "2019 Mercedes-Benz C200 AMG — Düşük Kilometre", 2150000,
      "İstanbul", "Ümraniye",
      {"marka": "Mercedes-Benz", "yil": 2019, "km": 52400, "yakit": "Benzin", "vites": "Otomatik",
       "kasa_tipi": "Sedan", "renk": "Siyah", "takas": "Evet"},
      "AMG paket, siyah deri döşeme, geniş ekran kokpit ve ambiyans aydınlatma. Kaza kaydı ve değişeni yoktur; "
      "boyasız orijinal araçtır. Kredi veya takas seçenekleri için bize ulaşabilirsiniz.", hours=50),
    L("otomobil", "bogaz", "2022 Audi A3 Sedan Advanced — Sıfır Ayarında", 1890000,
      "İstanbul", "Ümraniye",
      {"marka": "Audi", "yil": 2022, "km": 21700, "yakit": "Benzin", "vites": "Otomatik",
       "kasa_tipi": "Sedan", "renk": "Gri", "takas": "Hayır"},
      "Advanced paket, adaptif far, dijital gösterge paneli ve geri görüş kamerası. İlk sahibinden, tüm bakımları "
      "zamanında yapılmış, lastikleri yeni değiştirilmiştir.", hours=120),
    L("otomobil", "bogaz", "2018 Volkswagen Passat 1.6 TDI Comfortline", 1275000,
      "İstanbul", "Ümraniye",
      {"marka": "Volkswagen", "yil": 2018, "km": 134000, "yakit": "Dizel", "vites": "Otomatik",
       "kasa_tipi": "Sedan", "renk": "Lacivert", "takas": "Evet"},
      "Comfortline donanım, DSG şanzıman, yeni bakımdan çıktı. Şirket aracı olarak kullanıldı, tüm bakım kayıtları "
      "mevcuttur. Uzun yolda çok ekonomik, dört lastik sıfır ayarında.", hours=200),
    L("otomobil", "demo", "2016 Renault Megane 1.5 dCi Joy — Sahibinden, Acil Satılık", 585000,
      "İstanbul", "Kadıköy",
      {"marka": "Renault", "yil": 2016, "km": 128000, "yakit": "Dizel", "vites": "Manuel",
       "kasa_tipi": "Hatchback", "renk": "Beyaz", "takas": "Hayır"},
      "Aracım ilk sahibinden, tüm bakımları düzenli yapıldı. Şehir içi ortalama 4,5 litre yakıt tüketiyor. "
      "Küçük bir arka tampon çiziği dışında hatası yoktur. Yeni araç aldığım için acil satıyorum.",
      acil=True, hours=26),
    L("otomobil", "can", "2020 Fiat Egea 1.4 Fire Easy — 38.000 km'de", 745000,
      "İstanbul", "Beşiktaş",
      {"marka": "Fiat", "yil": 2020, "km": 38000, "yakit": "Benzin", "vites": "Manuel",
       "kasa_tipi": "Sedan", "renk": "Beyaz", "takas": "Evet"},
      "Easy paket, dokunmatik multimedya ekran, park sensörü ve hız sabitleyici. Garaj arabası, sigara içilmemiş, "
      "aile aracı olarak kullanıldı. Hasar kaydı yoktur.", hours=75),
    L("otomobil", "mehmet", "2017 Toyota Corolla 1.6 Valvematic Touch", 895000,
      "Ankara", "Çankaya",
      {"marka": "Toyota", "yil": 2017, "km": 96500, "yakit": "Benzin", "vites": "Otomatik",
       "kasa_tipi": "Sedan", "renk": "Gümüş", "takas": "Hayır"},
      "Touch donanım, geri görüş kamerası, çok fonksiyonlu direksiyon ve otomatik klima. Değişensiz, sadece iki "
      "lokal boyası vardır. Ankara içi görüşmeye açıktır.", hours=150),
    L("otomobil", "ayse", "2023 Tesla Model 3 Standard Range Plus — 12.000 km", 1980000,
      "İzmir", "Karşıyaka",
      {"marka": "Tesla", "yil": 2023, "km": 12000, "yakit": "Elektrik", "vites": "Otomatik",
       "kasa_tipi": "Sedan", "renk": "Beyaz", "takas": "Hayır"},
      "Autopilot dahil, cam tavan, beyaz iç mekân, ısı pompası. Evde şarj istasyonu hediye edilecektir. "
      "Batarya sağlığı %98, menzili 430 km civarındadır. Garantisi devam etmektedir.",
      vitrin=True, hours=30),
    L("otomobil", "emre", "2015 Ford Focus 1.6 TDCi Trend X", 615000,
      "Antalya", "Muratpaşa",
      {"marka": "Ford", "yil": 2015, "km": 176000, "yakit": "Dizel", "vites": "Manuel",
       "kasa_tipi": "Hatchback", "renk": "Mavi", "takas": "Evet"},
      "Trend X donanım, dijital klima, yağmur ve far sensörü. Motor ve şanzımanı çok bakımlı, son bakımı geçen ay "
      "yapıldı. Antalya içi her türlü teste açıktır.", hours=300),

    # ============================== SUV & ARAZİ ==============================
    L("suv-arazi-araci", "zeynep", "2020 Nissan Qashqai 1.3 DIG-T SkyPack", 1180000,
      "Bursa", "Nilüfer",
      {"marka": "Nissan", "yil": 2020, "km": 64000, "yakit": "Benzin", "vites": "Otomatik",
       "kasa_tipi": "SUV & Arazi", "renk": "Kırmızı", "takas": "Hayır"},
      "SkyPack paket: panoramik cam tavan, çevre görüş kamerası, deri koltuk ve Bose ses sistemi. Yetkili servis "
      "bakımlı, değişensiz ve boyasızdır.", hours=95),
    L("suv-arazi-araci", "bogaz", "2021 Volvo XC60 B4 Inscription — Hibrit, 4x4", 2750000,
      "İstanbul", "Ümraniye",
      {"marka": "Volvo", "yil": 2021, "km": 47800, "yakit": "Hibrit", "vites": "Otomatik",
       "kasa_tipi": "SUV & Arazi", "renk": "Gri", "takas": "Evet"},
      "Inscription donanım, Bowers & Wilkins ses sistemi, panaromik cam tavan, ısıtmalı-havalandırmalı deri "
      "koltuklar. Adaptif hız sabitleyici ve şerit takip sistemi aktiftir. Ekspertiz raporludur.",
      vitrin=True, hours=18),
    L("suv-arazi-araci", "fatma", "2017 Hyundai Tucson 1.6 T-GDI Elite — Bakımlı", 985000,
      "Konya", "Selçuklu",
      {"marka": "Hyundai", "yil": 2017, "km": 118000, "yakit": "Benzin", "vites": "Otomatik",
       "kasa_tipi": "SUV & Arazi", "renk": "Bej", "takas": "Hayır"},
      "Elite paket, deri koltuk, panoramik tavan, geri görüş kamerası. Aile aracı olarak kullanıldı, tüm bakımları "
      "zamanında yapıldı. Konya içi görüşmeye açıktır.", hours=260),

    # ============================== TİCARİ ==============================
    L("ticari-arac", "burak", "2019 Fiat Fiorino Combi 1.3 Multijet — 5 Koltuk", 690000,
      "Adana", "Çukurova",
      {"marka": "Fiat", "yil": 2019, "km": 142000, "yakit": "Dizel", "vites": "Manuel",
       "kasa_tipi": "Panelvan", "takas": "Evet"},
      "5 koltuklu Combi versiyon, klimalı, multimedya ekranlı. Ticari kullanıma uygun, yük bölmesi halıfleks kaplı. "
      "Yakıtı çok ekonomik, bakımları tamdır.", hours=130),
    L("ticari-arac", "merve", "2021 Ford Transit Custom 300L Trend — Kapalı Kasa", 1450000,
      "Kocaeli", "İzmit",
      {"marka": "Ford", "yil": 2021, "km": 87000, "yakit": "Dizel", "vites": "Manuel",
       "kasa_tipi": "Panelvan", "takas": "Hayır"},
      "Trend paket, 300L uzun kasa, geri görüş kamerası ve park sensörleri. Tek elden kullanıldı, kaza kaydı yoktur. "
      "Şirket filomuzdan çıkmadır, tüm bakım faturaları mevcuttur.", hours=400),

    # ============================== MOTOSİKLET ==============================
    L("motosiklet", "ege", "2023 Honda PCX 125 — Sıfır Ayarında, Garantili", 178500,
      "İzmir", "Bornova",
      {"marka": "Honda", "yil": 2023, "km": 4200, "motor_hacmi": 125, "tip": "Scooter", "renk": "Gri"},
      "Smart Key, ABS, çekiş kontrolü ve akıllı şarj girişi mevcut. İlk bakımı yetkili serviste yapıldı, "
      "garantisi devam ediyor. Kışın kapalı otoparkta muhafaza edildi.",
      vitrin=True, hours=8),
    L("motosiklet", "ege", "2022 Yamaha MT-07 — Akrapoviç Egzoz, 9.800 km", 385000,
      "İzmir", "Bornova",
      {"marka": "Yamaha", "yil": 2022, "km": 9800, "motor_hacmi": 689, "tip": "Naked", "renk": "Siyah"},
      "Orijinal Akrapoviç titanyum egzoz, kısa plakalık, şeffaf tank pedi ve koruma takozları takılıdır. "
      "Lastikler yeni, zincir-dişli seti bakımlıdır. Takasa kapalıyız, kredi kartına taksit imkânı vardır.", hours=60),
    L("motosiklet", "ege", "2021 Vespa Primavera 150 — Özel Renk, Düşük KM", 215000,
      "İzmir", "Bornova",
      {"marka": "Vespa", "yil": 2021, "km": 6400, "motor_hacmi": 155, "tip": "Scooter", "renk": "Mavi"},
      "Primavera 150, deri görünümlü sele, orijinal cam ve arka bagaj taşıyıcı ile birlikte verilecektir. "
      "Şehir içi kullanım için ideal, çiziksiz ve bakımlıdır.", hours=220),
    L("motosiklet", "hakan", "2024 Kawasaki Eliminator 500 — Daha 300 km'de", 465000,
      "Muğla", "Bodrum",
      {"marka": "Kawasaki", "yil": 2024, "km": 300, "motor_hacmi": 451, "tip": "Chopper", "renk": "Siyah"},
      "Sıfırdan farksız, Garajda muhafaza edildi. İlk bakımı yetkili serviste yapıldı. Ehliyet yükselttiğim için "
      "satıyorum; fiyatta ciddi alıcıya esneklik vardır.", acil=True, hours=14),
    L("motosiklet", "burak", "2019 Mondial Rx1i 150 — Başlangıç İçin İdeal", 54500,
      "Adana", "Çukurova",
      {"marka": "Mondial", "yil": 2019, "km": 21500, "motor_hacmi": 150, "tip": "Naked", "renk": "Kırmızı"},
      "Düzenli bakımlı, yeni akü ve yeni lastikler. Ufak bir sağ aynasında çizik vardır, onun dışında sorunsuzdur. "
      "Ehliyet alan herkesin rahatlıkla kullanabileceği bir motosiklet.", hours=340),

    # ============================== KLASİK ==============================
    L("klasik-arac", "hakan", "1976 Mercedes-Benz 230.4 W115 — Restore Edilmiş", 1250000,
      "Muğla", "Bodrum",
      {"marka": "Mercedes-Benz", "yil": 1976, "km": 85000, "renk": "Gümüş", "durum": "Restore Edilmiş"},
      "3 yıl süren titiz bir restorasyonla orijinaline sadık kalınarak yenilendi. Kaporta, döşeme ve ahşap kaplamalar "
      "elden geçirildi; motor revizyonu belgelidir. Koleksiyonerlere uygun, plakalı ve muayenelidir.", hours=500),

    # ============================== SATILIK DAİRE ==============================
    L("satilik-daire", "marmara", "Ataşehir'de Site İçinde 3+1 Lüks Daire — Açık Mutfak", 6850000,
      "İstanbul", "Ataşehir",
      {"oda_sayisi": "3+1", "metrekare": 145, "bina_yasi": "5-10", "bulundugu_kat": "7", "isitma": "Yerden Isıtma",
       "esyali": "Hayır", "krediye_uygun": "Evet", "site_icerisinde": "Evet"},
      "Site içinde, güvenlikli ve kapalı havuzlu sitede geniş 3+1 daire. Açık mutfak, ebeveyn banyosu ve giyinme odası "
      "mevcuttur. Finans Merkezi'ne ve metroya yürüme mesafesindedir. Tapu satışa hazırdır.", vitrin=True, hours=22),
    L("satilik-daire", "marmara", "Kadıköy Fikirtepe'de Sıfır 2+1 Yatırımlık Daire", 4250000,
      "İstanbul", "Kadıköy",
      {"oda_sayisi": "2+1", "metrekare": 92, "bina_yasi": "0 (Sıfır)", "bulundugu_kat": "4", "isitma": "Yerden Isıtma",
       "esyali": "Hayır", "krediye_uygun": "Evet", "site_icerisinde": "Evet"},
      "Yeni tamamlanan projede anahtar teslim sıfır daire. Site içinde yürüyüş parkuru, spor salonu ve çocuk oyun "
      "alanı bulunmaktadır. Kredi kullanımına uygundur, teslimde tapu devri yapılır.", hours=100),
    L("satilik-daire", "marmara", "Ümraniye Çakmak Mahallesi'nde 3+1 Ferah Daire", 4950000,
      "İstanbul", "Ümraniye",
      {"oda_sayisi": "3+1", "metrekare": 130, "bina_yasi": "11-15", "bulundugu_kat": "2", "isitma": "Doğalgaz (Kombi)",
       "esyali": "Hayır", "krediye_uygun": "Evet", "site_icerisinde": "Hayır"},
      "Çakmak Mahallesi'nde, çarşıya ve okula yakın konumda ferah 3+1 daire. Mutfak yenilendi, banyo tadilatlıdır. "
      "Önü açık, ışık alan bir dairedir. Kendi evimiz olduğu için sahibinden satılıktır.", hours=180),
    L("satilik-daire", "marmara", "Maltepe Sahilde Deniz Manzaralı 4+1 Dubleks", 9750000,
      "İstanbul", "Maltepe",
      {"oda_sayisi": "4+1", "metrekare": 210, "bina_yasi": "5-10", "bulundugu_kat": "Dubleks",
       "isitma": "Yerden Isıtma", "esyali": "Hayır", "krediye_uygun": "Evet", "site_icerisinde": "Evet"},
      "Sahil yoluna yürüme mesafesinde, tam deniz manzaralı dubleks daire. Üst katta geniş teras, alt katta salon ve "
      "ebeveyn yatak odası bulunur. Site içinde açık yüzme havuzu ve 24 saat güvenlik vardır.", hours=310),
    L("satilik-daire", "demo", "Kadıköy Moda'da Bakımlı 2+1 Daire — Sahibinden", 5400000,
      "İstanbul", "Kadıköy",
      {"oda_sayisi": "2+1", "metrekare": 105, "bina_yasi": "21-25", "bulundugu_kat": "3", "isitma": "Doğalgaz (Kombi)",
       "esyali": "Hayır", "krediye_uygun": "Evet", "site_icerisinde": "Hayır"},
      "Moda çarşısına ve çay bahçelerine yürüme mesafesinde, sessiz bir sokakta bakımlı daire. Salon ve odalar geniş, "
      "tavan yüksektir. Emlakçı değildir, doğrudan sahibinden satılıktır.", hours=110),

    # ============================== KİRALIK DAİRE ==============================
    L("kiralik-daire", "can", "Beşiktaş Merkez'de Eşyalı 1+1 Daire — Metroya 2 Dakika", 28000,
      "İstanbul", "Beşiktaş",
      {"oda_sayisi": "1+1", "metrekare": 55, "bina_yasi": "11-15", "bulundugu_kat": "3", "isitma": "Doğalgaz (Kombi)",
       "esyali": "Evet", "depozito": 28000, "site_icerisinde": "Hayır"},
      "Beşiktaş çarşının kalbinde, tamamen eşyalı ve kullanıma hazır 1+1 daire. Beyaz eşya ve mobilyalar dahildir. "
      "İş insanları veya tek yaşayanlar için idealdir. Depozito ve 1 aylık kira peşindir.", acil=True, hours=12),
    L("kiralik-daire", "elif", "Eskişehir Tepebaşı'nda Öğrenciye Uygun 2+1 Daire", 14500,
      "Eskişehir", "Tepebaşı",
      {"oda_sayisi": "2+1", "metrekare": 85, "bina_yasi": "16-20", "bulundugu_kat": "2", "isitma": "Doğalgaz (Kombi)",
       "esyali": "Evet", "depozito": 14500, "site_icerisinde": "Hayır"},
      "Anadolu Üniversitesi'ne yürüme mesafesinde, eşyalı ve bakımlı 2+1 daire. İki öğrenci veya küçük aile için uygundur. "
      "Su ve aidat fiyata dahildir. Ev sahibiyle doğrudan görüşebilirsiniz.", hours=65),
    L("kiralik-daire", "marmara", "Ataşehir'de Rezidans 2+1 — Site İçinde, Eşyalı", 38000,
      "İstanbul", "Ataşehir",
      {"oda_sayisi": "2+1", "metrekare": 110, "bina_yasi": "0 (Sıfır)", "bulundugu_kat": "10+", "isitma": "Merkezi",
       "esyali": "Evet", "depozito": 76000, "site_icerisinde": "Evet"},
      "Rezidans konseptli sitede eşyalı 2+1 daire. Kapalı havuz, fitness, sauna ve resepsiyon hizmeti mevcuttur. "
      "Şehir manzaralı, yüksek kattadır. 2 depozito ve 1 yıllık sözleşme şartları geçerlidir.", hours=160),
    L("kiralik-daire", "mehmet", "Çankaya'da Geniş 3+1 Daire — Otoparklı", 22000,
      "Ankara", "Çankaya",
      {"oda_sayisi": "3+1", "metrekare": 140, "bina_yasi": "21-25", "bulundugu_kat": "5", "isitma": "Merkezi",
       "esyali": "Hayır", "depozito": 22000, "site_icerisinde": "Hayır"},
      "Çankaya'nın merkezi konumunda, geniş ve aydınlık 3+1 daire. Kapalı otoparkı ve kileri vardır. Apartman sakin ve "
      "bakımlıdır; ailelere uygundur. Emlakçı komisyonu yoktur.", hours=240),

    # ============================== VİLLA ==============================
    L("villa", "marmara", "Beykoz'da Boğaz Manzaralı Havuzlu Villa", 28500000,
      "İstanbul", "Beykoz",
      {"oda_sayisi": "5+1", "metrekare": 380, "arsa_m2": 650, "havuz": "Var", "isitma": "Yerden Isıtma",
       "esyali": "Hayır"},
      "Boğaz'a karşı panoramik manzaraya sahip müstakil havuzlu villa. 5 yatak odası, geniş salon, kapalı garaj ve "
      "peyzajlı bahçe mevcuttur. Akıllı ev sistemi ve jeneratör bulunur. Yabancı uyruklulara satış uygundur.",
      vitrin=True, hours=90),

    # ============================== MÜSTAKİL EV ==============================
    L("mustakil-ev", "hakan", "Bodrum Yalıkavak'ta Taş Ev — Geniş Bahçeli", 8900000,
      "Muğla", "Bodrum",
      {"oda_sayisi": "3+1", "metrekare": 160, "arsa_m2": 420, "isitma": "Klima", "bahce": "Var",
       "krediye_uygun": "Evet"},
      "Yalıkavak merkeze 5 dakika mesafede, zeytin ağaçları arasında taş mimarili müstakil ev. Geniş verandası, barbekü "
      "alanı ve meyve ağaçlarıyla dolu bahçesi vardır. Tapusu müstakil, krediye uygundur.", hours=210),
    L("mustakil-ev", "fatma", "Konya Meram'da Müstakil Tek Katlı Ev — 320 m² Bahçe", 3150000,
      "Konya", "Meram",
      {"oda_sayisi": "3+1", "metrekare": 135, "arsa_m2": 320, "isitma": "Doğalgaz (Kombi)", "bahce": "Var",
       "krediye_uygun": "Evet"},
      "Meram'ın sakin bir sokağında, tek katlı müstakil ev. Bahçesinde otopark, sebze ekim alanı ve küçük bir kamelya "
      "vardır. Çatısı ve doğalgaz kombisi 2 yıl önce yenilendi.", hours=380),

    # ============================== DÜKKAN ==============================
    L("dukkan-magaza", "marmara", "Kadıköy Bağdat Caddesi'ne Yakın Devren Dükkan", 65000,
      "İstanbul", "Kadıköy",
      {"metrekare": 95, "konum": "Cadde Üstü", "devren": "Evet", "depozito": 130000},
      "Cadde üstünde, yüksek yaya trafiğine sahip konumda 95 m² dükkan. Mevcut kafe konseptiyle devredilecektir; "
      "mutfak ekipmanları ve mobilyalar dahildir. Kira sözleşmesi 2 yıl daha geçerlidir.", hours=45),
    L("dukkan-magaza", "burak", "Adana Çukurova'da Cadde Üstü Kiralık Mağaza", 32000,
      "Adana", "Çukurova",
      {"metrekare": 120, "konum": "Cadde Üstü", "devren": "Hayır", "depozito": 64000},
      "Toros Bulvarı'na yakın, geniş vitrinli, cadde üstü mağaza. Depo alanı ve tuvaleti mevcuttur. Market, giyim veya "
      "kuaför gibi işletmeler için uygundur. Boş teslim edilecektir.", hours=190),

    # ============================== OFİS ==============================
    L("ofis", "marmara", "Ataşehir Finans Merkezi'ne Yakın Plaza Ofis", 45000,
      "İstanbul", "Ataşehir",
      {"metrekare": 110, "oda_sayisi": "3", "isitma": "Merkezi", "kullanim": "Boş"},
      "A sınıfı iş merkezinde, 3 odalı, geniş ve ferah ofis. 7/24 güvenlik, kapalı otopark ve kafeterya hizmeti vardır. "
      "Metro ve Finans Merkezi'ne yürüme mesafesindedir. Boş olarak teslim edilir.", hours=140),

    # ============================== DEPO ==============================
    L("depo", "merve", "İzmit'te Ana Yola Cepheli Kiralık Depo — 450 m²", 26000,
      "Kocaeli", "İzmit",
      {"metrekare": 450, "tavan_yuksekligi": 7.5, "raf_sistemi": "Var", "yukleme_alani": "Var"},
      "D-100 karayoluna 2 dakika mesafede, tır girişine uygun geniş depo. 7,5 metre tavan yüksekliği, raf sistemi ve "
      "ayrı yükleme alanı bulunur. Sanayi ruhsatlıdır, hemen kullanıma hazırdır.", hours=170),

    # ============================== ARSA / TARLA / BAĞ ==============================
    L("arsa", "hakan", "Bodrum'da İmarlı Köşe Parsel — Yatırıma Uygun", 12500000,
      "Muğla", "Bodrum",
      {"metrekare": 850, "imar_durumu": "İmarlı", "tapu_durumu": "Müstakil Tapulu", "krediye_uygun": "Evet"},
      "Ortakent'te, imar planı tamamlanmış köşe parsel. Elektrik, su ve yol altyapısı mevcuttur. Villa yapımına uygun "
      "konumda, denize 3 km mesafededir. Tapu müstakildir, krediye uygundur.", vitrin=True, hours=70),
    L("tarla", "fatma", "Konya Çumra'da Sulamalı 12 Dönüm Tarla", 4800000,
      "Konya", "Çumra",
      {"metrekare": 12000, "tapu_durumu": "Müstakil Tapulu", "sulama": "Var"},
      "Çumra ovasında, derin kuyu sulama sistemine sahip verimli tarla. Yola cephesi vardır, traktörle rahatlıkla "
      "ulaşım sağlanır. Tapu müstakildir, hisse yoktur.", hours=290),
    L("bag-bahce", "ayse", "Urla'da Zeytin Bahçeli, Evli Bağ & Bahçe", 6750000,
      "İzmir", "Urla",
      {"metrekare": 4200, "tapu_durumu": "Müstakil Tapulu", "sulama": "Var", "ev": "Var"},
      "Urla'nın en güzel köylerinden birinde, 180 adet zeytin ağacı ve meyve bahçesi bulunan arazi. Üzerinde bakımlı "
      "tek katlı bağ evi ve su kuyusu mevcuttur. Şehir gürültüsünden uzak, doğayla iç içe bir yaşam için ideal.", hours=350),

    # ============================== AKILLI TELEFON ==============================
    L("akilli-telefon", "tekno", "iPhone 15 Pro Max 256 GB — Kutulu, Garantili", 62500,
      "Ankara", "Çankaya",
      {"marka": "Apple", "hafiza": "256 GB", "ram": "8 GB", "renk": "Titanium", "garanti": "Var",
       "batarya_sagligi": 100, "durum": "Az Kullanılmış"},
      "Sadece 2 ay kullanılmış, ekran koruyucu ve kılıfla muhafaza edilmiş cihaz. Tüm aksesuarları ve faturası "
      "kutusundadır. Mağazamızda tüm operatörlerle takas imkânı vardır.",
      vitrin=True, hours=6),
    L("akilli-telefon", "tekno", "Samsung Galaxy S24 Ultra 512 GB — Sıfır, Faturalı", 54900,
      "Ankara", "Çankaya",
      {"marka": "Samsung", "hafiza": "512 GB", "ram": "12 GB", "renk": "Siyah", "garanti": "Var",
       "durum": "Sıfır"},
      "Mağazamızdan faturalı, 2 yıl garantili sıfır ürün. Kutu açılmamıştır, renk seçenekleri mevcuttur. "
      "Aynı gün kargo veya mağazadan teslim alabilirsiniz.", hours=42),
    L("akilli-telefon", "tekno", "Xiaomi Redmi Note 13 Pro 256 GB — Sıfır", 14750,
      "Ankara", "Çankaya",
      {"marka": "Xiaomi", "hafiza": "256 GB", "ram": "8 GB", "renk": "Mavi", "garanti": "Var",
       "durum": "Sıfır"},
      "Sıfır, jelatinli ürün; Türkiye garantili ve faturalıdır. 67W hızlı şarj adaptörü kutu içeriğindedir. "
      "Kredi kartına taksit ve aynı gün kargo imkânı sunuyoruz.", hours=88),
    L("akilli-telefon", "demo", "iPhone 13 128 GB — Pil %89, Faturalı", 24500,
      "İstanbul", "Kadıköy",
      {"marka": "Apple", "hafiza": "128 GB", "ram": "4 GB", "renk": "Siyah", "garanti": "Yok",
       "batarya_sagligi": 89, "durum": "İkinci El"},
      "Kendi telefonumdur, 2 yıldır kılıf ve ekran koruyucu ile kullandım. Ekran ve kasada çizik yoktur, "
      "yüz tanıma sorunsuz çalışır. iPhone 16'ya geçtiğim için satıyorum.", acil=True, hours=3),
    L("akilli-telefon", "zeynep", "Samsung Galaxy A55 128 GB — Az Kullanıldı", 15200,
      "Bursa", "Nilüfer",
      {"marka": "Samsung", "hafiza": "128 GB", "ram": "8 GB", "renk": "Mavi", "garanti": "Var",
       "batarya_sagligi": 98, "durum": "Az Kullanılmış"},
      "6 ay önce alındı, hep kılıfla kullanıldı. Kutusu, faturası ve şarj aleti mevcuttur. Garantisi devam etmektedir. "
      "Bursa içi elden teslim, şehir dışına kargo yapılabilir.", hours=56),
    L("telefon-aksesuari", "can", "iPhone 15 Pro Kılıf + Ekran Koruyucu Seti (Sıfır)", 450,
      "İstanbul", "Beşiktaş",
      {"tur": "Kılıf", "marka": "Spigen", "uyumluluk": "iPhone 15 Pro 6.1 inç"},
      "Yanlış model için almışım, hiç kullanılmadı. Kutu açılmamıştır; şeffaf darbe emici kılıf ve temperli cam "
      "ekran koruyucudan oluşur. Beşiktaş içi elden teslim.", hours=130),

    # ============================== BİLGİSAYAR & ELEKTRONİK ==============================
    L("dizustu-bilgisayar", "tekno", 'MacBook Air M2 13" 16 GB / 512 GB SSD — Kutulu', 44900,
      "Ankara", "Çankaya",
      {"marka": "Apple", "islemci": "Apple M2", "ram": "16 GB", "ekran_karti": "Apple GPU",
       "disk": "512 GB SSD", "ekran_boyutu": '13"', "garanti": "Var", "durum": "Az Kullanılmış"},
      "Şarj döngüsü 46, batarya sağlığı %97. Ekran ve klavyede kullanım izi yoktur. Orijinal kutusu, şarj adaptörü "
      "ve faturası mevcuttur, Apple garantisi devam etmektedir.", vitrin=True, hours=16),
    L("dizustu-bilgisayar", "tekno", "Asus TUF Gaming A15 RTX 4060 — Sıfır, Faturalı", 38750,
      "Ankara", "Çankaya",
      {"marka": "Asus", "islemci": "AMD Ryzen 7", "ram": "16 GB", "ekran_karti": "NVIDIA RTX 4060",
       "disk": "1 TB SSD", "ekran_boyutu": '15,6"', "garanti": "Var", "durum": "Sıfır"},
      "144 Hz ekran, 16 GB DDR5 RAM ve 1 TB NVMe SSD. Mağazamızdan faturalı, 2 yıl garantili sıfır ürün. "
      "Kutu açılmamıştır, isteğe göre RAM yükseltmesi yapılabilir.", hours=52),
    L("dizustu-bilgisayar", "elif", "Lenovo IdeaPad 3 — Öğrenciye Uygun, Bakımlı", 11750,
      "Eskişehir", "Tepebaşı",
      {"marka": "Lenovo", "islemci": "Intel Core i5", "ram": "8 GB", "ekran_karti": "Entegre",
       "disk": "512 GB SSD", "ekran_boyutu": '15,6"', "garanti": "Yok", "durum": "İkinci El"},
      "Üniversite yıllarımda kullandım, ders ve günlük işler için fazlasıyla yeterli. Bataryası 3-4 saat gidiyor, "
      "şarj adaptörü ve kılıfı dahildir. Windows 11 yüklü olarak teslim edilecektir.", hours=145),
    L("masaustu-bilgisayar", "burak", "Toplama Oyuncu Bilgisayarı — RTX 4060 / Ryzen 5 / 16 GB", 27500,
      "Adana", "Çukurova",
      {"marka": "Toplama", "islemci": "AMD Ryzen 5", "ram": "16 GB", "ekran_karti": "NVIDIA RTX 4060",
       "disk": "1 TB SSD", "garanti": "Yok", "durum": "Az Kullanılmış"},
      "Tüm oyunları yüksek ayarlarda rahatça çalıştırır. Kasa içi temizliği yeni yapıldı, termal macun yenilendi. "
      "Monitör dahil değildir; istenirse uygun fiyata klavye-fare seti verilebilir.", hours=34),
    L("tablet-ipad", "zeynep", "iPad 10. Nesil 64 GB Wi-Fi — Kutulu, Garantili", 13900,
      "Bursa", "Nilüfer",
      {"marka": "Apple", "hafiza": "64 GB", "ekran_boyutu": '10,9"', "garanti": "Var", "durum": "Az Kullanılmış"},
      "Ders ve film için kullanıldı, ekranında çizik yoktur. Orijinal kutusu ve şarj adaptörü mevcuttur. "
      "Apple Pencil (1. nesil) isteyenlere ayrıca verilebilir.", hours=76),
    L("oyun-konsolu", "can", "PlayStation 5 Slim Digital + 2 Kol — Kutulu", 19750,
      "İstanbul", "Beşiktaş",
      {"marka": "Sony", "model": "PlayStation 5 Slim", "garanti": "Var", "durum": "Az Kullanılmış",
       "kol_sayisi": "2"},
      "Yaklaşık 4 ay kullanıldı, tozlanmasın diye hep örtüyle durdu. İki orijinal DualSense kol, tüm kablolar ve "
      "orijinal kutu dahildir. Bilgisayara geçtiğim için satıyorum.", acil=True, hours=9),
    L("oyun-konsolu", "emre", "Xbox Series X 1 TB — Çift Kol, Kutulu", 17500,
      "Antalya", "Muratpaşa",
      {"marka": "Microsoft", "model": "Xbox Series X", "garanti": "Var", "durum": "Az Kullanılmış",
       "kol_sayisi": "2"},
      "Garantisi devam eden, çiziksiz konsol. Game Pass aboneliği dahil değildir. İki kol ve orijinal kutu ile "
      "birlikte verilir. Antalya içi elden teslim edilebilir.", hours=118),

    # ============================== EV & YAŞAM ==============================
    L("beyaz-esya", "merve", "Bosch Çamaşır Makinesi — 9 kg, A Enerji, Az Kullanılmış", 14250,
      "Kocaeli", "İzmit",
      {"tur": "Çamaşır Makinesi", "marka": "Bosch", "enerji_sinifi": "A", "garanti": "Yok",
       "durum": "Az Kullanılmış"},
      "Evlilik hediyesi geldi, bizde çamaşır kurutma makinesi olduğu için kullanılmadı. 3 kez çalıştırıldı, "
      "sorunsuzdur. Nakliyesi alıcıya aittir, İzmit içi taşıma desteği verebiliriz.", hours=40),
    L("beyaz-esya", "elif", "Arçelik No-Frost Buzdolabı — 2 Yıl Garantili", 21500,
      "Eskişehir", "Tepebaşı",
      {"tur": "Buzdolabı", "marka": "Arçelik", "enerji_sinifi": "B", "garanti": "Var", "durum": "Sıfır"},
      "Teşhir ürünüdür, hiç kullanılmamıştır ve ambalajındadır. 2 yıl resmi garantilidir, faturası verilecektir. "
      "Eskişehir içi ücretsiz teslimat yapılır.", hours=230),
    L("mobilya", "ayse", "İskandinav Tarzı Köşe Koltuk Takımı — Gri", 18500,
      "İzmir", "Karşıyaka",
      {"tur": "Köşe Koltuk", "malzeme": "Kumaş", "renk": "Gri", "durum": "Az Kullanılmış"},
      "2 yıl kullanıldı, lekesi ve yırtığı yoktur. Yataklı değildir, sol köşe yönlüdür. Ölçüleri 260×170 cm'dir. "
      "Ev taşındığı için satılıktır, İzmir içi nakliye alıcıya aittir.", hours=28),
    L("mobilya", "zeynep", "Ceviz Yemek Masası + 6 Sandalye — Masif Ahşap", 12750,
      "Bursa", "Nilüfer",
      {"tur": "Yemek Masası", "malzeme": "Ahşap", "renk": "Ceviz", "durum": "İkinci El"},
      "Masif ceviz kaplama, 160×90 cm ölçülerinde masası ve 6 adet uyumlu sandalyesiyle birlikte satılıktır. "
      "Yüzeyinde birkaç ufak kullanım izi vardır, sağlamdır.", hours=210),

    # ============================== GİYİM & AKSESUAR ==============================
    L("kadin-giyim", "ayse", "Zara Kışlık Uzun Mont — Beden M, Etiketli", 1850,
      "İzmir", "Karşıyaka",
      {"tur": "Mont & Kaban", "beden": "M", "renk": "Bej", "durum": "Sıfır (Etiketli)"},
      "Mağazadan yeni alındı, beden bana büyük geldi. Etiketi üzerindedir, hiç giyilmedi. Fiyatı 2.999 TL'dir. "
      "İzmir içi elden teslim veya kargo ile gönderim yapılabilir.", hours=20),
    L("erkek-giyim", "mehmet", "Deri Erkek Mont — Beden L, Az Kullanılmış", 2400,
      "Ankara", "Çankaya",
      {"tur": "Mont & Kaban", "beden": "L", "renk": "Siyah", "durum": "Az Kullanılmış"},
      "Gerçek dana derisi, kışlık astarlı mont. Bir sezon kullanıldı, dikişlerinde ve fermuarında sorun yoktur. "
      "Kuru temizlemeciden yeni geldi. Ankara içi elden teslim edilebilir.", hours=330),
    L("saat-taki", "demo", "Seiko 5 Sports Otomatik Kol Saati — Kutulu", 7900,
      "İstanbul", "Kadıköy",
      {"tur": "Kol Saati", "marka": "Seiko", "kutu": "Var", "durum": "Az Kullanılmış"},
      "SRPD55 model otomatik saat, çelik kordon. 8 ay kadar kullanıldı, camında çizik yoktur. Kutusu, garantisi ve "
      "faturası mevcuttur. Kordon uzunluğu tüm bileklere uygundur.", hours=48),

    # ============================== HOBI & OYUNCAK ==============================
    L("muzik-aletleri", "elif", "Yamaha F310 Akustik Gitar + Kılıf ve Pena Seti", 4250,
      "Eskişehir", "Tepebaşı",
      {"tur": "Gitar", "marka": "Yamaha", "garanti": "Yok", "durum": "Az Kullanılmış"},
      "Başlangıç için aldığım, düzenli akort tutan gitar. Telleri yeni değiştirildi, klavyesinde sorun yoktur. "
      "Kılıf, kapo ve pena seti dahildir. Eskişehir içi elden teslim.", hours=96),
    L("bisiklet-scooter", "emre", "Trek Marlin 7 Dağ Bisikleti — 29 Jant, 12 Vites", 24500,
      "Antalya", "Muratpaşa",
      {"tur": "Dağ Bisikleti", "vites": "12 Vites", "jant": '29"', "marka": "Trek", "durum": "Az Kullanılmış"},
      "Hidrolik disk fren, kilitlenebilir amortisör, L beden kadro (175-185 cm için uygun). Bakımı yeni yapıldı, "
      "lastikler yeni sayılır. Kask ve ışık seti hediye edilecektir.", hours=58),
    L("kitap-dergi", "can", "Suç ve Ceza — Ciltli Özel Baskı (Sıfır)", 320,
      "İstanbul", "Beşiktaş",
      {"tur": "Roman", "kondisyon": "Yeni", "dil": "Türkçe"},
      "Dostoyevski'nin başyapıtı, ciltli özel baskı. İki kere aldığım için biri fazla, jelatininde duruyor. "
      "Beşiktaş içi elden teslim edebilirim, kargo alıcıya aittir.", hours=190),

    # ============================== YEDEK PARÇA & AKSESUAR ==============================
    L("jant-lastik", "burak", "Michelin Pilot Sport 4 — 225/45 R17 (4 Adet)", 18500,
      "Adana", "Çukurova",
      {"tur": "Lastik", "marka": "Michelin", "cap": '17"', "mevsim": "Yazlık", "adet": "4",
       "durum": "Az Kullanılmış"},
      "4 adet, yaklaşık 6.000 km kullanıldı; diş derinliği 6 mm civarındadır. Üretim tarihi 2024'tür, yama ve "
      "tamir görmemiştir. Jantlar dahil değildir.", hours=66),
    L("oto-aksesuar", "merve", "Android Multimedya Ekran — CarPlay Destekli, 10 inç", 9750,
      "Kocaeli", "İzmit",
      {"tur": "Multimedya & Ses Sistemi", "marka": "Kenwood", "uyumluluk": "Universal (2 DIN)", "garanti": "Var"},
      "Kablosuz Apple CarPlay ve Android Auto destekli, 10 inç dokunmatik ekran. Geri görüş kamerası girişi mevcuttur. "
      "Kendi aracımdan söktüm, montaj kiti ve kabloları dahildir. Montaj desteği verilebilir.", hours=124),
    L("motosiklet-ekipmanlari", "ege", "Shoei NXR2 Kask — Beden L, Çiziksiz", 12900,
      "İzmir", "Bornova",
      {"tur": "Kask", "beden": "L", "marka": "Shoei", "durum": "Az Kullanılmış"},
      "Shoei NXR2, Pinlock vizör ve taşıma çantası dahil. Bir sezon kullanıldı, hiç düşmedi; sadece iç yastıkları "
      "yıkanıp bakımı yapıldı. Kaskın DOT/ECE sertifikaları mevcuttur.", hours=37),

    # ============================== İŞ MAKİNELERİ & SANAYİ ==============================
    L("is-makineleri", "burak", "2018 Hidromek 102S Ekskavatör — Bakımlı, 6.850 Saat", 2450000,
      "Adana", "Çukurova",
      {"tur": "Ekskavatör", "marka": "Hidromek", "yil": 2018, "calisma_saati": 6850},
      "Tek operatör tarafından kullanıldı, tüm periyodik bakımları yetkili serviste yapıldı. Kırıcı hattı ve hızlı "
      "kuplaj mevcuttur. Lastikleri ve hidrolik pompası yeni bakımlıdır. Vergi borcu yoktur.", vitrin=True, hours=25),
    L("is-makineleri", "merve", "2016 Toyota 2.5 Ton Forklift — LPG'li, 5.200 Saat", 685000,
      "Kocaeli", "İzmit",
      {"tur": "Forklift", "marka": "Toyota", "yil": 2016, "calisma_saati": 5200},
      "2.5 ton kaldırma kapasiteli, 4.5 metre direkli forklift. LPG'li ve ekonomiktir, bakımları düzenli yapıldı. "
      "Lastikleri yeni, zinciri ve kolları sorunsuzdur. Fabrikamızın küçülmesi nedeniyle satılıktır.", hours=300),
    L("tarim-makineleri", "fatma", "2021 New Holland TD 5.100 Traktör — 480 Saat", 2150000,
      "Konya", "Selçuklu",
      {"tur": "Traktör", "marka": "New Holland", "yil": 2021, "calisma_saati": 480},
      "Çiftçi kullanımından çok temiz, sadece 480 saatte. Kabinli, klimalı, 4x4 çekişli modeldir. Ön ağırlıklar ve "
      "kabin içi ekstra ışıklar takılıdır. Konya içi görüşmeye açıktır; takas değerlendirilir.", acil=True, hours=19),
    L("sanayi-uretim", "mehmet", "Endüstriyel Vidalı Kompresör 10 HP — 500 Lt", 48500,
      "Ankara", "Çankaya",
      {"tur": "Kompresör", "marka": "Atlas Copco", "yil": 2022, "guc": "10 HP / 500 Lt / 10 bar"},
      "Atölyemizde 2 yıl kullanıldı, saat sayacı 1.100'dür. Kurutucu ve filtre bakımı yapılmıştır. Düşük ses seviyesiyle "
      "çalışır, bakımları düzenlidir. Taşıma alıcıya aittir.", hours=270),

    # ============================== HAYVANLAR ALEMİ ==============================
    L("kedi", "ayse", "British Shorthair Yavru — Erkek, Tuvalet Eğitimli", 8500,
      "İzmir", "Karşıyaka",
      {"irk": "British Shorthair", "yas": "3-6 Ay", "cinsiyet": "Erkek", "asi": "Karma Yapıldı", "tuy": "Kısa"},
      "Ev ortamında doğup büyümüş, annesinden ayrılmaya hazır tatlı bir yavru. Kuma alışkın, kuru mama yiyor. "
      "İlk aşıları ve iç-dış parazit uygulaması yapıldı. Sağlık karnesi mevcuttur.", hours=4),
    L("kedi", "zeynep", "Scottish Fold Yavru — Dişi, Aşıları Tam", 9750,
      "Bursa", "Nilüfer",
      {"irk": "Scottish Fold", "yas": "3-6 Ay", "cinsiyet": "Dişi", "asi": "Karma + Kuduz Yapıldı", "tuy": "Kısa"},
      "Çok sakin ve insan canlısı bir yavru. İki aşısı da tamamdır, sağlık karnesi ve aşı karnesi ile teslim edilir. "
      "Görüşmeye gelirken önceden haber vermenizi rica ederim.", hours=27),
    L("kopek", "hakan", "Golden Retriever Yavru — Anne Baba Safkan", 15000,
      "Muğla", "Bodrum",
      {"irk": "Golden Retriever", "yas": "0-3 Ay", "cinsiyet": "Erkek", "asi": "Yapılmadı", "tuy": "Orta",
       "boyut": "Büyük (25+ kg)"},
      "Bahçeli evimizde doğan 7 yavrudan biri; anne ve baba da bizim köpeklerimizdir, ikisi de Golden Retriever'dır. "
      "Sütten kesildi, katı mamaya alıştı. İlk aşısı ve parazit damlası yapıldı.", hours=44),
    L("kus", "fatma", "Muhabbet Kuşu — Erkek, Konuşuyor, 1 Yaşında", 1200,
      "Konya", "Selçuklu",
      {"tur": "Muhabbet Kuşu", "yas": "1-3 Yaş", "cinsiyet": "Erkek", "konusma": "Konuşuyor"},
      "Birkaç kelime konuşuyor, ele gelmeye alışkın. Kafesi ve yemliğiyle birlikte verilecektir. Evde kedi "
      "olduğu için maalesef bakamıyorum, güvenilir bir yuva arıyorum.", hours=80),
    L("akvaryum-balik", "emre", "120 Lt Bitkili Akvaryum + Tüm Ekipmanları", 7500,
      "Antalya", "Muratpaşa",
      {"tur": "Akvaryum & Ekipman", "akvaryum_hacmi": 120},
      "Kurulu çalışan bitkili tatlı su akvaryumu. İç filtre, LED aydınlatma, ısıtıcı ve canlı bitkiler dahildir. "
      "İçindeki neon tetra sürüsü ve karidesler de alıcıya hediye edilecektir.", hours=165),
    L("buyukbas", "fatma", "Simental Melezi Sağmal İnek — Günlük 28 Lt Süt", 92000,
      "Konya", "Çumra",
      {"tur": "İnek", "irk": "Simental Melezi", "yas": "2-4 Yaş", "gunluk_sut": 28, "gebe": "Boş"},
      "2. laktasyonunda, günlük ortalama 28 litre süt veren sağmal inek. Ahırda serbest sistemde bakılıyor, "
      "sağlık kayıtları düzenli tutuluyor. Küçülmeye gittiğimiz için satılıktır.", hours=15),
    L("kumes-hayvanlari", "burak", "Yumurtacı Tavuk — 50 Adet, Verimli Sürü", 7500,
      "Adana", "Çukurova",
      {"tur": "Tavuk", "verim": "Yüksek", "yas": "Yetişkin"},
      "50 adet yumurtacı tavuk, tamamı aşılı ve sağlıklıdır. Günlük ortalama 40-45 yumurta alınmaktadır. "
      "Toplu alımda fiyatta esneklik yapılır, Adana içi nakliye desteği verilir.", hours=135),

    # ============================== İŞ İLANLARI ==============================
    L("satis-pazarlama", "tekno", "Deneyimli Saha Satış Temsilcisi Aranıyor", 38000,
      "Ankara", "Çankaya",
      {"calisma_sekli": "Tam Zamanlı", "deneyim": "1-3 Yıl", "alan": "Saha Satış", "prim": "Var"},
      "Ankara ve çevre illerde elektronik ürünlerimizin saha satışını yürütecek, aktif araç kullanabilen takım "
      "arkadaşları arıyoruz. Sabit maaş + satış primi, yol ve yemek desteği sağlanır. SRC belgesi olanlar tercih edilir.", hours=10),
    L("bilisim-yazilim", "tekno", "Kıdemli Backend Geliştirici (Python) — Hibrit Çalışma", 95000,
      "Ankara", "Çankaya",
      {"calisma_sekli": "Tam Zamanlı", "deneyim": "5-10 Yıl", "pozisyon": "Kıdemli Yazılım Geliştirici", "alan": "Backend"},
      "Yüksek trafikli e-ticaret platformumuzun backend ekibinde görev alacak; Python, FastAPI ve PostgreSQL "
      "deneyimli geliştirici arıyoruz. Haftada 2 gün ofis, 3 gün uzaktan çalışma. Özel sağlık sigortası ve hisse opsiyonu.",
      vitrin=True, hours=33),
    L("bilisim-yazilim", "mehmet", "Frontend Geliştirici (React) — Tam Uzaktan", 72000,
      "Ankara", "Çankaya",
      {"calisma_sekli": "Uzaktan", "deneyim": "3-5 Yıl", "pozisyon": "Yazılım Geliştirici", "alan": "Frontend"},
      "React, TypeScript ve modern CSS araçlarıyla çalışacak frontend geliştirici arıyoruz. Tasarım sistemine katkı "
      "sağlayacak, erişilebilirlik konusunda titiz bir ekip arkadaşı aranıyor. Tam zamanlı, tam uzaktan çalışma.", hours=72),
    L("egitim-ogretmenlik", "ayse", "Özel Okulda Matematik Öğretmeni", 36000,
      "İzmir", "Karşıyaka",
      {"calisma_sekli": "Tam Zamanlı", "deneyim": "1-3 Yıl", "brans": "Matematik Öğretmeni", "kademe": "Ortaokul"},
      "İzmir Karşıyaka'da bulunan özel okulumuzun ortaokul kademesi için tam zamanlı matematik öğretmeni aranıyor. "
      "Pedagojik formasyonu olan, LGS sürecine hâkim adaylar tercih edilir. Servis ve yemek desteği vardır.", hours=105),
    L("turizm-otelcilik", "hakan", "Bodrum Butik Otelde Resepsiyon Görevlisi", 26000,
      "Muğla", "Bodrum",
      {"calisma_sekli": "Tam Zamanlı", "deneyim": "Deneyimsiz", "departman": "Resepsiyon", "dil": "İngilizce",
       "sezonluk": "Sezonluk"},
      "Bodrum merkezdeki 24 odalı butik otelimizde sezon boyunca çalışacak resepsiyon görevlisi arıyoruz. İngilizce "
      "iletişim kurabilen, güler yüzlü, vardiyalı çalışabilen adaylar için kalacak yer ve yemek otelden karşılanır.",
      acil=True, hours=29),
    L("lojistik-depo", "burak", "Ağır Vasıta Şoförü (CE Ehliyetli) — Adana Merkez", 34000,
      "Adana", "Çukurova",
      {"calisma_sekli": "Tam Zamanlı", "deneyim": "3-5 Yıl", "pozisyon": "Şoför (Ağır Vasıta)", "ehliyet": "CE",
       "src": "Var"},
      "Adana merkezli sevkiyat ekibimize CE ehliyetli, SRC belgeli tır şoförü arıyoruz. Yurt içi haftalık seferler "
      "yapılacaktır. Maaş + harcırah + prim sistemi mevcuttur. Sigara kullanmayan adaylar tercih edilir.", hours=155),
    L("insaat-teknik", "merve", "Şantiye Şefi — Kocaeli'nde Konut Projesi", 58000,
      "Kocaeli", "İzmit",
      {"calisma_sekli": "Tam Zamanlı", "deneyim": "5-10 Yıl", "pozisyon": "Şantiye Şefi"},
      "İzmit'te devam eden 180 daireli konut projemizde görev alacak, inşaat mühendisi diplomalı şantiye şefi arıyoruz. "
      "Metraj, imalat takibi ve taşeron koordinasyonundan sorumlu olacaktır. Yol ve yemek desteği sağlanır.", hours=250),

    # ============================== ÖZEL DERS ==============================
    L("ilkogretim-lgs", "elif", "LGS Matematik Özel Ders — Birebir, Online veya Yüz Yüze", 600,
      "Eskişehir", "Tepebaşı",
      {"ders_yeri": "Online", "seviye": "Sınav Hazırlık", "ders_suresi": "60 dk", "grup_dersi": "Hayır",
       "sinav": "LGS"},
      "Matematik öğretmenliği mezunuyum, 6 yıldır LGS öğrencileriyle çalışıyorum. Her öğrenci için haftalık soru takip "
      "sistemi ve veliye düzenli geri bildirim yapıyorum. İlk deneme dersi ücretsizdir.", hours=36),
    L("yks-universite", "mehmet", "YKS Sayısal Matematik — Dereceli Öğretmenden Birebir", 750,
      "Ankara", "Çankaya",
      {"ders_yeri": "Online", "seviye": "Sınav Hazırlık", "ders_suresi": "90 dk", "grup_dersi": "Hayır",
       "alan": "AYT Sayısal"},
      "ODTÜ Matematik Bölümü mezunuyum, 9 yıllık özel ders deneyimim var. Öğrencilerim arasında ilk 1000'e girenler "
      "bulunmaktadır. Konu anlatımı + soru çözümü + deneme analizi şeklinde ilerliyorum.", hours=64),
    L("yabanci-dil", "can", "Yetişkinlere İngilizce Konuşma Dersi — İlk Ders Ücretsiz", 500,
      "İstanbul", "Beşiktaş",
      {"ders_yeri": "Online", "seviye": "Orta", "ders_suresi": "45 dk", "grup_dersi": "Evet", "dil": "İngilizce"},
      "10 yıl yurt dışında yaşamış, CELTA sertifikalı bir eğitmenim. Dil bilgisi ağırlıklı değil, gerçek hayat "
      "konuşma pratiği odaklı dersler yapıyorum. Hafta içi akşam saatleri için müsaitim.", hours=84),
    L("yazilim-tasarim", "burak", "Python & Veri Bilimi Özel Ders — Sıfırdan İleri Seviye", 650,
      "Adana", "Çukurova",
      {"ders_yeri": "Online", "seviye": "Başlangıç", "ders_suresi": "60 dk", "grup_dersi": "Hayır",
       "alan": "Veri Bilimi"},
      "Veri bilimi uzmanı olarak 7 yıldır sektördeyim. Python temelleri, pandas, veri görselleştirme ve makine "
      "öğrenmesine giriş konularında uygulamalı ders veriyorum. Dersler gerçek veri setleriyle proje üzerinden işlenir.", hours=175),
    L("muzik", "ayse", "Piyano Dersi — Her Yaşa Uygun, Konservatuvar Mezunu", 700,
      "İzmir", "Karşıyaka",
      {"ders_yeri": "Öğretmenin Evi", "seviye": "Başlangıç", "ders_suresi": "45 dk", "grup_dersi": "Hayır",
       "enstruman": "Piyano"},
      "Dokuz Eylül Konservatuvarı mezunuyum, 12 yıldır piyano eğitimi veriyorum. Çocuklar ve yetişkinler için "
      "yaş gruplarına uygun, nota okuma ve repertuvar ağırlıklı program uyguluyorum. Evimdeki akustik piyanoda ders yapılır.", hours=260),

    # ============================== DENİZ ARAÇLARI ==============================
    L("yat", "hakan", "2019 Beneteau Oceanis 38.1 Yelkenli Yat — 3 Kabin", 9750000,
      "Muğla", "Bodrum",
      {"tip": "Yelkenli", "uzunluk": 11.4, "yil": 2019, "motor_gucu": 40, "kabin_sayisi": "3"},
      "Özel kullanım, marina bakımlı Beneteau Oceanis 38.1. 3 kabin, 2 ıslak hacim, geniş kokpit ve Bimini tente. "
      "Navigasyon cihazları ve otopilot mevcuttur. Yelkenleri 2024'te yenilenmiştir; ruhsatlı ve sigortalıdır.",
      vitrin=True, hours=38),
    L("tekne", "hakan", "2021 Sürat Teknesi 7,5 m — 250 HP Mercury, Römorklu", 3450000,
      "Muğla", "Bodrum",
      {"tip": "Sürat Teknesi", "uzunluk": 7.5, "yil": 2021, "motor_gucu": 250, "motor_marka": "Mercury"},
      "250 HP Mercury dört zamanlı motor, 320 çalışma saati. Güneşlik, buzdolabı ve ses sistemi mevcuttur. "
      "Motor bakımı her sezon başında yapılmıştır. Römork ve kışlık örtüsü dahildir.", hours=122),
    L("tekne", "ayse", "Şişme Bot 4,2 m + 15 HP Yamaha Motor — Set Halinde", 185000,
      "İzmir", "Çeşme",
      {"tip": "Şişme Bot", "uzunluk": 4.2, "yil": 2022, "motor_gucu": 15, "motor_marka": "Yamaha"},
      "Amatör denizcilik için ideal set: 4,2 metrelik şişme bot, 15 HP Yamaha dört zamanlı motor, kürekler ve pompa "
      "dahildir. Bot geçirgen değildir, motorun bakımı yeni yapılmıştır. Çeşme'de görülebilir.", hours=215),
    L("jet-ski-su-sporlari", "emre", "2018 Sea-Doo RXT-X 300 Jet Ski — 110 Saat", 685000,
      "Antalya", "Kemer",
      {"marka": "Sea-Doo", "yil": 2018, "motor_gucu": 300, "calisma_saati": 110},
      "Yalnızca 110 saatte; her kullanımdan sonra tatlı suyla yıkanmıştır. 300 HP süperşarjlı motor, akıllı fren ve "
      "geri vites sistemi mevcuttur. Römorku ile birlikte verilir.",
      acil=True, hours=11),

    # ============================== SATILMIŞ / PASİF ÖRNEKLER ==============================
    L("otomobil", "demo", "2014 Opel Corsa 1.3 CDTI Essentia — Satıldı", 420000,
      "İstanbul", "Kadıköy",
      {"marka": "Opel", "yil": 2014, "km": 142000, "yakit": "Dizel", "vites": "Manuel",
       "kasa_tipi": "Hatchback", "renk": "Kırmızı", "takas": "Hayır"},
      "Aracım satılmıştır, ilgilenen herkese teşekkür ederim.", status="sold", hours=480),
    L("erkek-giyim", "zeynep", "El Yapımı Deri Cüzdan — Erkek, Sıfır (Pasif İlan)", 850,
      "Bursa", "Nilüfer",
      {"tur": "Ayakkabı & Aksesuar", "beden": "Standart", "renk": "Kahverengi", "durum": "Sıfır (Etiketli)"},
      "Hediyelik el yapımı deri cüzdan. Şu anda satışa kapattım, yeniden stok gelince yayınlayacağım.",
      status="passive", hours=200),
]
