import pygame
import sys
import random

pygame.init()
pygame.mixer.init()

WIDTH = 1600
HEIGHT = 900
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Zombie Jeep Game")
clock = pygame.time.Clock()

ZOMBIE_AREA_LEFT = 450
ZOMBIE_AREA_WIDTH = 1000
ZOMBIE_AREA_TOP = 520
ZOMBIE_AREA_HEIGHT = 240
LANE_HEIGHT = ZOMBIE_AREA_HEIGHT // 3

background = pygame.image.load("image/background.jpg").convert()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

player_frames = [
    pygame.image.load("image/player_1.png").convert_alpha(),
    pygame.image.load("image/player_2.png").convert_alpha(),
    pygame.image.load("image/player_3.png").convert_alpha()
]
for i in range(len(player_frames)):
    player_frames[i] = pygame.transform.scale(player_frames[i], (460,260))

player_x = 5
player_y = HEIGHT - 430
player_rect = player_frames[0].get_rect(topleft=(player_x, player_y))

player_max_health = 10  
player_health = 10
last_damage_time = 0
frame_index = 0
frame_timer = 0
animation_speed = 8

zombie_walk_frames = [
    pygame.transform.scale(pygame.image.load("image/zombie_walk_1.png").convert_alpha(), (60,120)),
    pygame.transform.scale(pygame.image.load("image/zombie_walk_2.png").convert_alpha(), (60,120)),
    pygame.transform.scale(pygame.image.load("image/zombie_walk_3.png").convert_alpha(), (60,120)),
    pygame.transform.scale(pygame.image.load("image/zombie_walk_4.png").convert_alpha(), (60,120)),
]
zombie_death = pygame.transform.scale(pygame.image.load("image/zombie_death.png").convert_alpha(), (60,120))

bullet_img = pygame.transform.scale(pygame.image.load("image/bullet.png").convert_alpha(), (100,20))

btn_img = pygame.transform.scale(pygame.image.load("image/btn.png").convert_alpha(), (300,300))
btn_rect = btn_img.get_rect(bottomright=(WIDTH - 10, HEIGHT - 2))

coin_img = pygame.transform.scale(pygame.image.load("image/star.png").convert_alpha(), (50,50))
coin_rect = coin_img.get_rect(topleft=(27,20))

close_img = pygame.transform.scale(pygame.image.load("image/close.png").convert_alpha(), (50,50))
close_rect = close_img.get_rect(topright=(WIDTH-27,20))

shoot_sound = pygame.mixer.Sound("sound/shoot.wav")

font = pygame.font.SysFont("Arial", 40)
game_over_font = pygame.font.SysFont("Arial", 120, bold=True, italic=True)
button_font = pygame.font.SysFont("Arial", 50, bold=True)

score = 0
game_over = False

class Zombie:
    def __init__(self):
        self.lane = random.randint(0,2)
        self.x = ZOMBIE_AREA_LEFT + ZOMBIE_AREA_WIDTH
        self.y = ZOMBIE_AREA_TOP + self.lane * LANE_HEIGHT
        self.speed = random.randint(2,3)
        self.frames = zombie_walk_frames
        self.frame_index = 0
        self.animation_speed = 0.15
        self.max_health = 3
        self.health = 3
        self.dead = False
        self.death_time = 0
        self.rect = self.frames[0].get_rect(topleft=(self.x,self.y))

    def update(self):
        if not self.dead:
            if self.x > ZOMBIE_AREA_LEFT:
                self.x -= self.speed
            self.frame_index += self.animation_speed
            if self.frame_index >= len(self.frames):
                self.frame_index = 0
            self.rect.topleft = (self.x,self.y)
        else:
            if pygame.time.get_ticks() - self.death_time > 800:
                zombies.remove(self)

    def draw(self):
        if self.dead:
            screen.blit(zombie_death,(self.x,self.y))
        else:
            screen.blit(self.frames[int(self.frame_index)],(self.x,self.y))
            ratio = self.health / self.max_health
            pygame.draw.rect(screen,(60,60,60),(self.x,self.y-12,50,6))
            pygame.draw.rect(screen,(255,0,0),(self.x,self.y-12,50*ratio,6))

