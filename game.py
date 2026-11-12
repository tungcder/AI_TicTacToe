"""Trạng thái và luật chơi cờ caro, không phụ thuộc vào giao diện.

Quy ước: 0 là ô trống, 1 là X, -1 là O. X luôn đi trước.
Chỉ số hàng và cột bắt đầu từ 0.
"""


class Game:
    def __init__(self, size=10, win_length=5):
        """Tạo bàn cờ vuông và số quân liên tiếp cần có để thắng."""
        if not isinstance(size, int) or size < 1:
            raise ValueError("Kích thước bàn cờ phải là số nguyên dương.")
        if not isinstance(win_length, int) or not 1 <= win_length <= size:
            raise ValueError("Số quân để thắng phải từ 1 đến kích thước bàn cờ.")

        self.size = size
        self.win_length = win_length
        # Mỗi hàng là một danh sách riêng để các ô không ảnh hưởng lẫn nhau.
        self.board = [[0 for _ in range(size)] for _ in range(size)]
        self.current_player = 1

    def is_valid_move(self, row, col):
        """Kiểm tra tọa độ, ô trống và ván chơi chưa kết thúc."""
        if not isinstance(row, int) or not isinstance(col, int):
            return False
        if not (0 <= row < self.size and 0 <= col < self.size):
            return False
        return self.board[row][col] == 0 and not self.is_game_over()

    def make_move(self, row, col, player):
        """Đánh quân đúng lượt; trả về True nếu thành công, False nếu sai.

        Sau mỗi nước đi hợp lệ, current_player được đổi sang người còn lại.
        Khi ván đã kết thúc, không người chơi nào được đánh thêm.
        """
        if player not in (1, -1) or player != self.current_player:
            return False
        if not self.is_valid_move(row, col):
            return False

        self.board[row][col] = player
        self.current_player = -player
        return True

    def check_winner(self):
        """Trả về 1 nếu X thắng, -1 nếu O thắng, 0 nếu chưa ai thắng.

        Thắng khi có ít nhất win_length quân liên tiếp, không xét chặn hai đầu.
        Chỉ cần xét 4 hướng: ngang, dọc và hai đường chéo.
        """
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for row in range(self.size):
            for col in range(self.size):
                player = self.board[row][col]
                if player == 0:
                    continue

                for dr, dc in directions:
                    count = 0
                    r, c = row, col

                    while 0 <= r < self.size and 0 <= c < self.size:
                        if self.board[r][c] != player:
                            break
                        count += 1
                        if count >= self.win_length:
                            return player
                        r += dr
                        c += dc

        return 0

    def is_game_over(self):
        """Ván kết thúc khi có người thắng hoặc không còn ô trống."""
        if self.check_winner() != 0:
            return True

        for row in self.board:
            if 0 in row:
                return False
        return True

    def get_valid_moves(self):
        """Trả về danh sách (hàng, cột) của tất cả nước đi hợp lệ."""
        if self.is_game_over():
            return []

        moves = []
        for row in range(self.size):
            for col in range(self.size):
                if self.board[row][col] == 0:
                    moves.append((row, col))
        return moves

    def get_candidate_moves(self, radius=1):
        """Lấy các ô trống quanh quân đã đánh để thu hẹp tìm kiếm cho AI.

        Xét vùng vuông cách mỗi quân tối đa radius hàng và radius cột,
        bao gồm cả đường chéo. Bàn trống trả về ô giữa; hết ván trả về [].
        radius=0 trả về [] khi bàn đã có quân.
        """
        if not isinstance(radius, int) or radius < 0:
            raise ValueError("Bán kính phải là số nguyên không âm.")
        if self.is_game_over():
            return []

        candidates = set()
        has_piece = False

        for row in range(self.size):
            for col in range(self.size):
                if self.board[row][col] == 0:
                    continue
                has_piece = True

                for r in range(max(0, row - radius), min(self.size, row + radius + 1)):
                    for c in range(max(0, col - radius), min(self.size, col + radius + 1)):
                        if self.board[r][c] == 0:
                            candidates.add((r, c))

        if not has_piece:
            center = self.size // 2
            return [(center, center)]

        # set loại bỏ ô trùng; sắp xếp để thứ tự kết quả luôn ổn định.
        return sorted(candidates)

    def clone(self):
        """Sao chép trạng thái để AI thử nước đi mà không đổi bàn cờ gốc."""
        new_game = Game(self.size, self.win_length)
        new_game.board = [row.copy() for row in self.board]
        new_game.current_player = self.current_player
        return new_game
