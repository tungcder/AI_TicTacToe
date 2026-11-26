# Bảng số liệu thực nghiệm (tự sinh bởi plot_results.py)

## A. Số nút duyệt

|  | Minimax | Alpha-Beta | Alpha-Beta + sắp xếp nước | Giảm (Alpha-Beta) | Giảm (có sắp xếp) |
|---|---|---|---|---|---|
| 3x3 bàn trống / độ sâu 3 | 65 | 25 | 23 | 2.6 | 2.8 |
| 3x3 bàn trống / độ sâu 5 | 2081 | 339 | 307 | 6.1 | 6.8 |
| 3x3 bàn trống / độ sâu 9 | 55505 | 2459 | 431 | 22.6 | 128.8 |
| 3x3 sau 2 nước / độ sâu 3 | 259 | 125 | 81 | 2.1 | 3.2 |
| 3x3 sau 2 nước / độ sâu 5 | 2923 | 522 | 191 | 5.6 | 15.3 |
| 3x3 sau 2 nước / độ sâu 7 | 6811 | 831 | 263 | 8.2 | 25.9 |
| 10x10 giữa ván 1 / độ sâu 1 | 16 | 16 | 16 | 1 | 1 |
| 10x10 giữa ván 1 / độ sâu 2 | 306 | 112 | 48 | 2.7 | 6.4 |
| 10x10 giữa ván 1 / độ sâu 3 | 6174 | 1140 | 410 | 5.4 | 15.1 |
| 10x10 giữa ván 2 / độ sâu 1 | 20 | 20 | 20 | 1 | 1 |
| 10x10 giữa ván 2 / độ sâu 2 | 460 | 279 | 86 | 1.6 | 5.3 |
| 10x10 giữa ván 2 / độ sâu 3 | 11012 | 10572 | 1173 | 1 | 9.4 |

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
| 2000 | 94 | 96 | 94 | 96 |
| 5000 | 98 | 98 | 89 | 94 |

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
| 2000 | 0 | 0 | 0 | 0 |
| 5000 | 0 | 0 | 0 | 0 |

(mỗi ô: 100 ván, đổi lượt đi trước)

## C. Rollout, tỷ lệ thắng (%) vs Random

| iterations | rollout heuristic | rollout random |
|---|---|---|
| 10 | 95 | 83 |
| 25 | 92 | 87 |
| 50 | 94 | 89 |
| 100 | 93 | 94 |
| 200 | 93 | 95 |
| 500 | 96 | 95 |
| 1000 | 96 | 98 |
| 2000 | 98 | 98 |

## C. Rollout, tỷ lệ thua (%) vs đối thủ hoàn hảo

| iterations | rollout heuristic | rollout random |
|---|---|---|
| 10 | 25 | 59 |
| 25 | 4 | 34 |
| 50 | 1 | 18 |
| 100 | 12 | 10 |
| 200 | 4 | 7 |
| 500 | 0 | 0 |
| 1000 | 0 | 0 |
| 2000 | 0 | 0 |

## C. Thời gian mỗi ván

| iterations | rollout heuristic (ms/ván) | rollout random (ms/ván) |
|---|---|---|
| 10 | 2.1 | 0.8 |
| 25 | 4.4 | 1.5 |
| 50 | 7.5 | 2.6 |
| 100 | 12.1 | 4.9 |
| 200 | 19.7 | 9.3 |
| 500 | 39.6 | 23.6 |
| 1000 | 72.7 | 41.3 |
| 2000 | 120.6 | 81.1 |

## D. Tỷ lệ thua (%) vs đối thủ hoàn hảo: chọn theo N và theo W/N

| iterations | N lớn nhất | W/N lớn nhất |
|---|---|---|
| 10 | 65 | 48 |
| 25 | 38 | 35 |
| 50 | 21 | 21 |
| 100 | 11 | 16 |
| 200 | 9 | 3 |
| 500 | 0 | 0 |
| 1000 | 0 | 0 |

## E. Tại thế cờ thử nghiệm (nước đúng duy nhất là chặn ô 0,1)

| iterations | runs | pct_N_pick_correct | pct_WN_pick_correct | pct_two_rules_differ | avg_N_of_WN_pick | seed |
|---|---|---|---|---|---|---|
| 10 | 200 | 53 | 55 | 12.5 | 2.8 | 0 |
| 20 | 200 | 74.5 | 74.5 | 11 | 5.9 | 0 |
| 50 | 200 | 99 | 99 | 0.5 | 19.1 | 0 |
| 100 | 200 | 100 | 100 | 0 | 47.5 | 0 |

## F. Bàn lớn: MCTS vs Minimax

