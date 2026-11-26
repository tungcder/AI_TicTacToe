# Ghi chú các thay đổi theo từng thành viên

Các bản sửa ở 4 mục thành viên bên dưới được kiểm tra: kết quả thực nghiệm A, B, D, E giống hệt trước khi sửa
(chỉ làm nhanh hơn và đúng hơn). Riêng thực nghiệm C, F, G và số nút có sắp xếp nước ở A thay đổi
sau bản sửa `score_move` ở mục "Đợt sửa sau rà soát" (cuối file): cần dùng số liệu mới.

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
- (Đã gỡ dòng ghi `--jobs N`: tham số này chưa từng được cài đặt, các thí nghiệm chạy tuần tự.)
- Xóa file common.py. Số liệu trong báo cáo cần cập nhật theo summary_tables.md.

## Đợt sửa sau rà soát
- **Lỗi nghiêm trọng, ai/evaluation.py `score_move`:** các đoạn k ô được chọn bằng `row - offset*step` nên trượt
  về phía trước và chỉ 1/k đoạn chứa ô đang xét (ví dụ ô thắng ngay được 32 điểm, thấp hơn một ô trống xa quân là 120 điểm).
  Sửa thành `row + offset*step`. Ảnh hưởng: rollout heuristic (thí nghiệm C, F, G) và move ordering của Alpha-Beta (A).
  Đã thêm test hồi quy `tests/test_core.py::test_score_move_*` (test này thất bại trên mã cũ).
- main.py khớp với mô tả ở trên (dùng `choose_mcts_move`, không import thừa).
- experiments/run_experiments.py:
  * ITERATIONS mở rộng tới 2000 và 5000 (thí nghiệm B); C tới 2000; D tới 1000.
  * Thí nghiệm H mới: kiểm chứng "không bao giờ thua" trên 3x3 (H1 nhiều ván, H2 duyệt vét cạn mọi chuỗi nước đi của đối thủ).
  * Thí nghiệm I mới: luật 5 quân, bàn 10x10 (I1 rollout heuristic vs random cùng iteration, I2 vs Minimax cùng
    thời gian mỗi nước, I3 tăng số iteration).
  * Mọi file CSV có cột `seed`; mỗi lần chạy ghi thêm `results/meta.json` (seed, số ván, Python, hệ điều hành, CPU, git commit).
  * `--only` mặc định chạy A-I; thêm `--games-big`, `--time-per-move`.
- experiments/plot_results.py: thêm đồ thị/bảng cho H, I và mục thông tin tái lập; chú thích c = 1.4 là xấp xỉ sqrt(2).
- Thêm `tests/test_core.py`, `requirements.txt`; README bổ sung hướng dẫn chạy thực nghiệm.
- Lưu ý đã biết (không phải lỗi): ở thế "10x10 giữa ván 2", độ sâu 3, Alpha-Beta không sắp xếp nước cắt rất ít
  vì nước tốt nhất nằm cuối thứ tự hàng-cột; đảo thứ tự duyệt thì chỉ còn 959 nút so với 10.572.

