import math
import random
import time
from typing import Optional, Tuple
from game import EMPTY, Game
from ai.rollout import rollout, rollout_heuristic, rollout_random

Move = Tuple[int, int]


class Node:
    __slots__ = ("state", "parent", "move", "children", "untried", "W", "N", "player")

    def __init__(self, state: Game, parent: Optional["Node"] = None, move: Optional[Move] = None, radius: int = 1):
        self.state = state
        self.parent = parent
        self.move = move
        self.children = []
        self.W = 0.0
        self.N = 0
        # người vừa đi nước dẫn tới nút này (dùng để tính W khi lan truyền ngược)
        self.player = -state.current_player

        if state.is_game_over():
            self.untried = []
        else:
            self.untried = list(state.get_candidate_moves(radius=radius) or state.get_valid_moves())
            random.shuffle(self.untried)

    def uct(self, c: float) -> float:
        return self.W / self.N + c * math.sqrt(math.log(self.parent.N) / self.N)


def _tactical_move(game: Game) -> Optional[Move]:
    """Nước thắng ngay, hoặc nước bắt buộc phải chặn đối thủ thắng ngay (nếu có)."""
    moves = game.get_candidate_moves() or game.get_valid_moves()
    me = game.current_player
    for m in moves:
        if game.is_winning_move(m[0], m[1], me):
            return m
    for m in moves:
        if game.is_winning_move(m[0], m[1], -me):
            return m
    return None


def mcts_search(
    game: Game,
    iterations: int = 1000,
    c: float = math.sqrt(2),
    policy: str = "random",
    radius: int = 1,
    time_limit: Optional[float] = None,
    tactics: bool = False,
    return_stats: bool = False,
):
    """MCTS + UCT.

    - iterations: số lần lặp tối đa; time_limit: giới hạn thời gian (giây), tùy chọn.
    - c: hằng số cân bằng khai thác/khám phá trong UCT.
    - policy: "random" hoặc "heuristic" cho giai đoạn Simulation.
    - tactics: nếu True, đi ngay nước thắng / nước chặn bắt buộc mà không cần tìm kiếm
      (để False khi muốn đo thuần thuật toán MCTS).
    - return_stats: nếu True trả về dict gồm move, time, iterations và W, N, W/N của các
      nút con tại gốc; mặc định chỉ trả về nước đi.
    """
    if game.is_game_over():
        return None

    start = time.perf_counter()

    if tactics:
        forced = _tactical_move(game)
        if forced is not None:
            if return_stats:
                return {"move": forced, "time": time.perf_counter() - start, "iterations": 0, "stats": []}
            return forced

    root = Node(game.clone(), radius=radius)
    done = 0

    for _ in range(iterations):
        if time_limit is not None and time.perf_counter() - start >= time_limit:
            break

        # 1. Selection
        node = root
        while not node.untried and node.children:
            node = max(node.children, key=lambda ch: ch.uct(c))  # chọn nút con có UCT lớn nhất

        # 2. Expansion
        if node.untried:
            move = node.untried.pop()

            next_state = node.state.clone()
            next_state.make_move(move[0], move[1], next_state.current_player)
            child = Node(next_state, parent=node, move=move, radius=radius)
            node.children.append(child)
            node = child

        # 3. Simulation
        if policy == "heuristic":
            winner = rollout_heuristic(node.state)
        elif policy == "random":
            winner = rollout_random(node.state)
        elif callable(policy):
            winner = policy(node.state)
        else:
            winner = rollout(node.state, policy)

        # 4. Backpropagation
        while node is not None:
            node.N += 1
            if winner == EMPTY:
                node.W += 0.5
            elif winner == node.player:
                node.W += 1.0
            node = node.parent

        done += 1

    if root.children:
        # Chọn theo N lớn nhất (nếu bằng nhau thì xét thêm W/N): N vững hơn W/N
        # vì W/N của nút ít được thăm rất nhiễu (thăm 1 lần thắng 1 lần cho W/N = 1).
        best = max(root.children, key=lambda ch: (ch.N, ch.W / ch.N))
        best_move = best.move
    else:
        # Chưa kịp mở rộng nút nào (iterations = 0 hoặc time_limit quá nhỏ)
        best_move = root.untried[0]

    if not return_stats:
        return best_move

    return {
        "move": best_move,
        "time": time.perf_counter() - start,
        "iterations": done,
        "stats": [(ch.move, ch.W, ch.N, ch.W / ch.N) for ch in root.children],
    }


def choose_mcts_move(game: Game, iterations: int = 1000, time_limit: float = 2.0) -> Optional[Move]:
    """Hàm dùng cho giao diện: giới hạn thời gian để giao diện không bị treo."""
    return mcts_search(game, iterations=iterations, time_limit=time_limit, policy="random", tactics=True)