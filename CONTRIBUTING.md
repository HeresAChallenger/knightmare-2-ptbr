# Como contribuir

## Relatar um erro

Use um dos [formulários](../../issues/new/choose). Um erro por relato facilita a correção.

**Não envie ROMs, links para ROMs nem o texto japonês extraído do jogo**, em relatos ou em pull requests. Capturas de tela podem.

## Corrigir um texto

Os textos em português ficam em `ferramentas/`:

- `mensagens.txt`: falas dos deuses e das lojas. `/` muda de linha; cada linha tem até 20 letras.
- `historia.txt` e `epilogo.txt`: textos que rolam na abertura e no final. Cada linha tem até 28 letras e só aceita os acentos Ó, Ê, Í, Ç, Á, É e Ã.
- `monta.py`: rótulos curtos, como MUNDO e FIM DE JOGO, e a tela da senha.

A fonte do jogo só tem maiúsculas. Não altere o número no começo das falas nem marcas como `{F}`, `@10` e `!255`. Edite o arquivo e abra um pull request.

Os textos da versão Enhanced ficam em `ferramentas/enhanced/`: `falas.txt`, `itens.txt`, `historia.txt` e `epilogo.txt`. Ali, falas têm até 30 letras por linha e quatro linhas.

## Gerar a ROM e o patch

Com Python 3 e a sua ROM japonesa original:

```sh
cd ferramentas
python3 monta.py original.rom saida.rom
python3 bps.py original.rom saida.rom novo.bps
```

Para a versão Enhanced, use `python3 enhanced/monta_enhanced.py enhanced.rom saida.rom`.

O `monta.py` para com um erro se um texto usar letra que não existe na fonte ou não couber no espaço. Os detalhes estão em [docs/notas-tecnicas.md](docs/notas-tecnicas.md).
