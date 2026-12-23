# Knightmare II: The Maze of Galious (MSX, Konami, 1987) em português: notas técnicas

Pesquisa de 2026-12-23 em fontes públicas.

Fontes:
- https://github.com/antxiko/MazeOfGalious-disassembly (só consulta; não montar a ROM a partir dela)
- https://github.com/MiSTer-devel/MSX_MiSTer (mapper e base de CRC)
- softwaredb.xml do openMSX (versões conhecidas)

## ROM
- RC-749, MSX1, 128 KB, 16 bancos de 8 KB, mapper Konami sem SCC.
- sha256 usado pelo estudo: 420c42c18006eb5dbb25efa5b83e340d740824c15a714929a945c0db51f97280
- sha1 da versão "GoodMSX" no openMSX: 4d51d3c5036311392b173a576bc7d91dc9fed6cb
- Uma só ROM com os dois idiomas: p02:94EF soma 0x20 ao número da mensagem se os 4 bits baixos de 0x002B não são 0.
  A tela da senha usa o nibble alto de 0x002B (p02:98FA, 991C, 9933). Em máquina japonesa (FS-A1GT) sai katakana.

## Textos na ROM original (letra A = 0x0B, algarismo 0 = 0x01, espaço = 0)
- Mensagens das salas: 52 ponteiros em p15:B09E, textos em B106-B7C0 (1.722 bytes, japonês + inglês).
  Formato: [destino na cópia da tela, 2 bytes], letras, 0xFE nova linha, 0xFF fim.
- História p15:AE28 (630 bytes) e epílogo com créditos p15:A84A (1.502 bytes), só em inglês.
  [coluna][largura][letras], cada linha gravada duas vezes (metade de cima e de baixo).
- Tela da senha: p09:BEBD-BFE9 (300 bytes, japonês + inglês).
- Rótulos (VIT, EXP, GAME OVER, F5 CONTINUE, WORLD, CASTLE...): p01:7CAE-7D82 e 7ECF.
- Não traduzir: nomes dos chefes digitados (p09:BB6E, p02:9B55), ZEUS e UMBRELLA. São comparados letra a letra.
- Os itens não têm nome no jogo, só desenho.

## Fonte e espaço
- Fonte só de maiúsculas, 8x8 (0x9AD3 e 0x9B24, banco 14), carregada por p00:5E11. O texto que rola usa letra de duas meias filas.
- A tradução cabe nos 128 KB originais.

## MiSTer
- Acima de 64 KB o CRC32 precisa estar em vampier.db. Usar `iguala_crc()` (monta.py).

## Beta 1 (2026-12-23)
- CRC32 da japonesa: FE23D253, presente em vampier.db (tipo 52).
- `monta.py ROM_JP SAIDA.rom`, com `mensagens.txt`, `historia.txt`, `epilogo.txt` e `fonte.py`. 128 KB, mesmo CRC32 (4 últimos bytes do banco 15).
- Os ponteiros japoneses e ingleses apontam para o mesmo texto em português. Sobram 908 bytes no banco 15.
- Acentos: caracteres 0xBA-0xC5, no lugar do katakana (p14:9BEC). O katakana não é mais usado.
- Texto que rola: 42 letras em vez de 35 (p01:6B8A). Rotina nova em p03:BF93 põe Ó Ê Í Ç Á É Ã nos códigos 0x49-0x55; só essas 7 existem ali.
  Cada letra só pode ter 8 linhas: mais que isso, a sobra dá a volta e aparece embaixo durante a rolagem.
- O número do mundo é escrito logo depois da lista do rótulo; em p03:BF0B ele cai na posição 20 da frase.
- Testes: telas forçadas no openMSX e conferidas pela VRAM.
- Testado no MiSTer, sem ir até o fim. Não testado: partida completa, senha real digitada até o fim.

## Beta 2
- "APERTE ESPAÇO" no título. A letra do título é outra (A = 0x21): o Ç ocupa o caractere 0x12 (algarismo 2, sem uso ali).
  Quem o carrega é uma rotina no banco 14, logo depois dos acentos, chamada no fim de p00:5E34.

## Versão Enhanced v1.04, beta 1
- Mapper Konami SCC (0x5000, 0x7000, 0x9000, 0xB000). Banco 18 roda na RAM, em 0x2000. Idioma em 0x002B: 0 japonês, 1 inglês, 2 espanhol (agora português). ROM 0x1B: idioma inicial + 1.
- Fonte: banco 22, comprimida (RLE da Konami); a cópia com acentos fica no banco 12, que era vazio. Tabela código -> desenho em 18:0751.
- Textos: história e epílogo no banco 11; itens e falas nos bancos 62 e 63 (três idiomas seguidos, separados por FF); rótulos no banco 1; menu em 18:187C.
- História e epílogo: a linha 6 precisa ficar vazia, senão aparece cortada na rolagem (volta da VRAM).
- GAME OVER e nomes dos deuses eram comuns aos idiomas: há duas rotinas pequenas na tabela de letras (códigos 0A e A5).
- Tamanho livre: 2.556 bytes nos bancos 62 e 63, 3 no epílogo, 75 na história.
