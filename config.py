from collections import OrderedDict

STAGES = OrderedDict()

STAGES["bibit"] = {
    "label": "Bibit",
    "title": "Fase Bibit",
    "info": ("Tanaman padi mulai membentuk daun muda dan akar. Pada fase awal ini, "
             "jumlah daun bertambah, sedangkan pertumbuhan tinggi tanaman berlangsung secara perlahan."),
    "visual": ["Batang berukuran pendek", "Beberapa helai daun muda",
               "Akar mulai terbentuk", "Warna dominan hijau muda"],
    "params": dict(seed=1, height=125, bend=8, stem_width=7, roots=6, root_len=85,
                   leaves=3, leaf_len=0.85, leaf_w=13, tillers=0, panicle=None,
                   stem="#9ed36a", leaf_base="#8fcf5a", leaf_tip="#c4ec8a"),
}

STAGES["vegetatif"] = {
    "label": "Vegetatif",
    "title": "Fase Vegetatif",
    "info": ("Tanaman mulai mengalami perkembangan daun dan pembentukan anakan atau tillering. "
             "Jumlah anakan bertambah dan pertumbuhan tinggi tanaman berlangsung lebih cepat "
             "hingga jumlah anakan mencapai kondisi maksimum."),
    "visual": ["Batang utama lebih tinggi", "Jumlah daun lebih banyak",
               "Beberapa anakan mulai terbentuk", "Warna dominan hijau"],
    "params": dict(seed=2, height=215, bend=12, stem_width=8, roots=9, root_len=105,
                   leaves=6, leaf_len=0.62, leaf_w=15, tillers=4, tiller_h=0.72, panicle=None,
                   stem="#5fae3c", leaf_base="#3f9a2e", leaf_tip="#86cc4f"),
}

STAGES["generatif"] = {
    "label": "Generatif",
    "title": "Fase Generatif",
    "info": ("Tanaman memasuki periode reproduktif yang meliputi pembentukan malai, fase bunting, "
             "keluarnya malai, dan pembungaan. Pada periode ini, pertumbuhan tinggi tanaman berlangsung lebih lambat."),
    "visual": ["Batang telah berkembang", "Daun terbentuk lebih lengkap",
               "Malai mulai muncul pada ujung batang", "Bulir mulai terbentuk",
               "Hijau dengan malai yang mulai berkembang"],
    "params": dict(seed=3, height=250, bend=14, stem_width=8, roots=10, root_len=110,
                   leaves=6, leaf_len=0.58, leaf_w=15, tillers=4, tiller_h=0.8,
                   panicle=dict(length=105, branches=5, grains=4, droop=0.18, ripe=0.12),
                   stem="#4f9e34", leaf_base="#388a2a", leaf_tip="#79bd48"),
}

STAGES["matang"] = {
    "label": "Matang",
    "title": "Fase Matang",
    "info": ("Tanaman memasuki tahap pematangan gabah yang meliputi fase susu, adonan lunak, adonan keras, "
             "hingga matang. Pada tahap ini, pertumbuhan tinggi tanaman relatif berhenti dan malai dapat "
             "mulai merunduk akibat perkembangan bulir."),
    "visual": ["Malai dengan bulir lebih berkembang", "Posisi malai cenderung merunduk",
               "Bulir berwarna kuning keemasan", "Daun mulai menguning"],
    "params": dict(seed=4, height=255, bend=22, stem_width=8, roots=10, root_len=110,
                   leaves=6, leaf_len=0.56, leaf_w=14, tillers=4, tiller_h=0.82,
                   panicle=dict(length=120, branches=6, grains=5, droop=1.0, ripe=1.0),
                   stem="#a9a83c", leaf_base="#7fa23a", leaf_tip="#d9c94a"),
}

