import pygame

Width, Height = 900, 500
Spaceship_Width = 50
Spaceship_Height = 40

WIN = pygame.display.set_mode((Width, Height))

icon = pygame.image.load("Pygame/Assets/Rocket.png")
Yellow_Spaceship_Image = pygame.image.load("Pygame/Assets/spaceship_yellow.png")
Red_Spaceship_Image = pygame.image.load("Pygame/Assets/spaceship_red.png")

Yellow_Spaceship = pygame.transform.rotate(pygame.transform.scale(Yellow_Spaceship_Image, (Spaceship_Width, Spaceship_Height)), 90)
Red_Spaceship = pygame.transform.rotate(pygame.transform.scale(Red_Spaceship_Image, (Spaceship_Width, Spaceship_Height)), -90)

pygame.display.set_caption("Rocket Fighters !")
pygame.display.set_icon(icon)

FPS = 60
background_color = (0, 255, 255)

def draw_window(red, yellow):
    WIN.fill(("#0394fc"))
    WIN.blit(Yellow_Spaceship, (yellow.x, yellow.y))
    WIN.blit(Red_Spaceship, (red.x, red.y))
    pygame.display.update()


def main():
    red = pygame.Rect(700, 300, Spaceship_Width, Spaceship_Height)
    yellow = pygame.Rect(100, 300, Spaceship_Width, Spaceship_Height)

    run = True
    clock = pygame.time.Clock()
    while run:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        yellow.x += 2
        draw_window(red, yellow)

    pygame.quit()  

if __name__ == "__main__":
    main()

