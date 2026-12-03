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

Người chơi điều khiển tàu vũ trụ, né tránh và tiêu diệt enemy. Cứ sau 10 wave được dọn sạch, boss xuất hiện; hạ boss sẽ mở phase tiếp theo và các lựa chọn nâng cấp.

## Tính năng

- Di chuyển và ngắm tàu bằng bàn phím và chuột.
- Hai loại enemy: cận chiến và tầm xa.
- Enemy và boss theo dõi xu hướng di chuyển/bắn gần đây của player để dự đoán hướng di chuyển, điều chỉnh ngắm và chọn kỹ năng.
- Boss AI còn xét khoảng cách, máu hai bên, số lính và áp lực đạn.
- Boss có năm kiểu tấn công: spread, radial, summon, laser và barrage.
- Cảnh báo trước đòn boss để người chơi kịp nhận diện và né.
- Sau khi hạ boss, người chơi chọn một trong ba nâng cấp để chuẩn bị cho phase tiếp theo.
- Enemy xuất hiện theo đội hình thành wave; mỗi wave thứ tư là bonus wave với mục tiêu thưởng.
- Boss xuất hiện sau mỗi 10 wave đã hoàn thành và dọn sạch.
- Có vật phẩm hồi máu, tăng tốc bắn, bom dọn đạn, điểm thưởng và power-up mở/nâng vũ khí.
- Thêm Rapid Cannon và Heavy Blaster; vũ khí nâng tối đa cấp 3.
- Đạn Rapid Cannon/Heavy Blaster và power-up mới có sprite PNG riêng trong `assets/images`.
- Sau mỗi boss, chọn thêm một thẻ kỹ năng chủ động; nhấn `E` để kích hoạt khi hồi chiêu xong.
- Thống kê tối đa 20 lượt chơi gồm thời gian sống, số đạn, sát thương nhận, tỉ lệ hạ boss và mức sử dụng vũ khí.
- Hệ thống phase và điểm số.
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
| Kích hoạt thẻ kỹ năng | `E` |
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
- Boss AI chọn kỹ năng theo tình huống và thói quen player.
- Enemy/boss dự đoán hướng di chuyển và thích ứng khi player bắn hoặc chạy ngang.
- Boss hiển thị cảnh báo trước khi tung đòn.
- Chọn nâng cấp sau khi hạ boss.
- Wave theo đội hình và bonus wave mỗi 4 wave.
- Thu thập điểm thưởng, bom và mở khóa hai loại vũ khí mới.
- Chọn/kích hoạt active skill card và kiểm tra cooldown.
- Ghi thống kê lượt chơi ra file JSON.

Các test Pygame sử dụng màn hình dummy để không cần cửa sổ đồ họa.

## Cấu trúc dự án

```text
cosmic-vanguard/
├── main.py
├── requirements.txt
├── README.md
├── assets/
│   ├── images/
│   │   ├── bullet_rapid.png
│   │   ├── bullet_heavy.png
│   │   ├── powerup_rapid_cannon.png
│   │   ├── powerup_missile.png
│   │   ├── powerup_score.png
│   │   └── powerup_bomb.png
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
│   │   ├── boss_ai.py
│   │   ├── player_behavior.py
│   │   ├── run_statistics.py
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
- `UPGRADE`: chọn một nâng cấp sau khi hạ boss; sau đó tiếp tục phase mới.
- `SKILL_CARD`: chọn một kỹ năng chủ động sau nâng cấp phase.

Luồng chính:

```text
MENU -> PLAYING -> PAUSED -> PLAYING
          -> GAMEOVER -> RESTART -> PLAYING
                      -> MAIN MENU -> MENU
                      -> QUIT
          -> UPGRADE -> SKILL_CARD -> PLAYING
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

High score được lưu tại `high_score.txt` ở thư mục gốc dự án. Thống kê tối đa 20 lượt gần nhất được lưu tại `run_stats.json`, có thể dùng để so sánh thời gian sống, sát thương, tỉ lệ hạ boss và lựa chọn vũ khí giữa các lần cân bằng. Các file này bị ignore bởi Git vì là dữ liệu runtime của từng máy.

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
