import wave
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

# 1. Parâmetros base da Passacaglia Op. 1 (referência em Ré / D3 ~ 146.83 Hz)
FREQ_BASE = 146.832
N_VERTICES = 8
N_VARIACOES = 6        # Eixo Z: variações / tempo
DURACAO_NOTA = 0.45    # Segundos por nota no WAV (sincroniza o cursor 3D)
SAMPLE_RATE = 44100

notas_webern = [
    "D (Ré)", "C# (Dó#)", "Bb (Sib)", "A (Lá)",
    "G (Sol)", "F (Fá)", "E (Mi)", "D' (Ré8)"
]

razoes_pitagoricas = np.array([
    1.0,       # 1:1
    16 / 9,    # tensão cromática
    128 / 81,  # 6ª menor pitagórica
    3 / 2,     # 5ª justa
    4 / 3,     # 4ª justa
    32 / 27,   # 3ª menor pitagórica
    9 / 8,     # 2ª maior
    2.0        # 2:1
])

# Polaridade cromática de Goethe (Luz/Amarelo <-> Sombra/Azul)
cores_goethe = [
    "#FFE600", "#FF7F00", "#D9003B", "#7A008A",
    "#0047AB", "#008B8B", "#2E8B57", "#C0D725"
]

angulos = np.linspace(0, 2 * np.pi, N_VERTICES, endpoint=False)


def construir_malha_3d():
    """Gera coordenadas (x, y, z) dos octógonos modulados por variação (Z)."""
    xs, ys, zs, cores, freqs, camadas = [], [], [], [], [], []

    for v in range(N_VARIACOES):
        fator_variacao = 0.75 + 0.12 * np.sin(v * 0.9)
        rotacao_z = v * (np.pi / 32.0)
        raios = (0.45 + (razoes_pitagoricas / razoes_pitagoricas.max()) * 1.1) * fator_variacao

        ang_v = angulos + rotacao_z
        x_v = raios * np.cos(ang_v)
        y_v = raios * np.sin(ang_v)
        z_v = np.full(N_VERTICES, float(v))

        camadas.append((x_v, y_v, z_v))

        for i in range(N_VERTICES):
            xs.append(x_v[i])
            ys.append(y_v[i])
            zs.append(z_v[i])
            cores.append(cores_goethe[i])
            freqs.append(FREQ_BASE * razoes_pitagoricas[i] * (1.0 + 0.02 * v))

    return (
        np.array(xs),
        np.array(ys),
        np.array(zs),
        cores,
        np.array(freqs),
        camadas,
    )


