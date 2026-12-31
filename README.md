# Mô phỏng quản lý ô tô kết nối mạng

4 nút: 3, 9, 17, 25. Yêu cầu Python 3.8+, không cần thư viện ngoài.

    python car_sim.py          # kịch bản thực nghiệm: XE01 đi N3 → N9 → N17 → N25
    python car_sim.py --menu   # thêm, di chuyển, tìm ô tô

## Quy ước
- Số nút liên hệ: số nơi khác nhau nhận yêu cầu, không tính nút hỏi; gồm cả nút thư mục (Hierarchical) và nút đang giữ ô tô.
- Ô tô ở ngay nút hỏi: 0.
- Phân cấp: Gốc → D-A (N3, N9), D-B (N17, N25).
- Chord: khóa = SHA-1(ID) mod 32, chỉ dùng successor.
- Forwarding: bắt đầu từ nút đăng ký ban đầu; quay lại nút cũ thì xóa con trỏ cũ tại đó.
