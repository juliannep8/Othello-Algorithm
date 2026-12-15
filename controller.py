import time
import pygame
from model import OthelloModel
import asyncio


class OthelloController:
    """Handles everything."""

    def __init__(self, model: OthelloModel, view, player_b=None, player_w=None):
        self.model = model
        self.view = view
        self.players = {'B': player_b, 'W': player_w}
        self.clock = pygame.time.Clock()
        self.last_status = "Turn: Black - Press R to Reset"
        self.running = True

    def _is_human_turn(self, active_agent) -> bool:
        if active_agent is None:
            return True
        return active_agent.__class__.__name__ == "HumanPlayer"

    async def run(self) -> None:
        while self.running:
            active_agent = self.players[self.model.current_player]
            human_turn = self._is_human_turn(active_agent)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    self.running = False
                    break

                if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.model = OthelloModel(self.model.size)
                    self.last_status = "Game Reset! Turn: Black"
                    active_agent = self.players[self.model.current_player]
                    human_turn = self._is_human_turn(active_agent)

                if (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and human_turn
                    and not self.model.is_terminal()
                ):
                    mouse_x, mouse_y = event.pos
                    if mouse_y < self.view.board_size:
                        cell_size = self.view.board_size // self.model.size
                        col = mouse_x // cell_size
                        row = mouse_y // cell_size

                        if self.model.make_move(row, col, self.model.current_player):
                            self._update_turn_status()
                            active_agent = self.players[self.model.current_player]
                            human_turn = self._is_human_turn(active_agent)

            if not self.running:
                break

            if not human_turn and not self.model.is_terminal():
                self.view.render(
                    self.model,
                    show_hints=False,
                    status_message=f"{active_agent.name} is thinking...",
                )
                pygame.display.flip()
                await asyncio.sleep(0.01)

                start_time = time.perf_counter()
                move = active_agent.get_move(self.model)
                elapsed_ms = (time.perf_counter() - start_time) * 1000

                if move is not None:
                    self.model.make_move(move[0], move[1], self.model.current_player)
                    perf_info = (
                        f"{active_agent.name}: {active_agent.nodes_visited} nodes "
                        f"in {elapsed_ms:.1f} ms"
                    )
                    if self.model.last_turn_skipped:
                        next_p = "Black" if self.model.current_player == 'B' else "White"
                        self.last_status = f"No moves! Turn skipped --> {next_p}"
                    else:
                        self.last_status = perf_info
                    pygame.display.set_caption(f"Othello AI : {perf_info}")

            if self.model.is_terminal():
                winner = self.model.check_winner()
                result = f"Winner: {winner}!" if winner != 'Tie' else "Tie Game!"
                pygame.display.set_caption(f"GAME OVER : {result} - Press R to Reset")

            show_hints = self._is_human_turn(self.players[self.model.current_player])
            self.view.render(
                self.model,
                show_hints=show_hints,
                status_message=self.last_status,
            )
            pygame.display.flip()
            self.clock.tick(60)
            await asyncio.sleep(0)
        pygame.quit()

    def _update_turn_status(self) -> None:
        """Sets text after a human move + flag forced passes."""
        next_p = "Black" if self.model.current_player == 'B' else "White"
        if self.model.last_turn_skipped:
            self.last_status = f"No moves! Turn skipped --> {next_p}"
        else:
            self.last_status = f"Turn: {next_p}"
