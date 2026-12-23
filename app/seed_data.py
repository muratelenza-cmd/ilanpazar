"""Seed verisi: şehirler, ilçeler, kategori ağacı + özellikler, kullanıcılar.

Marka/isimden bağımsız demo içerik. İlanlar `seed_listings.py` içindedir.
"""

# ---------------------------------------------------------------------------
# ŞEHİRLER (81 il, plaka koduna göre id)
# ---------------------------------------------------------------------------
CITIES = [
    (1, "Adana"), (2, "Adıyaman"), (3, "Afyonkarahisar"), (4, "Ağrı"), (5, "Amasya"),
    (6, "Ankara"), (7, "Antalya"), (8, "Artvin"), (9, "Aydın"), (10, "Balıkesir"),
    (11, "Bilecik"), (12, "Bingöl"), (13, "Bitlis"), (14, "Bolu"), (15, "Burdur"),
    (16, "Bursa"), (17, "Çanakkale"), (18, "Çankırı"), (19, "Çorum"), (20, "Denizli"),
    (21, "Diyarbakır"), (22, "Edirne"), (23, "Elazığ"), (24, "Erzincan"), (25, "Erzurum"),
    (26, "Eskişehir"), (27, "Gaziantep"), (28, "Giresun"), (29, "Gümüşhane"), (30, "Hakkâri"),
    (31, "Hatay"), (32, "Isparta"), (33, "Mersin"), (34, "İstanbul"), (35, "İzmir"),
    (36, "Kars"), (37, "Kastamonu"), (38, "Kayseri"), (39, "Kırklareli"), (40, "Kırşehir"),
    (41, "Kocaeli"), (42, "Konya"), (43, "Kütahya"), (44, "Malatya"), (45, "Manisa"),
    (46, "Kahramanmaraş"), (47, "Mardin"), (48, "Muğla"), (49, "Muş"), (50, "Nevşehir"),
    (51, "Niğde"), (52, "Ordu"), (53, "Rize"), (54, "Sakarya"), (55, "Samsun"),
    (56, "Siirt"), (57, "Sinop"), (58, "Sivas"), (59, "Tekirdağ"), (60, "Tokat"),
    (61, "Trabzon"), (62, "Tunceli"), (63, "Şanlıurfa"), (64, "Uşak"), (65, "Van"),
    (66, "Yozgat"), (67, "Zonguldak"), (68, "Aksaray"), (69, "Bayburt"), (70, "Karaman"),
    (71, "Kırıkkale"), (72, "Batman"), (73, "Şırnak"), (74, "Bartın"), (75, "Ardahan"),
    (76, "Iğdır"), (77, "Yalova"), (78, "Karabük"), (79, "Kilis"), (80, "Osmaniye"),
    (81, "Düzce"),
]

# İlçeler (şehir adı -> ilçe listesi). Küçük illerde ilçe seçimi boş bırakılabilir.
DISTRICTS = {
    "İstanbul": [
        "Adalar", "Arnavutköy", "Ataşehir", "Avcılar", "Bağcılar", "Bahçelievler",
        "Bakırköy", "Başakşehir", "Bayrampaşa", "Beşiktaş", "Beykoz", "Beylikdüzü",
        "Beyoğlu", "Büyükçekmece", "Çatalca", "Çekmeköy", "Esenler", "Esenyurt",
        "Eyüpsultan", "Fatih", "Gaziosmanpaşa", "Güngören", "Kadıköy", "Kağıthane",
        "Kartal", "Küçükçekmece", "Maltepe", "Pendik", "Sancaktepe", "Sarıyer", "Silivri",
        "Sultanbeyli", "Sultangazi", "Şile", "Şişli", "Tuzla", "Ümraniye", "Üsküdar",
        "Zeytinburnu",
    ],
    "Ankara": [
        "Akyurt", "Altındağ", "Ayaş", "Bala", "Beypazarı", "Çankaya", "Çubuk", "Elmadağ",
        "Etimesgut", "Evren", "Gölbaşı", "Güdül", "Haymana", "Kahramankazan", "Kalecik",
        "Keçiören", "Kızılcahamam", "Mamak", "Nallıhan", "Polatlı", "Pursaklar", "Sincan",
        "Şereflikoçhisar", "Yenimahalle",
    ],
    "İzmir": [
        "Aliağa", "Balçova", "Bayraklı", "Bergama", "Bornova", "Buca", "Çeşme", "Çiğli",
        "Foça", "Gaziemir", "Güzelbahçe", "Karabağlar", "Karşıyaka", "Kemalpaşa", "Konak",
        "Menderes", "Menemen", "Narlıdere", "Ödemiş", "Seferihisar", "Tire", "Torbalı", "Urla",
    ],
    "Bursa": [
        "Gemlik", "Gürsu", "İnegöl", "Karacabey", "Kestel", "Mudanya", "Mustafakemalpaşa",
        "Nilüfer", "Osmangazi", "Yıldırım",
    ],
    "Antalya": [
        "Aksu", "Alanya", "Döşemealtı", "Kaş", "Kemer", "Kepez", "Konyaaltı", "Manavgat",
        "Muratpaşa", "Serik",
    ],
    "Kocaeli": [
        "Başiskele", "Çayırova", "Darıca", "Derince", "Dilovası", "Gebze", "Gölcük",
        "İzmit", "Kandıra", "Kartepe", "Körfez",
    ],
    "Eskişehir": ["Alpu", "Mihalgazi", "Odunpazarı", "Sarıcakaya", "Seyitgazi", "Sivrihisar", "Tepebaşı"],
    "Muğla": ["Bodrum", "Dalaman", "Datça", "Fethiye", "Kavaklıdere", "Köyceğiz", "Marmaris", "Menteşe", "Milas", "Ortaca", "Ula", "Yatağan"],
    "Adana": ["Aladağ", "Ceyhan", "Çukurova", "İmamoğlu", "Karaisalı", "Karataş", "Kozan", "Pozantı", "Saimbeyli", "Sarıçam", "Seyhan", "Tufanbeyli", "Yumurtalık", "Yüreğir"],
    "Konya": ["Ahırlı", "Akören", "Akşehir", "Beyşehir", "Bozkır", "Cihanbeyli", "Çumra", "Ereğli", "Güneysınır", "Halkapınar", "Karatay", "Meram", "Selçuklu", "Seydişehir", "Yunak"],
    "Gaziantep": ["Araban", "İslahiye", "Karkamış", "Nizip", "Nurdağı", "Oğuzeli", "Şahinbey", "Şehitkamil", "Yavuzeli"],
    "Kayseri": ["Akkışla", "Bünyan", "Develi", "Felahiye", "Hacılar", "İncesu", "Kocasinan", "Melikgazi", "Özvatan", "Pınarbaşı", "Sarıoğlan", "Talas", "Yahyalı"],
    "Mersin": ["Akdeniz", "Anamur", "Aydıncık", "Bozyazı", "Çamlıyayla", "Erdemli", "Gülnar", "Mezitli", "Mut", "Silifke", "Tarsus", "Toroslar", "Yenişehir"],
    "Trabzon": ["Akçaabat", "Araklı", "Beşikdüzü", "Çaykara", "Maçka", "Of", "Ortahisar", "Sürmene", "Vakfıkebir", "Yomra"],
    "Samsun": ["Atakum", "Bafra", "Canik", "Çarşamba", "İlkadım", "Kavak", "Ladik", "Tekkeköy", "Terme", "Vezirköprü", "Yakakent"],
    "Sakarya": ["Adapazarı", "Akyazı", "Arifiye", "Erenler", "Ferizli", "Hendek", "Karasu", "Pamukova", "Sapanca", "Serdivan"],
    "Balıkesir": ["Altıeylül", "Ayvalık", "Balya", "Bandırma", "Burhaniye", "Edremit", "Gönen", "Havran", "Karesi", "Susurluk"],
    "Tekirdağ": ["Çerkezköy", "Çorlu", "Ergene", "Hayrabolu", "Kapaklı", "Malkara", "Marmaraereğlisi", "Muratlı", "Süleymanpaşa"],
    "Manisa": ["Ahmetli", "Akhisar", "Alaşehir", "Demirci", "Kula", "Salihli", "Saruhanlı", "Soma", "Şehzadeler", "Turgutlu", "Yunusemre"],
    "Aydın": ["Bozdoğan", "Çine", "Didim", "Efeler", "Germencik", "İncirliova", "Koçarlı", "Kuşadası", "Nazilli", "Söke"],
    "Denizli": ["Acıpayam", "Buldan", "Çivril", "Honaz", "Merkezefendi", "Pamukkale", "Sarayköy", "Tavas"],
}


