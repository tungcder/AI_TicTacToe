from random import choice, random
from typing import Optional, Tuple

from ai.evaluation import score_move
from game import EMPTY, Game


Move = Tuple[int, int]
POLICIES = ("random", "heuristic")

# Xác suất đi ngẫu nhiên trong rollout heuristic. Nếu = 0 thì rollout gần như tất định
# (luôn đi nước điểm cao nhất) nên các lần mô phỏng giống hệt nhau, thiếu đa dạng.
ROLLOUT_EPSILON = 0.2


def choose_policy_move(
    game_snapshot: Game, policy: str = "heuristic", epsilon: float = 0.0
) -> Optional[Move]:
    """Chọn một nước cho rollout hoặc cho một lượt AI độc lập.

    Heuristic: thắng ngay > chặn đối thủ thắng ngay > nước có điểm cao nhất.
    Với xác suất `epsilon` thì đi một nước ngẫu nhiên trong các nước ứng viên.
    """
    _validate_policy(policy)
    if game_snapshot.is_game_over():
        return None

    if policy == "random":
        moves = game_snapshot.get_valid_moves()
        return choice(moves) if moves else None

    moves = game_snapshot.get_candidate_moves()
    if not moves:
        moves = game_snapshot.get_valid_moves()
    if not moves:
        return None

    player = game_snapshot.current_player
    opponent = -player

    # Kiểm tra thắng cục bộ, không cần sao chép trạng thái
    winning_moves = [m for m in moves if game_snapshot.is_winning_move(m[0], m[1], player)]
    if winning_moves:
        return choice(winning_moves)

    opponent_wins = [m for m in moves if game_snapshot.is_winning_move(m[0], m[1], opponent)]
    if opponent_wins:
        return choice(opponent_wins)

    if epsilon > 0 and random() < epsilon:
        return choice(moves)

    scores = {m: score_move(game_snapshot, m, player, opponent) for m in moves}
    best_score = max(scores.values())
    return choice([m for m, s in scores.items() if s == best_score])


def rollout_random(game_snapshot: Game) -> int:
    """Mô phỏng ngẫu nhiên hoàn toàn đến hết ván và trả về kết quả (PLAYER_X, PLAYER_O hoặc EMPTY).

    Các nước đi được chọn ngẫu nhiên đồng đều trong các nước hợp lệ.
    """
    simulated_game = game_snapshot.clone()
    while not simulated_game.is_game_over():
        moves = simulated_game.get_valid_moves()
        if not moves:
            break
        move = choice(moves)
        if not simulated_game.make_move(move[0], move[1], simulated_game.current_player):
            raise RuntimeError(f"Rollout random returned an illegal move: {move}.")
    return simulated_game.check_winner()


def rollout_heuristic(game_snapshot: Game, epsilon: float = ROLLOUT_EPSILON) -> int:
    """Mô phỏng theo hàm heuristic và chiến thuật đến hết ván.

    Quy tắc:
    1. Đi nước thắng ngay nếu có.
    2. Đi nước chặn đối thủ thắng ngay nếu có.
    3. Chọn nước có điểm đánh giá heuristic cao nhất (với xác suất epsilon chọn ngẫu nhiên để tăng đa dạng).
    """
    simulated_game = game_snapshot.clone()
    while not simulated_game.is_game_over():
        move = choose_policy_move(simulated_game, policy="heuristic", epsilon=epsilon)
        if move is None:
            raise RuntimeError("Rollout heuristic failed to return a legal move.")
        if not simulated_game.make_move(move[0], move[1], simulated_game.current_player):
            raise RuntimeError(f"Rollout heuristic returned an illegal move: {move}.")
    return simulated_game.check_winner()


def rollout(game_snapshot: Game, policy: str = "random", epsilon: float = ROLLOUT_EPSILON) -> int:
    """Mô phỏng đến hết ván và trả về PLAYER_X, PLAYER_O hoặc EMPTY (hòa).

    Trạng thái đầu vào được sao chép, nên MCTS có thể dùng lại an toàn.
    Điều hướng sang rollout_random hoặc rollout_heuristic theo tham số policy.
    """
    _validate_policy(policy)
    if policy == "random":
        return rollout_random(game_snapshot)
    return rollout_heuristic(game_snapshot, epsilon=epsilon)


# Bí danh tương thích
random_rollout = rollout_random
heuristic_rollout = rollout_heuristic


def _validate_policy(policy: str) -> None:
    if policy not in POLICIES:
        raise ValueError(f"Unknown rollout policy {policy!r}; expected one of {POLICIES}.")


def _score_move(game: Game, move: Move, player: int, opponent: int) -> float:
    return score_move(game, move, player, opponent)
