import math
import random

# Corners +100 X -50 C -20
WEIGHT_MATRIX = [
    [100, -20, 10,  5,  5, 10, -20, 100],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [ 10,  -2,  1,  1,  1,  1,  -2,  10],
    [  5,  -2,  1,  0,  0,  1,  -2,   5],
    [  5,  -2,  1,  0,  0,  1,  -2,   5],
    [ 10,  -2,  1,  1,  1,  1,  -2,  10],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [100, -20, 10,  5,  5, 10, -20, 100],
]


class HumanPlayer:
    """Placeholder if Human is not None."""
    def __init__(self, player: str):
        self.player = player
        self.name = f"Human ({player})"
        self.nodes_visited = 0

    def get_move(self, model):
        return None


class RandomAgent:
    """Random legal move."""
    def __init__(self, player: str, name: str = "RandomBot"):
        self.player = player
        self.name = name
        self.nodes_visited = 1

    def get_move(self, model) -> tuple[int, int] | None:
        self.nodes_visited = 1
        valid_moves = model.get_valid_moves(self.player)
        return random.choice(valid_moves) if valid_moves else None


class MinimaxAgent:
    """Depth-limited Minimax AI with Alpha-Beta Pruning and Positional Heuristics."""
    def __init__(
        self,
        player: str,
        depth: int = 3,
        use_alpha_beta: bool = True,
        use_mobility: bool = True,
        name: str | None = None,
    ):
        self.player = player
        self.opponent = 'W' if player == 'B' else 'B'
        self.depth = depth
        self.use_alpha_beta = use_alpha_beta
        self.use_mobility = use_mobility
        self.name = name or f"MinimaxBot (d={depth})"
        self.nodes_visited = 0

    def get_move(self, model) -> tuple[int, int] | None:
        """Finds the best move for self.player using depth-limited search."""
        self.nodes_visited = 0
        valid_moves = self._order_moves(model.get_valid_moves(self.player))

        if not valid_moves:
            return None

        best_score = -math.inf
        best_move = valid_moves[0]
        alpha = -math.inf
        beta = math.inf

        for move in valid_moves:
            sim_state = model.clone()
            sim_state.make_move(move[0], move[1], self.player)

            # never double-skip
            next_is_maximizing = (sim_state.current_player == self.player)
            score = self._alphabeta(
                sim_state,
                depth=self.depth - 1,
                alpha=alpha,
                beta=beta,
                is_maximizing=next_is_maximizing,
            )

            if score > best_score:
                best_score = score
                best_move = move

            if self.use_alpha_beta:
                alpha = max(alpha, best_score)

        return best_move

    def _alphabeta(
        self,
        state,
        depth: int,
        alpha: float,
        beta: float,
        is_maximizing: bool,
    ) -> float:
        self.nodes_visited += 1

        if depth == 0 or state.is_terminal():
            return self.evaluate(state)

        active_player = self.player if is_maximizing else self.opponent
        valid_moves = self._order_moves(state.get_valid_moves(active_player))

        #active_player has no moves
        if not valid_moves:
            return self._alphabeta(state, depth - 1, alpha, beta, not is_maximizing)

        if is_maximizing:
            max_eval = -math.inf
            for move in valid_moves:
                sim_state = state.clone()
                sim_state.make_move(move[0], move[1], active_player)

                next_is_maximizing = (sim_state.current_player == self.player)
                eval_score = self._alphabeta(
                    sim_state, depth - 1, alpha, beta, next_is_maximizing
                )
                max_eval = max(max_eval, eval_score)

                if self.use_alpha_beta:
                    alpha = max(alpha, eval_score)
                    if beta <= alpha:
                        break
            return max_eval
        else:
            min_eval = math.inf
            for move in valid_moves:
                sim_state = state.clone()
                sim_state.make_move(move[0], move[1], active_player)

                next_is_maximizing = (sim_state.current_player == self.player)
                eval_score = self._alphabeta(
                    sim_state, depth - 1, alpha, beta, next_is_maximizing
                )
                min_eval = min(min_eval, eval_score)

                if self.use_alpha_beta:
                    beta = min(beta, eval_score)
                    if beta <= alpha:
                        break
            return min_eval

    def evaluate(self, state) -> float:
        """Static heuristic evaluation from self.player."""
        # 1. Terminal override
        if state.is_terminal():
            scores = state.get_score()
            my_pieces = scores[self.player]
            opp_pieces = scores[self.opponent]
            if my_pieces > opp_pieces:
                return 10000.0 + (my_pieces - opp_pieces)
            elif my_pieces < opp_pieces:
                return -10000.0 + (my_pieces - opp_pieces)
            return 0.0

        positional_score = 0
        for r in range(state.size):
            for c in range(state.size):
                cell = state.grid[r][c]
                if cell == self.player:
                    positional_score += WEIGHT_MATRIX[r][c]
                elif cell == self.opponent:
                    positional_score -= WEIGHT_MATRIX[r][c]

        mobility_score = 0
        if self.use_mobility:
            my_moves = len(state.get_valid_moves(self.player))
            opp_moves = len(state.get_valid_moves(self.opponent))
            mobility_score = 5 * (my_moves - opp_moves)

        return float(positional_score + mobility_score)

    def _order_moves(self, moves: list[tuple[int, int]]) -> list[tuple[int, int]]:
        """Orders is by WEIGHT_MATRIX value decreasing for Alpha-Beta pruning."""
        return sorted(moves, key=lambda m: WEIGHT_MATRIX[m[0]][m[1]], reverse=True)