# Pedoman agronomis berdasarkan dokumen "Spesifikasi Padi.pdf" yang disertakan.
# Ambang klasifikasi pada fungsi classify_height() mengikuti spesifikasi fitur PadiGrow.
CHECK_GUIDE = {
    "bibit": {
        "age": "0–15 HST",
        "standard_height": "10–25 cm",
        "visual_detail": "Batang pendek dan lunak, memiliki sekitar 3–5 helai daun muda berwarna hijau cerah, serta akar serabut yang mulai berkembang.",
        "nutrition_title": "Fosfor (P) dan pupuk dasar",
        "nutrition": "Pada fase awal, tanaman masih memanfaatkan cadangan makanan dari biji. Perhatikan ketersediaan pupuk dasar yang mengandung Fosfor (P) untuk mendukung perkembangan akar.",
        "water_title": "Macak-macak 1–2 cm",
        "water": "Jaga kondisi tanah tetap lembap dengan genangan dangkal sekitar 1–2 cm agar bibit tidak terendam penuh.",
        "water_visual_cm": 2,
        "water_visual_label": "Batas genangan 1–2 cm",
    },
    "vegetatif": {
        "age": "16–55 HST",
        "standard_height": "26–75 cm",
        "visual_detail": "Pertumbuhan tinggi berlangsung cepat, anakan mulai banyak, daun melebar dan memanjang dengan warna hijau pekat, serta perakaran semakin lebat dan dalam.",
        "nutrition_title": "Nitrogen (N) / Urea",
        "nutrition": "Kebutuhan Nitrogen relatif tinggi untuk mendukung pembentukan daun dan anakan. Pemupukan perlu mengikuti kondisi lahan dan anjuran budidaya setempat.",
        "water_title": "Basah-kering / AWD 0–4 cm",
        "water": "Gunakan pengelolaan air basah-kering berselang (Alternate Wetting and Drying/AWD), dengan kisaran air 0–4 cm sesuai kondisi lahan.",
        "water_visual_cm": 4,
        "water_visual_label": "Batas genangan 0–4 cm",
    },
    "generatif": {
        "age": "56–85 HST",
        "standard_height": "76–105 cm",
        "visual_detail": "Pertumbuhan tinggi mulai melambat atau berhenti. Batang memasuki fase bunting, malai dan bunga muncul, serta daun bendera tampak tegak di bagian atas.",
        "nutrition_title": "Kalium (K) dan Fosfor (P)",
        "nutrition": "Kalium (K) dan Fosfor (P) berperan penting pada fase reproduktif dan pengisian bakal bulir. Hindari menentukan dosis pupuk hanya dari tinggi tanaman.",
        "water_title": "Genangan stabil 3–5 cm",
        "water": "Pertahankan genangan air stabil sekitar 3–5 cm karena fase pembungaan dan penyerbukan peka terhadap kekurangan air.",
        "water_visual_cm": 5,
        "water_visual_label": "Batas genangan 3–5 cm",
    },
    "matang": {
        "age": "86–115 HST",
        "standard_height": "95–115 cm",
        "visual_detail": "Tinggi tanaman relatif maksimal, malai mulai merunduk karena bulir terisi dan mengeras, serta daun bagian bawah berubah dari hijau menjadi kuning keemasan.",
        "nutrition_title": "Hentikan pemupukan",
        "nutrition": "Pemupukan dihentikan pada tahap pematangan sesuai pedoman yang dilampirkan.",
        "water_title": "Pengeringan lahan",
        "water": "Lahan mulai dikeringkan total (draining) sekitar 10–14 hari sebelum panen agar pematangan berlangsung seragam.",
        "water_visual_cm": 0,
        "water_visual_label": "Lahan dikeringkan",
    },
}

# Ambang ini sengaja mengikuti instruksi fitur pada file spesifikasi:
# <26 Bibit, 26–75 Vegetatif, 76–95 Generatif, dan >95 Matang.
# Nilai batas 95 cm masuk Generatif; mulai di atas 95 cm masuk Matang.
def classify_height(height_cm):
    if height_cm < 26:
        return "bibit"
    if height_cm <= 75:
        return "vegetatif"
    if height_cm <= 95:
        return "generatif"
    return "matang"

NOTE = ("Deskripsi dan bentuk visual merupakan penyederhanaan edukatif berdasarkan jurnal. "
        "Jumlah daun, anakan, warna, dan ukuran objek merupakan parameter ilustrasi, "
        "bukan data pengukuran biologis langsung.")