# ---------------------------------------------------------------------------
# KATEGORİ ÖZELLİK TANIMI KISAYOLLARI
# ---------------------------------------------------------------------------
def S(key, label, options, required=True, filterable=True):
    """Seçmeli alan."""
    return {"key": key, "label": label, "type": "select", "options": list(options),
            "unit": None, "required": required, "filterable": filterable}


def N(key, label, unit=None, required=True, filterable=True):
    """Sayısal alan (min-maks filtre)."""
    return {"key": key, "label": label, "type": "number", "options": None,
            "unit": unit, "required": required, "filterable": filterable}


def T(key, label, required=False, filterable=False):
    """Serbest metin alanı."""
    return {"key": key, "label": label, "type": "text", "options": None,
            "unit": None, "required": required, "filterable": filterable}


# ---------------------------------------------------------------------------
# ORTAK SEÇENEK LİSTELERİ
# ---------------------------------------------------------------------------
OTO_MARKALAR = [
    "Audi", "BMW", "Citroën", "Dacia", "Fiat", "Ford", "Honda", "Hyundai", "Kia",
    "Mercedes-Benz", "Nissan", "Opel", "Peugeot", "Renault", "Seat", "Skoda", "Tesla",
    "Toyota", "Volkswagen", "Volvo", "Diğer",
]
YAKIT = ["Benzin", "Dizel", "LPG", "Elektrik", "Hibrit", "Benzin + LPG"]
VITES = ["Manuel", "Otomatik", "Yarı Otomatik"]
RENKLER = ["Beyaz", "Siyah", "Gri", "Gümüş", "Lacivert", "Mavi", "Kırmızı", "Yeşil", "Bej",
           "Kahverengi", "Sarı", "Turuncu"]
