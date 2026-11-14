from random import choice
from typing import Optional, Tuple

from game import EMPTY, Game


Move = Tuple[int, int]
POLICIES = ("random", "heuristic")


def choose_policy_move(
    game_snapshot: Game, policy: str = "heuristic"
) -> Optional[Move]:
    """Choose one legal move using the policy used by simulated rollouts."""
    _validate_policy(policy)
    if game_snapshot.is_game_over():
        return None

    moves = game_snapshot.get_candidate_moves()
    if not moves:
        moves = game_snapshot.get_valid_moves()
    if policy == "random":
        return choice(moves)

    player = game_snapshot.current_player
    opponent = -player

    winning_moves = []
    opponent_wins = []
    for move in moves:
        trial = game_snapshot.clone()
        if trial.make_move(move[0], move[1], player) and trial.check_winner() == player:
            winning_moves.append(move)

        trial = game_snapshot.clone()
        trial.current_player = opponent
        if trial.make_move(move[0], move[1], opponent) and trial.check_winner() == opponent:
            opponent_wins.append(move)

    if winning_moves:
        return choice(winning_moves)
    if opponent_wins:
        return choice(opponent_wins)

    scores = {
        move: _score_move(game_snapshot, move, player, opponent)
        for move in moves
    }
    best_score = max(scores.values())
    return choice([move for move, score in scores.items() if score == best_score])


def rollout(game_snapshot: Game, policy: str = "random") -> int:
    """Play a simulated game to completion and return the winner (or EMPTY)."""
    _validate_policy(policy)
    simulated_game = game_snapshot.clone()

    while not simulated_game.is_game_over():
        move = choose_policy_move(simulated_game, policy)
        if move is None or not simulated_game.make_move(
            move[0], move[1], simulated_game.current_player
        ):
            raise RuntimeError("Rollout policy failed to return a legal move.")

    return simulated_game.check_winner()


def _validate_policy(policy: str) -> None:
    if policy not in POLICIES:
        raise ValueError(f"Unknown rollout policy {policy!r}; expected one of {POLICIES}.")


def _score_move(game: Game, move: Move, player: int, opponent: int) -> float:
    row, col = move
    score = 0.0
    weights = [8**count for count in range(game.win_length + 1)]

    for row_step, col_step in ((0, 1), (1, 0), (1, 1), (1, -1)):
        for offset in range(-(game.win_length - 1), 1):
            start_row = row - offset * row_step
            start_col = col - offset * col_step
            end_row = start_row + (game.win_length - 1) * row_step
            end_col = start_col + (game.win_length - 1) * col_step
            if not (
                0 <= start_row < game.size
                and 0 <= start_col < game.size
                and 0 <= end_row < game.size
                and 0 <= end_col < game.size
            ):
                continue

            cells = [
                game.board[start_row + index * row_step][start_col + index * col_step]
                for index in range(game.win_length)
            ]
            player_count = cells.count(player)
            opponent_count = cells.count(opponent)
            if opponent_count == 0:
                score += weights[player_count + 1]
            elif player_count == 0:
                score += 1.1 * weights[opponent_count]

    center = (game.size - 1) / 2
    score -= (abs(row - center) + abs(col - center)) * 0.01
    return score
