import pygame

Width, Height = 900, 500
WIN = pygame.display.set_mode((Width, Height))
pygame.display.set_caption("Rocket Fighters !")
pygame.display.set_icon("")

def main():
    run = True
    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
    pygame.quit()

if __name__ == "__main__":
    main()

