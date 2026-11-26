import time

from ai.evaluation import evaluate_board, score_move
from game import EMPTY

INF = float("inf")

# Điểm thắng/thua phải lớn hơn mọi điểm đánh giá thông thường.
# Cộng thêm `depth` còn lại để ưu tiên thắng sớm và thua muộn.
WIN_SCORE = 10 ** 9


def _ordered_moves(game, use_ordering=True):
    """Các nước ứng viên, sắp xếp từ tốt đến kém cho bên đang đi (move ordering).

    Duyệt nước tốt trước giúp Alpha-Beta cắt được nhiều nhánh hơn.
    Nếu use_ordering=False thì giữ nguyên thứ tự gốc (dùng để đo tác dụng của move ordering).
    """
    moves = game.get_candidate_moves(radius=1)
    if not use_ordering:
        return moves
    player = game.current_player
    opponent = -player
    return sorted(moves, key=lambda m: score_move(game, m, player, opponent), reverse=True)


def find_best_move(game, depth=2, use_pruning=True, return_stats=False, use_ordering=True):
    """Tìm nước đi tốt nhất bằng Minimax (có hoặc không có cắt tỉa Alpha-Beta).

    Mặc định trả về nước đi (row, col). Nếu return_stats=True thì trả về dict gồm
    move, score, nodes (số nút duyệt), time (giây), depth, pruning, ordering.
    """
    if game.is_game_over():
        return None

    start = time.perf_counter()
    stats = {"nodes": 0}

    ai_player = game.current_player
    best_move = None
    best_score = -INF

    alpha = -INF
    beta = INF

    for row, col in _ordered_moves(game, use_ordering):
        next_game = game.clone()
        next_game.make_move(row, col, ai_player)

        score = minimax(next_game, depth - 1, alpha, beta, ai_player, stats, use_pruning, use_ordering)

        if best_move is None or score > best_score:
            best_score = score
            best_move = (row, col)

        alpha = max(alpha, best_score)

    if not return_stats:
        return best_move

    return {
        "move": best_move,
        "score": best_score,
        "nodes": stats["nodes"],
        "time": time.perf_counter() - start,
        "depth": depth,
        "pruning": use_pruning,
        "ordering": use_ordering,
    }


def minimax(game, depth, alpha, beta, ai_player, stats=None, use_pruning=True, use_ordering=True):
    if stats is not None:
        stats["nodes"] += 1

    winner = game.check_winner()

    # Thắng càng sớm (depth còn lại càng lớn) điểm càng cao; thua càng muộn càng đỡ tệ
    if winner == ai_player:
        return WIN_SCORE + depth
    if winner != EMPTY:
        return -(WIN_SCORE + depth)
    if game.is_game_over():
        return 0

    # Ước lượng điểm bàn cờ khi hết độ sâu
    if depth == 0:
        return evaluate_board(game, ai_player)

    candidate_moves = _ordered_moves(game, use_ordering)

    # lượt AI, chọn nước có điểm cao nhất
    if game.current_player == ai_player:
        best_score = -INF

        for row, col in candidate_moves:
            next_game = game.clone()
            next_game.make_move(row, col, game.current_player)

            score = minimax(next_game, depth - 1, alpha, beta, ai_player, stats, use_pruning, use_ordering)
            best_score = max(best_score, score)

            alpha = max(alpha, best_score)

            # cắt nhánh không thể cải thiện lựa chọn
            if use_pruning and alpha >= beta:
                break

        return best_score

    # lượt đối thủ chọn nước có điểm thấp nhất cho AI
    else:
        best_score = INF

        for row, col in candidate_moves:
            next_game = game.clone()
            next_game.make_move(row, col, game.current_player)

            score = minimax(next_game, depth - 1, alpha, beta, ai_player, stats, use_pruning, use_ordering)
            best_score = min(best_score, score)

            beta = min(beta, best_score)

            # cắt nhánh không thể cải thiện lựa chọn
            if use_pruning and alpha >= beta:
                break

        return best_score


def choose_minimax_move(game, depth=None):
    """Hàm dùng cho giao diện: độ sâu 9 cho bàn 3x3, độ sâu 2 cho bàn lớn."""
    if depth is None:
        depth = 9 if game.size <= 3 else 2
    return find_best_move(game, depth=depth)