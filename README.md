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
