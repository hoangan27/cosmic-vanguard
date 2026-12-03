# Cosmic Vanguard

**Cosmic Vanguard** là game bắn súng không gian 2D phát triển bằng Python và Pygame. Dự án được thực hiện cho đồ án môn **Thực tế Công nghệ Phần mềm**.

![Python](https://img.shields.io/badge/Python-3.14-blue)
![Pygame](https://img.shields.io/badge/Pygame-CE-green)
![Tests](https://img.shields.io/badge/tests-pytest-orange)

## Nội dung

- [Giới thiệu](#giới-thiệu)
- [Tính năng](#tính-năng)
- [Điều khiển](#điều-khiển)
- [Cài đặt và chạy](#cài-đặt-và-chạy)
- [Kiểm thử](#kiểm-thử)
- [Cấu trúc dự án](#cấu-trúc-dự-án)
- [Luồng trạng thái](#luồng-trạng-thái)
- [Hiệu năng](#hiệu-năng)
- [Lưu trữ](#lưu-trữ)
- [Tài liệu đồ án](#tài-liệu-đồ-án)

## Giới thiệu

Người chơi điều khiển tàu vũ trụ, né tránh và tiêu diệt quái vật. Điểm số tăng khi tiêu diệt enemy hoặc boss. Khi đạt mốc điểm nhất định, game chuyển sang phase mới và xuất hiện boss.

## Tính năng

- Di chuyển và ngắm tàu bằng bàn phím và chuột.
- Hai loại enemy: cận chiến và tầm xa.
- Boss với AI quyết định kỹ năng dựa trên khoảng cách, máu boss/player, số lính và áp lực đạn.
- Boss có năm kiểu tấn công: spread, radial, summon, laser và barrage.
- Hệ thống phase, tăng cấp nhân vật và điểm số.
- Hệ thống máu, shield, rapid fire và nhiều loại vũ khí.
- Power-up hồi máu, tăng tốc độ bắn và thay đổi vũ khí.
- Menu chính, menu pause, menu game over và màn hình hướng dẫn điều khiển.
- HUD hiển thị điểm hiện tại, high score, phase, máu và boss HP.
- Lưu high score vào file local.
- Giới hạn số lượng đạn để giảm drop FPS.
- Ghi lỗi runtime vào `crash.log`.

## Điều khiển

| Hành động | Phím hoặc chuột |
|---|---|
| Di chuyển | `W`, `A`, `S`, `D` |
| Ngắm | Chuột |
| Bắn | Chuột trái hoặc `Space` |
| Tạm dừng | `Esc` |
| Chọn menu | `W/S`, mũi tên hoặc chuột |
| Xác nhận | `Enter` hoặc `Space` |
| Restart sau game over | `R` |

## Cài đặt và chạy

Yêu cầu: Python 3.12 trở lên.

```powershell
# Tạo môi trường ảo
python -m venv .venv

# Kích hoạt môi trường ảo
.venv\Scripts\Activate.ps1

# Cài dependencies
pip install -r requirements.txt

# Chạy game
python main.py
```

Nếu PowerShell chặn lệnh kích hoạt môi trường ảo:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## Kiểm thử

Chạy toàn bộ unit test bằng:

```powershell
pytest -q
```

Test hiện tại bao gồm:

- Giới hạn số lượng đạn player.
- Loại bỏ đạn khi bay ra ngoài màn hình.
- Lưu và đọc high score.
- Chặn giá trị high score âm.
- Chuyển trạng thái khi chọn Restart ở menu game over.
- Boss AI chọn `SUMMON` khi máu thấp và `RADIAL` khi player ở gần.

Các test Pygame sử dụng màn hình dummy để không cần cửa sổ đồ họa.

## Cấu trúc dự án

```text
cosmic-vanguard/
├── main.py
├── requirements.txt
├── README.md
├── assets/
│   ├── images/
│   └── sounds/
├── src/
│   ├── game_manager.py
│   ├── settings.py
│   ├── entities/
│   │   ├── bullet.py
│   │   ├── enemy.py
│   │   ├── boss.py
│   │   ├── player.py
│   │   └── powerup.py
│   ├── systems/
│   │   ├── collision_manager.py
│   │   ├── effects.py
│   │   ├── input_handler.py
│   │   ├── sound_engine.py
│   │   ├── state_manager.py
│   │   └── utils.py
│   └── ui/
│       ├── hud.py
│       └── menu.py
└── tests/
    ├── conftest.py
    └── test_game_logic.py
```

## Luồng trạng thái

Game sử dụng `StateManager` với các trạng thái:

- `MENU`: màn hình chính.
- `PLAYING`: cập nhật entity, va chạm và điểm số.
- `PAUSED`: tạm dừng game và hiển thị pause menu.
- `GAMEOVER`: hiển thị final score, high score và game over menu.

Luồng chính:

```text
MENU -> PLAYING -> PAUSED -> PLAYING
              -> GAMEOVER -> RESTART -> PLAYING
                          -> MAIN MENU -> MENU
                          -> QUIT
```

## Hiệu năng

Các biện pháp tối ưu hiện có:

- Cache surface ảnh đã load hoặc scale.
- Cache surface đạn sau khi xoay góc.
- Giới hạn tối đa 150 đạn player.
- Giới hạn tối đa 300 đạn enemy/boss.
- Giới hạn mixer Pygame ở 16 kênh âm thanh.
- Xóa đạn, enemy, power-up và hiệu ứng khi ra khỏi màn hình hoặc hết thời gian.

## Đóng gói EXE

Trên Windows, build gói one-folder bằng:

```powershell
pip install -r requirements.txt
python -m PyInstaller --noconsole --onedir --name CosmicVanguard --add-data "assets;assets" main.py
```

Sau khi build, chạy file:

```text
dist\CosmicVanguard\CosmicVanguard.exe
```

Phân phối cả thư mục `dist\CosmicVanguard`, không chỉ riêng file `.exe`.

## Lưu trữ

High score được lưu tại `high_score.txt` ở thư mục gốc dự án. File này bị ignore bởi Git vì là dữ liệu runtime của từng máy.

Nếu game bị crash, traceback sẽ được ghi tại `crash.log`. File này cũng không được đưa lên Git.

## Tài liệu đồ án

Các nội dung nên bổ sung khi nộp báo cáo:

- Use case và đặc tả use case.
- Sơ đồ use case, lớp và tuần tự.
- Mô hình kiến trúc và phân tách module.
- Yêu cầu chức năng và phi chức năng.
- Bảng test case, dữ liệu kiểm thử và kết quả.
- Hình ảnh giao diện menu, gameplay, pause và game over.
- Phân tích cải tiến hiệu năng và kết quả thử nghiệm.
- Hạn chế hiện tại và hướng phát triển tiếp theo.