class Bullet:
    def __init__(self,lane):
        self.lane = lane
        self.y = ZOMBIE_AREA_TOP + lane * LANE_HEIGHT + 50
        self.rect = bullet_img.get_rect(topleft=(player_x+350,self.y))
        self.speed = 15

    def update(self):
        self.rect.x += self.speed

    def draw(self):
        screen.blit(bullet_img,self.rect)

zombies=[]
bullets=[]
spawn_timer=0
damage_active = False  
damage_start_time = 0


def draw_game_over():
    overlay = pygame.Surface((WIDTH,HEIGHT))
    overlay.fill((255,140,0))
    screen.blit(overlay,(0,0))
    text=game_over_font.render("GAME OVER",True,(0,0,0))
    screen.blit(text,(WIDTH//2 - text.get_width()//2, HEIGHT//2 - 150))

    restart_rect = pygame.Rect(WIDTH//2 - 200, HEIGHT//2 + 50, 300,100)
    close_go_rect = pygame.Rect(WIDTH//2 - 200, HEIGHT//2 + 170, 300,100)
    pygame.draw.rect(screen,(255,165,0),restart_rect)
    pygame.draw.rect(screen,(255,165,0),close_go_rect)
    restart_text = button_font.render("RESTART",True,(0,0,0))
    close_text = button_font.render("CLOSE",True,(0,0,0))
    screen.blit(restart_text,(restart_rect.x + 40, restart_rect.y + 20))
    screen.blit(close_text,(close_go_rect.x + 60, close_go_rect.y + 20))
    return restart_rect, close_go_rect

running=True
while running:
    dt = clock.tick(60)
    screen.blit(background,(0,0))

    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            running=False

        if event.type==pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            if not game_over:
                if btn_rect.collidepoint(mouse_pos):
                    shoot_sound.play()
                    bullets.append(Bullet(0))
                    bullets.append(Bullet(1))
                    bullets.append(Bullet(2))
                elif close_rect.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()
            else:
                restart_rect, close_go_rect = draw_game_over()
                if restart_rect.collidepoint(mouse_pos):
                    zombies.clear()
                    bullets.clear()
                    player_health = player_max_health
                    score = 0
                    game_over = False
                    damage_active = False
                elif close_go_rect.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()

    if not game_over:
        spawn_timer+=1
        if spawn_timer>80:
            zombies.append(Zombie())
            spawn_timer=0

        damage_now = False
        for zombie in zombies[:]:
            zombie.update()
            zombie.draw()
            if zombie.rect.colliderect(player_rect):
                damage_now = True


        if damage_now:
            if not damage_active:
                damage_active = True
                damage_start_time = pygame.time.get_ticks()
            elapsed = (pygame.time.get_ticks() - damage_start_time) / 1000

            player_health = max(player_max_health * (1 - elapsed/10), 0)
            if player_health <= 0:
                game_over = True

        for bullet in bullets[:]:
            bullet.update()
            bullet.draw()
            for zombie in zombies:
                if not zombie.dead and bullet.lane==zombie.lane:
                    if bullet.rect.colliderect(zombie.rect):
                        zombie.health-=1
                        bullets.remove(bullet)
                        if zombie.health<=0:
                            zombie.dead=True
                            zombie.death_time=pygame.time.get_ticks()
                            score+=1
                        break

    frame_timer += 1
    if frame_timer >= animation_speed:
        frame_timer = 0
        frame_index = (frame_index + 1) % 3
    current_player = player_frames[frame_index]
    player_rect.topleft = (player_x, player_y)
    screen.blit(current_player, (player_x, player_y))

    ratio=player_health/player_max_health
    bar_width=200
    bar_height=30
    bar_x = player_x + (current_player.get_width()-bar_width)//2
    bar_y = player_y - 50
    pygame.draw.rect(screen,(80,80,80),(bar_x,bar_y,bar_width,bar_height))
    pygame.draw.rect(screen,(255,0,0),(bar_x,bar_y,bar_width*ratio,bar_height))
    pygame.draw.rect(screen,(0,0,0),(bar_x,bar_y,bar_width,bar_height),3)

    screen.blit(coin_img,(coin_rect.x,coin_rect.y))
    score_text=font.render(str(score),True,(255,255,255))
    screen.blit(score_text,(coin_rect.x + 60, coin_rect.y + 1))

    screen.blit(btn_img,btn_rect)

    screen.blit(close_img,close_rect)

    if game_over:
        draw_game_over()

    pygame.display.update()

pygame.quit()
sys.exit()
