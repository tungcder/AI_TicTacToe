"""Chạy toàn bộ thực nghiệm và xuất CSV vào experiments/results/.

Dùng trực tiếp code của dự án: Game (game.py), find_best_move (ai/minimax.py) và
mcts_search (ai/mcts.py). File này chỉ thêm các đối thủ chuẩn (random, hoàn hảo trên 3x3)
và phần tổ chức các ván đấu.

Cách dùng (chạy từ thư mục gốc của dự án):
    python experiments/run_experiments.py                  # A-E, mỗi cấu hình 100 ván
    python experiments/run_experiments.py --only F G --games 50
    python experiments/run_experiments.py --quick          # chạy thử rất nhanh
    python experiments/run_experiments.py --only B --games 200 --seed 7

Các thí nghiệm:
    A  Minimax thuần vs Alpha-Beta vs Alpha-Beta + move ordering: số nút duyệt, thời gian
    B  MCTS: ảnh hưởng của c và số iteration lên tỷ lệ thắng (rollout random)
    C  Rollout random vs heuristic (3x3)
    D  Chọn nước theo N lớn nhất vs W/N lớn nhất
    E  Số liệu W, N, W/N của các nút con tại nút gốc (minh họa mục D)
    F  Bàn 6x6 (thắng 4): MCTS vs Minimax độ sâu 2
    G  Bàn 6x6 (thắng 4): MCTS rollout heuristic đấu trực tiếp MCTS rollout random

Kết quả trong mỗi ván được tính từ góc nhìn của AI đang khảo sát; mỗi cấu hình chơi
n ván, một nửa AI đi trước, một nửa đi sau.
"""
import argparse
import csv
import math
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from game import PLAYER_O, PLAYER_X, Game          # noqa: E402
from ai.mcts import mcts_search                    # noqa: E402
from ai.minimax import find_best_move              # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
C_VALUES = [0.5, 1.0, 1.4, 2.0]
ITERATIONS = [10, 25, 50, 100, 200, 500, 1000]
SQRT2 = math.sqrt(2)


# ---------------------------------------------------------------------------
# Đối thủ
# ---------------------------------------------------------------------------
def random_player(game):
    """Đi ngẫu nhiên trong các ô trống."""
    return random.choice(game.get_valid_moves())


_perfect_cache = {}
_LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


def _solve(board, player):
    """Negamax chính xác cho 3x3. Trả về giá trị (1 thắng, 0 hòa, -1 thua) cho `player`."""
    key = (board, player)
    if key in _perfect_cache:
        return _perfect_cache[key]
    for a, b, c in _LINES:
        if board[a] != 0 and board[a] == board[b] == board[c]:
            v = 1 if board[a] == player else -1
            _perfect_cache[key] = v
            return v
    if 0 not in board:
        _perfect_cache[key] = 0
        return 0
    best = -2
    for i in range(9):
        if board[i] == 0:
            nb = board[:i] + (player,) + board[i + 1:]
            best = max(best, -_solve(nb, -player))
    _perfect_cache[key] = best
    return best


