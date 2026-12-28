"""Basit Tkinter arayüzü: nem ve sıcaklığı seç, önerilen süreyi gör."""
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import bulanik_sulama as bs


class Arayuz(ttk.Frame):
    def __init__(self, pencere):
        super().__init__(pencere, padding=16)
        pencere.title("Bulanık Mantık ile Sulama Süresi")
        pencere.columnconfigure(0, weight=1)
        pencere.rowconfigure(0, weight=1)
        self.grid(sticky="nsew")
        self.columnconfigure(1, weight=1)
        self.rowconfigure(4, weight=1)

        self.nem = tk.DoubleVar(value=35)
        self.sicaklik = tk.DoubleVar(value=28)
        self.nem_yazi = self._kaydirici(0, "Toprak nemi", self.nem, 100)
        self.sic_yazi = self._kaydirici(1, "Hava sıcaklığı", self.sicaklik, 45)

        self.sonuc = ttk.Label(self, font=("Helvetica", 24, "bold"))
        self.sonuc.grid(row=2, column=0, columnspan=3, sticky="w", pady=(12, 0))
        self.detay = ttk.Label(self, justify="left")
        self.detay.grid(row=3, column=0, columnspan=3, sticky="w", pady=(4, 8))

        fig = Figure(figsize=(6, 2.8), layout="constrained")
        self.ax = fig.add_subplot()
        self.tuval = FigureCanvasTkAgg(fig, self)
        self.tuval.get_tk_widget().grid(row=4, column=0, columnspan=3, sticky="nsew")
        self.guncelle()

    def _kaydirici(self, satir, ad, degisken, ust):
        ttk.Label(self, text=ad).grid(row=satir, column=0, sticky="w")
        ttk.Scale(self, from_=0, to=ust, variable=degisken,
                  command=lambda _: self.guncelle()).grid(
            row=satir, column=1, sticky="ew", padx=10, pady=4)
        yazi = ttk.Label(self, width=8)
        yazi.grid(row=satir, column=2)
        return yazi

    def guncelle(self):
        n, s = round(self.nem.get()), round(self.sicaklik.get())
        self.nem_yazi["text"], self.sic_yazi["text"] = f"%{n}", f"{s} °C"
        r = bs.adim_adim(n, s)
        self.sonuc["text"] = f"Önerilen süre: {r['sure']:.1f} dk"
        satirlar = [f"Klasik eşik yöntemi: {bs.klasik_sure(n):.0f} dk", "Ateşlenen kurallar:"]
        satirlar += [f"   {kn} VE {ks} → {bs.KURALLAR[(kn, ks)]}  ({w:.2f})"
                     for (kn, ks), w in r["atesleme"].items() if w > 0]
        satirlar += [""] * (6 - len(satirlar))      # pencere boyu sabit kalsın
        self.detay["text"] = "\n".join(satirlar)
        self.ax.clear()
        self.ax.fill_between(bs.SURE, r["birlesik"], color="#257de0", alpha=0.25)
        self.ax.plot(bs.SURE, r["birlesik"], color="#257de0")
        self.ax.axvline(r["sure"], color="#191919", linestyle="--")
        self.ax.set(xlim=(0, 30), ylim=(0, 1.05), xlabel="Sulama süresi (dk)",
                    ylabel="Üyelik derecesi")
        self.tuval.draw_idle()


if __name__ == "__main__":
    kok = tk.Tk()
    Arayuz(kok)
    kok.mainloop()
