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
