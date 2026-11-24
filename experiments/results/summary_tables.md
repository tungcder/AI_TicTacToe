# Bảng số liệu thực nghiệm (tự sinh bởi plot_results.py)

## A. Số nút duyệt

|  | Minimax | Alpha-Beta | Alpha-Beta + sắp xếp nước | Giảm (Alpha-Beta) | Giảm (có sắp xếp) |
|---|---|---|---|---|---|
| 3x3 bàn trống / độ sâu 3 | 65 | 25 | 23 | 2.6 | 2.8 |
| 3x3 bàn trống / độ sâu 5 | 2081 | 339 | 307 | 6.1 | 6.8 |
| 3x3 bàn trống / độ sâu 9 | 55505 | 2459 | 1809 | 22.6 | 30.7 |
| 3x3 sau 2 nước / độ sâu 3 | 259 | 125 | 109 | 2.1 | 2.4 |
| 3x3 sau 2 nước / độ sâu 5 | 2923 | 522 | 463 | 5.6 | 6.3 |
| 3x3 sau 2 nước / độ sâu 7 | 6811 | 831 | 708 | 8.2 | 9.6 |
| 10x10 giữa ván 1 / độ sâu 1 | 16 | 16 | 16 | 1 | 1 |
| 10x10 giữa ván 1 / độ sâu 2 | 306 | 112 | 66 | 2.7 | 4.6 |
| 10x10 giữa ván 1 / độ sâu 3 | 6174 | 1140 | 733 | 5.4 | 8.4 |
| 10x10 giữa ván 2 / độ sâu 1 | 20 | 20 | 20 | 1 | 1 |
| 10x10 giữa ván 2 / độ sâu 2 | 460 | 279 | 120 | 1.6 | 3.8 |
| 10x10 giữa ván 2 / độ sâu 3 | 11012 | 10572 | 10749 | 1 | 1 |

## B. MCTS, tỷ lệ thắng (%) vs Random

| iterations | c = 0.5 | c = 1.0 | c = 1.4 | c = 2.0 |
|---|---|---|---|---|
| 10 | 82 | 82 | 80 | 86 |
| 25 | 92 | 87 | 89 | 88 |
| 50 | 91 | 94 | 89 | 92 |
| 100 | 92 | 93 | 93 | 98 |
| 200 | 95 | 95 | 94 | 95 |
| 500 | 97 | 96 | 96 | 95 |
| 1000 | 93 | 97 | 96 | 96 |

## B. MCTS, tỷ lệ thua (%) vs đối thủ hoàn hảo

| iterations | c = 0.5 | c = 1.0 | c = 1.4 | c = 2.0 |
|---|---|---|---|---|
| 10 | 49 | 66 | 55 | 75 |
| 25 | 35 | 41 | 43 | 37 |
| 50 | 19 | 11 | 16 | 23 |
| 100 | 10 | 8 | 12 | 22 |
| 200 | 3 | 3 | 5 | 10 |
| 500 | 1 | 0 | 0 | 0 |
| 1000 | 0 | 0 | 0 | 0 |

(mỗi ô: 100 ván, đổi lượt đi trước)

## C. Rollout, tỷ lệ thắng (%) vs Random

| iterations | rollout heuristic | rollout random |
|---|---|---|
| 10 | 91 | 83 |
| 25 | 88 | 87 |
| 50 | 87 | 89 |
| 100 | 83 | 94 |
| 200 | 89 | 95 |
| 500 | 97 | 95 |

## C. Rollout, tỷ lệ thua (%) vs đối thủ hoàn hảo

| iterations | rollout heuristic | rollout random |
|---|---|---|
| 10 | 42 | 59 |
| 25 | 33 | 34 |
| 50 | 29 | 18 |
| 100 | 26 | 10 |
| 200 | 21 | 7 |
| 500 | 0 | 0 |

## C. Thời gian mỗi ván

| iterations | rollout heuristic (ms/ván) | rollout random (ms/ván) |
|---|---|---|
| 10 | 3.8 | 1 |
| 25 | 7.4 | 2.5 |
| 50 | 14.9 | 5 |
| 100 | 24 | 8.7 |
| 200 | 38.3 | 16.6 |
| 500 | 75.1 | 38.2 |

## D. Tỷ lệ thua (%) vs đối thủ hoàn hảo: chọn theo N và theo W/N

| iterations | N lớn nhất | W/N lớn nhất |
|---|---|---|
| 10 | 65 | 48 |
| 25 | 38 | 35 |
| 50 | 21 | 21 |
| 100 | 11 | 16 |
| 200 | 9 | 3 |

## E. Tại thế cờ thử nghiệm (nước đúng duy nhất là chặn ô 0,1)

| iterations | runs | pct_N_pick_correct | pct_WN_pick_correct | pct_two_rules_differ | avg_N_of_WN_pick |
|---|---|---|---|---|---|
| 10 | 200 | 53 | 55 | 12.5 | 2.8 |
| 20 | 200 | 74.5 | 74.5 | 11 | 5.9 |
| 50 | 200 | 99 | 99 | 0.5 | 19.1 |
| 100 | 200 | 100 | 100 | 0 | 47.5 |

## F. Bàn lớn: MCTS vs Minimax

| policy | win | draw | loss | sec_per_game |
|---|---|---|---|---|
| random | 0 | 0 | 50 | 0.0811 |
| heuristic | 2 | 0 | 48 | 0.5352 |

## G. Heuristic rollout vs random rollout (bàn lớn)

| random_iterations | heuristic_iterations | win | draw | loss | sec_per_game |
|---|---|---|---|---|---|
| 100 | 100 | 42 | 0 | 8 | 0.5766 |
| 1000 | 100 | 21 | 0 | 29 | 1.0014 |
