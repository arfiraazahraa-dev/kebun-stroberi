"""RESQ-BOT: simulasi 2D top-down robot penyelamat korban gempa."""
import json
import random
from pathlib import Path

import pygame

import ai

UKURAN, PANEL = 32, 320
WARNA = {".": (170, 170, 165), "~": (139, 101, 66), "^": (235, 120, 30), "#": (45, 45, 55)}
ALGO = {pygame.K_1: "A*", pygame.K_2: "DFS", pygame.K_3: "Greedy", pygame.K_4: "BFS"}


class Game:
    def __init__(self):
        self.algo = "A*"
        self.reset()

    def reset(self):
        cfg = json.loads(Path(__file__).with_name("config.json").read_text())
        self.peta = [list(b) for b in cfg["peta"]]
        self.biaya, self.cfg_ga = cfg["biaya"], cfg["ga"]
        self.robot = tuple(cfg["start"])
        self.korban = [dict(k, pos=tuple(k["pos"]), selamat=False) for k in cfg["korban"]]
        self.total = self.langkah = 0
        self.jalan = False
        self.jejak = [self.robot]
        self.susun_rencana()

    def susun_rencana(self):
        """DFS pindai -> fuzzy -> matriks biaya A* -> GA urutan."""
        bisa = ai.pindai_dfs(self.peta, self.robot)
        for k in self.korban:
            k["prio"] = ai.prioritas(k["kondisi"], k["risiko"])
            k["bisa"] = k["pos"] in bisa
        aktif = [k for k in self.korban if k["bisa"] and not k["selamat"]]
        titik = [self.robot] + [k["pos"] for k in aktif]
        jarak = [[ai.cari(self.peta, self.biaya, a, b)[1] for b in titik] for a in titik]
        prio = [0] + [k["prio"] for k in aktif]
        self.urutan = [aktif[i - 1] for i in ai.ga(jarak, prio, self.cfg_ga)]
        self.cari_rute()

    def cari_rute(self):
        self.rute, self.info = [], None
        if self.urutan:
            jalur, biaya, simpul, ms = ai.cari(
                self.peta, self.biaya, self.robot, self.urutan[0]["pos"], self.algo)
            self.rute = jalur[1:]
            self.info = (len(self.rute), biaya, simpul, ms)

    def maju(self):
        if self.rute:
            self.robot = self.rute.pop(0)
            x, y = self.robot
            self.total += self.biaya[self.peta[y][x]]
            self.langkah += 1
            self.jejak.append(self.robot)
        if self.urutan and self.robot == self.urutan[0]["pos"]:
            self.urutan.pop(0)["selamat"] = True
            self.cari_rute()
        if not self.urutan:
            self.jalan = False

    def klik(self, sel, tombol):
        for k in self.korban:
            if k["pos"] == sel:
                kunci = "kondisi" if tombol == 1 else "risiko"
                k[kunci] = {True: 2, False: 5 if k[kunci] < 5 else 9}[k[kunci] >= 9]
                return self.susun_rencana()
        if sel != self.robot and tombol == 1:
            x, y = sel
            self.peta[y][x] = "." if self.peta[y][x] == "#" else "#"
            self.susun_rencana()

    def gempa(self):
        terlarang = {self.robot} | {k["pos"] for k in self.korban}
        kosong = [(x, y) for y, b in enumerate(self.peta) for x, c in enumerate(b)
                  if c != "#" and (x, y) not in terlarang]
        for x, y in random.sample(kosong, min(12, len(kosong))):
            self.peta[y][x] = "#"
        self.susun_rencana()


