# Webern Passacaglia 3D & Audio

Visualização 3D interativa em Python (`matplotlib`), animação de cursor e síntese de áudio (`.wav`) unindo a série harmônica pitagórica, a polaridade cromática de Goethe e a *Passacaglia, Op. 1* de Anton Webern.

Interactive 3D visualization in Python (`matplotlib`), animated cursor, and audio synthesis (`.wav`) combining the Pythagorean harmonic series, Goethe's color polarity, and Anton Webern's *Passacaglia, Op. 1*.

---

## Português

### Visão geral
Este projeto explora correspondências estruturais entre acústica, cor e contraponto:
- **Série harmônica pitagórica:** relações intervalares e frequências de referência.
- **Teoria das cores de Goethe:** mapeamento cromático por polaridade e contraste.
- **Passacaglia, Op. 1 (Anton Webern):** trajetória temporal e vertical do cursor 3D sincronizada com a geração de áudio.

### Arquivos principais
- `Webern_passacaglia_3d_audio.py` — script principal (visualização 3D, animação e síntese de áudio).
- `executar.sh` — atalho de execução no macOS (`zsh`), reproduzindo o `.wav` em paralelo à janela/animação.
- `.gitignore` — ignora caches e arquivos pesados gerados localmente.

### Execução
```bash
python3 -m pip install matplotlib pillow
python3 Webern_passacaglia_3d_audio.py
