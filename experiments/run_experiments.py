"""
Experiment runner for the group's AI_TicTacToe project.

Run from the project root:
    python -m experiments.run_experiments
    python -m experiments.run_experiments --suite minimax --games 50
    python -m experiments.run_experiments --suite mcts --games 50 --iterations 100,300,500,1000
    python -m experiments.run_experiments --suite rollout --games 50

The script uses the project's Game, Node, rollout, and evaluation modules.
For a fair Minimax-vs-AlphaBeta comparison, it benchmarks an unpruned Minimax
reference against Alpha-Beta using the same evaluation and candidate generation.
"""

from __future__ import annotations

import argparse
import csv
import math
import random
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Allow both `python -m experiments.run_experiments` and direct execution.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from game import EMPTY, PLAYER_O, PLAYER_X, Game
from ai.evaluation import evaluate_board
from ai.mcts import Node
from ai.rollout import choose_policy_move, rollout

Move = Tuple[int, int]

CSV_DIR = PROJECT_ROOT / "results" / "csv"

COMMON_FIELDS = [
    "suite", "configuration", "game_index", "seed",
    "board_size", "win_length", "first_player",
    "tested_side", "winner", "result",
    "c", "iterations", "rollout_policy", "depth",
    "elapsed_ms", "nodes", "iterations_completed",
    "W", "N", "W_over_N", "last_W", "last_N", "last_W_over_N",
    "minimax_nodes", "alphabeta_nodes",
    "minimax_time_ms", "alphabeta_time_ms",
]


def player_name(player: int) -> str:
    if player == PLAYER_X:
        return "X"
    if player == PLAYER_O:
        return "O"
    return "DRAW"


def result_for_tested_player(winner: int, tested_side: int) -> str:
    if winner == EMPTY:
        return "draw"
    return "win" if winner == tested_side else "loss"


