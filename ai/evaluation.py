from game import EMPTY 

# Chấm điểm bàn cờ dưới góc nhìn của AI
def evaluate_board(game, ai_player): 
    """Chấm điểm trạng thái chưa kết thúc theo góc nhìn của AI.

    Nhận diện nước thắng ngay và hai ô thắng khác nhau trước khi dùng điểm
    ước lượng. Điểm +/-inf ở đây biểu thị một kết quả thắng/thua bắt buộc
    trong các lượt kế tiếp, dù chưa có chuỗi thắng trên bàn hiện tại.
    """
    opponent = -ai_player 
    total_score = 0 

    # set bảo đảm nhiều đoạn cùng cần một ô chỉ được tính là một ô thắng.
    ai_winning_cells = set()
    opponent_winning_cells = set()

    directions = [(0, 1), (1, 0), (1, 1), (1, -1)] 

    for row in range(game.size):
        for col in range(game.size):
            for row_step, col_step in directions:
                # kiểm tra ô cuối để bảo đảm cả đoạn nằm trong bàn cờ
                end_row = row + (game.win_length - 1) * row_step
                end_col = col + (game.win_length - 1) * col_step

                if not (0 <= end_row < game.size and 0 <= end_col < game.size):
                    continue

                ai_count = 0 
                opponent_count = 0
                empty_cell = None

                # duyệt các ô trong đoạn để đếm số quân của AI và đối thủ
                for i in range(game.win_length):
                    current_row = row + i * row_step
                    current_col = col + i * col_step
                    cell = game.board[current_row][current_col]

                    if cell == EMPTY:
                        empty_cell = (current_row, current_col)
                        continue
                    if cell == ai_player:
                        ai_count += 1
                    elif cell == opponent:
                        opponent_count += 1

                # đoạn có quân cả hai bên nên bỏ qua
                if ai_count > 0 and opponent_count > 0:  
                    continue

                # Đoạn có đủ win_length - 1 quân thì ô trống còn lại là ô thắng.
                if ai_count == game.win_length - 1 and empty_cell is not None:
                    ai_winning_cells.add(empty_cell)
                if opponent_count == game.win_length - 1 and empty_cell is not None:
                    opponent_winning_cells.add(empty_cell)

                if ai_count > 0:
                    total_score += 10 ** ai_count
                elif opponent_count > 0:
                    total_score -= 10 ** opponent_count

    # Bên đang đến lượt được ưu tiên đánh thắng trước.
    if game.current_player == ai_player:
        if ai_winning_cells:
            return float("inf")
        # AI chỉ chặn được một ô; đối thủ còn ô thắng thứ hai ở lượt sau.
        if len(opponent_winning_cells) >= 2:
            return -float("inf")
    else:
        if opponent_winning_cells:
            return -float("inf")
        if len(ai_winning_cells) >= 2:
            return float("inf")

    return total_score
