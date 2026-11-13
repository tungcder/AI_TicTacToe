
EMPTY = 0
PLAYER_X = 1
PLAYER_O = -1

class Game:
    def __init__(self, size = 10, win_length = 5):
        self.size = size
        self.win_length = win_length
        self.board = []
        self.current_player = PLAYER_X

        for row in range(size):
            new_row = []
            for col in range(size):
             new_row.append(EMPTY)
            self.board.append(new_row)

    def is_valid_move(self, row, col):
        if not (0 <= row < self.size and 0 <= col < self.size):
            return False
        
        if self.board[row][col] != 0:
            return False
        
        if self.is_game_over():
            return False

        return True

    def make_move (self, row, col, player):
        if not self.is_valid_move(row, col):
            return False

        if player not in (PLAYER_X, PLAYER_O):
            return False

        if player != self.current_player:
            return False

        self.board[row][col] = player
        self.current_player = -player

        return True

    def check_winner(self):
        n = self.size
        k = self.win_length

        # Kiểm tra hàng ngang
        for row in range(n):
            for col in range(n - k + 1):
                player = self.board[row][col]
                if player == EMPTY:
                    continue

                count = 0
                for i in range(k):
                    if self.board[row][col + i] == player:
                        count += 1
                    else:
                        break
                if count == k:
                    return player

        # Kiểm tra hàng dọc
        for row in range(n - k + 1):
            for col in range(n):
                player = self.board[row][col]
                if player == EMPTY:
                    continue

                count = 0
                for i in range(k):
                    if self.board[row + i][col] == player:
                        count += 1
                    else:
                        break
                if count == k:
                    return player

        # Kiểm tra đường chéo chính
        for row in range(n - k + 1):
            for col in range(n - k + 1):
                player = self.board[row][col]
                if player == EMPTY:
                    continue

                count = 0
                for i in range(k):
                    if self.board[row + i][col + i] == player:
                        count += 1
                    else:
                        break
                if count == k:
                    return player

        # Kiểm tra đường chéo phụ 
        for row in range(n - k + 1):
            for col in range(k - 1, n):
                player = self.board[row][col]
                if player == EMPTY:
                    continue

                count = 0
                for i in range(k):
                    if self.board[row + i][col - i] == player:
                        count += 1
                    else:
                        break
                if count == k:
                    return player

        # Không có người chiến thắng
        return EMPTY

    def is_game_over(self):
        if self.check_winner() != EMPTY:
            return True

        for row in range(self.size):
            for col in range(self.size):
                if self.board[row][col] == EMPTY:
                    return False

        return True

    def get_valid_moves(self):
        valid_moves = []

        if self.is_game_over():
            return valid_moves

        for row in range(self.size):
            for col in range(self.size):

                if self.board[row][col] == EMPTY:
                    valid_moves.append((row, col))

        return valid_moves

    def get_candidate_moves(self, radius=1):
        if self.is_game_over():
            return []

        candidates = set()
        has_X_or_O_Onboard = False

        for row in range(self.size):
            for col in range(self.size):

                if self.board[row][col] == EMPTY:
                    continue

                has_X_or_O_Onboard = True

                for dr in range(-radius, radius + 1):
                    for dc in range(-radius, radius + 1):
                        new_row = row + dr
                        new_col = col + dc

                        if not (0 <= new_row < self.size and 0 <= new_col < self.size):
                            continue

                        if self.board[new_row][new_col] == EMPTY:
                            candidates.add((new_row, new_col))

        if not has_X_or_O_Onboard:
            center = self.size // 2
            return [(center, center)]

        return sorted(candidates)

    def clone(self):
        new_game = Game(self.size, self.win_length)
        new_game.board = [row.copy() for row in self.board]
        new_game.current_player = self.current_player
        return new_game
