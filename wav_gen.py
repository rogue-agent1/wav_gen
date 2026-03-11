#!/usr/bin/env python3
"""WAV file generator — create audio tones, chords, and sequences."""
import sys, struct, math

def write_wav(filename, samples, sample_rate=44100, bits=16):
    n = len(samples); data_size = n * bits // 8
    with open(filename, 'wb') as f:
        f.write(b'RIFF'); f.write(struct.pack('<I', 36 + data_size))
        f.write(b'WAVE'); f.write(b'fmt ')
        f.write(struct.pack('<IHHIIHH', 16, 1, 1, sample_rate, sample_rate * bits // 8, bits // 8, bits))
        f.write(b'data'); f.write(struct.pack('<I', data_size))
        mx = max(abs(s) for s in samples) or 1
        for s in samples:
            val = int(s / mx * 32767)
            f.write(struct.pack('<h', max(-32768, min(32767, val))))

def sine(freq, duration, sr=44100, amp=1.0):
    return [amp * math.sin(2 * math.pi * freq * t / sr) for t in range(int(sr * duration))]

def square(freq, duration, sr=44100, amp=1.0):
    return [amp * (1 if math.sin(2 * math.pi * freq * t / sr) >= 0 else -1) for t in range(int(sr * duration))]

def chord(freqs, duration, sr=44100):
    n = int(sr * duration)
    return [sum(math.sin(2*math.pi*f*t/sr) for f in freqs) / len(freqs) for t in range(n)]

if __name__ == "__main__":
    freq = float(sys.argv[1]) if len(sys.argv) > 1 else 440
    output = sys.argv[2] if len(sys.argv) > 2 else "/tmp/tone.wav"
    # A major chord: A4 C#5 E5
    samples = chord([440, 554.37, 659.25], 2.0)
    write_wav(output, samples)
    print(f"Generated {output}: A major chord, 2s, 44100Hz")
    print(f"  Frequencies: 440Hz (A4), 554Hz (C#5), 659Hz (E5)")
    print(f"  Samples: {len(samples)}")
