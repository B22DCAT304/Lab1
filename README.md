# dsss-audio-hide

Lab Labtainer về **giấu tin trong âm thanh bằng DSSS** theo mô hình **client-server**.

## 1. Mục tiêu lab

Lab này mô phỏng quy trình:

1. `client` tạo một file âm thanh gốc `cover.wav`
2. `client` nhúng thông điệp bí mật từ `secret.txt` vào âm thanh để tạo `stego.wav`
3. `client` gửi `cover.wav` và `stego.wav` sang `server`
4. `server` dùng `extract.py` và `key.txt` để tách lại thông điệp
5. người học kiểm tra kết quả khôi phục ở `recovered.txt`

Thông điệp mong đợi:

```text
PTIT_DSSS_AUDIO_OK