| policy | win | draw | loss | sec_per_game |
|---|---|---|---|---|
| random | 2 | 0 | 98 | 0.0381 |
| heuristic | 24 | 0 | 76 | 0.1653 |

## G. Heuristic rollout vs random rollout (bàn lớn)

| random_iterations | heuristic_iterations | win | draw | loss | sec_per_game |
|---|---|---|---|---|---|
| 100 | 100 | 88 | 0 | 12 | 0.1885 |
| 1000 | 100 | 52 | 0 | 48 | 0.4914 |

## H1. Kiểm chứng 'không thua' bằng nhiều ván (3x3)

|  | games | win | draw | loss |
|---|---|---|---|---|
| perfect / 1000 it | 400 | 0 | 400 | 0 |
| perfect / 2000 it | 400 | 0 | 400 | 0 |
| perfect / 5000 it | 200 | 0 | 200 | 0 |
| random / 1000 it | 400 | 374 | 25 | 1 |
| random / 2000 it | 400 | 382 | 18 | 0 |
| random / 5000 it | 200 | 190 | 10 | 0 |

## H2. Duyệt vét cạn mọi chuỗi nước đi của đối thủ (3x3)

| cấu hình | bên | số lần lặp | số quyết định MCTS | số chiến lược đối thủ | số ván thua | số lần lặp có thua |
|---|---|---|---|---|---|---|
| 200 it | X (đi trước) | 10 | 1174 | 886 | 0 | 0 |
| 200 it | O (đi sau) | 10 | 6603 | 5062 | 139 | 10 |
| 500 it | X (đi trước) | 5 | 555 | 421 | 0 | 0 |
| 500 it | O (đi sau) | 5 | 3213 | 2427 | 0 | 0 |
| 1000 it | X (đi trước) | 5 | 593 | 445 | 0 | 0 |
| 1000 it | O (đi sau) | 5 | 3201 | 2419 | 0 | 0 |
| 2000 it | X (đi trước) | 3 | 359 | 269 | 0 | 0 |
| 2000 it | O (đi sau) | 3 | 1899 | 1437 | 0 | 0 |
| 5000 it | X (đi trước) | 1 | 115 | 87 | 0 | 0 |
| 5000 it | O (đi sau) | 1 | 630 | 477 | 0 | 0 |
| 200 it + tactics | X (đi trước) | 10 | 970 | 760 | 0 | 0 |
| 200 it + tactics | O (đi sau) | 10 | 6066 | 4650 | 59 | 10 |
| 1000 it + tactics | X (đi trước) | 5 | 485 | 380 | 0 | 0 |
| 1000 it + tactics | O (đi sau) | 5 | 3000 | 2285 | 0 | 0 |

## I. Luật 5 quân, bàn 10x10/5

| player | experiment | opponent | budget | games | win | draw | loss | avg_iter_per_move | sec_per_game |
|---|---|---|---|---|---|---|---|---|---|
| heuristic 100it vs random 100it | I1 | MCTS random | 100 iteration | 30 | 28 | 0 | 2 |  | 1.3831 |
| MCTS rollout random | I2 | Minimax d2 | 0.3s/nước | 30 | 0 | 0 | 30 | 988 | 1.7464 |
| MCTS rollout random + tactics | I2 | Minimax d2 | 0.3s/nước | 30 | 0 | 0 | 30 | 755 | 1.5924 |
| MCTS rollout heuristic | I2 | Minimax d2 | 0.3s/nước | 30 | 0 | 0 | 30 | 355 | 2.2804 |
| MCTS rollout heuristic + tactics | I2 | Minimax d2 | 0.3s/nước | 30 | 1 | 0 | 29 | 180 | 2.4357 |
| MCTS random + tactics 100it | I3 | Minimax d2 | 100 iteration | 30 | 0 | 0 | 30 | 79 | 0.1659 |
| MCTS random + tactics 500it | I3 | Minimax d2 | 500 iteration | 30 | 0 | 0 | 30 | 396 | 0.7551 |
| MCTS random + tactics 2000it | I3 | Minimax d2 | 2000 iteration | 30 | 0 | 0 | 30 | 1617 | 3.9431 |
| MCTS random + tactics 5000it | I3 | Minimax d2 | 5000 iteration | 30 | 2 | 2 | 26 | 4156 | 12.084 |

## Thông tin tái lập (meta.json)

- Python 3.12.3 (CPython), Linux-6.18.44-fc-v880-x86_64-with-glibc2.39
- CPU: Intel(R) Xeon(R) Processor @ 2.30GHz (1 nhân)
- seed = 0, số ván mỗi cấu hình = 100, bàn 10x10: 30 ván, 0.3s/nước
- git commit: 6f0ccb7 (có thay đổi chưa commit)