def perfect_player(game):
    """Đối thủ hoàn hảo trên 3x3, chọn ngẫu nhiên giữa các nước tối ưu."""
    assert game.size == 3 and game.win_length == 3, "perfect_player chỉ dùng cho 3x3"
    board = tuple(c for row in game.board for c in row)
    p = game.current_player
    scored = []
    for i in range(9):
        if board[i] == 0:
            nb = board[:i] + (p,) + board[i + 1:]
            scored.append((-_solve(nb, -p), (i // 3, i % 3)))
    best = max(s for s, _ in scored)
    return random.choice([m for s, m in scored if s == best])


def make_mcts_player(iterations, c, policy="random", select="N"):
    """MCTS thật của dự án. select="N": nước của mcts_search (N lớn nhất);
    select="WN": chọn nước có W/N lớn nhất trong cùng các thống kê (để so sánh ở mục D)."""
    def player(game):
        r = mcts_search(game, iterations=iterations, c=c, policy=policy, return_stats=True)
        if select == "N":
            return r["move"]
        return max(r["stats"], key=lambda s: s[3])[0]
    return player


def make_minimax_player(depth):
    return lambda game: find_best_move(game, depth=depth)


# ---------------------------------------------------------------------------
# Chạy ván đấu
# ---------------------------------------------------------------------------
def play_game(player_x, player_o, size=3, win=3):
    """Trả về (winner, số nước đi). winner: 1 = X, -1 = O, 0 = hòa."""
    g = Game(size, win)
    moves = 0
    while not g.is_game_over():
        f = player_x if g.current_player == PLAYER_X else player_o
        r, c = f(g)
        if not g.make_move(r, c, g.current_player):
            raise RuntimeError(f"Nước đi không hợp lệ: {(r, c)}")
        moves += 1
    return g.check_winner(), moves


def match(agent, opponent, n_games=50, size=3, win=3, seed=0):
    """AI thi đấu n_games ván, đổi lượt đi trước. Trả về dict thắng/hòa/thua và thời gian."""
    random.seed(seed)
    res = {"win": 0, "draw": 0, "loss": 0}
    t0 = time.perf_counter()
    for i in range(n_games):
        ai_is_x = i % 2 == 0
        w, _ = play_game(agent if ai_is_x else opponent, opponent if ai_is_x else agent, size, win)
        if w == 0:
            res["draw"] += 1
        elif (w == PLAYER_X) == ai_is_x:
            res["win"] += 1
        else:
            res["loss"] += 1
    res["time"] = time.perf_counter() - t0
    res["n"] = n_games
    return res


def summarize(res):
    n = res["n"]
    return {
        "games": n,
        "win": res["win"], "draw": res["draw"], "loss": res["loss"],
        "win_rate": round(res["win"] / n, 4),
        "draw_rate": round(res["draw"] / n, 4),
        "loss_rate": round(res["loss"] / n, 4),
        "sec_per_game": round(res["time"] / n, 4),
    }


def write_csv(name, rows):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  -> {path} ({len(rows)} dòng)", flush=True)


# ---------------------------------------------------------------------------
# Các thí nghiệm
# ---------------------------------------------------------------------------
def exp_A(**_):
    """Minimax thuần vs Alpha-Beta vs Alpha-Beta + move ordering."""
    print("[A] Minimax vs Alpha-Beta", flush=True)
    rows = []

    g1 = Game(3, 3)
    g2 = Game(3, 3); g2.make_move(1, 1, 1); g2.make_move(0, 0, -1)
    g3 = Game(); g3.make_move(5, 5, 1); g3.make_move(5, 6, -1); g3.make_move(4, 4, 1); g3.make_move(6, 6, -1)
    g4 = Game(); g4.make_move(4, 4, 1); g4.make_move(4, 5, -1); g4.make_move(5, 5, 1)
    g4.make_move(3, 3, -1); g4.make_move(6, 6, 1); g4.make_move(5, 4, -1)
    positions = {"3x3 bàn trống": (g1, [3, 5, 9]), "3x3 sau 2 nước": (g2, [3, 5, 7]),
                 "10x10 giữa ván 1": (g3, [1, 2, 3]), "10x10 giữa ván 2": (g4, [1, 2, 3])}
    methods = [("Minimax", False, False), ("Alpha-Beta", True, False), ("Alpha-Beta + sắp xếp nước", True, True)]

    for name, (g, depths) in positions.items():
        for d in depths:
            scores = set()
            for label, prune, order in methods:
                r = find_best_move(g, depth=d, use_pruning=prune, return_stats=True, use_ordering=order)
                scores.add(r["score"])
                rows.append({"position": name, "depth": d, "method": label, "nodes": r["nodes"],
                             "time_sec": round(r["time"], 4), "best_move": f"{r['move'][0]},{r['move'][1]}",
                             "score": r["score"]})
                print(f"  {name:18s} d={d} {label:26s} nodes={r['nodes']:7d} t={r['time']:.3f}s", flush=True)
            # cắt tỉa không được làm đổi điểm số tối ưu
            assert len(scores) == 1, f"Điểm khác nhau giữa các phương pháp ở {name}, độ sâu {d}: {scores}"
    write_csv("A_minimax_vs_alphabeta.csv", rows)


def exp_B(n_games, seed, iterations, **_):
    """Ảnh hưởng của c và số iteration (3x3, rollout random)."""
    print("[B] MCTS: c x iteration", flush=True)
    rows = []
    for opp_name, opp in (("random", random_player), ("perfect", perfect_player)):
        for c in C_VALUES:
            for it in iterations:
                res = match(make_mcts_player(it, c, "random"), opp, n_games, seed=seed + 1000 + it)
                rows.append({"opponent": opp_name, "c": c, "iterations": it, **summarize(res)})
                r = rows[-1]
                print(f"  vs {opp_name:7s} c={c:<3} it={it:5d} W/D/L={r['win']}/{r['draw']}/{r['loss']}", flush=True)
    write_csv("B_mcts_c_iterations.csv", rows)


def exp_C(n_games, seed, iterations, **_):
    """Rollout random vs heuristic (3x3, c = sqrt(2))."""
    print("[C] Rollout random vs heuristic", flush=True)
    rows = []
    for opp_name, opp in (("random", random_player), ("perfect", perfect_player)):
        for policy in ("random", "heuristic"):
            for it in iterations:
                res = match(make_mcts_player(it, SQRT2, policy), opp, n_games, seed=seed + 2000 + it)
                rows.append({"opponent": opp_name, "policy": policy, "iterations": it, **summarize(res)})
                r = rows[-1]
                print(f"  vs {opp_name:7s} {policy:9s} it={it:5d} W/D/L={r['win']}/{r['draw']}/{r['loss']}"
                      f" {r['sec_per_game']:.3f}s/ván", flush=True)
    write_csv("C_rollout_compare.csv", rows)


def exp_D(n_games, seed, iterations, **_):
    """Chọn nước theo N vs theo W/N (3x3, đối thủ hoàn hảo, c = sqrt(2))."""
    print("[D] Tiêu chí chọn nước: N vs W/N", flush=True)
    rows = []
    for sel in ("N", "WN"):
        for it in iterations:
            res = match(make_mcts_player(it, SQRT2, "random", sel), perfect_player, n_games, seed=seed + 3000 + it)
            rows.append({"select": "N lớn nhất" if sel == "N" else "W/N lớn nhất", "iterations": it, **summarize(res)})
            r = rows[-1]
            print(f"  {r['select']:13s} it={it:4d} W/D/L={r['win']}/{r['draw']}/{r['loss']}", flush=True)
    write_csv("D_select_N_vs_WN.csv", rows)


def exp_E(runs, seed, **_):
    """Tại một thế cờ cố định: chọn theo N và theo W/N khác nhau thế nào? Lưu W, N, W/N."""
    print("[E] Thống kê W, N, W/N tại nút gốc", flush=True)
    g = Game(3, 3)
    g.make_move(1, 1, PLAYER_X)
    g.make_move(0, 0, PLAYER_O)
    g.make_move(2, 2, PLAYER_X)
    g.make_move(0, 2, PLAYER_O)          # lượt X; O đe dọa hàng trên, nước đúng duy nhất là chặn (0,1)
    correct = (0, 1)
    random.seed(seed + 7)
    rows_detail, rows_sum = [], []
    for it in (10, 20, 50, 100):
        differ, n_of_wn_pick, ok_N, ok_WN = 0, [], 0, 0
        for run in range(runs):
            r = mcts_search(g, iterations=it, c=SQRT2, policy="random", return_stats=True)
            wn_pick = max(r["stats"], key=lambda s: s[3])
            n_pick = r["move"]
            differ += wn_pick[0] != n_pick
            n_of_wn_pick.append(wn_pick[2])
            ok_N += n_pick == correct
            ok_WN += wn_pick[0] == correct
            if run == 0:
                for mv, W, N, wn in sorted(r["stats"], key=lambda s: -s[2]):
                    rows_detail.append({"iterations": it, "move": f"{mv[0]},{mv[1]}",
                                        "W": W, "N": N, "W_over_N": round(wn, 4)})
        rows_sum.append({"iterations": it, "runs": runs,
                         "pct_N_pick_correct": round(100 * ok_N / runs, 1),
                         "pct_WN_pick_correct": round(100 * ok_WN / runs, 1),
                         "pct_two_rules_differ": round(100 * differ / runs, 1),
                         "avg_N_of_WN_pick": round(sum(n_of_wn_pick) / runs, 1)})
        s = rows_sum[-1]
        print(f"  it={it}: đúng(N)={s['pct_N_pick_correct']}% đúng(W/N)={s['pct_WN_pick_correct']}% "
              f"khác nhau={s['pct_two_rules_differ']}% N TB của nước W/N={s['avg_N_of_WN_pick']}", flush=True)
    write_csv("E_root_stats_detail.csv", rows_detail)
    write_csv("E_root_stats_summary.csv", rows_sum)


def exp_F(n_games, seed, iterations=100, size=6, win=4, depth=2, **_):
    """Bàn lớn hơn: MCTS vs Minimax Alpha-Beta giới hạn độ sâu."""
    print(f"[F] {size}x{size} (thắng {win}): MCTS {iterations} it vs Minimax độ sâu {depth}", flush=True)
    rows = []
    for policy in ("random", "heuristic"):
        res = match(make_mcts_player(iterations, SQRT2, policy), make_minimax_player(depth),
                    n_games, size, win, seed=seed + 4000)
        rows.append({"board": f"{size}x{size}/{win}", "policy": policy, "iterations": iterations,
                     "minimax_depth": depth, **summarize(res)})
        r = rows[-1]
        print(f"  {policy:9s} W/D/L={r['win']}/{r['draw']}/{r['loss']} {r['sec_per_game']:.2f}s/ván", flush=True)
    write_csv("F_large_board.csv", rows)


def exp_G(n_games, seed, iterations=100, size=6, win=4, multipliers=(1, 10), **_):
    """MCTS rollout heuristic đấu trực tiếp MCTS rollout random.

    multiplier = 1 : cùng số iteration. multiplier = 10 : random được chạy nhiều gấp 10 lần
    (để xem rollout heuristic có còn lợi khi random được bù bằng nhiều mô phỏng hơn).
    """
    print(f"[G] {size}x{size} (thắng {win}): heuristic ({iterations} it) vs random rollout", flush=True)
    rows = []
    for m in multipliers:
        opp = make_mcts_player(iterations * m, SQRT2, "random")
        res = match(make_mcts_player(iterations, SQRT2, "heuristic"), opp, n_games, size, win, seed=seed + 5000 + m)
        rows.append({"board": f"{size}x{size}/{win}", "heuristic_iterations": iterations,
                     "random_iterations": iterations * m, **summarize(res)})
        r = rows[-1]
        print(f"  heuristic {iterations} it vs random {iterations * m} it: W/D/L="
              f"{r['win']}/{r['draw']}/{r['loss']} {r['sec_per_game']:.2f}s/ván", flush=True)
    write_csv("G_heuristic_vs_random_rollout.csv", rows)


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true", help="ít ván, ít iteration (chỉ để thử)")
    ap.add_argument("--games", type=int, default=100, help="số ván mỗi cấu hình (nên chẵn)")
    ap.add_argument("--seed", type=int, default=0, help="hạt giống ngẫu nhiên (để tái lập kết quả)")
    ap.add_argument("--only", nargs="*", default=list("ABCDE"), help="chọn thí nghiệm: A B C D E F G")
    args = ap.parse_args()

    only = [x.upper() for x in args.only]
    bad = [x for x in only if x not in "ABCDEFG" or len(x) != 1]
    if bad:
        ap.error(f"Thí nghiệm không hợp lệ: {bad}")

    games = 10 if args.quick else args.games
    if games < 2 or games % 2:
        print(f"Cảnh báo: số ván {games} không chẵn, lượt đi trước sẽ không cân bằng.")
    its = [10, 50, 200] if args.quick else ITERATIONS
    its_c = [10, 50, 200] if args.quick else [10, 25, 50, 100, 200, 500]
    its_d = [10, 50, 200] if args.quick else [10, 25, 50, 100, 200]
    runs_e = 20 if args.quick else 200

    t0 = time.time()
    common = dict(n_games=games, seed=args.seed)
    if "A" in only: exp_A()
    if "B" in only: exp_B(iterations=its, **common)
    if "C" in only: exp_C(iterations=its_c, **common)
    if "D" in only: exp_D(iterations=its_d, **common)
    if "E" in only: exp_E(runs=runs_e, seed=args.seed)
    if "F" in only: exp_F(**common)
    if "G" in only: exp_G(**common)
    print(f"Xong sau {time.time() - t0:.1f}s")