#!/usr/bin/env python3
"""Knightmare II: The Maze of Galious (MSX, RC-749) em português.
Uso: monta.py ROM_JAPONESA SAIDA.rom   (128 KB, mesmo mapper e mesmo CRC32 da original)"""
import hashlib, os, sys, zlib
from fonte import ORDEM, letra
AQUI = os.path.dirname(os.path.abspath(__file__))
BANCOS_1_2_3 = 0x416C
JANELA = {0: 0x4000, 1: 0x6000, 2: 0x8000, 3: 0xA000, 9: 0xA000, 14: 0x8000, 15: 0xA000}
SHA = "420c42c18006eb5dbb25efa5b83e340d740824c15a714929a945c0db51f97280"

def off(b, a): return b * 0x2000 + a - JANELA[b]
def poe(d, b, a, novo, antes=None):
    o = off(b, a)
    if antes is not None: assert bytes(d[o:o + len(antes)]) == bytes(antes), (b, hex(a), d[o:o + len(antes)].hex())
    d[o:o + len(novo)] = novo
def w(x): return bytes((x & 255, x >> 8))
def linhas(n): return [l.rstrip("\n") for l in open(os.path.join(AQUI, n), encoding="utf-8") if l[0] != "#" and l.strip()]

# --- códigos das letras
SALA = {c: 0xBA + i for i, c in enumerate(ORDEM)}
SALA.update({chr(65 + i): 0x0B + i for i in range(26)}); SALA.update({str(i): 1 + i for i in range(10)})
SALA.update({" ": 0, "!": 0x27, "x": 0x26, "?": 0x29, ".": 0x2A, ",": 0x2B})
def sala(t):
    for k, v in ("{F}", (0x54, 0x55)), ("{M}", (0x56, 0x57)), ("{C}", (0x58, 0x59)): t = t.replace(k, "".join(chr(0xE000 + x) for x in v))
    return bytes(ord(c) - 0xE000 if ord(c) >= 0xE000 else SALA[c] for c in t)
CEDILHA = 0x12    # na tela de título, o algarismo 2 não é usado: vira Ç
def titulo(t): return bytes(0 if c == " " else CEDILHA if c == "Ç" else ord(c) - 65 + 0x21 for c in t)
ROLA = {chr(65 + i): 0x0B + 2 * i for i in range(26)}
ROLA.update({".": 0x3F, ",": 0x41, "©": 0x43, "'": 0x45, "1": 3, "7": 5, "8": 7, "9": 9, " ": 0})
ROLA.update({c: 0x49 + 2 * i for i, c in enumerate(ORDEM[:7])})

def rolagem(nome):
    s = bytearray()
    for l in linhas(nome):
        if l[0] == "@": s += b"\xfe" * int(l[1:])
        elif l[0] == "!": s += bytes((0xFD, int(l[1:])))
        elif l == "$": s.append(0xFB)
        else:
            t = l.lstrip("="); assert len(t) <= 28, (nome, l)
            col = 2 if l[0] == "=" else (32 - len(t)) // 2
            for meia in 0, 1: s += bytes((col, len(t))) + bytes(max(ROLA[c] - meia, 0) for c in t)
    return bytes(s) + b"\xff"

