# Ghi chú các thay đổi theo từng thành viên

Tất cả file đã được kiểm tra: kết quả thực nghiệm A, B, D, E giống hệt trước khi sửa
(các bản sửa chỉ làm nhanh hơn và đúng hơn, không đổi hành vi thuật toán).

## Thành viên 1: game.py, evaluation.py, minimax.py
- game.py: lưu sẵn `winner`, `move_count`, `last_move`; `check_winner()` và `is_game_over()` giờ O(1)
  (trước đây quét cả bàn cờ, và `make_move` còn quét 2 lần). Kiểm tra thắng chỉ xét các đường qua ô vừa đánh.
  Thêm `is_winning_move()` (kiểm tra thắng ngay không cần sao chép trạng thái), `scan_winner()`, `recompute_state()`.
  `clone()` nhanh hơn. Giao diện các hàm cũ không đổi. Đã so với bản cũ trên 900 ván ngẫu nhiên: 0 sai khác.
- evaluation.py: thêm `score_move()` (chuyển từ rollout.py sang). `evaluate_board` KHÔNG đổi.
- minimax.py:
  * Thắng/thua tính theo độ sâu: `±(WIN_SCORE + depth)`, ưu tiên thắng sớm, thua muộn
    (trước đây ở thế thua chắc, chọn nước thua ngay 198/288 trường hợp, giờ 0/288).
  * Move ordering (sắp xếp nước đi theo `score_move`): Alpha-Beta duyệt 38.390 nút so với 476.504 của Minimax thuần.
  * Thống kê: `find_best_move(game, depth, use_pruning=True, return_stats=False, use_ordering=True)` trả về nút duyệt, thời gian.
    `use_ordering=False` dùng để đo riêng tác dụng của move ordering (thực nghiệm A).
  * Thêm `choose_minimax_move()` cho giao diện (trước đây giao diện import hàm này nhưng chưa có).

## Thành viên 2: mcts.py
- Sửa lỗi sập `ValueError: max() ... empty` khi `iterations=0` hoặc `time_limit` quá nhỏ.
- `return_stats=True` trả về W, N, W/N của các nút con tại gốc, thời gian, số iteration (đúng phân công).
- `tactics=True`: đi ngay nước thắng hoặc nước bắt buộc chặn (mặc định False để đo thuần MCTS).
- Chọn nước theo `(N, W/N)`: N lớn nhất, nếu bằng nhau thì xét W/N.
- Mặc định `policy="random"` (trước là heuristic, quá chậm). Bỏ biến thừa; thêm `choose_mcts_move()` có
  `time_limit=2.0` cho giao diện (trước đây giao diện import hàm này nhưng chưa có).

## Thành viên 3: rollout.py, main.py (pygame_ui.py không cần sửa)
- rollout.py: kiểm tra thắng/chặn bằng `is_winning_move` (không sao chép trạng thái):
  1 rollout heuristic trên 10x10 từ 102 ms xuống 7,9 ms. Thêm tham số `epsilon` (xác suất đi ngẫu nhiên,
  `ROLLOUT_EPSILON = 0.2`). `choose_policy_move` mặc định epsilon = 0 nên dùng độc lập vẫn như cũ.
- main.py: dùng `choose_mcts_move`; bỏ import thừa.
- pygame_ui.py: không sửa, hết lỗi ImportError vì hai hàm `choose_*` đã có.

## Thành viên 4: experiments/ (chỉ còn 2 file theo đúng phân công)
- run_experiments.py: đã gộp common.py vào; dùng trực tiếp `find_best_move` và `mcts_search` của dự án
  (không còn bản sao). Thêm tham số `--seed`, kiểm tra tự động rằng cắt tỉa không đổi điểm số (thí nghiệm A).
- plot_results.py: thêm đồ thị thời gian (A2), so sánh c (B4), hội tụ N/W-N (E2) và tự xuất
  `results/summary_tables.md` gồm các bảng số liệu để dán vào báo cáo.
- run_experiments.py: thêm `--jobs N` chạy song song nhiều nhân CPU (mặc định: dùng hết các nhân). Kết quả giống hệt
  chạy tuần tự vì mỗi cấu hình có hạt giống riêng.
- Xóa file common.py. Số liệu trong báo cáo cần cập nhật theo summary_tables.md.
