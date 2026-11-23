import math
import random
import time
from typing import Optional, Tuple
from game import EMPTY, Game
from ai.rollout import rollout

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
        self.player = -state.current_player

        if state.is_game_over():
            self.untried = []
        else:
            self.untried = list(state.get_candidate_moves(radius=radius) or state.get_valid_moves())
            random.shuffle(self.untried)

    def uct(self, c: float) -> float:
        return self.W / self.N + c * math.sqrt(math.log(self.parent.N) / self.N)


def mcts_search(game: Game, iterations: int = 1000, c: float = math.sqrt(2), policy: str = "heuristic", radius: int = 1, time_limit: Optional[float] = None,) -> Optional[Move]:
    if game.is_game_over():
        return None

    start = time.perf_counter()
    root = Node(game.clone(), radius=radius)
    done = 0

    for _ in range(iterations):
        if time_limit is not None and time.perf_counter() - start >= time_limit:
            break

        # 1. Selection
        node = root
        while not node.untried and node.children:
            node = max(node.children, key=lambda ch: ch.uct(c))  # lấy ra node có điểm uct lớn nhất trong các node con

        # 2. Expansion
        if node.untried:
            move = node.untried.pop()

            next_state = node.state.clone()
            next_state.make_move(move[0], move[1], next_state.current_player)
            child = Node(next_state, parent=node, move=move, radius=radius)
            node.children.append(child)
            node = child

        # 3. Simulation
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

    best = max(root.children, key=lambda ch: ch.N)# N visits nhiều > W/N(thắng 1 lần , visit 1 lần)
    return best.move
