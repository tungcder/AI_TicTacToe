"""Kiểm thử nhanh cho phần lõi. Chạy từ thư mục gốc:  python -m pytest -q   (hoặc  python tests/test_core.py)"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import EMPTY, PLAYER_O, PLAYER_X, Game          # noqa: E402
from ai.evaluation import score_move                       # noqa: E402
from ai.minimax import find_best_move                      # noqa: E402
from ai.mcts import mcts_search                            # noqa: E402
from ai.rollout import (                                   # noqa: E402
    rollout,
    rollout_heuristic,
    rollout_random,
)


def test_score_move_prefers_winning_cell():
    """Hồi quy cho lỗi chọn đoạn sai: ô thắng ngay phải có điểm cao hơn ô xa quân."""
    g = Game(10, 5)
    for c in range(1, 5):
        g.board[5][c] = PLAYER_X
    for cell in ((5, 5), (5, 0)):                      # hai đầu của hàng 4 quân
        assert score_move(g, cell, PLAYER_X, PLAYER_O) > score_move(g, (0, 0), PLAYER_X, PLAYER_O) * 100
        assert score_move(g, cell, PLAYER_X, PLAYER_O) > score_move(g, (9, 9), PLAYER_X, PLAYER_O) * 100


def test_score_move_blocks_opponent_four():
    g = Game(10, 5)
    for c in range(1, 5):
        g.board[5][c] = PLAYER_O
    block = score_move(g, (5, 5), PLAYER_X, PLAYER_O)
    far = score_move(g, (0, 0), PLAYER_X, PLAYER_O)
    assert block > far * 100


def test_score_move_symmetric_directions():
    """Cùng một thế cờ xoay/lật phải cho cùng điểm (kiểm tra cả 4 hướng như nhau)."""
    vals = []
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
        g = Game(10, 5)
        r0, c0 = (4, 4) if dc != -1 else (4, 5)
        for i in range(1, 4):
            g.board[r0 + i * dr][c0 + i * dc] = PLAYER_X
        vals.append(round(score_move(g, (r0, c0), PLAYER_X, PLAYER_O), 1))
    assert max(vals) - min(vals) < 1.0, vals


def test_incremental_winner_matches_full_scan():
    random.seed(0)
    for _ in range(200):
        g = Game(10, 5)
        while not g.is_game_over():
            r, c = random.choice(g.get_valid_moves())
            g.make_move(r, c, g.current_player)
        assert g.check_winner() == g.scan_winner()


def test_alphabeta_same_score_as_minimax():
    g = Game(3, 3)
    g.make_move(1, 1, PLAYER_X)
    for depth in (3, 5, 9):
        a = find_best_move(g, depth=depth, use_pruning=False, return_stats=True)
        b = find_best_move(g, depth=depth, use_pruning=True, return_stats=True)
        c = find_best_move(g, depth=depth, use_pruning=True, return_stats=True, use_ordering=False)
        assert a["score"] == b["score"] == c["score"]
        assert b["nodes"] <= a["nodes"]


def test_minimax_blocks_and_wins():
    g = Game(10, 5)
    for c in range(1, 5):
        g.board[5][c] = PLAYER_X
    g.recompute_state()
    g.current_player = PLAYER_X
    assert find_best_move(g, depth=2) in ((5, 0), (5, 5))     # thắng ngay
    g.current_player = PLAYER_O
    assert find_best_move(g, depth=2) in ((5, 0), (5, 5))     # phải chặn


def test_mcts_blocks_obvious_threat():
    g = Game(3, 3)
    g.make_move(1, 1, PLAYER_X)
    g.make_move(0, 0, PLAYER_O)
    g.make_move(2, 2, PLAYER_X)
    g.make_move(0, 2, PLAYER_O)                              # O đe dọa hàng trên -> X phải chặn (0,1)
    random.seed(1)
    assert mcts_search(g, iterations=1500) == (0, 1)


def test_mcts_edge_cases():
    g = Game(3, 3)
    assert mcts_search(g, iterations=0) is not None
    assert mcts_search(g, iterations=5, policy="heuristic") is not None


def test_rollout_returns_valid_result():
    random.seed(2)
    assert rollout_random(Game(6, 4)) in (PLAYER_X, PLAYER_O, EMPTY)
    assert rollout_heuristic(Game(6, 4)) in (PLAYER_X, PLAYER_O, EMPTY)
    for policy in ("random", "heuristic"):
        assert rollout(Game(6, 4), policy) in (PLAYER_X, PLAYER_O, EMPTY)


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("OK  ", name)
