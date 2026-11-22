from ai.rollout import choose_policy_move
from game import Game
from ui.pygame_ui import run_game
from ai.mcts import mcts_search


def main():
    game = Game()
    run_game(game, ai_agent=mcts_search)


if __name__ == "__main__":
    main()