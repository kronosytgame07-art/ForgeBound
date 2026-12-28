"""Synthesize FORGEBOUND's 16-bit dark-fantasy orchestral BGM loops and metallic Forge/Combat SFX."""
import os
import wave
import numpy as np

OUT_DIR = "/home/antigravity/forgebound/godot_project/assets/audio"
os.makedirs(OUT_DIR, exist_ok=True)
SR = 22050  # Classic warm 16-bit console orchestral sample rate


def save_wav(filename: str, samples: np.ndarray):
    peak = np.max(np.abs(samples))
    if peak > 0.001:
        samples = samples / max(peak, 1.0) * 0.85
    # Subtle 16-bit warm saturation
    samples = np.tanh(samples * 1.15)
    pcm = (np.clip(samples, -1.0, 1.0) * 32767.0).astype(np.int16)
    path = os.path.join(OUT_DIR, filename)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def note_freq(midi_note: float) -> float:
    return 440.0 * (2.0 ** ((midi_note - 69.0) / 12.0))


def dark_choir(t: np.ndarray, freq: float) -> np.ndarray:
    """Rich low cathedral choir pad via detuned formant-weighted harmonics."""
    vib = 1.0 + 0.004 * np.sin(2 * np.pi * 4.6 * t)
    p = 2 * np.pi * freq * np.cumsum(vib) / SR
    sig = (
        0.55 * np.sin(p)
        + 0.28 * np.sin(2 * p + 0.4)
        + 0.14 * np.sin(3 * p + 0.9)
        + 0.07 * np.sin(4 * p)
        + 0.18 * np.sin(p * 1.004)  # Chorus detune
        + 0.18 * np.sin(p * 0.996)
    )
    return sig * 0.42


def dark_strings(t: np.ndarray, freq: float) -> np.ndarray:
    """Melancholic 16-bit bowed strings using band-limited sawtooth blend + vibrato."""
    vib = 1.0 + 0.005 * np.sin(2 * np.pi * 5.2 * t)
    p = 2 * np.pi * freq * np.cumsum(vib) / SR
    sig = np.zeros_like(t)
    for k in range(1, 8):
        sig += (1.0 / k) * np.sin(k * p)
    sig += 0.35 * np.sin(p * 1.005)
    return sig * 0.25


def deep_drum(length_samples: int, base_hz: float = 95.0) -> np.ndarray:
    t = np.arange(length_samples) / SR
    pitch = base_hz * np.exp(-t * 14.0) + 38.0
    phase = 2 * np.pi * np.cumsum(pitch) / SR
    body = np.sin(phase) * np.exp(-t * 6.5)
    noise = (np.random.rand(length_samples) * 2 - 1) * np.exp(-t * 32.0) * 0.25
    return (body + noise) * 0.85


def metallic_anvil(length_samples: int, pitch_mult: float = 1.0) -> np.ndarray:
    t = np.arange(length_samples) / SR
    # Inharmonic metallic partials for authentic forged iron anvil ring
    ratios = [1.0, 2.76, 4.18, 5.43, 6.89]
    base = 780.0 * pitch_mult
    sig = np.zeros_like(t)
    for idx, r in enumerate(ratios):
        decay = 4.2 + idx * 2.4
        sig += (0.55 / (idx + 1)) * np.sin(2 * np.pi * base * r * t) * np.exp(-t * decay)
    impact = np.sin(2 * np.pi * 130.0 * t * np.exp(-t * 8)) * np.exp(-t * 18.0) * 0.7
    sparks = (np.random.rand(length_samples) * 2 - 1) * np.exp(-t * 16.0) * 0.28
    return sig + impact + sparks


def add_reverb(sig: np.ndarray, delay_ms: float = 110.0, decay: float = 0.35) -> np.ndarray:
    out = sig.copy()
    d = int(SR * delay_ms / 1000.0)
    if d < len(out):
        out[d:] += sig[:-d] * decay
    d2 = int(d * 1.67)
    if d2 < len(out):
        out[d2:] += sig[:-d2] * (decay * 0.6)
    return out


