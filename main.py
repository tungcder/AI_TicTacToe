from game import Game
from ui.pygame_ui import run_game


def main():
    game = Game()
    # Chọn MCTS hoặc Minimax trong giao diện cho từng chế độ chơi.
    run_game(game)


if __name__ == "__main__":
    main()