def tengah(p):
    return (p[0] * UKURAN + UKURAN // 2, p[1] * UKURAN + UKURAN // 2)


def gambar(layar, font, g, posisi, waktu):
    layar.fill((25, 28, 36))
    for y, baris in enumerate(g.peta):
        for x, c in enumerate(baris):
            warna = WARNA[c]
            if c == "^" and (waktu // 250 + x + y) % 2:
                warna = (250, 165, 40)
            pygame.draw.rect(layar, warna, (x * UKURAN, y * UKURAN, UKURAN - 1, UKURAN - 1))
    for p in g.jejak:
        pygame.draw.circle(layar, (70, 120, 200), tengah(p), 3)
    if g.rute:
        pygame.draw.lines(layar, (30, 220, 255), False,
                          [tengah(p) for p in [g.robot] + g.rute], 3)
    for i, k in enumerate(g.korban):
        pr = k["prio"]
        warna = (220, 50, 50) if pr >= 65 else (240, 200, 40) if pr >= 40 else (60, 180, 80)
        if not k["bisa"] and not k["selamat"]:
            warna = (100, 100, 100)
        if k["selamat"]:
            warna = (60, 110, 230)
        pygame.draw.circle(layar, warna, tengah(k["pos"]), 13)
        teks = font.render("OK" if k["selamat"] else f"K{i + 1}", True, (0, 0, 0))
        layar.blit(teks, teks.get_rect(center=tengah(k["pos"])))
    rx, ry = posisi
    pygame.draw.rect(layar, (20, 200, 220), (rx - 12, ry - 12, 24, 24), border_radius=7)
    for dx in (-5, 5):
        pygame.draw.circle(layar, (0, 0, 0), (int(rx + dx), int(ry - 3)), 3)

    baris = ["RESQ-BOT", f"Algoritma: {g.algo}",
             f"Status: {'BERJALAN' if g.jalan else 'BERHENTI'}",
             f"Selamat: {sum(k['selamat'] for k in g.korban)}/{len(g.korban)}",
             f"Total biaya: {g.total}   Langkah: {g.langkah}", ""]
    if g.info:
        baris += ["Rute ke target saat ini:",
                  f"  langkah {g.info[0]}, biaya {g.info[1]}",
                  f"  simpul {g.info[2]}, {g.info[3]:.2f} ms", ""]
    baris.append("Urutan (GA) / prioritas fuzzy:")
    for k in g.urutan:
        baris.append(f"  K{g.korban.index(k) + 1}  prio {k['prio']:.0f}"
                     f"  (kon {k['kondisi']}, ris {k['risiko']})")
    baris += ["", "SPASI mulai/jeda   R reset", "G gempa susulan",
              "1 A*  2 DFS  3 Greedy  4 BFS", "Klik kotak: tembok",
              "Klik korban: kiri=kondisi", "            kanan=risiko"]
    for i, t in enumerate(baris):
        layar.blit(font.render(t, True, (235, 235, 235)), (20 * UKURAN + 14, 12 + i * 21))


def main():
    pygame.init()
    g = Game()
    lebar, tinggi = len(g.peta[0]) * UKURAN, len(g.peta) * UKURAN
    layar = pygame.display.set_mode((lebar + PANEL, tinggi))
    pygame.display.set_caption("RESQ-BOT")
    font = pygame.font.SysFont("consolas", 15, bold=True)
    jam = pygame.time.Clock()
    posisi, berikut = list(tengah(g.robot)), 0

    while True:
        jam.tick(60)
        waktu = pygame.time.get_ticks()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                return
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_SPACE:
                    g.jalan = not g.jalan
                elif e.key == pygame.K_r:
                    g.reset()
                    posisi = list(tengah(g.robot))
                elif e.key == pygame.K_g:
                    g.gempa()
                elif e.key in ALGO:
                    g.algo = ALGO[e.key]
                    g.cari_rute()
                elif hasattr(g, "tombol"):
                    g.tombol(e.key)
            if e.type == pygame.MOUSEBUTTONDOWN and e.button in (1, 3) and e.pos[0] < lebar:
                g.klik((e.pos[0] // UKURAN, e.pos[1] // UKURAN), e.button)
        if g.jalan and waktu >= berikut:
            g.maju()
            berikut = waktu + 140
        for i, target in enumerate(tengah(g.robot)):
            posisi[i] += (target - posisi[i]) * 0.3
        gambar(layar, font, g, posisi, waktu)
        pygame.display.flip()


if __name__ == "__main__":
    main()