def banco15(d):
    ini, tab, fim = 0xA84A, 0xB09E, 0xB7C0
    livres = [[ini, tab], [0xB106, fim]]
    def aloca(b):
        for z in livres:
            if z[1] - z[0] >= len(b):
                a = z[0]; z[0] += len(b); poe(d, 15, a, b); return a
        raise SystemExit("banco 15 cheio")
    d[off(15, ini):off(15, tab)] = b"\xff" * (tab - ini); d[off(15, 0xB106):off(15, fim)] = b"\xff" * (fim - 0xB106)
    ep, hi = aloca(rolagem("epilogo.txt")), aloca(rolagem("historia.txt"))
    poe(d, 1, 0x6ACA, b"\x21" + w(ep), b"\x21\x4a\xa8"); poe(d, 1, 0x6AC5, b"\x21" + w(hi), b"\x21\x28\xae")
    tabela = {}
    for l in linhas("mensagens.txt"):
        n, t = l.split("|"); n = int(n); ls = t.split("/")
        assert len(ls) <= {2: 4, 12: 4, 5: 2}.get(n, 5) and all(len(sala(x)) <= 20 for x in ls), l
        lin, col = (5, (32 - len(t)) // 2) if n >= 24 else (13, 9) if n == 13 else (12, 6) if n == 15 else (9, 6)
        tabela[n] = aloca(w(0xED00 + 32 * lin + col) + b"\xfe".join(map(sala, ls)) + b"\xff")
    for n in range(20, 24): tabela[n] = tabela[24]
    for n in 30, 31: tabela[n] = tabela[0]
    for n in range(20): tabela[n + 32] = tabela[n]             # japonês e inglês apontam para o português
    poe(d, 15, tab, b"".join(w(tabela[n]) for n in range(52)))
    return sum(z[1] - z[0] for z in livres)

def senha(d):
    a, fim = 0xBEBD, 0xC000
    d[off(9, a):off(9, fim)] = b"\xff" * (fim - a)
    T = [(0x3887, ["DIGITE O CÓDIGO", "SECRETO E APERTE", "RETURN."], 0x98FA, 0x98FF, 0xBEBD, 0xBF3C),
         (0x3A47, ["CÓDIGO ERRADO."], 0x991C, 0x9921, 0xBEE3, 0xBF6C),
         (0x39C7, ["MINHA MEMÓRIA VOLTOU!", "DERROTE GALIOUS E", "SALVE PAMPERSE O", "QUANTO ANTES! VÁ!"], 0x9933, 0x9938, 0xBEF6, 0xBF86)]
    for dest, ls, p1, p2, v1, v2 in T:
        b = sala(ls[0])
        for i, l in enumerate(ls[1:], 1): b += b"\xfe" + w(dest + 32 * i) + sala(l)
        b += b"\xff"; assert a + len(b) <= fim
        poe(d, 9, a, b)
        poe(d, 2, p1, b"\x11" + w(a), b"\x11" + w(v1)); poe(d, 2, p2, b"\x11" + w(a), b"\x11" + w(v2))
        a += len(b)

def rotulos(d):
    poe(d, 1, 0x7CB9, sala("AFRODITE "), sala("APHRODITE"))
    L = {  # nome: (destino, bytes, [endereços de ld de], valor antigo)
        "caiu_a": (0x390A, sala("AFRODITE CAIU"), [(0, 0x453C)], 0x7CF6),
        "caiu_p": (0x390A, sala("POPOLON CAIU"), [(0, 0x4541)], 0x7D06),
        "mundo": (0x39AD, sala("MUNDO "), [(0, 0x45AF)], 0x7D14),
        "castelo": (0x39AC, sala("CASTELO") + b"\x28", [(0, 0x472A)], 0x7D1D),
        "castelo_topo": (0x3863, sala("CASTELO "), [(0, 0x45A9), (0, 0x4713), (0, 0x51AA)], 0x7D28),
        "mundo_topo": (0x3863, sala("MUNDO "), [(0, 0x51AF)], 0x7D33),
        "titulo": (0x39EA, bytes(d[off(1, 0x7D53):off(1, 0x7D5F)]) + b"\xfe" + w(0x3A29) + titulo("APERTE ESPAÇO "), [(1, 0x622F)], 0x7D51),
        "inicio": (0x3A29, titulo(" INICIAR JOGO "), [(0, 0x43FB)], 0x7D71),
        "continuar": (0x39AA, sala("F5 CONTINUAR"), [(0, 0x4590), (1, 0x7E9A)], 0x7ECF),
    }
    fim_jogo = w(0x394B) + sala("FIM DE JOGO") + b"\xff"
    poe(d, 0, 0x4586, b"\x11" + w(0x7ECF), b"\x11" + w(0x7D44)); assert len(fim_jogo) == 14
    a = 0x7CF6; d[off(1, a):off(1, 0x7D82)] = b"\xff" * (0x7D82 - a)
    for dest, t, refs, velho in L.values():
        b = w(dest) + t + b"\xff"; assert a + len(b) <= 0x7D82, hex(a + len(b))
        poe(d, 1, a, b)
        for bk, r in refs: poe(d, bk, r, b"\x11" + w(a), b"\x11" + w(velho))
        a += len(b)
    poe(d, 1, 0x7ECF, fim_jogo)
    m = (sala("    RETOMEI O MUNDO  ") + b"\x28").ljust(29, b"\0"); assert len(m) == 29 and m[20] == 0
    poe(d, 3, 0xBF0B, m, b"\0\x13\0\x12")

def fonte(d):
    """Troca o katakana (banco 14, 0x9BEC) pelas letras acentuadas e leva 7 delas ao texto que rola."""
    g = b"".join(map(letra, ORDEM)); poe(d, 14, 0x9BEC, bytes((0x80 + len(g),)) + g + b"\0")
    cod = bytes.fromhex(
        "CD955E"            # call caracteres_25d0: os acentos na VRAM
        "21D025" "1100E8" "013800" "CD5900"   # 7 letras da VRAM para E800
        "214822" "1100E8" "0607"              # caractere 49h
        "C5E5D5" "010800" "CDD85B"            # laço: 8 bytes nos três terços
        "D1" "210800" "19" "EB"               # letra seguinte
        "E1" "011000" "09" "C1" "10E9"        # caractere + 2
        "211020" "C3B56A")                    # segue como no original
    assert len(cod) <= 93
    poe(d, 3, 0xBF93, cod, b"\xff" * len(cod))
    poe(d, 1, 0x6AB2, bytes.fromhex("C393BF"), bytes.fromhex("211020"))
    poe(d, 1, 0x6B8A, b"\x06\x2A", b"\x06\x23"); poe(d, 1, 0x6B9F, b"\x01\xA0\x02", b"\x01\x30\x02")

def cedilha_no_titulo(d):
    """Rotina no espaço que o katakana deixou no banco 14 (já visível nesse momento em 0x8000)."""
    a, fim = 0x9BEC + 98, 0x9D90
    g = bytes((0x88,)) + letra("Ç") + b"\0"
    cod = b"\x11" + w(a + 12) + b"\x21" + w(0x2000 + 8 * CEDILHA) + bytes.fromhex("CDFC5B") + b"\xc3" + w(BANCOS_1_2_3)
    assert len(cod) == 12 and a + 12 + len(g) <= fim
    poe(d, 14, a, cod + g)
    poe(d, 0, 0x5E69, b"\xc3" + w(a), b"\xc3" + w(BANCOS_1_2_3))

def iguala_crc(d, alvo):
    """4 últimos bytes (sem uso) para dar o CRC32 da original, que o MiSTer reconhece."""
    t0 = []
    for i in range(256):
        c = i
        for _ in range(8): c = c >> 1 ^ (0xEDB88320 if c & 1 else 0)
        t0.append(c)
    alto = {c >> 24: i for i, c in enumerate(t0)}; c = alvo ^ 0xFFFFFFFF
    for _ in range(4): i = alto[c >> 24]; c = (c ^ t0[i]) << 8 & 0xFFFFFFFF | i
    assert d[-54:] == b"\xff" * 54
    d[-4:] = (c ^ zlib.crc32(d[:-4]) ^ 0xFFFFFFFF).to_bytes(4, "little"); assert zlib.crc32(d) == alvo

if __name__ == "__main__":
    jp = open(sys.argv[1], "rb").read()
    if hashlib.sha256(jp).hexdigest() != SHA: sys.exit("Esta não é a ROM japonesa original (sha256 diferente).")
    d = bytearray(jp)
    sobra = banco15(d); senha(d); rotulos(d); fonte(d); cedilha_no_titulo(d); iguala_crc(d, zlib.crc32(jp))
    assert len(d) == len(jp)
    open(sys.argv[2], "wb").write(d)
    print("ok; livres no banco 15:", sobra, "| bytes diferentes:", sum(a != b for a, b in zip(d, jp)))
