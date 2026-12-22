"""Draws docs/pipeline.png (the processing overview used in the README)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BG, PANEL, LINE, FG, MUTED = "#0e0e10", "#16161a", "#2a2a30", "#e8e6e1", "#8a8893"
ACCENT, MINT, GOLD = "#ff6b4a", "#7fd1b9", "#e8c170"

BOXES = [
    # x, y, title, subtitle, colour
    (0.4, 3.0, "MP3 / audio", "mono, 22 050 Hz", MUTED),
    (0.4, 1.2, "Lyrics", "LRC · SRT · text\nor lrclib.net", MUTED),
    (3.3, 3.0, "psychoacoustics.py", "A-weighted STFT, Mel dB,\nchroma, onsets, tempo", MINT),
    (3.3, 1.2, "vocals.py", "voice presence, pitch,\nstyle, lyric alignment", MINT),
    (6.2, 2.1, "semantics.py", "segments, key, chords,\nform, mood, events", GOLD),
    (6.2, 0.2, "listener.py", "your impression:\nfaders, tags, moments", ACCENT),
    (9.1, 3.3, "LLM JSON / .md", "semantic report", FG),
    (9.1, 1.9, "NN input (.npz)", "CNN / Transformer layout", FG),
    (9.1, 0.5, "Plots & WAV", "spectrogram, chroma, rhythm", FG),
]
ARROWS = [(0, 2), (1, 3), (2, 4), (3, 4), (2, 3), (5, 4), (4, 6), (4, 7), (4, 8)]

W, H = 2.5, 1.15


def centre(b):
    return b[0] + W / 2, b[1] + H / 2


def main():
    fig, ax = plt.subplots(figsize=(12, 4.9), dpi=150)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 11.8)
    ax.set_ylim(-0.1, 4.7)
    ax.axis("off")

    for i, j in ARROWS:
        (x1, y1), (x2, y2) = centre(BOXES[i]), centre(BOXES[j])
        # start/end at box edges
        if abs(x2 - x1) > 0.1:
            x1 += W / 2 * (1 if x2 > x1 else -1)
            x2 -= W / 2 * (1 if x2 > x1 else -1)
        else:
            y1 += H / 2 * (1 if y2 > y1 else -1)
            y2 -= H / 2 * (1 if y2 > y1 else -1)
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=LINE, lw=1.6,
                                    shrinkA=2, shrinkB=2))

    for x, y, title, sub, col in BOXES:
        ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=PANEL, ec=col, lw=1.6))
        ax.text(x + 0.15, y + H - 0.28, title, color=col, fontsize=11, weight="bold", va="center")
        ax.text(x + 0.15, y + H - 0.62, sub, color=MUTED, fontsize=8.5, va="top", linespacing=1.3)

    ax.text(0.4, 4.45, "Hörbild – processing pipeline", color=FG, fontsize=15, weight="bold")
    out = Path(__file__).with_name("pipeline.png")
    fig.savefig(out, facecolor=BG, bbox_inches="tight", pad_inches=0.25)
    print(out)


if __name__ == "__main__":
    main()
