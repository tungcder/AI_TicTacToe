"""Các tình huống thắng ngay, chặn thắng và đe dọa kép của Minimax."""

import math
import unittest

from ai.evaluation import evaluate_board
from ai.minimax import find_best_move, minimax
from game import Game, PLAYER_O, PLAYER_X


def make_four_threat(block_left=False):
    game = Game()
    for col in (3, 4, 5, 6):
        game.board[5][col] = PLAYER_X
    for row, col in ((0, 0), (0, 1), (1, 0)):
        game.board[row][col] = PLAYER_O
    if block_left:
        game.board[0][1] = 0
        game.board[5][2] = PLAYER_O
    game.current_player = PLAYER_O
    return game


class MinimaxTacticsTests(unittest.TestCase):
    def test_two_open_ends_choose_a_block_instead_of_a_distant_cell(self):
        game = make_four_threat()
        original = [row.copy() for row in game.board]
        move = find_best_move(game, depth=3)
        self.assertIn(move, ((5, 2), (5, 7)))
        self.assertEqual(game.board, original)
        self.assertEqual(game.current_player, PLAYER_O)

        # Tình thế này đã thua bắt buộc: chặn một đầu thì X thắng ở đầu kia.
        game.make_move(*move, PLAYER_O)
        remaining = (5, 7) if move == (5, 2) else (5, 2)
        game.make_move(*remaining, PLAYER_X)
        self.assertEqual(game.check_winner(), PLAYER_X)

    def test_unique_winning_cell_is_blocked_at_every_difficulty(self):
        for depth in (1, 2, 3):
            with self.subTest(depth=depth):
                self.assertEqual(
                    find_best_move(make_four_threat(block_left=True), depth=depth),
                    (5, 7),
                )

    def test_immediate_win_has_priority_over_blocking(self):
        game = make_four_threat()
        for col in (1, 2, 3, 4):
            game.board[8][col] = PLAYER_O
        move = find_best_move(game, depth=3)
        self.assertIn(move, ((8, 0), (8, 5)))
        self.assertTrue(game.make_move(*move, PLAYER_O))
        self.assertEqual(game.check_winner(), PLAYER_O)

    def test_win_and_block_in_all_four_directions_for_both_sides(self):
        directions = ((3, 0, 0, 1), (0, 3, 1, 0), (0, 0, 1, 1), (0, 9, 1, -1))
        for ai_player in (PLAYER_X, PLAYER_O):
            for threat_player in (ai_player, -ai_player):
                for row, col, dr, dc in directions:
                    with self.subTest(ai=ai_player, threat=threat_player, direction=(dr, dc)):
                        game = Game()
                        game.current_player = ai_player
                        for index in range(4):
                            game.board[row + index * dr][col + index * dc] = threat_player
                        self.assertEqual(
                            find_best_move(game, depth=3),
                            (row + 4 * dr, col + 4 * dc),
                        )

    def test_depth_zero_recognizes_opponent_can_win_next(self):
        game = make_four_threat(block_left=True)
        game.current_player = PLAYER_X
        self.assertEqual(
            minimax(game, 0, -float("inf"), float("inf"), PLAYER_O),
            -float("inf"),
        )

    def test_two_distinct_winning_cells_are_a_forced_loss(self):
        game = make_four_threat()
        self.assertEqual(evaluate_board(game, PLAYER_O), -float("inf"))

    def test_several_windows_with_the_same_empty_cell_are_not_a_double_threat(self):
        game = Game()
        game.board[5][0] = PLAYER_O
        for col in (1, 2, 3, 4, 6, 7, 8, 9):
            game.board[5][col] = PLAYER_X
        game.current_player = PLAYER_O
        self.assertTrue(math.isfinite(evaluate_board(game, PLAYER_O)))
        self.assertEqual(find_best_move(game, depth=3), (5, 5))

    def test_side_to_move_wins_before_opponents_double_threat(self):
        game = make_four_threat()
        for col in (1, 2, 3, 4):
            game.board[8][col] = PLAYER_O
        self.assertEqual(evaluate_board(game, PLAYER_O), float("inf"))
        game.current_player = PLAYER_X
        self.assertEqual(evaluate_board(game, PLAYER_O), -float("inf"))

    def test_empty_and_finished_boards(self):
        game = Game()
        self.assertEqual(find_best_move(game, depth=3), (5, 5))
        for col in range(5):
            game.board[0][col] = PLAYER_X
        self.assertIsNone(find_best_move(game, depth=3))

    def test_full_classic_search_still_cannot_lose(self):
        for ai_player in (PLAYER_X, PLAYER_O):
            visited = set()

            def explore(game):
                key = (tuple(tuple(row) for row in game.board), game.current_player)
                if key in visited:
                    return
                visited.add(key)

                if game.is_game_over():
                    self.assertNotEqual(game.check_winner(), -ai_player)
                    return

                moves = game.get_valid_moves()
                if game.current_player == ai_player:
                    moves = [find_best_move(game, depth=len(moves))]
                for row, col in moves:
                    child = game.clone()
                    self.assertTrue(child.make_move(row, col, game.current_player))
                    explore(child)

            explore(Game(3, 3))


if __name__ == "__main__":
    unittest.main()
