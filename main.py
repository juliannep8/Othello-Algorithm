import pygame
from model import OthelloModel
from view import OthelloView
from controller import OthelloController
from agent import HumanPlayer, RandomAgent, MinimaxAgent

WIDTH = 800
HEIGHT = 860


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Othello AI")

    model = OthelloModel()
    view = OthelloView(screen, board_size=800)


    #HumanB vs. MM AI W
    player_b = None
    player_w = MinimaxAgent(player='W', depth=3)

    #MM AI B vs. HumanW
    # player_b = MinimaxAgent(player='B', depth=3)
    # player_w = None

    # MM Black vs. Random W
    # player_b = MinimaxAgent(player='B', depth=3)
    # player_w = RandomAgent(player='W')

    controller = OthelloController(
        model=model,
        view=view,
        player_b=player_b,
        player_w=player_w
    )
    controller.run()


if __name__ == "__main__":
    main()