def build_bgm_era1():
    """Era 1: Les Terres Calcinées — melancholic D minor dark fantasy 16-bit orchestral loop (16s)."""
    bpm = 90.0
    beat_s = 60.0 / bpm
    total_beats = 24
    n = int(total_beats * beat_s * SR)
    buf = np.zeros(n)

    # Chord progression in D minor / Phrygian: Dm -> Bb -> Gm -> A7sus4 -> Dm -> Eb -> C -> A
    chords = [
        (0, 4, [38, 45, 50, 53]),   # Dm
        (4, 4, [34, 46, 50, 53]),   # Bb
        (8, 4, [43, 46, 50, 55]),   # Gm
        (12, 4, [45, 50, 52, 57]),  # Asus4
        (16, 4, [38, 45, 50, 53]),  # Dm
        (20, 4, [39, 46, 51, 55]),  # Eb (Phrygian dark fantasy color)
    ]
    for start_b, dur_b, notes in chords:
        i0 = int(start_b * beat_s * SR)
        i1 = min(n, int((start_b + dur_b) * beat_s * SR))
        t = np.arange(i1 - i0) / SR
        env = np.minimum(1.0, t / 0.25) * np.minimum(1.0, (t[-1] - t) / 0.35 + 0.15)
        for m in notes:
            buf[i0:i1] += dark_choir(t, note_freq(m)) * env * 0.35

    # Melancholic solo cello/string melody (Castlevania / Darkest Dungeon feel)
    melody = [
        (0.0, 1.5, 62), (1.5, 0.5, 65), (2.0, 1.0, 64), (3.0, 1.0, 62),
        (4.0, 2.0, 65), (6.0, 1.0, 62), (7.0, 1.0, 60),
        (8.0, 1.5, 58), (9.5, 0.5, 62), (10.0, 2.0, 60),
        (12.0, 2.0, 57), (14.0, 1.0, 60), (15.0, 1.0, 61),
        (16.0, 2.0, 62), (18.0, 1.0, 65), (19.0, 1.0, 69),
        (20.0, 2.0, 67), (22.0, 1.0, 65), (23.0, 1.0, 64),
    ]
    for sb, db, midi in melody:
        i0 = int(sb * beat_s * SR)
        i1 = min(n, int((sb + db) * beat_s * SR))
        t = np.arange(i1 - i0) / SR
        env = np.minimum(1.0, t / 0.08) * np.exp(-t * 0.65)
        buf[i0:i1] += dark_strings(t, note_freq(midi)) * env * 0.65

    # Deep war drum pulse
    drum = deep_drum(int(0.45 * SR), 92.0)
    for b in range(0, total_beats, 2):
        i0 = int(b * beat_s * SR)
        end = min(n, i0 + len(drum))
        buf[i0:end] += drum[: end - i0] * (0.6 if b % 4 == 0 else 0.32)

    save_wav("bgm_era1_calcinated.wav", add_reverb(buf, 130.0, 0.38))


def build_bgm_forge():
    """La Forge Monumentale — rhythmic anvil heartbeat, deep furnace choir drone (12s loop)."""
    bpm = 80.0
    beat_s = 60.0 / bpm
    total_beats = 16
    n = int(total_beats * beat_s * SR)
    buf = np.zeros(n)

    t_all = np.arange(n) / SR
    # Deep resonant forge drone (D2 + A2 + F3)
    buf += dark_choir(t_all, note_freq(38)) * 0.42
    buf += dark_choir(t_all, note_freq(45)) * 0.30
    buf += dark_choir(t_all, note_freq(50)) * 0.18 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * t_all))

    # Distant rhythmic anvil + deep drum heartbeat
    drum = deep_drum(int(0.5 * SR), 82.0)
    anvil = metallic_anvil(int(0.55 * SR), 0.72) * 0.24
    for b in range(total_beats):
        i0 = int(b * beat_s * SR)
        if b % 2 == 0:
            end = min(n, i0 + len(drum))
            buf[i0:end] += drum[: end - i0] * 0.65
        if b % 4 == 2:
            end = min(n, i0 + len(anvil))
            buf[i0:end] += anvil[: end - i0]

    save_wav("bgm_forge_sanctum.wav", add_reverb(buf, 160.0, 0.42))


def build_bgm_boss():
    """Boss Ignis-Vael — fierce dark fantasy 16-bit boss battle theme (12s loop)."""
    bpm = 132.0
    beat_s = 60.0 / bpm
    total_beats = 24
    n = int(total_beats * beat_s * SR)
    buf = np.zeros(n)

    # Relentless war-drum ostinato
    drum_hi = deep_drum(int(0.28 * SR), 118.0)
    drum_lo = deep_drum(int(0.36 * SR), 78.0)
    for step in range(total_beats * 2):
        i0 = int(step * 0.5 * beat_s * SR)
        d = drum_lo if step % 4 == 0 else drum_hi
        gain = 0.8 if step % 4 == 0 else (0.45 if step % 2 == 0 else 0.28)
        end = min(n, i0 + len(d))
        buf[i0:end] += d[: end - i0] * gain

    # Aggressive low strings riff in D Phrygian
    riff = [38, 38, 39, 38, 45, 38, 44, 43]
    for idx in range(total_beats):
        midi = riff[idx % len(riff)]
        i0 = int(idx * beat_s * SR)
        i1 = min(n, int((idx + 0.85) * beat_s * SR))
        t = np.arange(i1 - i0) / SR
        env = np.minimum(1.0, t / 0.02) * np.exp(-t * 2.2)
        buf[i0:i1] += dark_strings(t, note_freq(midi)) * env * 0.68
        buf[i0:i1] += dark_strings(t, note_freq(midi + 12)) * env * 0.35

    # Ominous brassy choir stabs
    for b, chord in [(0, [50, 53, 57]), (8, [51, 55, 58]), (16, [50, 56, 57])]:
        i0 = int(b * beat_s * SR)
        i1 = min(n, int((b + 6) * beat_s * SR))
        t = np.arange(i1 - i0) / SR
        env = np.minimum(1.0, t / 0.12) * np.exp(-t * 0.4)
        for m in chord:
            buf[i0:i1] += dark_choir(t, note_freq(m)) * env * 0.38

    save_wav("bgm_boss_ignis.wav", add_reverb(buf, 95.0, 0.32))


