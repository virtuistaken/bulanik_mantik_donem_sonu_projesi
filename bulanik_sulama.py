"""Bulanık mantık ile bitki sulama süresinin belirlenmesi (Mamdani).

CENG462 Bulanık Mantık dersi projesi - Mehmet Mercimek, 22118080011

Girdiler : toprak nemi (%), hava sıcaklığı (°C)
Çıktı    : sulama süresi (dakika)
AND = min, gerektirme = min (kırpma), birleştirme = max, durulaştırma = centroid
"""
from functools import lru_cache

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

# --- Evrensel kümeler -------------------------------------------------------
NEM = np.linspace(0, 100, 1001)
SICAKLIK = np.linspace(0, 45, 901)
SURE = np.linspace(0, 30, 601)

# --- Üyelik fonksiyonları: 3 parametre üçgen, 4 parametre yamuk -------------
# TASLAK: proje önerisindeki başlangıç değerleri.
# SON   : çıktı yüzeyi incelendikten sonra düzeltilen değerler. Komşu kümeler
#         0,5 üyelikte kesişir ve her noktada üyeliklerin toplamı 1'dir.
TASLAK = {
    "nem": {
        "kuru": (0, 0, 20, 40),
        "nemli": (30, 50, 70),
        "ıslak": (60, 80, 100, 100),
    },
    "sicaklik": {
        "serin": (0, 0, 10, 20),
        "ılık": (15, 22, 30),
        "sıcak": (25, 35, 45, 45),
    },
}
SON = {
    "nem": {
        "kuru": (0, 0, 20, 50),
        "nemli": (20, 50, 80),
        "ıslak": (50, 80, 100, 100),
    },
    "sicaklik": {
        "serin": (0, 0, 10, 22),
        "ılık": (10, 22, 35),
        "sıcak": (22, 35, 45, 45),
    },
}
SURE_MF = {
    "çok kısa": (0, 0, 5),
    "kısa": (2, 7, 12),
    "orta": (9, 15, 21),
    "uzun": (18, 23, 28),
    "çok uzun": (25, 30, 30),
}

# --- Kural tabanı: (nem, sıcaklık) -> süre ----------------------------------
KURALLAR = {
    ("kuru", "serin"): "orta",
    ("kuru", "ılık"): "uzun",
    ("kuru", "sıcak"): "çok uzun",
    ("nemli", "serin"): "kısa",
    ("nemli", "ılık"): "orta",
    ("nemli", "sıcak"): "uzun",
    ("ıslak", "serin"): "çok kısa",
    ("ıslak", "ılık"): "çok kısa",
    ("ıslak", "sıcak"): "kısa",
}

ESIK_NEM = 30      # klasik yöntemin eşiği (%)
ESIK_SURE = 15     # klasik yöntemin sulama süresi (dk)


def uyelik(evren, p):
    """Parametre sayısına göre üçgen ya da yamuk üyelik fonksiyonu üretir."""
    return fuzz.trimf(evren, p) if len(p) == 3 else fuzz.trapmf(evren, p)


def derece(x, p):
    """Tek bir x değerinin üyelik derecesi."""
    return float(uyelik(np.array([float(x)]), p)[0])


@lru_cache(maxsize=None)
def sistem_kur(taslak=False):
    """scikit-fuzzy ile dokuz kurallı Mamdani sistemini kurar."""
    ayar = TASLAK if taslak else SON
    nem = ctrl.Antecedent(NEM, "nem")
    sicaklik = ctrl.Antecedent(SICAKLIK, "sicaklik")
    sure = ctrl.Consequent(SURE, "sure", defuzzify_method="centroid")
    for degisken, tanim in ((nem, ayar["nem"]), (sicaklik, ayar["sicaklik"]),
                            (sure, SURE_MF)):
        for ad, p in tanim.items():
            degisken[ad] = uyelik(degisken.universe, p)
    kurallar = [ctrl.Rule(nem[n] & sicaklik[s], sure[c])
                for (n, s), c in KURALLAR.items()]
    return ctrl.ControlSystem(kurallar)


def _kontrol(nem, sicaklik):
    if not (0 <= nem <= 100):
        raise ValueError("Toprak nemi 0-100 aralığında olmalı")
    if not (0 <= sicaklik <= 45):
        raise ValueError("Hava sıcaklığı 0-45 aralığında olmalı")


def bulanik_sure(nem, sicaklik, taslak=False):
    """Verilen girdiler için bulanık sistemin önerdiği süre (dk)."""
    _kontrol(nem, sicaklik)
    sim = ctrl.ControlSystemSimulation(sistem_kur(taslak))
    sim.input["nem"] = nem
    sim.input["sicaklik"] = sicaklik
    sim.compute()
    return float(sim.output["sure"])


def klasik_sure(nem, sicaklik=None):
    """Tek eşikli klasik kural: nem eşiğin altındaysa sabit süre, değilse 0."""
    return float(ESIK_SURE) if nem < ESIK_NEM else 0.0


def adim_adim(nem, sicaklik, taslak=False):
    """Çıkarımın ara sonuçlarını (üyelik, ateşleme, birleşik küme) döndürür.

    ctrl modülünü kullanmaz; dört adım tek tek hesaplanır. Bu nedenle hem
    raporda anlatım için hem de scikit-fuzzy sonucunu doğrulamak için kullanılır.
    """
    _kontrol(nem, sicaklik)
    ayar = TASLAK if taslak else SON
    mu_nem = {a: derece(nem, p) for a, p in ayar["nem"].items()}
    mu_sic = {a: derece(sicaklik, p) for a, p in ayar["sicaklik"].items()}
    atesleme = {(n, s): min(mu_nem[n], mu_sic[s]) for (n, s) in KURALLAR}
    birlesik = np.zeros_like(SURE)
    for kural, w in atesleme.items():
        kirpik = np.minimum(w, uyelik(SURE, SURE_MF[KURALLAR[kural]]))
        birlesik = np.maximum(birlesik, kirpik)
    sure = float((SURE * birlesik).sum() / birlesik.sum())
    return {"mu_nem": mu_nem, "mu_sicaklik": mu_sic, "atesleme": atesleme,
            "birlesik": birlesik, "sure": sure}


def yuzey(nemler, sicakliklar, taslak=False):
    """Çıktı yüzeyi: Z[i, j] = süre(nem=nemler[j], sıcaklık=sicakliklar[i])."""
    return np.array([[adim_adim(n, s, taslak)["sure"] for n in nemler]
                     for s in sicakliklar])


if __name__ == "__main__":
    for n, s in ((15, 35), (50, 20), (29, 25), (31, 25)):
        print(f"nem=%{n:<3} sıcaklık={s:<3}°C  bulanık={bulanik_sure(n, s):5.2f} dk"
              f"  klasik={klasik_sure(n):4.1f} dk")