def sintetizar_audio_wav(
    caminho_saida="passacaglia_pitagoras.wav",
    duracao_nota=DURACAO_NOTA,
    sr=SAMPLE_RATE,
):
    """Gera um WAV com o ciclo de 8 notas pitagóricas repetido nas variações."""
    audio_total = []
    n_amostras = int(sr * duracao_nota)
    t = np.linspace(0, duracao_nota, n_amostras, endpoint=False)
    env = np.sin(np.pi * np.linspace(0, 1, n_amostras)) ** 0.6

    for v in range(N_VARIACOES):
        desloc_var = 1.0 + 0.02 * v
        for razao in razoes_pitagoricas:
            freq = FREQ_BASE * razao * desloc_var
            onda = 0.7 * np.sin(2 * np.pi * freq * t) + 0.2 * np.sin(2 * np.pi * (2 * freq) * t)
            audio_total.append(onda * env)

    sinal = np.concatenate(audio_total)
    sinal = np.clip(sinal / np.max(np.abs(sinal)) * 0.85, -1.0, 1.0)
    pcm = (sinal * 32767).astype(np.int16)

    with wave.open(caminho_saida, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    return caminho_saida


def montar_cena_3d(xs, ys, zs, cores, freqs, camadas):
    """Monta a mandala octogonal 3D e inicializa o marcador e o rastro do cursor."""
    plt.style.use("dark_background")
    fig = plt.figure(figsize=(10.5, 8.8))
    fig.patch.set_facecolor("#0B0C10")

    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor("#0B0C10")

    # Malha base (vértices, octógonos, diagonais e eixos verticais)
    ax.scatter(xs, ys, zs, c=cores, s=65, edgecolors="white", linewidths=0.5, alpha=0.45, depthshade=True)

    for x_v, y_v, z_v in camadas:
        x_f = np.append(x_v, x_v[0])
        y_f = np.append(y_v, y_v[0])
        z_f = np.append(z_v, z_v[0])
        ax.plot(x_f, y_f, z_f, color="#EAECEE", linewidth=1.2, alpha=0.45)

        for i in range(N_VERTICES):
            for passo in (3, 5):
                j = (i + passo) % N_VERTICES
                ax.plot(
                    [x_v[i], x_v[j]], [y_v[i], y_v[j]], [z_v[i], z_v[j]],
                    color=cores_goethe[i], linewidth=0.7, alpha=0.16
                )

    for i in range(N_VERTICES):
        ax.plot(
            [c[0][i] for c in camadas],
            [c[1][i] for c in camadas],
            [c[2][i] for c in camadas],
            linestyle=":", linewidth=1.1, color=cores_goethe[i], alpha=0.45
        )

    # Marcador ativo (salta de vértice em vértice e sobe no eixo Z)
    cursor = ax.scatter(
        [xs[0]], [ys[0]], [zs[0]],
        s=280, c=[cores[0]], edgecolors="#FFFFFF", linewidths=2.2, depthshade=False, zorder=10
    )
    # Rastro recente da leitura
    rastro, = ax.plot([xs[0]], [ys[0]], [zs[0]], color="#FFFFFF", linewidth=2.6, alpha=0.9)

    titulo = ax.set_title("", color="#EAECEE", fontsize=12, fontweight="bold", pad=16)
    ax.set_xlabel("X (Harmônico)", color="#BDC3C7")
    ax.set_ylabel("Y (Harmônico)", color="#BDC3C7")
    ax.set_zlabel("Variação / Tempo (Z)", color="#BDC3C7")
    ax.view_init(elev=24, azim=-52)

    total_passos = len(xs)
    janela_rastro = N_VERTICES * 2

    def atualizar(passo):
        idx = passo % total_passos
        v = idx // N_VERTICES
        n = idx % N_VERTICES
        tempo_s = passo * DURACAO_NOTA

        # Atualiza posição e cor do marcador 3D
        cursor._offsets3d = (np.array([xs[idx]]), np.array([ys[idx]]), np.array([zs[idx]]))
        cursor.set_facecolor(cores[idx])

        # Atualiza rastro acumulando até o passo atual
        inicio = max(0, idx - janela_rastro)
        rastro.set_data_3d(xs[inicio:idx + 1], ys[inicio:idx + 1], zs[inicio:idx + 1])
        rastro.set_color(cores[idx])

        # Rotação sutil da câmera acompanhando a subida no eixo Z
        ax.view_init(elev=24 + 5 * np.sin(2 * np.pi * idx / total_passos), azim=-52 + idx * 1.4)

        titulo.set_text(
            f"Passacaglia Op. 1 — Var {v + 1}/{N_VARIACOES} | "
            f"{notas_webern[n]} ({razoes_pitagoricas[n]:.2f}x, {freqs[idx]:.1f} Hz) | t={tempo_s:.1f}s"
        )
        return cursor, rastro, titulo

    intervalo_ms = int(DURACAO_NOTA * 1000)
    anim = FuncAnimation(fig, atualizar, frames=total_passos, interval=intervalo_ms, blit=False)
    return fig, ax, anim, total_passos, intervalo_ms


def exportar_gif_cursor(anim, total_passos, intervalo_ms, caminho_gif="webern_passacaglia_cursor.gif"):
    """Salva uma passagem completa do cursor 3D em GIF."""
    fps = max(1, round(1000 / intervalo_ms))
    anim.save(caminho_gif, writer=PillowWriter(fps=fps), dpi=120)
    print(f"Animação do cursor salva em: {caminho_gif} ({total_passos} passos)")


if __name__ == "__main__":
    xs, ys, zs, cores, freqs, camadas = construir_malha_3d()
    wav_path = sintetizar_audio_wav()
    print(f"Áudio sincronizado salvo em: {wav_path}")

    fig, ax, anim, total_passos, intervalo_ms = montar_cena_3d(xs, ys, zs, cores, freqs, camadas)
    exportar_gif_cursor(anim, total_passos, intervalo_ms)

    plt.tight_layout()
    plt.show()


# ./executar.sh

