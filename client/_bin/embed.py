#!/usr/bin/env python3
import argparse
import wave
import numpy as np


def parse_key_file(path: str) -> dict:
    config = {}
    with open(path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                raise ValueError(f"Invalid line in key file: {raw_line.rstrip()}")
            k, v = line.split("=", 1)
            config[k.strip()] = v.strip()

    required = ["seed", "chip_size", "alpha"]
    for item in required:
        if item not in config:
            raise ValueError(f"Missing '{item}' in key file")

    return {
        "seed": int(config["seed"]),
        "chip_size": int(config["chip_size"]),
        "alpha": float(config["alpha"]),
    }


def read_wav_mono_int16(path: str):
    with wave.open(path, "rb") as wf:
        nch = wf.getnchannels()
        sw = wf.getsampwidth()
        fr = wf.getframerate()
        nf = wf.getnframes()

        if nch != 1:
            raise ValueError(f"{path}: only mono WAV is supported")
        if sw != 2:
            raise ValueError(f"{path}: only 16-bit PCM WAV is supported")

        raw = wf.readframes(nf)
        pcm = np.frombuffer(raw, dtype=np.int16).copy()
        samples = pcm.astype(np.float32) / 32767.0
        return samples, fr


def write_wav_mono_int16(path: str, samples: np.ndarray, sample_rate: int) -> None:
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767.0).astype(np.int16)

    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def bytes_to_bits(data: bytes):
    bits = []
    for b in data:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    return bits


def int_to_32bits(value: int):
    if value < 0 or value > 0xFFFFFFFF:
        raise ValueError("Length is out of 32-bit range")
    bits = []
    for i in range(31, -1, -1):
        bits.append((value >> i) & 1)
    return bits


def main():
    parser = argparse.ArgumentParser(description="Embed secret text into cover.wav using DSSS.")
    parser.add_argument("--input", required=True, help="Input cover.wav")
    parser.add_argument("--secret", required=True, help="Input secret.txt")
    parser.add_argument("--key", required=True, help="Input key.txt")
    parser.add_argument("--output", default="stego.wav", help="Output stego.wav")
    args = parser.parse_args()

    params = parse_key_file(args.key)
    seed = params["seed"]
    chip_size = params["chip_size"]
    alpha = params["alpha"]

    cover, sample_rate = read_wav_mono_int16(args.input)

    with open(args.secret, "rb") as f:
        secret_bytes = f.read()

    header_bits = int_to_32bits(len(secret_bytes))
    payload_bits = bytes_to_bits(secret_bytes)
    all_bits = header_bits + payload_bits

    capacity_bits = len(cover) // chip_size
    if len(all_bits) > capacity_bits:
        raise ValueError(
            f"Not enough capacity: need {len(all_bits)} bits, "
            f"but cover only supports {capacity_bits} bits with chip_size={chip_size}"
        )

    stego = cover.copy()
    rng = np.random.default_rng(seed)

    for idx, bit in enumerate(all_bits):
        start = idx * chip_size
        end = start + chip_size

        pn = rng.choice(np.array([-1.0, 1.0], dtype=np.float32), size=chip_size)
        bit_symbol = 1.0 if bit == 1 else -1.0
        stego[start:end] += alpha * bit_symbol * pn

    write_wav_mono_int16(args.output, stego, sample_rate)

    print(f"Created {args.output}")
    print(f"Sample rate      : {sample_rate} Hz")
    print(f"Secret length    : {len(secret_bytes)} bytes")
    print(f"Header bits      : {len(header_bits)}")
    print(f"Payload bits     : {len(payload_bits)}")
    print(f"Total bits       : {len(all_bits)}")
    print(f"Capacity bits    : {capacity_bits}")
    print(f"chip_size        : {chip_size}")
    print(f"alpha            : {alpha}")
    print(f"seed             : {seed}")


if __name__ == "__main__":
    main()
