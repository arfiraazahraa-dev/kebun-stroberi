"""Kebun Stroberi: tampilan baru, logika AI tetap dari main.py dan ai.py.
Istilah di config.json: korban = stroberi, kondisi = kematangan, risiko = hama.
"""
import random

import pygame

import ai
import main
from main import UKURAN as U, tengah



main.ALGO = {pygame.K_1: "A*", pygame.K_2: "DFS"}  # pilihan metode jalan
WARNA_JALUR = {"A*": (255, 255, 255), "DFS": (220, 40, 160)}


def tahap(umur):
    return "mentah" if umur <= 20 else "setengah matang" if umur <= 26 else "matang"


class Kebun(main.Game):
    pilih = 0  # nomor stroberi yang sedang dipilih

    def tombol(self, key):
        k = self.korban[self.pilih]
        if key in (pygame.K_UP, pygame.K_DOWN):
            geser = 1 if key == pygame.K_DOWN else -1
            self.pilih = (self.pilih + geser) % len(self.korban)
        elif key in (pygame.K_LEFT, pygame.K_RIGHT):
            ubah = 10 if key == pygame.K_RIGHT else -10
            k["urgensi"] = max(0, min(100, k["urgensi"] + ubah))
            self.susun_rencana()
        elif key in (pygame.K_a, pygame.K_d):
            k["umur"] = max(14, min(34, k["umur"] + (2 if key == pygame.K_d else -2)))
            self.susun_rencana()

    def susun_rencana(self):  # DFS -> fuzzy -> urut prioritas -> A*
        bisa = ai.pindai_dfs(self.peta, self.robot)
        for k in self.korban:
            k.setdefault("urgensi", 50)  # 0-100, bisa diisi di config.json
            k.setdefault("umur", 14 + 2 * k["kondisi"])  # hari sejak berbunga
            k["kondisi"] = max(0, min(10, (k["umur"] - 14) / 2))  # masukan fuzzy
            fuzzy = ai.prioritas(k["kondisi"], k["risiko"])
            k["prio"] = (fuzzy + k["urgensi"]) / 2
            k["bisa"] = k["pos"] in bisa
        aktif = [k for k in self.korban if k["bisa"] and not k["selamat"]]
        self.urutan = sorted(aktif, key=lambda k: k["prio"], reverse=True)
        self.cari_rute()

    def cari_rute(self):
        tujuan = self.urutan[0]["pos"] if self.urutan else self.jejak[0]
        jalur, biaya, simpul, ms = ai.cari(
            self.peta, self.biaya, self.robot, tujuan, self.algo)
        self.rute = jalur[1:] if jalur else []
        self.info = (len(self.rute), biaya, simpul, ms)
        self.banding = []  # hasil kedua metode ke target yang sama
        for algo in WARNA_JALUR:
            j, b, n, _ = ai.cari(self.peta, self.biaya, self.robot, tujuan, algo)
            if j:
                self.banding.append(f"  {algo:3} biaya {b}, cek {n} petak")

    def maju(self):
        super().maju()
        self.jalan = bool(self.rute)  # lanjut sampai tiba di rumah

    def klik(self, sel, tombol):
        for i, k in enumerate(self.korban):
            if k["pos"] == sel and tombol == 1:  # klik kiri: pilih stroberi
                self.pilih = i
                return
        if sel != self.jejak[0]:
            super().klik(sel, tombol)


