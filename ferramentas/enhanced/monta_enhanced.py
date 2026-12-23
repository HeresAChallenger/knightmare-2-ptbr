#!/usr/bin/env python3
"""Knightmare II Enhanced v1.04 (MSX2, 512 KB) em português. O português ocupa o lugar do espanhol.
Uso: monta_enhanced.py ROM_ENHANCED SAIDA.rom"""
import hashlib, os, sys, zlib
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))
from fonte import letra
SHA = "cdeaa916d198a3ca9891076eb79e05709876fa7ce18dcd929e76f1cf25403f53"
w = lambda n: n.to_bytes(2, "little")
ler = lambda n: open(os.path.join(AQUI, n), encoding="utf-8").read()
# acento -> (código no texto, desenho na folha da fonte). ã ç õ ocupam o lugar de ñ ¡ ¿
ACENTOS = {"Á": (0x7E, 0x70), "É": (0x7F, 0x71), "Í": (0x80, 0x72), "Ó": (0x81, 0x73), "Ú": (0x82, 0x74),
           "Ã": (0x7B, 0x65), "Ç": (0x7C, 0x62), "Õ": (0x7D, 0x64),
           "Â": (0x83, 0x75), "Ê": (0x84, 0x76), "Ô": (0x85, 0x77), "À": (0x60, 0x78)}
TABELA = 0x751          # banco 18: código do texto -> desenho
BR = 2                  # valor do idioma em 0x002B (antes, espanhol)

def poe(d, banco, a, novo, velho=None):
    p = banco * 0x2000 + a
    if velho is not None: assert d[p:p + len(velho)] == velho, (banco, hex(a), d[p:p + len(velho)].hex())
    assert a + len(novo) <= 0x2000
    d[p:p + len(novo)] = novo

def cod(d, t):
    s = bytearray()
    for c in t:
        if c.upper() in ACENTOS: s.append(ACENTOS[c.upper()][0]); continue
        assert 0x20 <= ord(c) < 0x7B and (c == " " or d[18 * 0x2000 + TABELA + ord(c)]), (c, t)
        s.append(ord(c))
    return bytes(s)

def tijolos(t):         # números de desenho, sem tabela
    t = t.upper(); return bytes(0 if c == " " else ACENTOS[c][1] if c in ACENTOS else ord(c) - 54 for c in t)

# --- fonte
def descomprime(b):
    o = bytearray(); p = 0
    while b[p] not in (0, 0x80):
        n = b[p]; p += 1
        if n & 0x80: o += b[p:p + (n & 0x7F)]; p += n & 0x7F
        else: o += b[p:p + 1] * n; p += 1
    return o

def comprime(b):
    n = len(b); custo = [0] + [1 << 30] * n; como = [None] * (n + 1)
    for i in range(n):
        r = 1
        while i + r < n and r < 127 and b[i + r] == b[i]: r += 1
        for k in range(1, r + 1):
            if custo[i] + 2 < custo[i + k]: custo[i + k] = custo[i] + 2; como[i + k] = (True, i)
        for k in range(1, min(127, n - i) + 1):
            if custo[i] + 1 + k < custo[i + k]: custo[i + k] = custo[i] + 1 + k; como[i + k] = (False, i)
    s = []; i = n
    while i:
        rep, j = como[i]; s.append(bytes((i - j, b[j])) if rep else bytes((0x80 | i - j,)) + b[j:i]); i = j
    return b"".join(reversed(s))

