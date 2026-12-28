"""Çalıştırma: python -m unittest -v"""
import random
import unittest

import numpy as np

import bulanik_sulama as bs


class UyelikTestleri(unittest.TestCase):
    def test_bilinen_noktalar(self):
        nem = bs.SON["nem"]
        self.assertAlmostEqual(bs.derece(10, nem["kuru"]), 1)
        self.assertAlmostEqual(bs.derece(35, nem["kuru"]), 0.5)
        self.assertAlmostEqual(bs.derece(35, nem["nemli"]), 0.5)
        self.assertAlmostEqual(bs.derece(100, nem["ıslak"]), 1)

    def test_uyelikler_toplami_bir(self):
        for evren, ad in ((bs.NEM, "nem"), (bs.SICAKLIK, "sicaklik")):
            toplam = sum(bs.uyelik(evren, p) for p in bs.SON[ad].values())
            np.testing.assert_allclose(toplam, 1, atol=1e-9)


class SistemTestleri(unittest.TestCase):
    def test_kural_tabani_tam(self):
        beklenen = {(n, s) for n in bs.SON["nem"] for s in bs.SON["sicaklik"]}
        self.assertEqual(set(bs.KURALLAR), beklenen)

    def test_scikit_fuzzy_ile_elle_hesap_ayni(self):
        # İki yol da aynı kümeyi durulaştırır; integral yöntemi farkı < 0,05 dk
        r = random.Random(462)
        for taslak in (False, True):
            for _ in range(150):
                n, s = r.uniform(0, 100), r.uniform(0, 45)
                self.assertAlmostEqual(bs.bulanik_sure(n, s, taslak),
                                       bs.adim_adim(n, s, taslak)["sure"], delta=0.05)

    def test_tek_kural_ateslenince_kume_merkezi(self):
        self.assertAlmostEqual(bs.bulanik_sure(50, 22), 15, places=3)   # orta
        self.assertAlmostEqual(bs.bulanik_sure(50, 40), 23, places=3)   # uzun

    def test_nem_artinca_sure_artmaz(self):
        z = bs.yuzey(np.arange(0, 101, 2), np.arange(0, 46, 3))
        self.assertLessEqual(np.diff(z, axis=1).max(), 1e-6)

    def test_ani_sicrama_yok(self):
        z = bs.yuzey(np.arange(0, 101), np.arange(0, 46, 3))
        self.assertLess(np.abs(np.diff(z, axis=1)).max(), 3)

    def test_aralik_disi_girdi(self):
        for n, s in ((-1, 20), (101, 20), (50, -1), (50, 46), (float("nan"), 20)):
            with self.assertRaises(ValueError):
                bs.bulanik_sure(n, s)

    def test_klasik_esik(self):
        self.assertEqual([bs.klasik_sure(n) for n in (29, 30, 31)], [15, 0, 0])


if __name__ == "__main__":
    unittest.main()
