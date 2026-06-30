import pygame
from game import Game
from settings import WIDTH, HEIGHT, TITLE

def main():
    pygame.init()
    pygame.mixer.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)

    game = Game(screen)
    game.run()

    pygame.quit()

if __name__ == "__main__":
    main()