def fonte(d):
    """Folha de 256x32 pontos, 4 bits por ponto (banco 22). Vai para o banco 12, que está vazio."""
    orig = d[22 * 0x2000:23 * 0x2000]; f = descomprime(orig); assert len(f) == 4096
    cores = [4, 15, 15, 15, 4, 4, 13, 13]; fundo, sombra = 14, 2
    for c, (_, n) in ACENTOS.items():
        g = [[b >> 7 - x & 1 for x in range(8)] for b in letra(c)]
        # sem sombra embaixo do acento: ele se destaca da letra
        ini = 0 if c == "Ç" else 3 if c in "ÃÕ" else 2
        for y in range(8):
            v = []
            for x in range(8):
                cima = y > ini and (g[y - 1][x] or x and g[y - 1][x - 1])
                v.append((15 if y < ini + 2 and ini else cores[y]) if g[y][x] else sombra if cima else fundo)
            p = (n // 32 * 8 + y) * 128 + n % 32 * 4
            f[p:p + 4] = bytes(v[i] << 4 | v[i + 1] for i in range(0, 8, 2))
    novo = comprime(bytes(f)) + b"\x80\0\0\0"; assert descomprime(novo) == f
    poe(d, 12, 0, novo, b"\xff" * 0x2000)
    poe(d, 17, 0x951, b"\x3e\x0c", b"\x3e\x16")
    for c, (k, n) in ACENTOS.items(): poe(d, 18, TABELA + k, bytes((n,)))

# --- história e epílogo (banco 11)
def rolagem(d, nome):
    s = bytearray(); ls = ler(nome).rstrip("\n").split("\n")
    for i, l in enumerate(ls):
        if l[:1] == "~": s += bytes((0xFD, int(l[1:]))); 
        else:
            assert len(l) <= 31, l
            s += cod(d, l)
        s.append(0xFE)
    return s

def historias(d):
    fim = b"\xfe\xfe\xfd\x60" + b"\xfe" * 17 + b"\xff"
    s = bytes(rolagem(d, "historia.txt")) + fim
    print("história:", len(s), "de 425"); assert len(s) <= 425
    poe(d, 11, 0x476, s.ljust(425, b"\xff"))
    s = bytes(rolagem(d, "epilogo.txt"))[:-1] + b"\xff"
    print("epílogo:", len(s), "de 1034"); assert len(s) <= 1034
    poe(d, 11, 0xE00, s.ljust(1034, b"\xff"))

# --- itens, armas e falas (bancos 62 e 63, vistos em 0x4000-0x7FFF)
def falas(d):
    r = {}
    for l in ler("falas.txt").splitlines():
        n, t = l.split("|"); r[int(n)] = t.split("/")
    return r

def itens_e_falas(d):
    B = 62 * 0x2000; ini = bytes(d[B:B + 0x4000])
    lp = lambda b, o: int.from_bytes(d[b * 0x2000 + o:][:2], "little")
    str_ = lambda p: ini[p - 0x4000:ini.index(255, p - 0x4000)]
    pts = [(18, 0xA7D + 2 * i) for i in range(40) if not 30 <= i <= 33] + [(18, a) for a in (0xA2C, 0xA34, 0x91F, 0x925, 0x937, 0x93F, 0x947, 0x94F, 0x957, 0x95D)]
    novos = [l for l in ler("itens.txt").splitlines() if l]; assert len(novos) == len(pts), (len(novos), len(pts))
    o = bytearray()
    for (b, a), t in zip(pts, novos):
        p = lp(b, a); jp = str_(p); en = str_(p + len(jp) + 1); assert jp[:1] == en[:1] == b"[", (hex(a), jp)
        t = cod(d, t); assert len(t) < 380, t
        poe(d, b, a, w(0x4000 + len(o))); o += jp + b"\xff" + en + b"\xff" + t + b"\xff"
    # espaços da arma vazia e créditos: iguais nos três idiomas ou fora deles
    p = lp(18, 0x92F); assert lp(18, 0xA25) == p and lp(18, 0x1755) == p + 12
    for a in (0x92F, 0xA25): poe(d, 18, a, w(0x4000 + len(o)))
    o += ini[p - 0x4000:p - 0x4000 + 12]
    q = p + 12 - 0x4000; z = ini.index(255, ini.index(b"-STAFF-", q)) + 1
    poe(d, 18, 0x1755, w(0x4000 + len(o))); o += ini[q:z]
    # tabela das falas
    tb = lp(18, 0x1287) - 0x4000; assert tb == z
    n0 = 23; nt = 0x4000 + len(o); poe(d, 18, 0x1287, w(nt)); o += bytes(2 * n0)
    F = falas(d); feito = {}
    for i in range(n0):
        p = int.from_bytes(ini[tb + 2 * i:][:2], "little")
        if p not in feito:
            jp = str_(p); en = str_(p + len(jp) + 1); es = str_(p + len(jp) + len(en) + 2)
            if i in F:
                ls = F[i]
                if i == 5: ls = [l.ljust(25) for l in ls]       # cobre a fala 17, escrita no mesmo lugar
                larg = max(map(len, ls)); assert larg <= 30 and len(ls) <= 4, ls
                lin = int.from_bytes(es[:2], "little") & ~31
                t = w(lin + (32 - larg) // 2) + b"\xfe".join(cod(d, l) for l in ls)
            elif i == 13: t = es[:2] + cod(d, "SIM         NÃO")
            elif i == 15: t = es[:2] + cod(d, "Anotou a senha?") + b"\xfe" + cod(d, "   Sim")
            else: t = b"\xfe".join(w(e) + cod(d, l) for e, l in {
                20: [(0x3887, "Digite a senha"), (0x38A7, "secreta e aperte"), (0x38C7, "a tecla RETURN.")],
                21: [(0x39C3, "Senha correta."), (0x39E3, "Recuperei a memória."), (0x3A03, "Agora, derrote o sumo"),
                     (0x3A23, "sacerdote Galious e"), (0x3A43, "salve Pamperse o mais"), (0x3A63, "rápido possível."), (0x3A83, "Vá!")],
                22: [(0x3A47, "Esta senha"), (0x3A67, "está errada.")]}[i])
            feito[p] = 0x4000 + len(o); o += jp + b"\xff" + en + b"\xff" + t + b"\xff"
        o[nt - 0x4000 + 2 * i:nt - 0x4000 + 2 * i + 2] = w(feito[p])
    print("itens e falas:", len(o), "de", 0x4000); assert len(o) <= 0x4000
    d[B:B + 0x4000] = o.ljust(0x4000, b"\0")

# --- rótulos (banco 1) e textos do banco 18, que o jogo copia para a RAM em 0x2000
def rotulos(d):
    def troca(b, a, velho, novo):
        assert len(novo) == len(velho), novo
        poe(d, b, a, novo, velho)
    troca(1, 0x19B4, tijolos("AFRODITA"), tijolos("AFRODITE"))
    troca(1, 0x19E6, w(0x3929) + b"Afrodita muerta\xff\xff", w(0x392A) + b"Afrodite caiu\xff\xff\xff\xff")
    troca(1, 0x1A07, w(0x392A) + b"Popolon muerto\xff", w(0x392B) + b"Popolon caiu\xff\xff\xff")
    troca(1, 0x1A35, tijolos("CASTILLO"), tijolos("CASTELO "))
    troca(1, 0x1A4D, b"CASTILLO ", b"CASTELO  ")
    troca(1, 0x1AAA, b"pulsa espacio", cod(d, "aperte espaço"))
    troca(1, 0x1AD0, b"  Comenzamos     ", b"  Iniciar jogo   ")
    troca(18, 0x1356, b"Song Number:", cod(d, "Música num.:"))
    # "Retomei o mundo n!!"; o algarismo é escrito pelo código em p03:BD0C
    velho = w(0xEE42) + b" |He recuperado el mundo X! \xff"; i = d.index(velho, 18 * 0x2000) - 18 * 0x2000
    t = cod(d, "Retomei o mundo X!!"); novo = w(0xEE40 + (32 - len(t)) // 2) + t + b"\xff"
    troca(18, i, velho, novo.ljust(len(velho), b"\xff"))
    poe(d, 3, 0x1D0D, w(0x2000 + i + novo.index(b"X")), w(0x33ED))

def deuses(d):
    """Nomes de quem fala: as entradas 24 a 29 são comuns aos idiomas. Em português, o código usa as
    entradas 32 a 37, que ficaram sem uso, e os textos entram no lugar das antigas falas em inglês."""

    a = 0x13DD
    for i, n in enumerate(("MORTE", "HEFESTO", "ASCLÉPIO", "DEMÉTER", "ARES", "ATENA")):
        t = w(0xEDE0 + (33 - len(n)) // 2) + tijolos(n) + b"\xff"
        poe(d, 15, 0x109E + 2 * (32 + i), w(0xA000 + a)); poe(d, 15, a, t); a += len(t)
    # códigos 0A a 1F da tabela de letras não são usados: ali cabe a rotina
    r = bytes.fromhex("F5 3A2B00 FE02 2005 F1 C608 18 01 F1 C3A632")
    poe(d, 18, TABELA + 0x0A, r, bytes(len(r))); assert len(r) <= 0x16
    poe(d, 2, 0x1309, b"\xcd" + w(0x2000 + TABELA + 0x0A), bytes.fromhex("CDA632"))

def fim_de_jogo(d):
    """GAME OVER também é comum aos idiomas. Rotina nos códigos A5-B1 e texto nos CD-DA, sem uso."""
    t = w(0x394A) + tijolos("FIM DE JOGO") + b"\xff"; at = TABELA + 0xCD; ar = TABELA + 0xA5
    r = bytes.fromhex("3A2B00 FE02 2003 11") + w(0x2000 + at) + bytes.fromhex("C3A85C")
    poe(d, 18, ar, r, bytes(13)); poe(d, 18, at, t, bytes(14)); assert len(t) == 14 and len(r) == 13
    poe(d, 0, 0x669, b"\xcd" + w(0x2000 + ar), bytes.fromhex("CDA85C"))

def menu(d):
    c = lambda t: cod(d, t); R = 0x2000
    tx = lambda *l: b"\xfe".join(w(e) + c(t) for e, t in l) + b"\xff"
    s = b""
    for ref, t in ((0x15A1, tx((0x3805, "Galious Enhanced V1.04 BR"), (0x3863, "Idioma"), (0x38A3, "Frequência VDP"), (0x38E3, "PSG duplo"), (0x3923, "Chip de música"))),
                   (0x15AC, tx((0x3963, "CPU turbo"), (0x39A3, "Joymega"), (0x39E3, "Cartucho 2"))),
                   (0x15B7, tx((0x3A63, "[Aperte espaço para jogar]")))):
        poe(d, 18, ref, w(R + 0x187C + len(s))); s += t
    sn = [(0x38FB, "NÃO"), (0x38FB, "SIM")]; em = lambda e: [(e, t) for _, t in sn]
    listas = [[(0x3875, "  JAPONÊS"), (0x3875, "   INGLÊS"), (0x3875, "PORTUGUÊS")], [(0x38B9, "60 HZ"), (0x38B9, "50 HZ")], sn,
              [(0x393B, "PSG"), (0x393B, "SCC")], em(0x397B), em(0x39BB), [(0x39F4, "    NENHUM"), (0x39F4, "KNIGHTMARE"), (0x39F4, "     QBERT")]]
    # duas áreas livres, antes e depois da tabela das sete listas (0x1923)
    areas = [[0x1931, 0x19D9, b""], [0x187C, 0x1923, s]]
    for i, l in ((i, listas[i]) for i in (6, 0, 1, 2, 3, 4, 5)):
        tam = sum(len(tx(x)) + 2 for x in l); ar = next(r for r in areas if r[0] + len(r[2]) + tam <= r[1])
        p0 = ar[0] + len(ar[2]); p = p0 + 2 * len(l); cab = corpo = b""
        for x in l: cab += w(R + p + len(corpo)); corpo += tx(x)
        poe(d, 18, 0x1923 + 2 * i, w(R + p0)); ar[2] += cab + corpo
    for a, z, b in areas: assert len(b) <= z - a; poe(d, 18, a, b.ljust(z - a, b"\xff"))

def iguala_crc(d, alvo):
    """Os 4 últimos bytes, sem uso, dão o CRC32 da original, que o MiSTer reconhece."""
    t0 = []
    for i in range(256):
        c = i
        for _ in range(8): c = c >> 1 ^ (0xEDB88320 if c & 1 else 0)
        t0.append(c)
    alto = {c >> 24: i for i, c in enumerate(t0)}; c = alvo ^ 0xFFFFFFFF
    for _ in range(4): i = alto[c >> 24]; c = (c ^ t0[i]) << 8 & 0xFFFFFFFF | i
    assert d[-64:] == bytes(64)
    d[-4:] = (c ^ zlib.crc32(d[:-4]) ^ 0xFFFFFFFF).to_bytes(4, "little"); assert zlib.crc32(d) == alvo

if __name__ == "__main__":
    e = open(sys.argv[1], "rb").read()
    if hashlib.sha256(e).hexdigest() != SHA: sys.exit("Esta não é a Enhanced English v1.04 (sha256 diferente).")
    d = bytearray(e)
    fonte(d); historias(d); itens_e_falas(d); rotulos(d); deuses(d); fim_de_jogo(d); menu(d)
    poe(d, 0, 0x1B, bytes((BR + 1,)), b"\0")      # idioma inicial do menu
    iguala_crc(d, zlib.crc32(e)); assert len(d) == len(e)
    open(sys.argv[2], "wb").write(d); print(hashlib.sha256(d).hexdigest())