EVET_HAYIR = ["Evet", "Hayır"]
KASA_TIPI = ["Sedan", "Hatchback", "Coupe", "Cabrio", "Station Wagon", "SUV", "MPV"]
ODA_SAYISI = ["Stüdyo", "1+1", "2+1", "3+1", "4+1", "5+1"]
BINA_YASI = ["0 (Sıfır)", "1", "2", "3", "4", "5-10", "11-15", "16-20", "21-25", "26-30", "31+"]
KATLAR = ["Bodrum", "Zemin", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10+", "Çatı Katı", "Dubleks"]
ISITMA = ["Doğalgaz (Kombi)", "Merkezi", "Yerden Isıtma", "Soba", "Klima", "Elektrikli", "Yok"]
TAPU = ["Müstakil Tapulu", "Hisseli Tapulu", "Kooperatif Hisseli"]
DURUM_SEC = ["Sıfır", "Az Kullanılmış", "İkinci El"]
GARANTI = ["Var", "Yok"]
HAFIZA = ["64 GB", "128 GB", "256 GB", "512 GB", "1 TB"]
RAM = ["4 GB", "6 GB", "8 GB", "12 GB", "16 GB", "24 GB", "32 GB", "64 GB"]
ISLEMCI = ["Intel Core i3", "Intel Core i5", "Intel Core i7", "Intel Core i9",
           "Intel Core Ultra 5", "Intel Core Ultra 7", "AMD Ryzen 5", "AMD Ryzen 7",
           "AMD Ryzen 9", "Apple M1", "Apple M2", "Apple M3", "Apple M4"]
EKRAN_KARTI = ["Entegre", "NVIDIA RTX 3050", "NVIDIA RTX 4050", "NVIDIA RTX 4060",
               "NVIDIA RTX 4070", "NVIDIA RTX 4080", "AMD Radeon", "Apple GPU"]
DISK = ["256 GB SSD", "512 GB SSD", "1 TB SSD", "2 TB SSD", "512 GB HDD + 256 GB SSD", "1 TB HDD"]
EKSPRES = ["Sıfır", "Az Kullanılmış", "İkinci El"]  # iş makinesi vb. için ortak "durum"
CALISMA_SEKLI = ["Tam Zamanlı", "Yarı Zamanlı", "Uzaktan", "Serbest", "Stajyer"]
DENEYIM = ["Deneyimsiz", "1-3 Yıl", "3-5 Yıl", "5-10 Yıl", "10+ Yıl"]


def _otomobil_attrs(kasa_tipleri=KASA_TIPI, kasa_zorunlu=False):
    return [
        S("marka", "Marka", OTO_MARKALAR),
        N("yil", "Yıl"),
        N("km", "Kilometre", "km"),
        S("yakit", "Yakıt", YAKIT),
        S("vites", "Vites", VITES),
        S("kasa_tipi", "Kasa Tipi", kasa_tipleri, required=kasa_zorunlu),
        S("renk", "Renk", RENKLER, required=False),
        S("takas", "Takasa Uygun", EVET_HAYIR, required=False),
    ]


def _is_ilani_attrs(extra):
    return [S("calisma_sekli", "Çalışma Şekli", CALISMA_SEKLI),
            S("deneyim", "Deneyim", DENEYIM)] + extra


def _ders_attrs(extra=None):
    base = [
        S("ders_yeri", "Ders Yeri", ["Online", "Öğrencinin Evi", "Öğretmenin Evi", "Derslik"]),
        S("seviye", "Seviye", ["Başlangıç", "Orta", "İleri", "Sınav Hazırlık"]),
        S("ders_suresi", "Ders Süresi", ["30 dk", "45 dk", "60 dk", "90 dk", "120 dk"]),
        S("grup_dersi", "Grup Dersi", EVET_HAYIR),
    ]
    return base + (extra or [])


# ---------------------------------------------------------------------------
# KATEGORİ AĞACI
# ---------------------------------------------------------------------------
CATEGORIES = [
    # ======================= VASITA =======================
    {"name": "Vasıta", "icon": "car", "children": [
        {"name": "Otomobil", "attrs": _otomobil_attrs()},
        {"name": "SUV & Arazi Aracı", "attrs": _otomobil_attrs(["SUV & Arazi", "Pickup"], True)},
        {"name": "Ticari Araç", "attrs": [
            S("marka", "Marka", OTO_MARKALAR + ["Isuzu", "MAN", "Otokar"]),
            N("yil", "Yıl"), N("km", "Kilometre", "km"),
            S("yakit", "Yakıt", YAKIT), S("vites", "Vites", VITES),
            S("kasa_tipi", "Kasa Tipi", ["Panelvan", "Kamyonet", "Minibüs", "Kamyon", "Çekici", "Otobüs"]),
            S("takas", "Takasa Uygun", EVET_HAYIR, required=False),
        ]},
        {"name": "Motosiklet", "attrs": [
            S("marka", "Marka", ["Honda", "Yamaha", "Kawasaki", "Suzuki", "BMW", "Ducati", "KTM",
                                 "Harley-Davidson", "Vespa", "Piaggio", "SYM", "RKS", "Mondial",
                                 "Bajaj", "CFMOTO", "Diğer"]),
            N("yil", "Yıl"), N("km", "Kilometre", "km"), N("motor_hacmi", "Motor Hacmi", "cc"),
            S("tip", "Tip", ["Scooter", "Naked", "Sport", "Touring", "Chopper", "Enduro", "ATV", "Elektrikli"]),
            S("renk", "Renk", RENKLER, required=False),
        ]},
        {"name": "Klasik Araç", "attrs": [
            S("marka", "Marka", OTO_MARKALAR), N("yil", "Yıl"), N("km", "Kilometre", "km"),
            S("renk", "Renk", RENKLER),
            S("durum", "Durumu", ["Orijinal", "Restore Edilmiş", "Proje"]),
        ]},
    ]},

    # ======================= EMLAK =======================
    {"name": "Emlak", "icon": "home", "children": [
        {"name": "Konut", "children": [
            {"name": "Satılık Daire", "attrs": [
                S("oda_sayisi", "Oda Sayısı", ODA_SAYISI), N("metrekare", "Brüt Metrekare", "m²"),
                S("bina_yasi", "Bina Yaşı", BINA_YASI), S("bulundugu_kat", "Bulunduğu Kat", KATLAR),
                S("isitma", "Isıtma", ISITMA), S("esyali", "Eşyalı", EVET_HAYIR, required=False),
                S("krediye_uygun", "Krediye Uygun", EVET_HAYIR, required=False),
                S("site_icerisinde", "Site İçerisinde", EVET_HAYIR, required=False),
            ]},
            {"name": "Kiralık Daire", "attrs": [
                S("oda_sayisi", "Oda Sayısı", ODA_SAYISI), N("metrekare", "Brüt Metrekare", "m²"),
                S("bina_yasi", "Bina Yaşı", BINA_YASI), S("bulundugu_kat", "Bulunduğu Kat", KATLAR),
                S("isitma", "Isıtma", ISITMA), S("esyali", "Eşyalı", EVET_HAYIR),
                N("depozito", "Depozito", "TL", required=False),
                S("site_icerisinde", "Site İçerisinde", EVET_HAYIR, required=False),
            ]},
            {"name": "Villa", "attrs": [
                S("oda_sayisi", "Oda Sayısı", ODA_SAYISI), N("metrekare", "Kullanım Alanı", "m²"),
                N("arsa_m2", "Arsa Alanı", "m²", required=False),
                S("havuz", "Havuz", ["Var", "Yok"]), S("isitma", "Isıtma", ISITMA),
                S("esyali", "Eşyalı", EVET_HAYIR, required=False),
            ]},
            {"name": "Müstakil Ev", "attrs": [
                S("oda_sayisi", "Oda Sayısı", ODA_SAYISI), N("metrekare", "Kullanım Alanı", "m²"),
                N("arsa_m2", "Arsa Alanı", "m²", required=False), S("isitma", "Isıtma", ISITMA),
                S("bahce", "Bahçe", ["Var", "Yok"]),
                S("krediye_uygun", "Krediye Uygun", EVET_HAYIR, required=False),
            ]},
        ]},
        {"name": "İş Yeri", "children": [
            {"name": "Dükkan & Mağaza", "attrs": [
                N("metrekare", "Metrekare", "m²"),
                S("konum", "Konum", ["Cadde Üstü", "Ara Sokak", "AVM İçi", "Han İçi"]),
                S("devren", "Devren", EVET_HAYIR),
                N("depozito", "Depozito", "TL", required=False),
            ]},
            {"name": "Ofis", "attrs": [
                N("metrekare", "Metrekare", "m²"),
                S("oda_sayisi", "Oda Sayısı", ["1", "2", "3", "4", "5+"]),
                S("isitma", "Isıtma", ISITMA),
                S("kullanim", "Kullanım Durumu", ["Boş", "Kiracılı"]),
            ]},
            {"name": "Depo", "attrs": [
                N("metrekare", "Metrekare", "m²"),
                N("tavan_yuksekligi", "Tavan Yüksekliği", "m", required=False),
                S("raf_sistemi", "Raf Sistemi", ["Var", "Yok"]),
                S("yukleme_alani", "Yükleme Alanı", ["Var", "Yok"]),
            ]},
        ]},
        {"name": "Arsa", "children": [
            {"name": "Arsa", "attrs": [
                N("metrekare", "Metrekare", "m²"),
                S("imar_durumu", "İmar Durumu", ["İmarlı", "İmarsız", "Belediye İmar Planında"]),
                S("tapu_durumu", "Tapu Durumu", TAPU),
                S("krediye_uygun", "Krediye Uygun", EVET_HAYIR, required=False),
            ]},
            {"name": "Tarla", "attrs": [
                N("metrekare", "Metrekare", "m²"), S("tapu_durumu", "Tapu Durumu", TAPU),
                S("sulama", "Sulama", ["Var", "Yok"]),
            ]},
            {"name": "Bağ & Bahçe", "attrs": [
                N("metrekare", "Metrekare", "m²"), S("tapu_durumu", "Tapu Durumu", TAPU),
                S("sulama", "Sulama", ["Var", "Yok"]), S("ev", "Üzerinde Ev", ["Var", "Yok"]),
            ]},
        ]},
    ]},

    # ======================= ALIŞVERİŞ =======================
    {"name": "İkinci El & Sıfır", "icon": "bag", "children": [
        {"name": "Cep Telefonu", "children": [
            {"name": "Akıllı Telefon", "attrs": [
                S("marka", "Marka", ["Apple", "Samsung", "Xiaomi", "Huawei", "Oppo", "Realme",
                                     "Google", "Nothing", "Vivo", "Diğer"]),
                S("hafiza", "Dahili Hafıza", HAFIZA), S("ram", "RAM", RAM, required=False),
                S("renk", "Renk", ["Siyah", "Beyaz", "Mavi", "Titanium", "Altın", "Yeşil", "Mor",
                                   "Gümüş", "Kırmızı", "Bej"], required=False),
                S("garanti", "Garanti", GARANTI),
                N("batarya_sagligi", "Batarya Sağlığı", "%", required=False),
                S("durum", "Durum", ["Sıfır", "Az Kullanılmış", "İkinci El"]),
            ]},
            {"name": "Telefon Aksesuarı", "attrs": [
                S("tur", "Tür", ["Kılıf", "Ekran Koruyucu", "Şarj Aleti", "Kablosuz Şarj", "Kulaklık",
                                 "Powerbank", "Tutucu"]),
                T("marka", "Marka"), T("uyumluluk", "Uyumlu Modeller"),
            ]},
        ]},
        {"name": "Bilgisayar & Elektronik", "children": [
            {"name": "Dizüstü Bilgisayar", "attrs": [
                S("marka", "Marka", ["Apple", "Asus", "Lenovo", "HP", "Dell", "MSI", "Acer", "Monster",
                                     "Casper", "Huawei", "Samsung", "Diğer"]),
                S("islemci", "İşlemci", ISLEMCI), S("ram", "RAM", RAM),
                S("ekran_karti", "Ekran Kartı", EKRAN_KARTI), S("disk", "Disk", DISK),
                S("ekran_boyutu", "Ekran Boyutu", ['13"', '14"', '15,6"', '16"', '17,3"']),
                S("garanti", "Garanti", GARANTI), S("durum", "Durum", DURUM_SEC),
            ]},
            {"name": "Masaüstü Bilgisayar", "attrs": [
                T("marka", "Marka / Toplama"), S("islemci", "İşlemci", ISLEMCI), S("ram", "RAM", RAM),
                S("ekran_karti", "Ekran Kartı", EKRAN_KARTI), S("disk", "Disk", DISK),
                S("garanti", "Garanti", GARANTI), S("durum", "Durum", DURUM_SEC),
            ]},
            {"name": "Tablet & iPad", "attrs": [
                S("marka", "Marka", ["Apple", "Samsung", "Lenovo", "Huawei", "Xiaomi", "Realme", "Diğer"]),
                S("hafiza", "Dahili Hafıza", HAFIZA),
                S("ekran_boyutu", "Ekran Boyutu", ['8"', '10,1"', '10,9"', '11"', '11,5"', '12,4"', '12,9"', '13"']),
                S("garanti", "Garanti", GARANTI), S("durum", "Durum", DURUM_SEC),
            ]},
            {"name": "Oyun Konsolu", "attrs": [
                S("marka", "Marka", ["Sony", "Microsoft", "Nintendo", "Diğer"]),
                S("model", "Model", ["PlayStation 5", "PlayStation 5 Slim", "PlayStation 5 Pro",
                                     "PlayStation 4", "Xbox Series X", "Xbox Series S",
                                     "Nintendo Switch OLED", "Nintendo Switch Lite", "Diğer"]),
                S("garanti", "Garanti", GARANTI), S("durum", "Durum", DURUM_SEC),
                S("kol_sayisi", "Kol Sayısı", ["1", "2", "3", "4+"], required=False),
            ]},
        ]},
        {"name": "Ev & Yaşam", "children": [
            {"name": "Beyaz Eşya", "attrs": [
                S("tur", "Ürün Grubu", ["Buzdolabı", "Çamaşır Makinesi", "Bulaşık Makinesi", "Fırın & Ocak",
                                        "Klima", "Derin Dondurucu", "Mikrodalga", "Süpürge"]),
                S("marka", "Marka", ["Arçelik", "Beko", "Bosch", "Siemens", "Samsung", "LG", "Vestel",
                                     "Profilo", "Dyson", "Philips", "Diğer"]),
                S("enerji_sinifi", "Enerji Sınıfı", ["A", "B", "C", "D", "E", "F", "G"], required=False),
                S("garanti", "Garanti", GARANTI), S("durum", "Durum", ["Sıfır", "Az Kullanılmış", "İkinci El"]),
            ]},
            {"name": "Mobilya", "attrs": [
                S("tur", "Tür", ["Koltuk Takımı", "Köşe Koltuk", "Yemek Masası", "Yatak Odası",
                                 "Çalışma Masası", "Kitaplık", "Sandalye", "Sehpa"]),
                S("malzeme", "Malzeme", ["Ahşap", "MDF", "Deri", "Kumaş", "Metal", "Cam"]),
                T("renk", "Renk"), S("durum", "Durum", ["Sıfır", "Az Kullanılmış", "İkinci El"]),
            ]},
        ]},
        {"name": "Giyim & Aksesuar", "children": [
            {"name": "Kadın Giyim", "attrs": [
                S("tur", "Ürün Türü", ["Elbise", "Mont & Kaban", "Pantolon", "Kazak & Triko", "Takım",
                                       "Etek", "Gömlek", "Ayakkabı & Çanta"]),
                S("beden", "Beden", ["XS", "S", "M", "L", "XL", "XXL", "36", "37", "38", "39", "40", "Standart"]),
                T("renk", "Renk"),
                S("durum", "Durum", ["Sıfır (Etiketli)", "Az Kullanılmış", "İkinci El"]),
            ]},
            {"name": "Erkek Giyim", "attrs": [
                S("tur", "Ürün Türü", ["Gömlek", "Mont & Kaban", "Pantolon", "Kazak & Triko",
                                       "Takım Elbise", "Tişört", "Ayakkabı & Aksesuar"]),
                S("beden", "Beden", ["XS", "S", "M", "L", "XL", "XXL", "39", "40", "41", "42", "43", "44", "Standart"]),
                T("renk", "Renk"),
                S("durum", "Durum", ["Sıfır (Etiketli)", "Az Kullanılmış", "İkinci El"]),
            ]},
            {"name": "Saat & Takı", "attrs": [
                S("tur", "Tür", ["Kol Saati", "Akıllı Saat", "Kolye", "Küpe", "Yüzük", "Bileklik", "Set"]),
                T("marka", "Marka"), S("kutu", "Kutusu", ["Var", "Yok"]),
                S("durum", "Durum", ["Sıfır", "Az Kullanılmış", "İkinci El"]),
            ]},
        ]},
        {"name": "Hobi & Oyuncak", "children": [
            {"name": "Müzik Aletleri", "attrs": [
                S("tur", "Enstrüman", ["Gitar", "Klavye & Piyano", "Keman", "Darbuka & Perküsyon",
                                       "Amfi & Ekipman", "Ney & Üflemeli", "Bağlama"]),
                T("marka", "Marka"), S("garanti", "Garanti", GARANTI),
                S("durum", "Durum", ["Sıfır", "Az Kullanılmış", "İkinci El"]),
            ]},
            {"name": "Bisiklet & Scooter", "attrs": [
                S("tur", "Tür", ["Dağ Bisikleti", "Şehir Bisikleti", "Yol Bisikleti", "Çocuk Bisikleti",
                                 "Elektrikli Bisiklet", "Elektrikli Scooter"]),
                S("vites", "Vites", ["Tek Vites", "6 Vites", "7 Vites", "8 Vites", "10 Vites", "11 Vites",
                                     "12 Vites", "18 Vites", "21 Vites", "24 Vites", "27 Vites"]),
                S("jant", "Jant", ['16"', '20"', '24"', '26"', '27,5"', '28"', '29"']),
                T("marka", "Marka"), S("durum", "Durum", ["Sıfır", "Az Kullanılmış", "İkinci El"]),
            ]},
            {"name": "Kitap & Dergi", "attrs": [
                S("tur", "Tür", ["Roman", "Ders Kitabı & Test", "Çizgi Roman", "Kişisel Gelişim", "Tarih",
                                 "Ansiklopedi & Referans", "Çocuk Kitabı"]),
                S("kondisyon", "Kondisyon", ["Yeni", "Az Kullanılmış", "Yıpranmış"]),
                S("dil", "Dil", ["Türkçe", "İngilizce", "Almanca", "Diğer"], required=False),
            ]},
        ]},
    ]},

    # ======================= YEDEK PARÇA & AKSESUAR =======================
    {"name": "Yedek Parça & Aksesuar", "icon": "wrench", "children": [
        {"name": "Otomotiv Ekipmanları", "children": [
            {"name": "Jant & Lastik", "attrs": [
                S("tur", "Tür", ["Jant", "Lastik", "Jant + Lastik"]), T("marka", "Marka"),
                S("cap", "Çap", ['13"', '14"', '15"', '16"', '17"', '18"', '19"', '20"', '21"', '22"']),
                S("mevsim", "Mevsim", ["Yazlık", "Kışlık", "Dört Mevsim"], required=False),
                S("adet", "Adet", ["1", "2", "3", "4", "5+"]),
                S("durum", "Durum", ["Sıfır", "Az Kullanılmış", "İkinci El"]),
            ]},
            {"name": "Oto Aksesuar", "attrs": [
                S("tur", "Tür", ["Multimedya & Ses Sistemi", "Geri Görüş Kamerası", "Döşeme & Kılıf",
                                 "Şarj & Elektronik", "Bakım & Temizlik", "Aydınlatma", "Taşıyıcı & Bagaj"]),
                T("marka", "Marka"), T("uyumluluk", "Uyumlu Araçlar"), S("garanti", "Garanti", GARANTI),
            ]},
            {"name": "Motosiklet Ekipmanları", "attrs": [
                S("tur", "Tür", ["Kask", "Mont", "Eldiven", "Çanta & Bagaj", "Egzoz", "Yedek Parça"]),
                S("beden", "Beden", ["S", "M", "L", "XL", "XXL", "Standart"]), T("marka", "Marka"),
                S("durum", "Durum", ["Sıfır", "Az Kullanılmış", "İkinci El"]),
            ]},
        ]},
    ]},

    # ======================= İŞ MAKİNELERİ & SANAYİ =======================
    {"name": "İş Makineleri & Sanayi", "icon": "tractor", "children": [
        {"name": "İş Makineleri", "attrs": [
            S("tur", "Makine Türü", ["Ekskavatör", "Forklift", "Yükleyici & Kepçe", "Vinç", "Beton Pompası",
                                     "Silindir & Kompaktör"]),
            S("marka", "Marka", ["Caterpillar", "Komatsu", "Volvo", "JCB", "Case", "New Holland", "Hidromek",
                                 "Linde", "Toyota", "Manitou", "Diğer"]),
            N("yil", "Model Yılı"), N("calisma_saati", "Çalışma Saati", "saat"),
        ]},
        {"name": "Tarım Makineleri", "attrs": [
            S("tur", "Makine Türü", ["Traktör", "Biçerdöver", "Pulluk", "Ekim Makinesi", "İlaçlama Makinesi",
                                     "Balya Makinesi"]),
            S("marka", "Marka", ["New Holland", "Case IH", "John Deere", "Massey Ferguson", "Fendt",
                                 "Deutz-Fahr", "Kubota", "Erkunt", "Tümosan", "Hattat", "Diğer"]),
            N("yil", "Model Yılı"), N("calisma_saati", "Çalışma Saati", "saat", required=False),
        ]},
        {"name": "Sanayi & Üretim", "attrs": [
            S("tur", "Makine Türü", ["Kompresör", "Jeneratör", "Kaynak Makinesi", "CNC Tezgah",
                                     "Matkap & Testere", "Kompaktör"]),
            T("marka", "Marka"), N("yil", "Model Yılı", required=False), T("guc", "Güç / Kapasite"),
        ]},
    ]},

    # ======================= HAYVANLAR ALEMİ =======================
    {"name": "Hayvanlar Alemi", "icon": "paw", "children": [
        {"name": "Evcil Hayvanlar", "children": [
            {"name": "Kedi", "attrs": [
                S("irk", "Irk", ["Tekir", "British Shorthair", "Scottish Fold", "İran Kedisi", "Siyam",
                                 "Maine Coon", "Ragdoll", "Bengal", "Melez", "Diğer"]),
                S("yas", "Yaş", ["0-3 Ay", "3-6 Ay", "6-12 Ay", "1-3 Yaş", "3-6 Yaş", "6+ Yaş"]),
                S("cinsiyet", "Cinsiyet", ["Erkek", "Dişi"]),
                S("asi", "Aşı Durumu", ["Karma Yapıldı", "Karma + Kuduz Yapıldı", "Yapılmadı"]),
                S("tuy", "Tüy Uzunluğu", ["Kısa", "Orta", "Uzun"]),
            ]},
            {"name": "Köpek", "attrs": [
                S("irk", "Irk", ["Golden Retriever", "Labrador Retriever", "Alman Kurdu", "French Bulldog",
                                 "Pomeranian", "Jack Russell", "Kangal", "Toy Poodle", "Beagle", "Melez", "Diğer"]),
                S("yas", "Yaş", ["0-3 Ay", "3-6 Ay", "6-12 Ay", "1-3 Yaş", "3-6 Yaş", "6+ Yaş"]),
                S("cinsiyet", "Cinsiyet", ["Erkek", "Dişi"]),
                S("asi", "Aşı Durumu", ["Karma Yapıldı", "Karma + Kuduz Yapıldı", "Yapılmadı"]),
                S("tuy", "Tüy Uzunluğu", ["Kısa", "Orta", "Uzun"]),
                S("boyut", "Boyut", ["Küçük (0-10 kg)", "Orta (10-25 kg)", "Büyük (25+ kg)"]),
            ]},
            {"name": "Kuş", "attrs": [
                S("tur", "Tür", ["Muhabbet Kuşu", "Kanarya", "Sultan Papağanı", "Sevda Papağanı", "Jako & Ara",
                                 "Güvercin", "Diğer"]),
                S("yas", "Yaş", ["0-3 Ay", "3-6 Ay", "6-12 Ay", "1-3 Yaş", "3+ Yaş"]),
                S("cinsiyet", "Cinsiyet", ["Erkek", "Dişi", "Bilinmiyor"]),
                S("konusma", "Konuşma", ["Konuşuyor", "Konuşmuyor", "Eğitimde"], required=False),
            ]},
            {"name": "Akvaryum & Balık", "attrs": [
                S("tur", "Tür", ["Tatlı Su Balığı", "Tuzlu Su Balığı", "Canlı Bitki", "Akvaryum & Ekipman",
                                 "Kabuklu & Salyangoz"]),
                N("akvaryum_hacmi", "Akvaryum Hacmi", "Lt", required=False),
            ]},
        ]},
        {"name": "Çiftlik Hayvanları", "children": [
            {"name": "Büyükbaş", "attrs": [
                S("tur", "Tür", ["İnek", "Düve", "Dana", "Boğa", "Manda"]), T("irk", "Irk"),
                S("yas", "Yaş", ["0-6 Ay", "6-12 Ay", "1-2 Yaş", "2-4 Yaş", "4+ Yaş"]),
                N("gunluk_sut", "Günlük Süt", "Lt", required=False),
                S("gebe", "Gebelik", ["Gebe", "Boş", "Bilinmiyor"], required=False),
            ]},
            {"name": "Küçükbaş", "attrs": [
                S("tur", "Tür", ["Koyun", "Keçi", "Kuzu", "Oğlak", "Koç", "Teke"]), T("irk", "Irk"),
                S("yas", "Yaş", ["0-6 Ay", "6-12 Ay", "1-2 Yaş", "2-4 Yaş", "4+ Yaş"]),
                S("gebe", "Gebelik", ["Gebe", "Boş", "Bilinmiyor"], required=False),
            ]},
            {"name": "Kümes Hayvanları", "attrs": [
                S("tur", "Tür", ["Tavuk", "Horoz", "Civciv & Palaz", "Ördek", "Kaz", "Hindi", "Bıldırcın"]),
                S("verim", "Verim", ["Yüksek", "Orta", "Düşük", "Bilinmiyor"]),
                S("yas", "Yaş", ["1 Günlük", "1 Haftalık", "1 Aylık", "3 Aylık", "Yetişkin"]),
            ]},
        ]},
    ]},

    # ======================= İŞ İLANLARI =======================
    {"name": "İş İlanları", "icon": "briefcase", "children": [
        {"name": "Satış & Pazarlama", "attrs": _is_ilani_attrs([
            S("alan", "Alan", ["Saha Satış", "Ofis Satış", "Mağaza Satış", "Dijital Pazarlama", "Marka Yönetimi"]),
            S("prim", "Prim Sistemi", ["Var", "Yok"]),
        ])},
        {"name": "Eğitim & Öğretmenlik", "attrs": _is_ilani_attrs([
            S("brans", "Branş", ["Sınıf Öğretmeni", "İngilizce Öğretmeni", "Matematik Öğretmeni",
                                 "Okul Öncesi Öğretmeni", "Rehber Öğretmen", "Diğer"]),
            S("kademe", "Kademe", ["Anaokulu", "İlkokul", "Ortaokul", "Lise", "Üniversite"], required=False),
        ])},
        {"name": "Bilişim & Yazılım", "attrs": _is_ilani_attrs([
            S("pozisyon", "Pozisyon", ["Yazılım Geliştirici", "Kıdemli Yazılım Geliştirici", "Veri Analisti",
                                        "Veri Bilimci", "Sistem & Ağ Uzmanı", "DevOps Mühendisi", "Test Uzmanı",
                                        "Ürün Yöneticisi", "UI/UX Tasarımcı"]),
            S("alan", "Alan", ["Backend", "Frontend", "Mobil", "Veri & Yapay Zeka", "Siber Güvenlik",
                               "Bulut & DevOps", "Diğer"]),
        ])},
        {"name": "Sağlık", "attrs": _is_ilani_attrs([
            S("pozisyon", "Pozisyon", ["Doktor", "Hemşire", "Diş Hekimi", "Eczacı", "Fizyoterapist",
                                        "Laborant", "Sağlık Teknikeri", "Psikolog"]),
            S("vardiya", "Vardiya", ["Gündüz", "Gece", "Vardiyalı", "Esnek"], required=False),
        ])},
        {"name": "Turizm & Otelcilik", "attrs": _is_ilani_attrs([
            S("departman", "Departman", ["Resepsiyon", "Mutfak", "Servis & Bar", "Kat Hizmetleri", "Animasyon",
                                         "Misafir İlişkileri", "Seyahat Acentesi"]),
            S("dil", "Yabancı Dil", ["İngilizce", "Almanca", "Rusça", "Arapça", "Fransızca", "Gerekmiyor"],
              required=False),
            S("sezonluk", "Çalışma Süresi", ["Sezonluk", "12 Ay"], required=False),
        ])},
        {"name": "Lojistik & Depo", "attrs": _is_ilani_attrs([
            S("pozisyon", "Pozisyon", ["Depo Görevlisi", "Forklift Operatörü", "Şoför (Ağır Vasıta)",
                                        "Şoför (Hafif Ticari)", "Sevkiyat Görevlisi", "Lojistik Uzmanı"]),
            S("ehliyet", "Ehliyet", ["Yok", "B", "C", "E", "CE", "D"], required=False),
            S("src", "SRC Belgesi", ["Var", "Yok"], required=False),
        ])},
        {"name": "İnşaat & Teknik", "attrs": _is_ilani_attrs([
            S("pozisyon", "Pozisyon", ["Şantiye Şefi", "Mimar", "İnşaat Mühendisi", "Elektrik Mühendisi",
                                        "Makine Mühendisi", "Tekniker", "Usta (Kalıp/Demir/Boya)", "İşçi"]),
        ])},
    ]},

    # ======================= ÖZEL DERS =======================
    {"name": "Özel Ders", "icon": "book", "attrs": _ders_attrs(), "children": [
        {"name": "İlköğretim & LGS", "attrs": [
            S("sinav", "Sınav / Amaç", ["LGS", "Bursluluk", "Okula Destek"], required=False),
        ]},
        {"name": "YKS & Üniversite", "attrs": [
            S("alan", "Alan", ["TYT", "AYT Sayısal", "AYT Eşit Ağırlık", "AYT Sözel", "YDS / YÖKDİL",
                               "Üniversite Dersleri"], required=False),
        ]},
        {"name": "Yabancı Dil", "attrs": [
            S("dil", "Dil", ["İngilizce", "Almanca", "Fransızca", "İspanyolca", "Arapça", "Rusça"]),
        ]},
        {"name": "Yazılım & Tasarım", "attrs": [
            S("alan", "Alan", ["Python", "Web Geliştirme", "Mobil Uygulama", "Veri Bilimi", "Grafik Tasarım",
                               "Robotik & Kodlama"]),
        ]},
        {"name": "Müzik", "attrs": [
            S("enstruman", "Enstrüman", ["Piyano", "Gitar", "Keman", "Şan & Vokal", "Bateri", "Bağlama",
                                         "Yan Flüt"]),
        ]},
        {"name": "Spor & Sanat", "attrs": [
            S("brans", "Branş", ["Yüzme", "Fitness & Pilates", "Tenis", "Basketbol", "Resim", "Satranç", "Dans"]),
        ]},
    ]},

    # ======================= DENİZ ARAÇLARI =======================
    {"name": "Deniz Araçları", "icon": "anchor", "children": [
        {"name": "Yat", "attrs": [
            S("tip", "Tip", ["Motor Yat", "Yelkenli", "Katamaran", "Gulet"]),
            N("uzunluk", "Uzunluk", "m"), N("yil", "Model Yılı"),
            N("motor_gucu", "Motor Gücü", "HP", required=False),
            S("kabin_sayisi", "Kabin Sayısı", ["1", "2", "3", "4", "5+"]),
        ]},
        {"name": "Tekne", "attrs": [
            S("tip", "Tip", ["Sürat Teknesi", "Balıkçı Teknesi", "Şişme Bot", "Kano"]),
            N("uzunluk", "Uzunluk", "m"), N("yil", "Model Yılı"),
            N("motor_gucu", "Motor Gücü", "HP"), T("motor_marka", "Motor Markası"),
        ]},
        {"name": "Jet Ski & Su Sporları", "attrs": [
            S("marka", "Marka", ["Yamaha", "Sea-Doo", "Kawasaki", "Diğer"]),
            N("yil", "Model Yılı"), N("motor_gucu", "Motor Gücü", "HP"),
            N("calisma_saati", "Çalışma Saati", "saat", required=False),
        ]},
    ]},
]


# ---------------------------------------------------------------------------
# KULLANICILAR
# ---------------------------------------------------------------------------
# store: mağaza vitrini bilgileri (yoksa bireysel üye)
USERS = [
    {
        "key": "admin", "name": "Site Yöneticisi", "email": "admin@ilanpazar.demo",
        "password": "admin1234", "phone": "0532 000 00 01", "city": "İstanbul", "district": "Kadıköy",
        "is_admin": True,
    },
    {
        "key": "demo", "name": "Ahmet Yılmaz", "email": "demo@ilanpazar.demo",
        "password": "demo1234", "phone": "0532 418 27 63", "city": "İstanbul", "district": "Kadıköy",
    },
    {
        "key": "bogaz", "name": "Boğaz Otomotiv", "email": "bogaz@ilanpazar.demo",
        "password": "store1234", "phone": "0216 555 01 01", "city": "İstanbul", "district": "Ümraniye",
        "store": {
            "name": "Boğaz Otomotiv",
            "about": ("2004'ten bu yana İstanbul'da ikinci el otomobil alım-satımı yapıyoruz. "
                      "Tüm araçlarımız ekspertiz raporludur, takas ve kredi imkânı sunuyoruz."),
        },
    },
    {
        "key": "marmara", "name": "Marmara Emlak", "email": "marmara@ilanpazar.demo",
        "password": "store1234", "phone": "0216 555 02 02", "city": "İstanbul", "district": "Ataşehir",
        "store": {
            "name": "Marmara Emlak",
            "about": ("Anadolu Yakası'nın güvenilir emlak ofisi. Satılık, kiralık konut ve iş yeri "
                      "portföyümüzle 15 yıldır hizmetinizdeyiz."),
        },
    },
    {
        "key": "tekno", "name": "TeknoMarket", "email": "tekno@ilanpazar.demo",
        "password": "store1234", "phone": "0312 555 03 03", "city": "Ankara", "district": "Çankaya",
        "store": {
            "name": "TeknoMarket",
            "about": ("Sıfır ve yenilenmiş telefon, bilgisayar ve elektronik ürünler. "
                      "Faturalı, garantili teslimat; aynı gün kargo."),
        },
    },
    {
        "key": "ege", "name": "Ege Motosiklet", "email": "ege@ilanpazar.demo",
        "password": "store1234", "phone": "0232 555 04 04", "city": "İzmir", "district": "Bornova",
        "store": {
            "name": "Ege Motosiklet",
            "about": ("İzmir'de motosiklet, scooter ve ekipman satışı. Bakımlı ikinci el motosikletler, "
                      "kask ve aksesuar çeşitleri."),
        },
    },
    {"key": "ayse", "name": "Ayşe Demir", "email": "ayse@ilanpazar.demo", "password": "demo1234",
     "phone": "0533 214 56 78", "city": "İzmir", "district": "Karşıyaka"},
    {"key": "mehmet", "name": "Mehmet Kaya", "email": "mehmet@ilanpazar.demo", "password": "demo1234",
     "phone": "0532 341 22 19", "city": "Ankara", "district": "Çankaya"},
    {"key": "zeynep", "name": "Zeynep Çelik", "email": "zeynep@ilanpazar.demo", "password": "demo1234",
     "phone": "0530 772 41 08", "city": "Bursa", "district": "Nilüfer"},
    {"key": "emre", "name": "Emre Şahin", "email": "emre@ilanpazar.demo", "password": "demo1234",
     "phone": "0535 610 93 27", "city": "Antalya", "district": "Muratpaşa"},
    {"key": "fatma", "name": "Fatma Öztürk", "email": "fatma@ilanpazar.demo", "password": "demo1234",
     "phone": "0542 388 17 45", "city": "Konya", "district": "Selçuklu"},
    {"key": "can", "name": "Can Aydın", "email": "can@ilanpazar.demo", "password": "demo1234",
     "phone": "0538 204 66 90", "city": "İstanbul", "district": "Beşiktaş"},
    {"key": "elif", "name": "Elif Arslan", "email": "elif@ilanpazar.demo", "password": "demo1234",
     "phone": "0507 129 73 54", "city": "Eskişehir", "district": "Tepebaşı"},
    {"key": "burak", "name": "Burak Doğan", "email": "burak@ilanpazar.demo", "password": "demo1234",
     "phone": "0543 927 34 61", "city": "Adana", "district": "Çukurova"},
    {"key": "merve", "name": "Merve Koç", "email": "merve@ilanpazar.demo", "password": "demo1234",
     "phone": "0539 553 82 30", "city": "Kocaeli", "district": "İzmit"},
    {"key": "hakan", "name": "Hakan Yıldız", "email": "hakan@ilanpazar.demo", "password": "demo1234",
     "phone": "0536 471 08 62", "city": "Muğla", "district": "Bodrum"},
    {
        "key": "spam", "name": "Deneme Hesabı", "email": "deneme@ilanpazar.demo",
        "password": "demo1234", "phone": "0555 555 55 55", "city": "İstanbul", "district": "Fatih",
        "is_banned": True,
    },
]
