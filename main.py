import pygame
import math
import random

pygame.init()

clock = pygame.time.Clock()
myfont = pygame.font.SysFont("monospace", 50)
font_sm = pygame.font.SysFont("monospace", 20)

screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Flappy Bird Ai")

running = True
TRAINING = False
USE_OPTIMAL_PARAMS = True

pipes = []
birds = []

epsilon = 0.01

evolution = 0

font_sm = pygame.font.SysFont("monospace", 20)

last_best_values = [[-0.2696624209004371, -0.2571294279719295, -0.43180604410117274, 0.42220740870014023], -0.027748175780127858] if USE_OPTIMAL_PARAMS else None

def draw_nn(bird, x, y):
    input_nodes = 4
    radius = 10
    gap_y = 40
    
    input_labels = ["dist_x", "dist_y_top", "dist_y_bottom", "vel"]
    input_positions = []

    for i in range(input_nodes):
        pos_y = y + i * gap_y
        input_positions.append((x, pos_y))
        pygame.draw.circle(screen, (0, 0, 255), (x, pos_y), radius)
        
        left_label = font_sm.render(input_labels[i]+f" |  {bird.weights[i]:.2f}", True, (0, 0, 0))
        screen.blit(left_label, (x - radius - 5 - left_label.get_width(), pos_y - left_label.get_height() // 2))


    output_pos = (x + 200, y + (input_nodes - 1) * gap_y // 2)
    pygame.draw.circle(screen, (255, 0, 0), output_pos, radius)
    
    right_label = font_sm.render("Flap?", True, (0,0,0))
    screen.blit(right_label, (output_pos[0] + radius + 5, output_pos[1] - right_label.get_height() // 2))

    for i, ipos in enumerate(input_positions):
        weight = bird.weights[i]
        color = (0, 255, 0) if weight >= 0 else (255, 0, 0)
        thickness = max(1, int(abs(weight) * 5))
        pygame.draw.line(screen, color, ipos, output_pos, thickness)

class Pipe:
    def __init__(self, x, height, gap):
        self.x = x
        self.height = height
        self.gap = gap
        self.top = pygame.Rect(x, 0, 80, height)
        self.bottom = pygame.Rect(x, height + gap, 80, 600 - (height + gap))

def sigmoid(x):
    return 1 / (1 + math.exp(-x))

class Bird:
    def __init__(self, x, y, weights=None, bias=None):
        self.x = x
        self.y = y
        self.vel = 0.0
        self.rect = pygame.Rect(x, y, 34, 24)
        self.bias = bias if bias else random.uniform(-1, 1)
        self.weights = weights if weights else [random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)]
        self.last_flap = 15
        self.fitness = 0.0
    def flap(self):
        if self.last_flap > 15:
            self.vel -= 15
            self.last_flap = 0
    def calculate_next_move(self, pipes):
        cur_pipe = pipes[0]
        dist_x = cur_pipe.x - self.x
        dist_y_top = cur_pipe.height - self.y
        dist_y_bottom = (cur_pipe.height + cur_pipe.gap) - self.y
        input_vector = [dist_x / 800, dist_y_top / 600, dist_y_bottom / 600, self.vel / 30]
        weighted_sum = 0.0
        for i in range(len(input_vector)):
            weighted_sum += input_vector[i] * self.weights[i]
        weighted_sum += self.bias
        if sigmoid(weighted_sum) > 0.5:
            self.flap()
    def check_dead(self, pipes):
        cur_pipe = pipes[0]
        if self.y > 600:
            return True
        elif self.y < 0:
            return True
        elif self.rect.colliderect(cur_pipe.top) or self.rect.colliderect(cur_pipe.bottom):
            return True
        else:
            return False
    def apply_vel(self):
        if self.vel < -20:
            self.vel = -20
        elif self.vel > 30:
            self.vel = 30
        self.y += self.vel
        self.rect.y = self.y
    def calc_fitness(self, pipes):
        pipe = pipes[0]
        dist_to_center = abs((pipe.height + pipe.gap/2) - self.y)
        center_bonus = max(0, 100 - dist_to_center) / 100   # 0..1
        self.fitness = score + center_bonus

def create_pipe():
    height = random.randint(50, 400)
    gap = 210
    new_pipe = Pipe(800, height, gap)
    pipes.append(new_pipe)

def create_bird(last_bird=None):
    if last_bird:
        new_weights = []
        for w in last_bird.weights:
            new_weights.append(w+random.uniform(-epsilon, epsilon))
        new_bias = last_bird.bias+random.uniform(-epsilon, epsilon)
        spawn_y = random.randint(100, 500)
        new_bird = Bird(100, spawn_y, weights=new_weights, bias=new_bias)
    else:
        new_bird = Bird(100, 300+random.randint(-10, 10))
    birds.append(new_bird)

def render_info(score, birds_count):
    score_label = myfont.render(str(score), 1, (0, 0, 0))
    screen.blit(score_label, (10, 10))
    bird_label = myfont.render(f"Left: {str(birds_count)}", 1, (0, 0, 0))
    screen.blit(bird_label, (200, 10))

create_pipe()

best_bird = None
max_birds = 100
score = 0

if last_best_values:
    for i in range(0, max_birds):
        new_weights = []
        for w in last_best_values[0]:
            new_weights.append(w+random.uniform(-epsilon, epsilon))
        new_bias = last_best_values[1]+random.uniform(-epsilon, epsilon)
        spawn_y = random.randint(100, 500)
        new_bird = Bird(100, spawn_y, weights=new_weights, bias=new_bias)
        birds.append(new_bird)
else:
    for i in range(0, max_birds):
        create_bird()

dead_birds = []

while running:
    if len(dead_birds) == max_birds:
        dead_birds.sort(key=lambda b: b.fitness, reverse=True)
        best_bird = dead_birds[0] 
        evolution += 1
        for i in range(0, max_birds):
            if random.random() < 0.1:
                create_bird()
            else:
                create_bird(best_bird)
        pipes = []
        create_pipe()
        dead_birds = []
        print(f"Evolution: {evolution} | Last Score: {score} | [{birds[0].weights}, {birds[0].bias}]")
        score = 0
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            print(f"Opt_weights: {birds[0].weights}")
            print(f"Opt_bias:    {birds[0].bias}")
            print(f"[{birds[0].weights}, {birds[0].bias}]")
            running = False

    screen.fill((135, 206, 235))
    for p in pipes:
        pygame.draw.rect(screen, (34, 139, 34), p.top)
        pygame.draw.rect(screen, (34, 139, 34), p.bottom)
        p.x -= 3
        p.top.x = p.x
        p.bottom.x = p.x
        if p.x < -80:
            pipes.remove(p)
            score += 1
        if p.x == 200:
            create_pipe()

    for b in birds[:]:
        pygame.draw.rect(screen, (255, 255, 0), b.rect)
        b.vel += 0.5
        b.rect.y = b.y
        if b.check_dead(pipes):
            b.calc_fitness(pipes)
            dead_birds.append(b)
            birds.remove(b)
        b.apply_vel()
        b.calculate_next_move(pipes)
        b.last_flap += 1
        

    render_info(score=score, birds_count=len(birds))
    if best_bird:
        draw_nn(best_bird, 500, 50)
    elif birds:
        draw_nn(birds[0], 500, 50)
    pygame.display.flip()
    if not TRAINING:
        clock.tick(60)