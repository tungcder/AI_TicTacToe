EMPTY = 0
PLAYER_X = 1
PLAYER_O = -1

# 4 hướng kiểm tra: ngang, dọc, chéo chính, chéo phụ
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))


class Game:
    def __init__(self, size = 10, win_length = 5):
        self.size = size
        self.win_length = win_length
        self.board = []
        self.current_player = PLAYER_X

        # Trạng thái lưu sẵn để không phải quét cả bàn cờ sau mỗi nước đi
        self.winner = EMPTY      # người đã thắng (EMPTY nếu chưa có)
        self.move_count = 0      # số quân đã đặt
        self.last_move = None    # nước đi gần nhất (row, col)

        for row in range(size):
            new_row = []
            for col in range(size):
                new_row.append(EMPTY)
            self.board.append(new_row)

    def is_valid_move(self, row, col):
        if not (0 <= row < self.size and 0 <= col < self.size):
            return False

        if self.board[row][col] != EMPTY:
            return False

        if self.is_game_over():
            return False

        return True

    def make_move(self, row, col, player):
        if not self.is_valid_move(row, col):
            return False

        if player not in (PLAYER_X, PLAYER_O):
            return False

        if player != self.current_player:
            return False

        self.board[row][col] = player
        self.current_player = -player
        self.move_count += 1
        self.last_move = (row, col)

        # Chỉ cần kiểm tra các đường đi qua ô vừa đánh
        if self._makes_line(row, col, player):
            self.winner = player

        return True

    def _makes_line(self, row, col, player):
        """True nếu quân `player` tại (row, col) tạo được đủ win_length quân liên tiếp."""
        k = self.win_length
        board = self.board
        n = self.size

        for dr, dc in DIRECTIONS:
            count = 1

            r, c = row + dr, col + dc
            while 0 <= r < n and 0 <= c < n and board[r][c] == player:
                count += 1
                r += dr
                c += dc

            r, c = row - dr, col - dc
            while 0 <= r < n and 0 <= c < n and board[r][c] == player:
                count += 1
                r -= dr
                c -= dc

            if count >= k:
                return True

        return False

    def is_winning_move(self, row, col, player):
        """True nếu `player` đặt quân vào ô trống (row, col) thì thắng ngay.

        Không đổi trạng thái ván cờ và không phụ thuộc lượt đi, nên dùng được để
        kiểm tra cả nước thắng của đối thủ (nước cần chặn).
        """
        if self.is_game_over():
            return False
        if not (0 <= row < self.size and 0 <= col < self.size):
            return False
        if self.board[row][col] != EMPTY:
            return False

        self.board[row][col] = player
        result = self._makes_line(row, col, player)
        self.board[row][col] = EMPTY
        return result

    def check_winner(self):
        return self.winner

    def scan_winner(self):
        """Quét toàn bộ bàn cờ để tìm người thắng (chậm, dùng để kiểm tra lại)."""
        n = self.size
        k = self.win_length

        for row in range(n):
            for col in range(n):
                player = self.board[row][col]
                if player == EMPTY:
                    continue

                for dr, dc in DIRECTIONS:
                    end_row = row + (k - 1) * dr
                    end_col = col + (k - 1) * dc
                    if not (0 <= end_row < n and 0 <= end_col < n):
                        continue

                    if all(self.board[row + i * dr][col + i * dc] == player for i in range(k)):
                        return player

        return EMPTY

    def recompute_state(self):
        """Tính lại winner và move_count nếu board bị sửa trực tiếp (không qua make_move)."""
        self.winner = self.scan_winner()
        self.move_count = sum(1 for row in self.board for cell in row if cell != EMPTY)

    def is_game_over(self):
        return self.winner != EMPTY or self.move_count >= self.size * self.size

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
        new_game = Game.__new__(Game)
        new_game.size = self.size
        new_game.win_length = self.win_length
        new_game.board = [row.copy() for row in self.board]
        new_game.current_player = self.current_player
        new_game.winner = self.winner
        new_game.move_count = self.move_count
        new_game.last_move = self.last_move
        return new_game