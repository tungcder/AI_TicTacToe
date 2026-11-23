from ai.evaluation import evaluate_board
from game import EMPTY


def find_immediate_winning_move(game, player, candidate_moves):
    """Trả về một ô giúp player thắng ngay, hoặc None nếu không có.

    Đổi lượt trên bản sao để có thể thử cả quân AI lẫn quân đối thủ.
    """
    for row, col in candidate_moves:
        trial = game.clone()
        trial.current_player = player
        if trial.make_move(row, col, player) and trial.check_winner() == player:
            return (row, col)
    return None


def find_best_move(game, depth=2):
    if not isinstance(depth, int) or depth < 1:
        raise ValueError("Độ sâu phải là số nguyên lớn hơn hoặc bằng 1.")

    if game.is_game_over():
        return None

    ai_player = game.current_player
    best_move = None
    best_score = -float("inf")

    alpha = -float("inf")
    beta = float("inf")

    # Bàn 3x3 nhỏ nên xét mọi ô trống để tìm kiếm đầy đủ.
    # Bàn caro lớn chỉ xét ô gần quân đã đánh để giảm thời gian tìm kiếm.
    if game.size == 3:
        candidate_moves = game.get_valid_moves()
    else:
        candidate_moves = game.get_candidate_moves(radius=1)

    # Ưu tiên 1: có thể thắng ngay thì đánh luôn, kể cả đối thủ cũng sắp thắng.
    winning_move = find_immediate_winning_move(game, ai_player, candidate_moves)
    if winning_move is not None:
        return winning_move

    # Ưu tiên 2: chặn ô đối thủ có thể đánh thắng ngay.
    # Nếu đối thủ có hai ô thắng khác nhau thì chặn một ô vẫn có thể thua,
    # nhưng AI sẽ chọn một ô chặn thay vì một ô xa khi mọi điểm đều là -inf.
    blocking_move = find_immediate_winning_move(game, -ai_player, candidate_moves)
    if blocking_move is not None:
        return blocking_move

    # Ưu tiên 3: chưa có nước thắng ngay thì dùng Minimax để tính xa hơn.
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

    if game.size == 3:
        candidate_moves = game.get_valid_moves()
    else:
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
