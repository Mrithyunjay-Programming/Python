import pygame
pygame.init()

win = pygame.display.set_mode((500, 500))
pygame.display.set_caption("My Game")
 
x = 50
y = 50

isJump = True
JumpCount = 10

run = True
while run:
    pygame.time.delay(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
    key = pygame.key.get_pressed()
    if key[pygame.K_RIGHT] and x < 500 - 50 - 5:
        x += 5
    if key[pygame.K_LEFT] and x > 5:
        x -= 5
    if not(isJump):
        if key[pygame.K_UP] and y > 5:
            y -= 5
        if key[pygame.K_DOWN] and y < 500 - 50 - 5:
            y += 5
        if key[pygame.K_SPACE]:
            isJump = True
    
    win.fill((0, 0, 0))

    pygame.draw.rect(win, (255, 255, 255), (x, y, 50 ,50))
    pygame.display.update()

pygame.display.quit()