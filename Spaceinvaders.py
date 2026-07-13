import pygame
import random
import numpy

#Directions config
UP = (0,-1)
DOWN = (0,1)
LEFT = (-1,0)
RIGHT = (1,0)

#Board Config
GRID_SIZE = 30
CELL_SIZE = 30
WINDOW_SIZE = GRID_SIZE * CELL_SIZE

#Colors

COLOR_SPACESHIP = (0, 255, 0)
COLOR_ALIEN = (255,255,255)
COLOR_BACKGROUND = (20,20,20)
COLOR_GRID = (40,40,40)
COLOR_LASER = (255, 255, 0)

#SetUp Window
screen = pygame.display.set_mode((WINDOW_SIZE,WINDOW_SIZE))
pygame.display.set_caption("SpaceInvaders")
clock = pygame.time.Clock()

class Laser:
    def __init__(self, x, y):
        self.width = 4
        self.height = 15
        self.image = pygame.Surface((self.width, self.height))
        self.image.fill(COLOR_LASER)
        
        self.rect = self.image.get_rect(midbottom=(x, y))
        self.speed = 8


    def update(self):
        self.rect.y -= self.speed

    def draw(self, surface):
        surface.blit(self.image, self.rect)


class Alien:
    def __init__(self, x, y):
        self.width = CELL_SIZE
        self.height = CELL_SIZE
        self.image = pygame.Surface((self.width, self.height))
        self.image.fill(COLOR_ALIEN)
        

        pygame.draw.rect(self.image, COLOR_BACKGROUND, [6, 10, 4, 4])  
        pygame.draw.rect(self.image, COLOR_BACKGROUND, [20, 10, 4, 4]) 
        
        self.rect = self.image.get_rect(topleft=(x, y))

    def update(self, speed_x):
        self.rect.x += speed_x
    def draw(self, surface):
        surface.blit(self.image, self.rect)



class Spaceship:
    def __init__(self):
        self.reset()

    def reset(self):
        self.width = CELL_SIZE 
        self.height = CELL_SIZE

        self.image = pygame.Surface((self.width, self.height))
        self.image.fill(COLOR_SPACESHIP)

        self.rect = self.image.get_rect(midbottom=(WINDOW_SIZE // 2, WINDOW_SIZE - CELL_SIZE))

        self.speed = 6

        self.laser_shoot_time = 0
        self.laster_cooldown = 400

    def handle_input(self,laser_list):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
        if keys[pygame.K_SPACE]:
            current_time = pygame.time.get_ticks()
            if current_time - self.laser_shoot_time >= self.laster_cooldown:
                new_laser = Laser(self.rect.centerx,self.rect.top)
                laser_list.append(new_laser)
                self.laser_shoot_time = current_time


    def constrain_movement(self):
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WINDOW_SIZE:
            self.rect.right = WINDOW_SIZE

    def update(self,laser_list):
        self.handle_input(laser_list)
        self.constrain_movement()

    def draw(self, surface):
        surface.blit(self.image, self.rect)


class Game:
    def __init__(self):
        if not pygame.get_init():
            pygame.init()
        if not pygame.font.get_init():
            pygame.font.init()
            
        self.font = pygame.font.SysFont("Arial", 40)
        self.player =Spaceship()
        self.lasers = []
        self.aliens = []
        self.game_over = False
        self.victory = False

        self.swarm_direction = 1
        self.base_swarm_speed = 1
        self.speed_per_kill = 0.05       
        self.swarm_speed = self.base_swarm_speed
        self.initial_alien_count = 0

        self.spawn_aliens()

    def spawn_aliens(self):
        for row in range(1,10,2):
            for col in range(2, 20, 2):
                new_alien = Alien(col * CELL_SIZE, row * CELL_SIZE)
                self.aliens.append(new_alien)

        self.initial_alien_count = len(self.aliens)    
    def update_swarm(self):
        shift_down = False

        for alien in self.aliens:
            next_x = alien.rect.x + (self.swarm_direction * self.swarm_speed)
            if next_x < 0 or next_x + alien.width > WINDOW_SIZE:
                shift_down = True
                break
        
        if shift_down:
            self.swarm_direction *= -1
            for alien in self.aliens:
                alien.rect.y += CELL_SIZE
        else:
            for alien in self.aliens:
                alien.update(self.swarm_direction * self.swarm_speed)

    def check_collisions(self):
        for laser in self.lasers:
            for alien in self.aliens:
                if laser.rect.colliderect(alien.rect):
                    if laser in self.lasers:
                        self.lasers.remove(laser)
                    if alien in self.aliens:
                        self.aliens.remove(alien)
                    break
        
        aliens_killed = self.initial_alien_count - len(self.aliens)
        self.swarm_speed = self.base_swarm_speed + (aliens_killed * self.speed_per_kill)

        if(len(self.aliens) == 0):
            self.victory = True
            self.game_over = True
            

        for alien in self.aliens:
            if alien.rect.colliderect(self.player.rect) or alien.rect.bottom >= self.player.rect.top:
                self.game_over = True
                break

    def update(self):
        if not self.game_over:
            self.player.update(self.lasers)
        
        for laser in self.lasers:
            laser.update()
        self.lasers = [laser for laser in self.lasers if laser.rect.bottom >= 0]

        self.update_swarm()
        self.check_collisions()

    
    def draw(self, surface):
        for x in range(0, WINDOW_SIZE, CELL_SIZE):
            pygame.draw.line(surface, COLOR_GRID, (x, 0), (x, WINDOW_SIZE))
        for y in range(0, WINDOW_SIZE, CELL_SIZE):
            pygame.draw.line(surface, COLOR_GRID, (0, y), (WINDOW_SIZE, y))

        self.player.draw(surface)
        for laser in self.lasers:
            laser.draw(surface)
        for alien in self.aliens:
            alien.draw(surface)

        if self.game_over:
            if self.victory:
                text_surf = self.font.render("VICTORY!", True, (0, 255, 0))
            else:
                text_surf = self.font.render("GAME OVER! Invaded!", True, (255, 0, 0))
            
            text_rect = text_surf.get_rect(center=(WINDOW_SIZE // 2, WINDOW_SIZE // 2))
            surface.blit(text_surf, text_rect)

    
game = Game()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

    game.update()

    screen.fill(COLOR_BACKGROUND)
    game.draw(screen)

    pygame.display.flip()
    clock.tick(60)
pygame.quit()