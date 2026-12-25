"""Modul kecerdasan RESQ-BOT: pencarian jalur, logika fuzzy, dan GA."""
import heapq
import random
import time

ARAH = ((1, 0), (-1, 0), (0, 1), (0, -1))


def tetangga(peta, p):
    for dx, dy in ARAH:
        x, y = p[0] + dx, p[1] + dy
        if 0 <= y < len(peta) and 0 <= x < len(peta[0]) and peta[y][x] != "#":
            yield (x, y)


def cari(peta, biaya, awal, tujuan, algo="A*"):
    """Mengembalikan (jalur, total_biaya, simpul_diperiksa, waktu_ms)."""
    t0 = time.perf_counter()
    h_min = min(biaya.values())

    def h(p):  # Manhattan x biaya terkecil (admissible)
        return (abs(p[0] - tujuan[0]) + abs(p[1] - tujuan[1])) * h_min

    antrean = [(0, 0, awal, None, 0)]  # kunci, nomor, simpul, induk, g
    induk, nomor = {}, 0
    while antrean:
        _, _, p, asal, g = heapq.heappop(antrean)
        if p in induk:
            continue
        induk[p] = asal
        if p == tujuan:
            jalur = []
            while p is not None:
                jalur.append(p)
                p = induk[p]
            return jalur[::-1], g, len(induk), (time.perf_counter() - t0) * 1000
        for q in tetangga(peta, p):
            if q in induk:
                continue
            nomor += 1
            gq = g + biaya[peta[q[1]][q[0]]]
            kunci = {"A*": gq + h(q), "Greedy": h(q), "BFS": nomor, "DFS": -nomor}[algo]
            heapq.heappush(antrean, (kunci, nomor, q, p, gq))
    return None, 0, len(induk), (time.perf_counter() - t0) * 1000


def pindai_dfs(peta, awal):
    """DFS: semua kotak yang bisa dijangkau dari posisi awal."""
    tumpukan, dikunjungi = [awal], set()
    while tumpukan:
        p = tumpukan.pop()
        if p not in dikunjungi:
            dikunjungi.add(p)
            tumpukan.extend(tetangga(peta, p))
    return dikunjungi


# ---------- Logika fuzzy (Mamdani, centroid) ----------
def segitiga(x, a, b, c):
    return max(0.0, min((x - a) / (b - a), (c - x) / (c - b)))


def fuzzifikasi(x):  # himpunan: rendah, sedang, tinggi (skala 0-10)
    return [segitiga(x, -5, 0, 5), segitiga(x, 0, 5, 10), segitiga(x, 5, 10, 15)]


# ATURAN[kondisi][risiko] -> 0 rendah, 1 sedang, 2 tinggi (9 aturan)
ATURAN = [[0, 0, 1],
          [1, 1, 2],
          [2, 2, 2]]


def prioritas(kondisi, risiko):
    """Masukan 0-10 (kondisi: makin besar makin parah). Keluaran 0-100."""
    kuat = [0.0, 0.0, 0.0]
    for i, a in enumerate(fuzzifikasi(kondisi)):
        for j, b in enumerate(fuzzifikasi(risiko)):
            k = ATURAN[i][j]
            kuat[k] = max(kuat[k], min(a, b))
    atas = bawah = 0.0
    for y in range(101):
        mu = max(min(kuat[k], segitiga(y, k * 50 - 50, k * 50, k * 50 + 50)) for k in range(3))
        atas += y * mu
        bawah += mu
    return atas / bawah if bawah else 0.0


# ---------- Genetic Algorithm ----------
def fitness(urutan, jarak, prio, bobot):
    """Makin kecil makin baik. Indeks 0 pada jarak adalah posisi robot."""
    total = penalti = 0
    sekarang = 0
    for k in urutan:
        total += jarak[sekarang][k]
        penalti += prio[k] / 100 * total
        sekarang = k
    return total + bobot * penalti


def crossover(a, b, acak):  # order crossover: hasil selalu permutasi valid
    i, j = sorted(acak.sample(range(len(a) + 1), 2))
    tengah = a[i:j]
    sisa = [g for g in b if g not in tengah]
    return sisa[:i] + tengah + sisa[i:]


def ga(jarak, prio, cfg):
    gen = list(range(1, len(jarak)))
    if len(gen) < 2:
        return gen
    acak = random.Random(cfg["seed"])

    def nilai(u):
        return fitness(u, jarak, prio, cfg["bobot_prioritas"])

    populasi = [acak.sample(gen, len(gen)) for _ in range(cfg["populasi"])]
    for _ in range(cfg["generasi"]):
        populasi.sort(key=nilai)
        baru = populasi[:cfg["elit"]]
        while len(baru) < cfg["populasi"]:
            ibu = min(acak.sample(populasi, 3), key=nilai)  # seleksi turnamen
            ayah = min(acak.sample(populasi, 3), key=nilai)
            anak = crossover(ibu, ayah, acak)
            if acak.random() < cfg["mutasi"]:
                i, j = acak.sample(range(len(anak)), 2)
                anak[i], anak[j] = anak[j], anak[i]
            baru.append(anak)
        populasi = baru
    return min(populasi, key=nilai)
