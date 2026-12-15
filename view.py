import pygame

BOARD_GREEN = (32, 79, 72)
GRID_LINE = (20, 59, 46)
BLACK_PIECE = (20, 20, 20)
WHITE_PIECE = (245, 245, 245)
PIECE_OUTLINE = (100, 100, 100)
HINT_DOT = (24, 105, 24)
STATUS_BG = (30, 30, 30)
TEXT_COLOR = (240, 240, 240)
ALERT_COLOR = (255, 215, 0)


class OthelloView:
    def __init__(self, screen: pygame.Surface, board_size: int = 800):
        self.screen = screen
        self.board_size = board_size
        self.font = pygame.font.SysFont("arial", 22, bold=True)

    def render(
        self,
        model,
        show_hints: bool = True,
        status_message: str = "",
    ) -> None:
        cell_size = self.board_size // model.size

        self.screen.fill(BOARD_GREEN)

        for i in range(1, model.size + 1):
            pos = i * cell_size
            pygame.draw.line(
                self.screen, GRID_LINE, (0, pos), (self.board_size, pos), 3
            )
            pygame.draw.line(
                self.screen, GRID_LINE, (pos, 0), (pos, self.board_size), 3
            )

        if show_hints and not model.is_terminal():
            valid_moves = model.get_valid_moves(model.current_player)
            hint_radius = max(6, cell_size // 10)
            for r, c in valid_moves:
                center_x = c * cell_size + cell_size // 2
                center_y = r * cell_size + cell_size // 2
                pygame.draw.circle(
                    self.screen, HINT_DOT, (center_x, center_y), hint_radius
                )

        piece_radius = int(cell_size * 0.4)
        for r in range(model.size):
            for c in range(model.size):
                mark = model.grid[r][c]
                if mark in ('B', 'W'):
                    center_x = c * cell_size + cell_size // 2
                    center_y = r * cell_size + cell_size // 2
                    color = BLACK_PIECE if mark == 'B' else WHITE_PIECE
                    pygame.draw.circle(
                        self.screen, color, (center_x, center_y), piece_radius
                    )
                    pygame.draw.circle(
                        self.screen, PIECE_OUTLINE, (center_x, center_y), piece_radius, 2
                    )

        self._draw_status_bar(model, status_message)

    def _draw_status_bar(self, model, status_message: str) -> None:
        bar_height = self.screen.get_height() - self.board_size
        if bar_height <= 0:
            return

        bar_rect = pygame.Rect(0, self.board_size, self.board_size, bar_height)
        pygame.draw.rect(self.screen, STATUS_BG, bar_rect)

        scores = model.get_score()
        score_text = f"Black: {scores['B']} - White: {scores['W']}"

        if model.is_terminal():
            winner = model.check_winner()
            if winner == 'B':
                right_text = "GAME OVER: Black Wins! (Press R to Reset)"
            elif winner == 'W':
                right_text = "GAME OVER: White Wins! (Press R to Reset)"
            else:
                right_text = "GAME OVER: Tie Game! (Press R to Reset)"
            right_color = ALERT_COLOR
        elif status_message:
            right_text = status_message
            right_color = ALERT_COLOR if "skipped" in status_message.lower() else TEXT_COLOR
        else:
            turn_name = "Black" if model.current_player == 'B' else "White"
            if model.last_turn_skipped:
                right_text = f"No moves! Turn skipped -> {turn_name}"
                right_color = ALERT_COLOR
            else:
                right_text = f"Turn: {turn_name}"
                right_color = TEXT_COLOR

        left_surf = self.font.render(score_text, True, TEXT_COLOR)
        right_surf = self.font.render(right_text, True, right_color)

        y_pos = self.board_size + (bar_height - left_surf.get_height()) // 2
        self.screen.blit(left_surf, (20, y_pos))
        self.screen.blit(
            right_surf, (self.board_size - right_surf.get_width() - 20, y_pos)
        )
