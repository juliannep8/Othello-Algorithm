DIRECTIONS = [
    (-1, -1), (-1, 0), (-1, 1),
    ( 0, -1),          ( 0, 1),
    ( 1, -1), ( 1, 0), ( 1, 1)
]

class OthelloModel:
    def __init__(self, size: int = 8):
        self.size = size
        self.grid = [[' ' for _ in range(self.size)] for _ in range(self.size)]

        mid = self.size // 2
        self.grid[mid - 1][mid - 1] = 'W'
        self.grid[mid][mid] = 'W'
        self.grid[mid - 1][mid] = 'B'
        self.grid[mid][mid - 1] = 'B'

        self.current_player = 'B'
        self.last_turn_skipped = False

    def _in_bounds(self, r: int, c: int) -> bool:
        return 0 <= r < self.size and 0 <= c < self.size

    def _get_flips_in_direction(
        self, r: int, c: int, dr: int, dc: int, player: str
    ) -> list[tuple[int, int]]:
        """Raycasts along (dr, dc) and returns bracketed opponent coordinates."""
        flips = []
        curr_r, curr_c = r + dr, c + dc
        opponent = 'W' if player == 'B' else 'B'

        while self._in_bounds(curr_r, curr_c):
            cell = self.grid[curr_r][curr_c]
            if cell == opponent:
                flips.append((curr_r, curr_c))
                curr_r += dr
                curr_c += dc
            elif cell == player:
                return flips
            else:
                return []

        return []

    def get_flips(self, r: int, c: int, player: str) -> list[tuple[int, int]]:
        """Returns all coordinates that would flip if `player` plays at (r, c)."""
        if not self._in_bounds(r, c) or self.grid[r][c] != ' ':
            return []

        all_flips = []
        for dr, dc in DIRECTIONS:
            all_flips.extend(self._get_flips_in_direction(r, c, dr, dc, player))
        return all_flips

    def get_valid_moves(self, player: str | None = None) -> list[tuple[int, int]]:
        """Returns a list of all legal (row, col) moves for `player`."""
        if player is None:
            player = self.current_player

        return [
            (r, c)
            for r in range(self.size)
            for c in range(self.size)
            if len(self.get_flips(r, c, player)) > 0
        ]

    def make_move(self, r: int, c: int, player: str | None = None) -> bool:
        """
        Places `player`'s piece at (r, c), flips bracketed pieces, and updates
        `current_player` (automatically handling forced passes).
        Returns True if the move succeeded, False if illegal.
        """
        if player is None:
            player = self.current_player

        flips = self.get_flips(r, c, player)
        if not flips:
            return False

        self.grid[r][c] = player
        for fr, fc in flips:
            self.grid[fr][fc] = player

        opponent = 'W' if player == 'B' else 'B'
        if self.get_valid_moves(opponent):
            self.current_player = opponent
            self.last_turn_skipped = False
        elif self.get_valid_moves(player):
            self.current_player = player
            self.last_turn_skipped = True
        else:
            self.current_player = opponent
            self.last_turn_skipped = False

        return True

    def is_terminal(self) -> bool:
        """Game ends when neither Black nor White has any legal moves."""
        return (
            len(self.get_valid_moves('B')) == 0
            and len(self.get_valid_moves('W')) == 0
        )

    def get_score(self) -> dict[str, int]:
        """Counts current pieces on the board for Black and White."""
        b_count = sum(row.count('B') for row in self.grid)
        w_count = sum(row.count('W') for row in self.grid)
        return {'B': b_count, 'W': w_count}

    def check_winner(self) -> str | None:
        """Returns 'B', 'W', 'Tie', or None if the game is not over."""
        if not self.is_terminal():
            return None

        scores = self.get_score()
        if scores['B'] > scores['W']:
            return 'B'
        elif scores['W'] > scores['B']:
            return 'W'
        return 'Tie'

    def clone(self) -> "OthelloModel":
        """Creates a fast, isolated copy of the model for Minimax simulation."""
        new_model = OthelloModel(self.size)
        new_model.grid = [row[:] for row in self.grid]
        new_model.current_player = self.current_player
        new_model.last_turn_skipped = self.last_turn_skipped
        return new_model
