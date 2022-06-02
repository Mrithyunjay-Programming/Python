import pygame

height, width = 500, 500
WIN = pygame.display.set_mode((height, width))

def main():
    run = True
    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
    pygame.quit()

if __name__ == "__main__":
    main()