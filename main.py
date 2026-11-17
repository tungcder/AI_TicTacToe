from ai.rollout import choose_policy_move
from game import Game
from ui.pygame_ui import run_game


def main():
    game = Game()
    run_game(game, ai_agent=choose_policy_move)


if __name__ == "__main__":
    main()