def build_sfx():
    # 1. Anvil hammer strike
    save_wav("sfx_anvil_hit.wav", add_reverb(metallic_anvil(int(0.75 * SR), 1.0), 80.0, 0.3))

    # 2. Legendary forge reveal fanfare
    t = np.arange(int(1.6 * SR)) / SR
    leg = np.zeros_like(t)
    for idx, midi in enumerate([50, 57, 62, 66, 69, 74]):
        delay = int(idx * 0.08 * SR)
        sub_t = np.arange(len(t) - delay) / SR
        env = np.minimum(1.0, sub_t / 0.03) * np.exp(-sub_t * 1.45)
        leg[delay:] += (dark_choir(sub_t, note_freq(midi)) + 0.4 * np.sin(2 * np.pi * note_freq(midi + 12) * sub_t)) * env * 0.32
    leg[: int(0.6 * SR)] += metallic_anvil(int(0.6 * SR), 1.25) * 0.35
    save_wav("sfx_forge_legendary.wav", add_reverb(leg, 140.0, 0.45))

    # 3. Sword cleave slash
    t = np.arange(int(0.24 * SR)) / SR
    noise = np.random.rand(len(t)) * 2 - 1
    sweep = np.sin(2 * np.pi * (480 - 300 * t / 0.24) * t) * 0.35
    slash = (noise * 0.55 + sweep) * np.sin(np.pi * t / 0.24) * np.exp(-t * 6.0)
    save_wav("sfx_sword_slash.wav", slash)

    # 4. Critical hit punch + fire crack
    t = np.arange(int(0.32 * SR)) / SR
    crit = deep_drum(len(t), 150.0) * 0.9 + metallic_anvil(len(t), 1.6) * 0.45
    save_wav("sfx_crit_hit.wav", crit)

    # 5. Enemy defeat ash crumble
    t = np.arange(int(0.42 * SR)) / SR
    crumble = (np.random.rand(len(t)) * 2 - 1) * np.exp(-t * 7.5) * 0.55 + np.sin(2 * np.pi * 120 * np.exp(-t * 4) * t) * np.exp(-t * 8) * 0.5
    save_wav("sfx_enemy_die.wav", crumble)

    # 6. Dragon Boss Ignis-Vael roar
    t = np.arange(int(1.25 * SR)) / SR
    freq = 145.0 * np.exp(-t * 0.95) + 52.0
    fm = np.sin(2 * np.pi * 34.0 * t) * 28.0
    phase = 2 * np.pi * np.cumsum(freq + fm) / SR
    roar = (np.tanh(np.sin(phase) * 3.0) * 0.6 + (np.random.rand(len(t)) * 2 - 1) * 0.32) * np.minimum(1.0, t / 0.12) * np.exp(-t * 1.6)
    save_wav("sfx_boss_roar.wav", add_reverb(roar, 120.0, 0.45))

    # 7. UI carved stone/iron click
    t = np.arange(int(0.08 * SR)) / SR
    click = np.sin(2 * np.pi * 620.0 * t) * np.exp(-t * 55.0) * 0.6 + (np.random.rand(len(t)) * 2 - 1) * np.exp(-t * 75.0) * 0.25
    save_wav("sfx_ui_click.wav", click)

    # 8. Level up / evolution dark-gold cadence
    t = np.arange(int(0.95 * SR)) / SR
    lvl = np.zeros_like(t)
    for idx, midi in enumerate([62, 65, 69, 74]):
        d = int(idx * 0.11 * SR)
        st = np.arange(len(t) - d) / SR
        lvl[d:] += dark_strings(st, note_freq(midi)) * np.exp(-st * 2.5) * 0.65
    save_wav("sfx_level_up.wav", add_reverb(lvl, 100.0, 0.35))


def main():
    build_bgm_era1()
    build_bgm_forge()
    build_bgm_boss()
    build_sfx()
    print("Synthesized 3 16-bit dark fantasy BGM loops + 8 Forge/Combat SFX into:", OUT_DIR)


if __name__ == "__main__":
    main()
