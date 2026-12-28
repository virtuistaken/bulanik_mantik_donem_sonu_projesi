"""Test senaryolarını çalıştırır; grafikleri ve sonuç tablosunu üretir.

Çıktılar: grafikler/*.png ve sonuclar/senaryolar.csv
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import bulanik_sulama as bs

KLASOR = Path(__file__).resolve().parent
GRAFIK = KLASOR / "grafikler"
SONUC = KLASOR / "sonuclar"

MAVI, TURUNCU, YESIL, SARI, PEMBE = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"
RENK5 = [MAVI, TURUNCU, YESIL, SARI, PEMBE]
KOYU, GRI = "#191919", "#666666"

plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#b5b5b5", "axes.labelcolor": KOYU, "xtick.color": GRI,
    "ytick.color": GRI, "axes.grid": True, "grid.color": "#e8e8e8",
    "axes.axisbelow": True, "lines.linewidth": 2, "axes.titlesize": 11,
    "axes.titleweight": "bold", "axes.titlelocation": "left",
})

# (nem %, sıcaklık °C): uç durumlar, orta bölge ve %30 eşiğinin çevresi
SENARYOLAR = [
    (5, 5), (5, 40), (15, 20), (15, 35), (25, 12), (25, 30),
    (29, 10), (31, 10), (29, 25), (31, 25), (29, 38), (31, 38),
    (40, 28), (50, 20), (50, 38), (65, 25), (80, 15), (95, 40),
]


def senaryo_tablosu():
    return pd.DataFrame([{
        "No": i, "Nem (%)": n, "Sıcaklık (°C)": s,
        "Bulanık (dk)": round(bs.bulanik_sure(n, s), 1),
        "Klasik (dk)": bs.klasik_sure(n),
        "Taslak bulanık (dk)": round(bs.bulanik_sure(n, s, taslak=True), 1),
    } for i, (n, s) in enumerate(SENARYOLAR, 1)])


def yuzey_olcutleri(taslak=False):
    """1 birimlik adımlarda çıktı yüzeyinin ne kadar sert değiştiğini ölçer."""
    z = bs.yuzey(np.arange(0, 101), np.arange(0, 46), taslak)
    dn, ds = np.diff(z, axis=1), np.diff(z, axis=0)
    return {
        "%1 nem değişiminde en büyük fark (dk)": round(np.abs(dn).max(), 2),
        "1 °C değişiminde en büyük fark (dk)": round(np.abs(ds).max(), 2),
        "Nem artarken sürenin en büyük artışı (dk)": round(max(dn.max(), 0), 2),
        "Sıcaklık artarken sürenin en büyük azalışı (dk)": round(max(-ds.min(), 0), 2),
        "En küçük süre (dk)": round(z.min(), 2),
        "En büyük süre (dk)": round(z.max(), 2),
    }


def ciz_uyelik(taslak=False):
    ayar = bs.TASLAK if taslak else bs.SON
    fig, eksenler = plt.subplots(3, 1, figsize=(7, 6.6), layout="constrained")
    for ax, evren, tanim, ad in (
            (eksenler[0], bs.NEM, ayar["nem"], "Toprak nemi (%)"),
            (eksenler[1], bs.SICAKLIK, ayar["sicaklik"], "Hava sıcaklığı (°C)"),
            (eksenler[2], bs.SURE, bs.SURE_MF, "Sulama süresi (dk)")):
        for renk, (etiket, p) in zip(RENK5, tanim.items()):
            mu = bs.uyelik(evren, p)
            ax.plot(evren, mu, color=renk)
            ax.fill_between(evren, mu, color=renk, alpha=0.10)
            ax.text(evren[mu >= mu.max() - 1e-9].mean(), 1.04, etiket,
                    ha="center", va="bottom", color=KOYU)
        ax.set(xlabel=ad, ylabel="Üyelik derecesi", ylim=(0, 1.22),
               xlim=(evren[0], evren[-1]), yticks=[0, 0.5, 1])
    return fig


def ciz_cikarim(nem, sicaklik):
    """Ateşlenen kuralların kırpılmış kümeleri ve birleşik küme."""
    r = bs.adim_adim(nem, sicaklik)
    fig, (a, b) = plt.subplots(2, 1, figsize=(7, 5), sharex=True, layout="constrained")
    aktif = [(k, w) for k, w in r["atesleme"].items() if w > 0]
    for renk, ((n, s), w) in zip(RENK5, aktif):
        c = bs.KURALLAR[(n, s)]
        mu = np.minimum(w, bs.uyelik(bs.SURE, bs.SURE_MF[c]))
        a.plot(bs.SURE, mu, color=renk, label=f"{n} VE {s} → {c}  ({w:.2f})")
        a.fill_between(bs.SURE, mu, color=renk, alpha=0.12)
    a.set(title="Ateşlenen kuralların kırpılmış çıktıları", ylabel="Üyelik derecesi",
          ylim=(0, 1))
    a.legend(frameon=False, fontsize=9, loc="upper left")
    b.fill_between(bs.SURE, r["birlesik"], color=MAVI, alpha=0.2)
    b.plot(bs.SURE, r["birlesik"], color=MAVI)
    b.axvline(r["sure"], color=KOYU, linestyle="--", linewidth=1.5)
    b.text(r["sure"] + 0.4, 0.9, f"ağırlık merkezi = {r['sure']:.1f} dk", color=KOYU)
    b.set(title="Birleşik küme (max) ve durulaştırma", xlabel="Sulama süresi (dk)",
          ylabel="Üyelik derecesi", ylim=(0, 1), xlim=(0, 30))
    return fig


def ciz_yuzey(taslak=False):
    n, s = np.arange(0, 101, 2), np.arange(0, 46, 1)
    z = bs.yuzey(n, s, taslak)
    fig = plt.figure(figsize=(7, 5.2), layout="constrained")
    ax = fig.add_subplot(projection="3d")
    x, y = np.meshgrid(n, s)
    yuz = ax.plot_surface(x, y, z, cmap="Blues", vmin=-6, vmax=30, rstride=1, cstride=1,
                          linewidth=0.15, edgecolor="#5b7fa8")
    ax.set(xlabel="Toprak nemi (%)", ylabel="Hava sıcaklığı (°C)",
           zlabel="Sulama süresi (dk)", zlim=(0, 30))
    ax.view_init(elev=26, azim=50)
    ax.set_box_aspect(None, zoom=0.88)
    return fig


def ciz_taslak_son(sicaklik=17):
    n = np.arange(0, 100.5, 0.5)
    fig, ax = plt.subplots(figsize=(7, 3.6), layout="constrained")
    for taslak, renk, ad in ((True, TURUNCU, "Taslak değerler (öneri)"),
                             (False, MAVI, "Düzeltilmiş değerler")):
        ax.plot(n, bs.yuzey(n, [sicaklik], taslak)[0], color=renk, label=ad)
    ax.set(xlabel="Toprak nemi (%)", ylabel="Sulama süresi (dk)", xlim=(0, 100),
           ylim=(0, 25), title=f"Hava sıcaklığı {sicaklik} °C")
    ax.legend(frameon=False)
    return fig


def ciz_karsilastirma():
    n = np.arange(0, 100.5, 0.5)
    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    for renk, s in zip((MAVI, YESIL, TURUNCU), (10, 22, 35)):
        ax.plot(n, bs.yuzey(n, [s])[0], color=renk, label=f"Bulanık, {s} °C")
    ax.step([0, bs.ESIK_NEM, 100], [bs.ESIK_SURE, 0, 0], where="post", color=KOYU,
            linestyle="--", label="Klasik eşik (%30)")
    ax.set(xlabel="Toprak nemi (%)", ylabel="Sulama süresi (dk)", xlim=(0, 100),
           ylim=(-0.5, 31))
    ax.legend(frameon=False)
    return fig


def main():
    GRAFIK.mkdir(exist_ok=True)
    SONUC.mkdir(exist_ok=True)
    for ad, fig in (("1_uyelik_fonksiyonlari", ciz_uyelik()),
                    ("2_cikarim_ornegi", ciz_cikarim(35, 28)),
                    ("3_cikti_yuzeyi", ciz_yuzey()),
                    ("4_taslak_ve_duzeltilmis", ciz_taslak_son()),
                    ("5_klasik_karsilastirma", ciz_karsilastirma())):
        fig.savefig(GRAFIK / f"{ad}.png", dpi=200, facecolor="white")
        plt.close(fig)
    tablo = senaryo_tablosu()
    tablo.to_csv(SONUC / "senaryolar.csv", index=False, encoding="utf-8-sig")
    print(tablo.to_string(index=False), "\n")
    print(pd.DataFrame({"Taslak": yuzey_olcutleri(True),
                        "Düzeltilmiş": yuzey_olcutleri()}).to_string())


if __name__ == "__main__":
    main()