def petak(layar, c, x, y):
    px, py = x * U, y * U

    def kotak(warna, a, b, w, h, r=0):
        pygame.draw.rect(layar, warna, (px + a, py + b, w, h), border_radius=r)

    def bulat(warna, a, b, r):
        pygame.draw.circle(layar, warna, (px + a, py + b), r)

    def poli(warna, *titik):
        pygame.draw.polygon(layar, warna, [(px + a, py + b) for a, b in titik])

    kotak((132, 196, 58), 0, 0, U, U)  # dasar: rumput hijau
    n = x * 37 + y * 91
    for i in range(3):
        bulat((158, 215, 75), (n + i * 13) % 28 + 2, (n * 3 + i * 11) % 28 + 2, 2)
    if c == "." and n % 11 == 0:  # bunga kecil
        bulat((255, 255, 255), 9, 22, 3)
        bulat((250, 200, 40), 9, 22, 1)
    elif c == "~":  # genangan air berlumpur
        kotak((140, 105, 65), 1, 3, 30, 26, 12)
        kotak((70, 165, 200), 4, 7, 24, 18, 9)
        kotak((170, 225, 240), 9, 11, 10, 3, 2)
    elif c == "^":  # ladang jagung lebat
        kotak((140, 90, 45), 0, 0, U, U)
        for a in (6, 16, 26):
            for b in (12, 28):
                kotak((70, 140, 45), a - 1, b - 9, 3, 11)
                bulat((250, 205, 60), a, b - 9, 3)
    elif c == "#":
        kotak((125, 80, 45), 13, 20, 6, 12)  # pohon (satu-satunya rintangan)
        for a, b, r in ((10, 15, 9), (22, 15, 9), (16, 9, 10)):
            bulat((45, 130, 55), a, b, r)
        for a, b in ((10, 12), (21, 9), (18, 18)):
            bulat((220, 50, 50), a, b, 2)


def rumah(layar, pos):  # titik start sekaligus finish
    x, y = tengah(pos)
    pygame.draw.rect(layar, (245, 240, 230), (x - 14, y - 2, 28, 18))
    pygame.draw.polygon(layar, (60, 75, 130), [(x - 18, y), (x, y - 18), (x + 18, y)])
    pygame.draw.rect(layar, (130, 85, 55), (x - 4, y + 4, 8, 12))


def lahan(layar, g, k):
    """Ladang cokelat 3x3 di bawah tanaman (hanya hiasan, biaya tetap 1)."""
    kx, ky = k["pos"]
    for y in range(max(ky - 1, 0), min(ky + 2, len(g.peta))):
        for x in range(max(kx - 1, 0), min(kx + 2, len(g.peta[0]))):
            if g.peta[y][x] == ".":
                px, py = x * U, y * U
                pygame.draw.rect(layar, (165, 105, 55), (px, py, U, U))
                for b in (6, 16, 26):
                    pygame.draw.line(layar, (125, 75, 40), (px, py + b), (px + U, py + b), 3)
                if (x, y) != (kx, ky):  # tanaman muda
                    for dx in (8, 23):
                        pygame.draw.circle(layar, (70, 150, 50), (px + dx, py + 15), 5)
    cx, cy = tengah(k["pos"])  # rumpun daun stroberi
    for dx, dy in ((-9, 3), (9, 3), (0, -8), (-6, -5), (6, -5), (0, 7)):
        pygame.draw.circle(layar, (50, 135, 50), (cx + dx, cy + dy), 8)


def stroberi(layar, pos, matang, hama):
    x, y = tengah(pos)
    warna = (190, 225, 120) if matang <= 3 else (255, 150, 90) if matang <= 6 else (225, 35, 55)
    pygame.draw.circle(layar, warna, (x - 5, y - 2), 8)
    pygame.draw.circle(layar, warna, (x + 5, y - 2), 8)
    pygame.draw.polygon(layar, warna, [(x - 13, y), (x + 13, y), (x, y + 15)])
    for dx, dy in ((-5, 0), (5, 0), (0, 6), (0, -3)):
        pygame.draw.circle(layar, (255, 235, 150), (x + dx, y + dy), 1)
    pygame.draw.polygon(layar, (40, 130, 50),
                        [(x - 9, y - 10), (x, y - 6), (x + 9, y - 10), (x, y - 15)])
    if hama >= 6:  # ulat
        for i in range(3):
            pygame.draw.circle(layar, (150, 90, 190), (x + 7 + i * 4, y + 10), 3)


