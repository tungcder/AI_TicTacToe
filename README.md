# Tic-Tac-Toe (5 quân liên tiếp)

## Chạy trò chơi

```bash
python main.py
```

Chọn chế độ chơi trong menu:

- **Human vs Human**: hai người chơi bằng chuột.
- **Human vs Bot**: người chơi cầm X, bot heuristic cầm O.
- **Bot vs Bot**: hai bot heuristic chơi với nhau.

Agent được chạy nền để cửa sổ Pygame vẫn phản hồi.

## Kết nối thuật toán AI

`run_game(game, ai_agent=...)` nhận hàm agent có dạng
`choose_move(game_snapshot) -> (row, col)`.
Hàm nhận bản sao của trạng thái game và chỉ trả về nước đi; UI kiểm tra rồi
áp dụng nước đi. Có thể thay `choose_policy_move` trong `main.py` bằng agent
Minimax hoặc MCTS khi các module đó sẵn sàng.

`rollout(game_snapshot, policy="random")` mô phỏng đến khi kết thúc và trả về
quân thắng (`PLAYER_X`, `PLAYER_O`) hoặc `EMPTY` nếu hòa. Hai policy hiện có là
`"random"` và `"heuristic"`. Hàm mô phỏng trên bản sao, không thay đổi bàn cờ
được truyền vào. Đây là phần hỗ trợ rollout, chưa phải cài đặt MCTS/UCT.
