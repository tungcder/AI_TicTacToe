# Tic-Tac-Toe (5 quân liên tiếp)

## Chạy trò chơi

```bash
python main.py
```

Chọn chế độ chơi trong menu:

- **vs Human**: Hai người chơi trực tiếp bằng chuột (không hiển thị chọn thuật toán AI).
- **vs AI**: Người chơi thi đấu với AI, cho phép tùy chọn thuật toán cho AI giữa **MCTS** và **Minimax**.
- **AI vs AI**: Hai AI tự động thi đấu với nhau, cho phép tùy chọn thuật toán riêng biệt cho từng AI:
  - **AI 1 (X)**: MCTS hoặc Minimax
  - **AI 2 (O)**: MCTS hoặc Minimax

Agent được chạy nền qua ThreadPool để giao diện Pygame luôn mượt mà.

## Thuật toán AI

- **Minimax**: Tìm kiếm cây nước đi kết hợp tỉa nhánh Alpha-Beta và hàm đánh giá thế cờ (heuristic evaluation).
- **MCTS (Monte Carlo Tree Search)**: Sử dụng công thức UCT (Upper Confidence Bound for Trees) kết hợp mô phỏng (rollout) để tìm nước đi tối ưu.
- **Rollout**: Mô phỏng nhanh trạng thái ván đấu đến khi kết thúc.

## Thực nghiệm (thư mục `experiments/`)

Cài thư viện:

```bash
pip install -r requirements.txt
```

Chạy thực nghiệm và vẽ đồ thị:

```bash
python experiments/run_experiments.py                 # chạy A-I (khoảng 30-40 phút trên 1 nhân)
python experiments/run_experiments.py --quick         # chạy thử nhanh
python experiments/run_experiments.py --only B H      # chỉ chạy một số thí nghiệm
python experiments/run_experiments.py --seed 7        # đổi hạt giống
python experiments/plot_results.py                    # vẽ đồ thị + sinh results/summary_tables.md
```

| Mã | Nội dung | Bàn |
|---|---|---|
| A | Minimax vs Alpha-Beta vs Alpha-Beta + sắp xếp nước (số nút, thời gian) | 3x3, 10x10 |
| B | MCTS: ảnh hưởng của c ∈ {0.5, 1.0, 1.4, 2.0} và số iteration (10 đến 5000) lên tỷ lệ thắng/thua | 3x3 |
| C | Rollout random vs heuristic (cùng iteration và cùng thời gian) | 3x3 |
| D, E | Chọn nước theo N lớn nhất và theo W/N lớn nhất | 3x3 |
| F, G | MCTS vs Minimax; rollout heuristic vs random | 6x6, thắng 4 |
| H | Kiểm chứng "không bao giờ thua": nhiều ván và duyệt vét cạn mọi chuỗi nước của đối thủ | 3x3 |
| I | Luật 5 quân thẳng hàng: rollout heuristic vs random, MCTS vs Minimax | 10x10 |

Kết quả nằm ở `experiments/results/` (CSV, `figures/`, `summary_tables.md`).
Mỗi CSV có cột `seed`, và `results/meta.json` ghi seed, số ván, phiên bản Python, máy, git commit của từng lần chạy.
Các thí nghiệm có tính ngẫu nhiên và thí nghiệm I giới hạn theo thời gian nên kết quả chạy lại sẽ dao động nhẹ,
kể cả khi dùng cùng seed (I2 còn phụ thuộc tốc độ máy).

Kiểm thử: `python -m pytest -q` hoặc `python tests/test_core.py`.

## Lưu ý khi đọc kết quả

- c = 1.4 trong thực nghiệm là xấp xỉ √2 (1.414).
- "MCTS không bao giờ thua" chỉ đúng một cách thực tế khi đủ iteration (từ khoảng 500 trở lên trên 3x3);
  với ít iteration MCTS vẫn thua. Chỉ Minimax độ sâu 9 trên 3x3 mới là đảm bảo chính xác.
- Trên bàn 10x10 luật 5 quân, MCTS hiện tại vẫn yếu hơn Minimax độ sâu 2 (xem thí nghiệm I).
