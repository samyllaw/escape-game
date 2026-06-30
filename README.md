# Samy's Escape Game — Final

Demo de jogo 2D em Python com Pygame, visual pixel art e paleta azul + rosa.

## Ajustes finais

- Tela inicial mais limpa
- Remoção dos quadrados/planetas decorativos do fundo
- Asteroides com queda aleatória, velocidades variadas e deslocamento lateral
- Fonte configurada para usar **Jersey 15**, quando instalada no computador
- Tiro com a tecla ESPAÇO
- Meteoros destrutíveis
- Dash com SHIFT
- Pause com P
- Vidas representadas por gatinhos
- Partículas
- High Score salvo localmente
- Boss final
- Som ao pressionar ENTER
- Música durante o gameplay

## Fonte

A fonte configurada no código é **Jersey 15**.

Para usar exatamente essa fonte, instale-a no computador antes de rodar o jogo:

https://fonts.google.com/specimen/Jersey+15

Observação: o arquivo da fonte não está incluído no projeto. O código tenta encontrar a fonte instalada no sistema; se ela não existir, usa uma fonte pixel/monospace similar como fallback.

## Controles

- SETAS ou WASD: mover a nave
- ESPAÇO: atirar
- SHIFT: dash/impulso
- P: pausar/continuar
- ENTER: iniciar/reiniciar
- ESC: voltar ao menu/sair

## Como rodar no Mac

Dentro da pasta do projeto, execute:

```bash
python3 -m pip install pygame
python3 main.py
```

## Como gerar executável no Windows

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name SamysEscapeGame main.py
```

Ou execute:

```bash
build_exe_windows.bat
```

## Áudio

O jogo inclui arquivos de áudio gerados para o projeto:

- `assets/start.wav`: som ao iniciar/reiniciar com ENTER
- `assets/music.wav`: música retrô em loop durante o jogo



## Gerar `.exe` sem ter Windows

Este projeto já inclui um workflow do GitHub Actions para gerar o executável de Windows automaticamente.

### Passos

1. Crie um repositório no GitHub.
2. Envie todos os arquivos deste projeto para o repositório.
3. No GitHub, abra a aba **Actions**.
4. Selecione **Build Windows EXE**.
5. Clique em **Run workflow**.
6. Aguarde finalizar.
7. Baixe o arquivo em **Artifacts** chamado `SamysEscapeGame_Windows`.

O ZIP baixado terá o arquivo:

```text
SamysEscapeGame.exe
```

Esse é o arquivo final para Windows.
