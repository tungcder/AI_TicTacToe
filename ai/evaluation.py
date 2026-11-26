from game import EMPTY 



# Chấm điểm bàn cờ dưới góc nhìn của AI

def evaluate_board(game, ai_player): 

    opponent = -ai_player 

    total_score = 0 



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



                # duyệt các ô trong đoạn để đếm số quân của AI và đối thủ

                for i in range(game.win_length):

                    current_row = row + i * row_step

                    current_col = col + i * col_step

                    cell = game.board[current_row][current_col]



                    if cell == EMPTY:

                        continue

                    if cell == ai_player:

                        ai_count += 1

                    elif cell == opponent:

                        opponent_count += 1



                # đoạn có quân cả hai bên nên bỏ qua

                if ai_count > 0 and opponent_count > 0:  

                    continue



                if ai_count > 0:

                    total_score += 10 ** ai_count

                elif opponent_count > 0:

                    total_score -= 10 ** opponent_count



    return total_score



# Điểm ưu tiên cho một nước đi cụ thể (dùng để sắp xếp nước đi và làm rollout heuristic)
def score_move(game, move, player, opponent):
    row, col = move
    score = 0.0
    weights = [8 ** count for count in range(game.win_length + 1)]

    for row_step, col_step in ((0, 1), (1, 0), (1, 1), (1, -1)):
        # offset = -(k-1)..0: các đoạn k ô bắt đầu từ (row, col) lùi về tối đa k-1 ô,
        # nên MỌI đoạn đều chứa ô (row, col). (Bản cũ dùng `row - offset*step` làm đoạn
        # trượt sang phía trước và chỉ 1/k đoạn chứa ô đang xét -> điểm sai.)
        for offset in range(-(game.win_length - 1), 1):
            start_row = row + offset * row_step
            start_col = col + offset * col_step
            end_row = start_row + (game.win_length - 1) * row_step
            end_col = start_col + (game.win_length - 1) * col_step
            if not (
                0 <= start_row < game.size
                and 0 <= start_col < game.size
                and 0 <= end_row < game.size
                and 0 <= end_col < game.size
            ):
                continue

            cells = [
                game.board[start_row + index * row_step][start_col + index * col_step]
                for index in range(game.win_length)
            ]
            player_count = cells.count(player)
            opponent_count = cells.count(opponent)
            if opponent_count == 0:
                # đoạn chưa có quân đối thủ: càng nhiều quân mình càng tốt
                score += weights[player_count + 1]
            elif player_count == 0:
                # đoạn chỉ có quân đối thủ: nước này giúp chặn
                score += 1.1 * weights[opponent_count]

    # ưu tiên ô gần trung tâm khi điểm bằng nhau
    center = (game.size - 1) / 2
    score -= (abs(row - center) + abs(col - center)) * 0.01
    return score