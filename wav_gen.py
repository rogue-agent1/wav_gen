#!/usr/bin/env python3
"""wav_gen — Generate WAV audio files (sine, square, saw, noise). Zero deps."""
import struct, math, random, sys

def write_wav(filename, samples, sample_rate=44100, bits=16):
    n = len(samples)
    max_val = (1 << (bits - 1)) - 1
    data = b''.join(struct.pack('<h', max(-max_val, min(max_val, int(s * max_val)))) for s in samples)
    with open(filename, 'wb') as f:
        f.write(b'RIFF')
        f.write(struct.pack('<I', 36 + len(data)))
        f.write(b'WAVE')
        f.write(b'fmt ')
        f.write(struct.pack('<IHHIIHH', 16, 1, 1, sample_rate, sample_rate * bits // 8, bits // 8, bits))
        f.write(b'data')
        f.write(struct.pack('<I', len(data)))
        f.write(data)

def sine(freq, duration, sr=44100, amp=0.8):
    return [amp * math.sin(2 * math.pi * freq * t / sr) for t in range(int(sr * duration))]

def square(freq, duration, sr=44100, amp=0.8):
    return [amp * (1 if math.sin(2 * math.pi * freq * t / sr) >= 0 else -1) for t in range(int(sr * duration))]

def sawtooth(freq, duration, sr=44100, amp=0.8):
    return [amp * (2 * (freq * t / sr % 1) - 1) for t in range(int(sr * duration))]

def noise(duration, sr=44100, amp=0.5):
    return [amp * (random.random() * 2 - 1) for _ in range(int(sr * duration))]

def envelope(samples, attack=0.01, decay=0.05, sustain=0.7, release=0.1, sr=44100):
    n = len(samples)
    a, d, r = int(attack * sr), int(decay * sr), int(release * sr)
    result = []
    for i, s in enumerate(samples):
        if i < a: env = i / a
        elif i < a + d: env = 1.0 - (1.0 - sustain) * (i - a) / d
        elif i < n - r: env = sustain
        else: env = sustain * (n - i) / r
        result.append(s * env)
    return result

def mix(*tracks):
    length = max(len(t) for t in tracks)
    return [sum(t[i] if i < len(t) else 0 for t in tracks) / len(tracks) for i in range(length)]

def main():
    sr = 44100
    print("WAV Generator:\n")
    # Generate tones
    tones = {
        'sine_440': envelope(sine(440, 1.0, sr)),
        'square_440': envelope(square(440, 0.5, sr)),
        'saw_220': envelope(sawtooth(220, 0.5, sr)),
    }
    # Simple melody (C major scale)
    freqs = [261.63, 293.66, 329.63, 349.23, 392.00, 440.00, 493.88, 523.25]
    melody = []
    for f in freqs:
        melody.extend(envelope(sine(f, 0.3, sr), attack=0.01, release=0.05))
    for name, samples in {**tones, 'melody': melody}.items():
        fname = f"/tmp/{name}.wav"
        write_wav(fname, samples, sr)
        print(f"  {fname} ({len(samples)/sr:.1f}s, {len(samples)*2//1024}KB)")

if __name__ == "__main__":
    main()
