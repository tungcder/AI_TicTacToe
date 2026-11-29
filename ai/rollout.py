from random import choice, random
from typing import Optional, Tuple

from ai.evaluation import score_move
from game import EMPTY, Game


Move = Tuple[int, int]
POLICIES = ("random", "heuristic")

# Xác suất đi ngẫu nhiên trong rollout heuristic. Nếu = 0 thì rollout gần như tất định
# (luôn đi nước điểm cao nhất) nên các lần mô phỏng giống hệt nhau, thiếu đa dạng.
ROLLOUT_EPSILON = 0.2


def choose_random_move(game_snapshot: Game) -> Optional[Move]:
    """Chọn một nước đi hoàn toàn ngẫu nhiên trong các nước hợp lệ."""
    if game_snapshot.is_game_over():
        return None
    moves = game_snapshot.get_valid_moves()
    return choice(moves) if moves else None


def choose_heuristic_move(
    game_snapshot: Game, epsilon: float = ROLLOUT_EPSILON
) -> Optional[Move]:
    """Chọn nước đi dựa trên heuristic:
    1. Thắng ngay nếu có nước tạo chuỗi thắng.
    2. Chặn ngay nếu đối thủ có nước thắng ở lượt kế tiếp.
    3. Với xác suất epsilon: chọn ngẫu nhiên trong các nước ứng viên (để tránh tất định).
    4. Còn lại: chọn nước có điểm đánh giá heuristic (score_move) cao nhất.
    """
    if game_snapshot.is_game_over():
        return None

    moves = game_snapshot.get_candidate_moves()
    if not moves:
        moves = game_snapshot.get_valid_moves()
    if not moves:
        return None

    player = game_snapshot.current_player
    opponent = -player

    # 1. Thắng ngay cục bộ
    winning_moves = [m for m in moves if game_snapshot.is_winning_move(m[0], m[1], player)]
    if winning_moves:
        return choice(winning_moves)

    # 2. Chặn đối thủ thắng ngay
    opponent_wins = [m for m in moves if game_snapshot.is_winning_move(m[0], m[1], opponent)]
    if opponent_wins:
        return choice(opponent_wins)

    # 3. Epsilon-greedy exploration
    if epsilon > 0 and random() < epsilon:
        return choice(moves)

    # 4. Đánh giá heuristic
    scores = {m: score_move(game_snapshot, m, player, opponent) for m in moves}
    best_score = max(scores.values())
    return choice([m for m, s in scores.items() if s == best_score])


def choose_policy_move(
    game_snapshot: Game, policy: str = "heuristic", epsilon: float = 0.0
) -> Optional[Move]:
    """Chọn một nước cho rollout hoặc cho một lượt AI độc lập theo policy."""
    _validate_policy(policy)
    if policy == "random":
        return choose_random_move(game_snapshot)
    return choose_heuristic_move(game_snapshot, epsilon=epsilon)


def random_rollout(game_snapshot: Game) -> int:
    """Mô phỏng ngẫu nhiên (pure random rollout) đến hết ván.
    
    Chọn ngẫu nhiên đồng đều trong các nước đi hợp lệ cho đến khi kết thúc.
    Trả về PLAYER_X, PLAYER_O hoặc EMPTY (hòa).
    """
    simulated_game = game_snapshot.clone()
    while not simulated_game.is_game_over():
        moves = simulated_game.get_valid_moves()
        if not moves:
            break
        move = choice(moves)
        simulated_game.make_move(move[0], move[1], simulated_game.current_player)
    return simulated_game.check_winner()


def heuristic_rollout(game_snapshot: Game, epsilon: float = ROLLOUT_EPSILON) -> int:
    """Mô phỏng có heuristic (heuristic-guided rollout) đến hết ván.
    
    Sử dụng heuristic tri thức cục bộ (thắng ngay, chặn thua, chấm điểm mẫu thế cờ)
    kết hợp epsilon-greedy để mô phỏng ván chơi có chất lượng cao hơn.
    Trả về PLAYER_X, PLAYER_O hoặc EMPTY (hòa).
    """
    simulated_game = game_snapshot.clone()
    while not simulated_game.is_game_over():
        move = choose_heuristic_move(simulated_game, epsilon=epsilon)
        if move is None:
            break
        simulated_game.make_move(move[0], move[1], simulated_game.current_player)
    return simulated_game.check_winner()


def rollout(game_snapshot: Game, policy: str = "random", epsilon: float = ROLLOUT_EPSILON) -> int:
    """Mô phỏng đến hết ván và trả về kết quả (hàm điều hướng giữ tương thích).
    
    - policy="random": gọi random_rollout
    - policy="heuristic": gọi heuristic_rollout
    """
    _validate_policy(policy)
    if policy == "random":
        return random_rollout(game_snapshot)
    return heuristic_rollout(game_snapshot, epsilon=epsilon)


def _validate_policy(policy: str) -> None:
    if policy not in POLICIES:
        raise ValueError(f"Unknown rollout policy {policy!r}; expected one of {POLICIES}.")


# Giữ tên cũ để code khác (nếu có) vẫn chạy được
def _score_move(game: Game, move: Move, player: int, opponent: int) -> float:
    return score_move(game, move, player, opponent)