def gambar(layar, font, g, posisi, waktu):
    pygame.display.set_caption("Kebun Stroberi")
    for y, baris in enumerate(g.peta):
        for x, c in enumerate(baris):
            petak(layar, c, x, y)
    for k in g.korban:
        lahan(layar, g, k)
    rumah(layar, g.jejak[0])
    for p in g.jejak:
        pygame.draw.circle(layar, (245, 225, 170), tengah(p), 4)
    for p in g.rute:
        pygame.draw.circle(layar, WARNA_JALUR[g.algo], tengah(p), 4)
    for k in g.korban:
        if not k["selamat"]:
            stroberi(layar, k["pos"], k["kondisi"], k["risiko"])

    x, y = int(posisi[0]), int(posisi[1])  # robot petani
    for dx in (-9, 9):
        pygame.draw.circle(layar, (50, 50, 60), (x + dx, y + 12), 5)
    pygame.draw.rect(layar, (90, 170, 235), (x - 12, y - 8, 24, 20), border_radius=8)
    for dx in (-5, 5):
        pygame.draw.circle(layar, (255, 255, 255), (x + dx, y - 1), 4)
        pygame.draw.circle(layar, (20, 20, 20), (x + dx, y - 1), 2)
    pygame.draw.ellipse(layar, (230, 190, 90), (x - 16, y - 13, 32, 8))
    pygame.draw.ellipse(layar, (215, 170, 70), (x - 8, y - 18, 16, 10))

    kiri = len(g.peta[0]) * U
    pygame.draw.rect(layar, (255, 244, 225), (kiri, 0, main.PANEL, len(g.peta) * U))
    panen = sum(k["selamat"] for k in g.korban)
    baris = ["KEBUN STROBERI", "", f"Dipanen : {panen} dari {len(g.korban)}",
             f"Tenaga terpakai : {g.total}", f"Metode jalan : {g.algo}",
             "Ke target saat ini:", *g.banding, "",
             "Antrean panen:"]
    for k in g.urutan:
        baris.append(f"  S{g.korban.index(k) + 1}  urgensi {k['urgensi']}  prio {k['prio']:.0f}")
    if not g.urutan:
        baris.append("  selesai, pulang ke rumah" if g.rute else "  sudah di rumah")
    k = g.korban[g.pilih]
    baris += ["", f"Dipilih: S{g.pilih + 1} ({tahap(k['umur'])})",
              f"Umur {k['umur']} hari, urgensi {k['urgensi']}", "",
              "SPASI = mulai / jeda", "R = ulang    G = hujan",
              "Atas/Bawah = pilih stroberi", "Kiri/Kanan = urgensi",
              "A / D = umur buah", "Klik kanan stroberi = hama",
              "Klik rumput = pohon", "1 = A* (putih)  2 = DFS (ungu)"]
    pygame.draw.rect(layar, (150, 100, 55), (kiri, 0, main.PANEL, len(g.peta) * U), 10)
    pygame.draw.rect(layar, (55, 85, 140), (kiri + 22, 16, main.PANEL - 44, 42), border_radius=10)
    judul = pygame.font.SysFont("georgia", 22, bold=True).render(baris[0], True, (255, 215, 70))
    layar.blit(judul, judul.get_rect(center=(kiri + main.PANEL // 2, 37)))
    for i, t in enumerate(baris[2:]):
        layar.blit(font.render(t, True, (110, 45, 40)), (kiri + 20, 68 + i * 20))
    for i, k in enumerate(g.korban):
        if not k["selamat"]:
            px, py = k["pos"][0] * U, k["pos"][1] * U
            layar.blit(font.render(f"S{i + 1}:{k['urgensi']}", True, (30, 30, 30)), (px, py))
            nama = tahap(k["umur"]).replace("setengah", "1/2")
            label = pygame.font.SysFont("arial", 12, bold=True).render(
                f"{nama} {k['umur']:.0f}h", True, (90, 40, 30))
            kotak = label.get_rect(center=(px + U // 2, py + U + 6))
            pygame.draw.rect(layar, (255, 244, 225), kotak.inflate(8, 4), border_radius=5)
            layar.blit(label, kotak)


main.Game, main.gambar = Kebun, gambar

if __name__ == "__main__":
    main.main()