def write_rows(path: Path, rows: List[Dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=COMMON_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print(f"\n[CSV] Đã lưu {len(rows)} dòng: {path}")


# ---------------------------------------------------------------------------
# Minimax benchmark: same game rules, candidate moves and evaluation.
# The reference Minimax does NOT prune; Alpha-Beta does.
# ---------------------------------------------------------------------------

def minimax_value(
    game: Game,
    depth: int,
    alpha: float,
    beta: float,
    ai_player: int,
    use_alpha_beta: bool,
    counter: List[int],
) -> float:
    counter[0] += 1

    winner = game.check_winner()
    if winner == ai_player:
        return 1_000_000_000.0
    if winner != EMPTY:
        return -1_000_000_000.0
    if game.is_game_over():
        return 0.0
    if depth <= 0:
        return float(evaluate_board(game, ai_player))

    moves = game.get_candidate_moves(radius=1)
    if not moves:
        return float(evaluate_board(game, ai_player))

    maximizing = game.current_player == ai_player

    if maximizing:
        best_value = -math.inf
        for row, col in moves:
            child = game.clone()
            child.make_move(row, col, child.current_player)
            value = minimax_value(
                child, depth - 1, alpha, beta, ai_player,
                use_alpha_beta, counter
            )
            best_value = max(best_value, value)
            if use_alpha_beta:
                alpha = max(alpha, best_value)
                if alpha >= beta:
                    break
        return best_value

    best_value = math.inf
    for row, col in moves:
        child = game.clone()
        child.make_move(row, col, child.current_player)
        value = minimax_value(
            child, depth - 1, alpha, beta, ai_player,
            use_alpha_beta, counter
        )
        best_value = min(best_value, value)
        if use_alpha_beta:
            beta = min(beta, best_value)
            if alpha >= beta:
                break
    return best_value


def search_minimax_benchmark(
    game: Game, depth: int, use_alpha_beta: bool
) -> Tuple[Optional[Move], int, float]:
    """Return (best_move, visited_recursive_nodes, elapsed_ms)."""
    if game.is_game_over():
        return None, 0, 0.0

    started = time.perf_counter()
    ai_player = game.current_player
    moves = game.get_candidate_moves(radius=1)
    if not moves:
        moves = game.get_valid_moves()

    best_move = None
    best_score = -math.inf
    alpha, beta = -math.inf, math.inf
    counter = [0]

    for row, col in moves:
        child = game.clone()
        child.make_move(row, col, ai_player)
        score = minimax_value(
            child, depth - 1, alpha, beta, ai_player,
            use_alpha_beta, counter
        )
        if best_move is None or score > best_score:
            best_score = score
            best_move = (row, col)

        if use_alpha_beta:
            alpha = max(alpha, best_score)

    elapsed_ms = (time.perf_counter() - started) * 1000.0
    return best_move, counter[0], elapsed_ms


def run_minimax_experiment(games: int, depth: int, seed: int) -> List[Dict]:
    print("\n=== TN01: Minimax không cắt tỉa vs Alpha-Beta ===")
    rows: List[Dict] = []

    for game_index in range(games):
        game_seed = seed + game_index
        random.seed(game_seed)

        # Alternate which algorithm controls X (the first player).
        minimax_side = PLAYER_X if game_index % 2 == 0 else PLAYER_O
        alphabeta_side = -minimax_side
        game = Game()
        mm_nodes = ab_nodes = 0
        mm_time = ab_time = 0.0

        while not game.is_game_over():
            side = game.current_player
            use_ab = side == alphabeta_side
            move, nodes, elapsed = search_minimax_benchmark(
                game, depth=depth, use_alpha_beta=use_ab
            )
            if move is None:
                break

            if use_ab:
                ab_nodes += nodes
                ab_time += elapsed
            else:
                mm_nodes += nodes
                mm_time += elapsed

            if not game.make_move(move[0], move[1], side):
                raise RuntimeError(f"Minimax benchmark returned illegal move {move}")

        winner = game.check_winner()
        minimax_won = winner == minimax_side
        result = "draw" if winner == EMPTY else (
            "minimax" if minimax_won else "alphabeta"
        )

        rows.append({
            "suite": "minimax_vs_alphabeta",
            "configuration": f"depth_{depth}",
            "game_index": game_index + 1,
            "seed": game_seed,
            "board_size": game.size,
            "win_length": game.win_length,
            "first_player": "X",
            "tested_side": player_name(minimax_side),
            "winner": player_name(winner),
            "result": result,
            "depth": depth,
            "minimax_nodes": mm_nodes,
            "alphabeta_nodes": ab_nodes,
            "minimax_time_ms": round(mm_time, 3),
            "alphabeta_time_ms": round(ab_time, 3),
            "nodes": mm_nodes + ab_nodes,
            "elapsed_ms": round(mm_time + ab_time, 3),
        })

        if (game_index + 1) % 10 == 0 or game_index + 1 == games:
            print(f"  Đã chạy {game_index + 1}/{games} ván")

    write_rows(CSV_DIR / "minimax_vs_alphabeta.csv", rows)
    return rows


# ---------------------------------------------------------------------------
# Instrumented MCTS. It uses the project's Node/UCT and rollout() functions.
# The small wrapper exposes root-child W and N for the experiment CSV.
# ---------------------------------------------------------------------------

def mcts_search_with_stats(
    game: Game,
    iterations: int,
    c: float,
    policy: str,
    radius: int = 1,
) -> Tuple[Optional[Move], Dict[str, float]]:
    if game.is_game_over():
        return None, {
            "nodes": 0, "iterations_completed": 0,
            "W": 0.0, "N": 0, "W_over_N": 0.0, "elapsed_ms": 0.0,
        }

    started = time.perf_counter()
    root = Node(game.clone(), radius=radius)
    completed = 0
    expanded_nodes = 0

    for _ in range(iterations):
        node = root

        # 1. Selection
        while not node.untried and node.children:
            node = max(node.children, key=lambda child: child.uct(c))

        # 2. Expansion
        if node.untried:
            move = node.untried.pop()
            next_state = node.state.clone()
            next_state.make_move(move[0], move[1], next_state.current_player)
            child = Node(next_state, parent=node, move=move, radius=radius)
            node.children.append(child)
            node = child
            expanded_nodes += 1

        # 3. Simulation
        winner = rollout(node.state, policy)

        # 4. Backpropagation (same reward convention as ai/mcts.py)
        while node is not None:
            node.N += 1
            if winner == EMPTY:
                node.W += 0.5
            elif winner == node.player:
                node.W += 1.0
            node = node.parent

        completed += 1

        if not root.children and not root.untried:
            break

    elapsed_ms = (time.perf_counter() - started) * 1000.0

    if not root.children:
        return None, {
            "nodes": expanded_nodes,
            "iterations_completed": completed,
            "W": 0.0, "N": 0, "W_over_N": 0.0,
            "elapsed_ms": elapsed_ms,
        }

    # Final move selection: most visited child, as in the group's mcts.py.
    best_child = max(root.children, key=lambda child: child.N)
    win_rate = best_child.W / best_child.N if best_child.N else 0.0

    return best_child.move, {
        "nodes": expanded_nodes,
        "iterations_completed": completed,
        "W": best_child.W,
        "N": best_child.N,
        "W_over_N": win_rate,
        "elapsed_ms": elapsed_ms,
    }


def play_mcts_match(
    game_index: int,
    seed: int,
    iterations: int,
    c: float,
    policy: str,
) -> Dict:
    random.seed(seed)
    game = Game()

    # MCTS alternates between X and O across games.
    mcts_side = PLAYER_X if game_index % 2 == 0 else PLAYER_O

    total_time = 0.0
    total_nodes = 0
    total_iterations = 0
    total_W = 0.0
    total_N = 0
    last_W = 0.0
    last_N = 0
    last_rate = 0.0

    while not game.is_game_over():
        side = game.current_player

        if side == mcts_side:
            move, stats = mcts_search_with_stats(
                game, iterations=iterations, c=c, policy=policy, radius=1
            )
            total_time += stats["elapsed_ms"]
            total_nodes += int(stats["nodes"])
            total_iterations += int(stats["iterations_completed"])
            total_W += stats["W"]
            total_N += int(stats["N"])
            last_W, last_N, last_rate = (
                stats["W"], int(stats["N"]), stats["W_over_N"]
            )
        else:
            # Fixed opponent baseline: greedy heuristic move from rollout.py.
            move = choose_policy_move(game, policy="heuristic")

        if move is None:
            break
        if not game.make_move(move[0], move[1], side):
            raise RuntimeError(f"MCTS experiment returned illegal move {move}")

    winner = game.check_winner()
    result = result_for_tested_player(winner, mcts_side)

    return {
        "tested_side": player_name(mcts_side),
        "winner": player_name(winner),
        "result": result,
        "elapsed_ms": round(total_time, 3),
        "nodes": total_nodes,
        "iterations_completed": total_iterations,
        "W": round(total_W, 3),
        "N": total_N,
        "W_over_N": round(total_W / total_N, 5) if total_N else 0.0,
        "last_W": round(last_W, 3),
        "last_N": last_N,
        "last_W_over_N": round(last_rate, 5),
    }


def run_mcts_parameters(
    games: int, iteration_values: List[int], seed: int
) -> List[Dict]:
    print("\n=== TN02/TN03: Khảo sát c và số iteration của MCTS ===")
    rows: List[Dict] = []
    c_values = [0.5, 1.0, 1.4, 2.0]
    total_configs = len(c_values) * len(iteration_values)
    config_number = 0

    for c in c_values:
        for iterations in iteration_values:
            config_number += 1
            print(
                f"\n  Cấu hình {config_number}/{total_configs}: "
                f"c={c}, iterations={iterations}"
            )
            for game_index in range(games):
                game_seed = seed + config_number * 100_000 + game_index
                stats = play_mcts_match(
                    game_index=game_index,
                    seed=game_seed,
                    iterations=iterations,
                    c=c,
                    policy="heuristic",
                )
                rows.append({
                    "suite": "mcts_parameters",
                    "configuration": f"c_{c}_iter_{iterations}",
                    "game_index": game_index + 1,
                    "seed": game_seed,
                    "board_size": 10,
                    "win_length": 5,
                    "first_player": "X",
                    "c": c,
                    "iterations": iterations,
                    "rollout_policy": "heuristic",
                    **stats,
                })

                if (game_index + 1) % 10 == 0 or game_index + 1 == games:
                    print(f"    Đã chạy {game_index + 1}/{games} ván")

    write_rows(CSV_DIR / "mcts_parameters.csv", rows)
    return rows


def run_rollout_comparison(
    games: int, iterations: int, c: float, seed: int
) -> List[Dict]:
    print("\n=== TN04: Random Rollout vs Heuristic Rollout ===")
    rows: List[Dict] = []

    for policy_index, policy in enumerate(("random", "heuristic")):
        print(f"\n  Policy: {policy}")
        for game_index in range(games):
            game_seed = seed + (policy_index + 1) * 1_000_000 + game_index
            stats = play_mcts_match(
                game_index=game_index,
                seed=game_seed,
                iterations=iterations,
                c=c,
                policy=policy,
            )
            rows.append({
                "suite": "rollout_comparison",
                "configuration": policy,
                "game_index": game_index + 1,
                "seed": game_seed,
                "board_size": 10,
                "win_length": 5,
                "first_player": "X",
                "c": c,
                "iterations": iterations,
                "rollout_policy": policy,
                **stats,
            })

            if (game_index + 1) % 10 == 0 or game_index + 1 == games:
                print(f"    Đã chạy {game_index + 1}/{games} ván")

    write_rows(CSV_DIR / "rollout_comparison.csv", rows)
    return rows


def parse_iterations(value: str) -> List[int]:
    try:
        values = [int(part.strip()) for part in value.split(",") if part.strip()]
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Iteration phải là các số nguyên, ví dụ 100,300,500") from exc

    if not values or any(item <= 0 for item in values):
        raise argparse.ArgumentTypeError("Iteration phải lớn hơn 0.")
    return values


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Chạy thực nghiệm cho dự án AI Tic-Tac-Toe/Gomoku."
    )
    parser.add_argument(
        "--suite",
        choices=("all", "minimax", "mcts", "rollout"),
        default="all",
        help="Nhóm thực nghiệm cần chạy (mặc định: all).",
    )
    parser.add_argument(
        "--games", type=int, default=50,
        help="Số ván mỗi cấu hình, mặc định 50.",
    )
    parser.add_argument(
        "--iterations", type=parse_iterations, default=[100, 300, 500],
        help="Danh sách iteration, ví dụ 100,300,500,1000.",
    )
    parser.add_argument(
        "--depth", type=int, default=2,
        help="Độ sâu Minimax/Alpha-Beta trong TN01 (mặc định 2).",
    )
    parser.add_argument(
        "--rollout-iterations", type=int, default=300,
        help="Iteration cố định cho TN04 (mặc định 300).",
    )
    parser.add_argument(
        "--seed", type=int, default=42,
        help="Seed ngẫu nhiên để có thể tái lập thực nghiệm.",
    )
    args = parser.parse_args()

    if args.games < 1:
        parser.error("--games phải >= 1.")
    if args.depth < 1:
        parser.error("--depth phải >= 1.")
    if args.rollout_iterations < 1:
        parser.error("--rollout-iterations phải >= 1.")

    print("AI_TicTacToe - EXPERIMENT RUNNER")
    print(f"Số ván/cấu hình: {args.games}")
    print(f"Iteration: {args.iterations}")
    print(f"Thư mục kết quả: {CSV_DIR}")

    if args.suite in ("all", "minimax"):
        run_minimax_experiment(args.games, args.depth, args.seed)

    if args.suite in ("all", "mcts"):
        run_mcts_parameters(args.games, args.iterations, args.seed)

    if args.suite in ("all", "rollout"):
        run_rollout_comparison(
            args.games, args.rollout_iterations, 1.4, args.seed
        )

    print("\nHoàn tất thực nghiệm.")
    print("Tiếp theo chạy: python -m experiments.plot_results")


if __name__ == "__main__":
    main()
