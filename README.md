# Knightmare II: The Maze of Galious (MSX): tradução não oficial para português do Brasil

Tradução de fãs de **Knightmare II: The Maze of Galious** (Konami, 1987, MSX), com acentos e cedilha. Parte da ROM original e mantém os gráficos e o som de 1987.

Há também uma tradução da versão **Enhanced** para MSX2, feita por outros fãs. Veja a [seção dela](#versão-enhanced-msx2).

> **Status: beta 2.** Todos os textos estão traduzidos, mas o jogo ainda não foi jogado inteiro em português. Se você jogar, [relate o que encontrar](../../issues/new/choose).

## O que foi traduzido

- Falas dos deuses e das lojas
- História de abertura, epílogo e créditos
- Tela da senha
- Tela de título, avisos e rótulos

O português aparece tanto em MSX japonês quanto em ocidental.

Continuam como no original o logotipo do título e as palavras que o jogador digita: os nomes dos chefes, ZEUS e UMBRELLA.

## O que você precisa

Um arquivo da ROM original (RC-749), feito a partir do seu próprio cartucho. **Este repositório não contém o jogo**, e pedidos de ROM serão fechados.

| | Tamanho | SHA-256 |
|---|---|---|
| ROM original | 131.072 bytes | `420c42c18006eb5dbb25efa5b83e340d740824c15a714929a945c0db51f97280` |
| ROM em português (beta 2) | 131.072 bytes | `0e8fae1546cd2a758f6752aba7451b22e92780e62ca2494d039ab43266beebda` |

Este patch não serve para ROMs modificadas. A versão Enhanced tem um [patch próprio](#versão-enhanced-msx2).

## Como aplicar

1. Baixe [`patch/KM2-ptbr-beta2.bps`](patch/KM2-ptbr-beta2.bps).
2. Abra o [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) no navegador ou o Floating IPS (Flips) no computador. O Lunar IPS não abre arquivos BPS.
3. Escolha a ROM original e o patch, e salve o resultado com outro nome.

Se o programa avisar que a ROM não confere, compare o SHA-256 dela com o da tabela.

## Como jogar

**openMSX e blueMSX:** abra a ROM nova como cartucho e escolha o mapper **Konami** (sem SCC).

**MiSTer FPGA (core MSX):** copie a ROM nova para a pasta de jogos do core e use as mesmas opções da original.

**Cartucho flash:** use as mesmas opções da ROM original. O tamanho e o mapper não mudaram.

O CRC32 da ROM em português é igual ao da original (`FE23D253`). Isso é proposital, porque o MiSTer usa esse número para reconhecer o jogo. Para distinguir as duas, use o SHA-256.

## O que já foi conferido

| Parte | Situação |
|---|---|
| Falas, história, epílogo, créditos, senha, título e avisos | Vistos no openMSX, indo direto para cada tela |
| Senha verdadeira, anotada e digitada depois | Ainda não testada |
| Partida do começo ao fim | Ainda não feita |
| MiSTer FPGA | Testado e funcionando, sem ir até o fim do jogo |
| **MSX real e cartucho flash** | **Ainda sem teste registrado** |

## Versão Enhanced (MSX2)

A Enhanced v1.04 é uma versão melhorada por fãs, com gráficos de MSX2, música para o chip SCC e descrições dos itens. O patch dela é outro, e o estado também: **beta 1**.

| | Tamanho | SHA-256 |
|---|---|---|
| Enhanced English v1.04 | 524.288 bytes | `cdeaa916d198a3ca9891076eb79e05709876fa7ce18dcd929e76f1cf25403f53` |
| Enhanced em português (beta 1) | 524.288 bytes | `ce2388855a6783744bd9f6ad1be206c0a57ba8f24d6958cf8e0be1fbc54fa3ac` |

1. Baixe [`patch/KM2-Enhanced-ptbr-beta1.bps`](patch/KM2-Enhanced-ptbr-beta1.bps).
2. Aplique na ROM Enhanced English v1.04, do mesmo jeito explicado acima.
3. No emulador, escolha um MSX2 e o mapper **Konami SCC**. O CRC32 também é igual ao da original (`60731B3E`).

O português ocupa o lugar do espanhol e já vem escolhido no menu de abertura. O inglês e o japonês continuam disponíveis.

A tradução foi testada no MiSTer. No openMSX, foram vistas as telas principais e parte das descrições dos itens. Ainda não há teste registrado de partida completa, senha real, aviso "Retomei o mundo", MSX real e cartucho flash.

## Encontrou um erro?

[Abra um relato](../../issues/new/choose) se vir erro de português, texto cortado ou travamento. Mande uma foto da tela e diga em que parte do jogo estava. Para propor a correção você mesmo, leia o [CONTRIBUTING.md](CONTRIBUTING.md).

## Créditos e aviso legal

**Projeto e curadoria:** Rafael "Riris" Barbosa ([@HeresAChallenger](https://github.com/HeresAChallenger)).

**Coautoria:** Claude (Anthropic), que fez a maior parte do trabalho técnico e da tradução.

**Agradecimentos:** [antxiko/MazeOfGalious-disassembly](https://github.com/antxiko/MazeOfGalious-disassembly), estudo comentado do código do jogo que mostrou onde ficam os textos e a fonte.

**Versão Enhanced, segundo os créditos dela:** programação de Víctor Martínez e David Madurga, gráficos de Toni Gálvez, música SCC de Jan van Valburg, retradução de 232 Translations, vozes de WYZ, ARTRAG e Todojingles, rotinas de vsync e Joymega de FRS. Esta tradução não é oficial deles.

Knightmare II pertence à Konami. Este é um projeto de fãs, gratuito, sem fins comerciais e sem vínculo com a Konami nem apoio dela.

As ferramentas têm [licença MIT](LICENSE). A licença não cobre o jogo, nem a tradução dos textos dele.
