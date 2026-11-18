from ai.evaluation import evaluate_board
from game import EMPTY

def find_best_move(game, depth=2):
    if game.is_game_over():
        return None

    ai_player = game.current_player
    best_move = None
    best_score = -float("inf")

    alpha = -float("inf")
    beta = float("inf")

    candidate_moves = game.get_candidate_moves(radius=1)

    for row, col in candidate_moves:
        next_game = game.clone()
        next_game.make_move(row, col, ai_player)

        score = minimax(next_game, depth - 1, alpha, beta, ai_player)

        if best_move is None or score > best_score:
            best_score = score
            best_move = (row, col)

        alpha = max(alpha, best_score)

        if best_score == float("inf"):
            break

    return best_move


def minimax(game, depth, alpha, beta, ai_player):
    winner = game.check_winner()

    if winner == ai_player:
        return float("inf")
    if winner != EMPTY:
        return -float("inf")
    if game.is_game_over():
        return 0 

    # Ước lượng điểm bàn cờ khi hết độ sâu
    if depth == 0:
        return evaluate_board(game, ai_player)

    candidate_moves = game.get_candidate_moves(radius=1)

    # lượt AI, chọn nước có điểm cao nhất
    if game.current_player == ai_player:  
        best_score = -float("inf")

        for row, col in candidate_moves:
            next_game = game.clone()
            next_game.make_move(row, col, game.current_player)

            score = minimax(next_game, depth - 1, alpha, beta, ai_player)
            best_score = max(best_score, score)

            alpha = max(alpha, best_score)

            # cắt nhánh không thể cải thiện lựa chọn
            if alpha >= beta:  
                break

        return best_score
    
    # lượt đối thủ chọn nước có điểm thấp nhất cho AI
    else:  
        best_score = float("inf")

        for row, col in candidate_moves:
            next_game = game.clone()
            next_game.make_move(row, col, game.current_player)

            score = minimax(next_game, depth - 1, alpha, beta, ai_player)
            best_score = min(best_score, score)
        
            beta = min(beta, best_score)

            # cắt nhánh không thể cải thiện lựa chọn
            if alpha >= beta:  
                break

        return best_score
