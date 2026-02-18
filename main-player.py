import pygame
import random

pygame.init()

clock = pygame.time.Clock()
myfont = pygame.font.SysFont("monospace", 50)
font_sm = pygame.font.SysFont("monospace", 20)

screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Flappy Bird - Du spielst!")

running = True
game_over = False
score = 0

pipes = []

class Pipe:
    def __init__(self, x, height, gap):
        self.x = x
        self.height = height
        self.gap = gap
        self.top = pygame.Rect(x, 0, 80, height)
        self.bottom = pygame.Rect(x, height + gap, 80, 600 - (height + gap))

class Bird:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vel = 0.0
        self.rect = pygame.Rect(x, y, 34, 24)
    def flap(self):
        self.vel = -10
    def apply_vel(self):
        self.vel += 0.5
        if self.vel > 10:
            self.vel = 10
        self.y += self.vel
        self.rect.y = self.y
    def check_dead(self, pipes):
        if self.y > 600 or self.y < 0:
            return True
        for p in pipes:
            if self.rect.colliderect(p.top) or self.rect.colliderect(p.bottom):
                return True
        return False

def create_pipe():
    height = random.randint(50, 400)
    gap = 210
    pipes.append(Pipe(800, height, gap))

def reset_game():
    global player, pipes, score, game_over
    player = Bird(100, 300)
    pipes = []
    create_pipe()
    score = 0
    game_over = False

def render_info(score):
    score_label = myfont.render(str(score), 1, (0, 0, 0))
    screen.blit(score_label, (10, 10))

reset_game()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_over:
                player.flap()
            if event.key == pygame.K_r and game_over:
                reset_game()

    screen.fill((135, 206, 235))

    for p in pipes[:]:
        if not game_over:
            p.x -= 3
            p.top.x = p.x
            p.bottom.x = p.x
        pygame.draw.rect(screen, (34, 139, 34), p.top)
        pygame.draw.rect(screen, (34, 139, 34), p.bottom)
        if p.x < -80 and not game_over:
            pipes.remove(p)
            score += 1
        if p.x == 200 and not game_over:
            create_pipe()

    pygame.draw.rect(screen, (255, 255, 0), player.rect)
    if not game_over:
        player.apply_vel()
        if player.check_dead(pipes):
            game_over = True
            print("Game Over! Dein Score:", score)

    render_info(score)

    if game_over:
        over_text = myfont.render("GAME OVER! Drücke R zum Neustart", 1, (255, 0, 0))
        screen.blit(over_text, (100, 250))

    pygame.display.flip()
    clock.tick(60)
