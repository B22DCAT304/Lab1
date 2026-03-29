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


def bits_to_int(bits):
    value = 0
    for bit in bits:
        value = (value << 1) | int(bit)
    return value


def bits_to_bytes(bits):
    if len(bits) % 8 != 0:
        raise ValueError("Bit length is not a multiple of 8")
    out = bytearray()
    for i in range(0, len(bits), 8):
        byte_val = bits_to_int(bits[i:i + 8])
        out.append(byte_val)
    return bytes(out)


def main():
    parser = argparse.ArgumentParser(description="Extract secret text from stego.wav using DSSS.")
    parser.add_argument("--cover", required=True, help="Original cover.wav")
    parser.add_argument("--stego", required=True, help="Stego wav")
    parser.add_argument("--key", required=True, help="key.txt")
    parser.add_argument("--output", default="recovered.txt", help="Recovered message output")
    args = parser.parse_args()

    params = parse_key_file(args.key)
    seed = params["seed"]
    chip_size = params["chip_size"]

    cover, sr_cover = read_wav_mono_int16(args.cover)
    stego, sr_stego = read_wav_mono_int16(args.stego)

    if sr_cover != sr_stego:
        raise ValueError("cover.wav and stego.wav have different sample rates")
    if len(cover) != len(stego):
        raise ValueError("cover.wav and stego.wav have different lengths")

    delta = stego - cover
    capacity_bits = len(delta) // chip_size
    if capacity_bits < 32:
        raise ValueError("Audio is too short to contain 32-bit length header")

    rng = np.random.default_rng(seed)
    recovered_bits = []

    for idx in range(capacity_bits):
        start = idx * chip_size
        end = start + chip_size
        pn = rng.choice(np.array([-1.0, 1.0], dtype=np.float32), size=chip_size)
        corr = float(np.dot(delta[start:end], pn))
        bit = 1 if corr >= 0 else 0
        recovered_bits.append(bit)

    header_bits = recovered_bits[:32]
    msg_len_bytes = bits_to_int(header_bits)
    total_needed_bits = 32 + (msg_len_bytes * 8)

    if total_needed_bits > capacity_bits:
        raise ValueError(
            f"Decoded length is invalid or wrong key used: "
            f"need {total_needed_bits} bits but capacity is only {capacity_bits}"
        )

    payload_bits = recovered_bits[32:total_needed_bits]
    payload_bytes = bits_to_bytes(payload_bits)

    try:
        message = payload_bytes.decode("utf-8")
    except UnicodeDecodeError:
        message = payload_bytes.decode("utf-8", errors="replace")

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(message)

    print(f"Recovered message: {message}")
    print(f"Recovered bytes  : {msg_len_bytes}")
    print(f"Capacity bits    : {capacity_bits}")
    print(f"chip_size        : {chip_size}")
    print(f"seed             : {seed}")


if __name__ == "__main__":
    main()
