# import os
import sys
import math
import pygame
from math import sin, cos, radians

pygame.init()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
PINK = (255, 105, 180)
CRIMSON = (177, 0, 0)
GRAY = (100, 100, 100)
screen = pygame.display.set_mode((960, 720))
squish_factor = 20
bounce_counter = 0
player_angle = 0
boop = False
acceleration = 0.003
friction = 0.996
movement_switch = True
push_margin = 1
bounce_factor = -1
obs_click = False
pause = False
moving = False
keys = None
last_move = None
direction = None
detect_limit = 250
item_list = []
item_click = False
fullscreen = True
itemNameEntryMode = False  # Manual item name entry mode toggle
itemName = "Item"
# print(pygame.font.get_fonts())
font = pygame.font.SysFont("consolas", 28)
img_list = ["BlackShard", "BlackShard2x100", "KnightSword", "TiltedKnightSword"]
gameOver = False
attack_toggle = False
slow_move = False

# ^ remember you'll save the last 50 moves and do the +1 -1 for x and y thing


class Obs:
    def __init__(self, x_pos, y_pos):
        self.x_pos = x_pos // 50 * 50
        self.y_pos = y_pos // 50 * 50
        self.color = BLACK
        self.size = [50, 50]
        self.rect = pygame.Rect(self.x_pos, self.y_pos, self.size[0], self.size[1])


class Item:
    def __init__(self, x_pos, y_pos, name="Item"):
        self.x_pos = x_pos // 50 * 50
        self.y_pos = y_pos // 50 * 50
        self.color = CRIMSON
        self.size = [50, 50]
        self.rect = pygame.Rect(self.x_pos, self.y_pos, self.size[0], self.size[1])
        self.name = name


class Bullet(pygame.sprite.Sprite):  # New Class for Bullet
    def __init__(self, x_pos, y_pos, angle=0, turn_angle=0, speed=1/2):
        self.x_pos = x_pos
        self.y_pos = y_pos
        self.color = RED
        self.size = [90, 30]  # Bullet size
        self.rect = pygame.Rect(self.x_pos, self.y_pos, self.size[0], self.size[1])
        self.speed = speed
        self.angle = angle
        self.surface = pygame.image.load(img_list[3] + ".png").convert_alpha()
        self.surface = pygame.transform.scale(self.surface, self.size)
        self.surface = pygame.transform.rotate(self.surface, turn_angle)

    def update(self):
        self.x_pos += self.speed * cos(radians(self.angle))
        self.y_pos += self.speed * sin(radians(self.angle))
        self.rect.topleft = (self.x_pos, self.y_pos)

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)


bullet_list = []

obs_list = []




class Player(pygame.sprite.Sprite):

    def __init__(self, color=WHITE, size=50, hp=100):
        super().__init__()
        self.d_size = (size, size)
        self.size = self.d_size
        self.color = color
        self.x_pos = 100
        self.y_pos = 100
        self.last_x = []
        self.last_y = []
        self.x_detect_offset = 0
        self.y_detect_offset = 0
        self.x_d_off_2 = 0
        self.y_d_off_2 = 0
        self.vx = 0  # x velocity
        self.vy = 0  # y velocity
        self.vt = 0
        self.ax = 0  # x acceleration
        self.ay = 0  # y acceleration
        self.angle = 0
        self.inv = []
        self.hp = hp
        self.invinc_count = 0
        self.rect = pygame.Rect(self.x_pos, self.y_pos, self.size[0], self.size[1])
        self.detect_box = pygame.Rect(self.x_pos, self.y_pos,
                                      self.size[0] + (self.vx * squish_factor),
                                      self.size[1] + (self.vy * squish_factor))

    def update(self, keys):
        global player_num
        global obs_list
        global friction
        self.ax = 0
        self.ay = 0
        if movement_switch:
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                # print("Left")
                self.ax = -acceleration
                self.last_x.append(-1)
                if len(self.last_x) > detect_limit:
                    self.last_x.pop(0)

            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                # print("Right")
                self.ax = acceleration
                self.last_x.append(1)
                if len(self.last_x) > detect_limit:
                    self.last_x.pop(0)

            if keys[pygame.K_UP] or keys[pygame.K_w]:
                # print("Up")
                self.ay = -acceleration
                self.last_y.append(-1)
                if len(self.last_y) > detect_limit:
                    self.last_y.pop(0)

            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                # print("Down")
                self.ay = acceleration
                self.last_y.append(1)
                if len(self.last_y) > detect_limit:
                    self.last_y.pop(0)

            # apply acceleration to velocity
            # print("angle: " + str(self.angle))
            self.vx += self.ax
            self.vy += self.ay

            # apply velocity to positionA
            self.x_pos += self.vx
            self.y_pos += self.vy
            if slow_move:
                self.vx *= friction * friction
                self.vy *= friction * friction
            self.vx *= friction
            self.vy *= friction
            self.vt = math.sqrt(self.vx ** 2 + self.vy ** 2)
            self.rect.topleft = (self.x_pos, self.y_pos)
            self.size = (self.d_size[0] + abs(self.vx * squish_factor) - abs(self.vy * squish_factor),
                         self.d_size[1] + abs(self.vy * squish_factor) - abs(self.vx * squish_factor))
            self.rect = pygame.Rect(self.x_pos, self.y_pos, self.size[0], self.size[1])
            for bullet in bullet_list:
                if pygame.sprite.spritecollideany(bullet, all_sprites):
                    print("hm")
                    if not self.invinc_count > 0:
                        self.hp -= 10  # Reduce health when bullet hits
                        self.invinc_count = 150
                self.invinc_count -= 1

    def detect(self):

        # print("c1")
        for i in range(len(self.last_x)):
            self.x_detect_offset += self.last_x[i]
        for i in range(len(self.last_y)):
            self.y_detect_offset += self.last_y[i]

        self.x_detect_offset /= (detect_limit // detect_limit * 5)
        self.y_detect_offset /= (detect_limit // detect_limit * 5)
        """
        if self.x_detect_offset < 50:
            self.x_d_off_2 = 50
        else:
            self.x_d_off_2 = self.x_detect_offset
        if self.y_detect_offset < 50:
            self.y_d_off_2 = 50
        else:
            self.y_d_off_2 = self.y_detect_offset
        """
        if moving:
            # print("\n\nc2\n\n")

            self.detect_box = pygame.Rect(self.x_pos + self.x_detect_offset,
                                          self.y_pos + self.y_detect_offset,
                                          self.d_size[0],
                                          self.d_size[1])

    def hit_wall(self, objs):
        global bounce_counter
        global boop
        # apply velocity to position
        # print(str(self.x_pos < obs.x_pos + obs.size[0]))
        if boop:
            # print("once")
            # print(str(self.x_pos < obs.x_pos + obs.size[0]) + ", " + str(self.x_pos + self.size[0] > obs.x_pos))
            if self.x_pos < objs.x_pos + objs.size[0]:
                self.vx = bounce_factor * self.vx
            if self.x_pos + self.size[0] > objs.x_pos:
                self.vx = bounce_factor * self.vx
            if self.y_pos < objs.y_pos + objs.size[1]:
                self.vy = bounce_factor * self.vy
            if self.y_pos + self.size[1] > objs.y_pos:
                self.vy = bounce_factor * self.vy
        # print(self.x_pos < obs.x_pos + obs.size[0])
        if not movement_switch:
            self.x_pos += self.vx
            self.y_pos += self.vy
            self.vx *= friction
            self.vy *= friction
            self.rect.topleft = (self.x_pos, self.y_pos)
        # self.size = (self.d_size[0] + abs(self.vx * squish_factor) - abs(self.vy * squish_factor),
        # self.d_size[1] + abs(self.vy * squish_factor) - abs(self.vx * squish_factor))
        # self.rect = pygame.Rect(self.x_pos, self.y_pos, self.size[0], self.size[1])
        bounce_counter -= 1

        # print(self.vx, self.vy)


def calculate_angle(player_x, player_y, bullet_x, bullet_y):
    dx = bullet_x - player_x
    dy = bullet_y - player_y
    angle = (math.degrees(math.atan2(-dy, -dx)))
    turn_angle = math.atan2(dy, -dx) * 180 / math.pi
    return angle, turn_angle


def make_screen_full(screen):
    pygame.display.set_mode((0, 0), pygame.FULLSCREEN)


def sword_down():
    for i in range(6):
        bullet_list.append(Bullet(20 + i * (screen.get_width() // 6), 10, 90, 270))


pygame.init()
p1 = Player(WHITE, 100)
p2 = Player(BLUE)
p3 = Player(BLACK, 25)
p4 = Player(PINK, 9999999)
# p4 = Player(WHITE, 200)
player = p2
player_list = [p2]
all_sprites = pygame.sprite.Group()
all_sprites.add(p2)
player_num = player_list.index(player)
bullet_patterns = [sword_down]

# print(player_list.index(player))


def main():
    while True:
        global player, obs_click, pause, fullscreen, gameOver, attack_toggle, slow_move
        global player_num
        global bounce_counter
        global boop
        global obs
        global movement_switch
        global keys
        global moving
        global last_move
        global item_click
        global itemNameEntryMode
        global itemName
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                print(mouse_pos)
                if pygame.mouse.get_pressed()[2]:
                    for it in item_list:
                        if (mouse_pos[0] // 50 * 50, mouse_pos[1] // 50 * 50) == (it.x_pos, it.y_pos):
                            item_list.remove(it)
                            item_click = True

                    if not item_click:
                        print(itemName)
                        item_list.append(Item(mouse_pos[0], mouse_pos[1], itemName))
                elif pygame.mouse.get_pressed()[0]:
                    for ob in obs_list:
                        if (mouse_pos[0] // 50 * 50, mouse_pos[1] // 50 * 50) == (ob.x_pos, ob.y_pos):
                            obs_list.remove(ob)
                            obs_click = True
                    if not obs_click:
                        obs_list.append(Obs(mouse_pos[0], mouse_pos[1]))
                elif pygame.mouse.get_pressed()[1]:
                    bullet = (Bullet(mouse_pos[0], mouse_pos[1],
                                     calculate_angle(player.x_pos, player.y_pos, mouse_pos[0], mouse_pos[1])[0],
                                     calculate_angle(player.x_pos, player.y_pos, mouse_pos[0], mouse_pos[1])[1]))
                    bullet_list.append(bullet)

                obs_click = False
                item_click = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_i:
                    if not itemNameEntryMode:
                        itemNameEntryMode = True
                        if itemNameEntryMode:
                            itemName = ""
                if event.key == pygame.K_RETURN:
                    itemNameEntryMode = False
                if itemNameEntryMode:
                    itemName += event.unicode
                if event.key == pygame.K_r:
                    if gameOver:
                        for pl in player_list:
                            pl.hp = 100
                        gameOver = False
                        player_num = 0
                if event.key == pygame.K_BACKSPACE:
                    itemName = itemName[:-2]
                    print(itemName)
                if event.key == pygame.K_LCTRL:
                    pause = not pause
                if event.key == pygame.K_p:
                    # print(player.last_x, player.last_y)
                    print(player.inv)
                    if keys is not None:
                        print(len(keys))
                if event.key == pygame.K_ASTERISK:
                    fullscreen = True
                if event.key == pygame.K_e:
                    for it in item_list:
                        if player.detect_box.colliderect(it.rect):
                            player.inv.append(it.name)
                            item_list.remove(it)
                if event.key == pygame.K_q:
                    attack_toggle = not attack_toggle
                if event.key == pygame.K_LSHIFT:
                    slow_move = True
                if (event.key == pygame.K_1 or event.key == pygame.K_2 or event.key == pygame.K_3 or
                        event.key == pygame.K_4 or event.key == pygame.K_5 or
                        event.key == pygame.K_6 or event.key == pygame.K_7 or
                        event.key == pygame.K_8 or event.key == pygame.K_9):
                    if attack_toggle:
                        if (event.key - 49) <= len(bullet_patterns) - 1:
                            attack = bullet_patterns[event.key - 49]
                            attack()
                    player_num = event.key - 49
                    # print(event.key)
                    if player_num >= len(player_list):
                        player_num = len(player_list) - 1
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_LSHIFT:
                    slow_move = False
        if keys is not None:
            last_move = [keys[pygame.K_a] or keys[pygame.K_LEFT], keys[pygame.K_d] or keys[pygame.K_RIGHT],
                         keys[pygame.K_w] or keys[pygame.K_UP], keys[pygame.K_s] or keys[pygame.K_DOWN]]
        keys = pygame.key.get_pressed()
        new_move = [keys[pygame.K_a] or keys[pygame.K_LEFT], keys[pygame.K_d] or keys[pygame.K_RIGHT],
                    keys[pygame.K_w] or keys[pygame.K_UP], keys[pygame.K_s] or keys[pygame.K_DOWN]]
        moving = True
        if last_move is not None:
            # print(last_move, "   ", new_move)
            if last_move != new_move:
                moving = False
        try:
            player = player_list[player_num]
        except IndexError:
            gameOver = True
        screen.fill((0, 125, 50))
        for ob in obs_list:
            # print(ob.rect.collide rect((player.x_pos, player.y_pos, player.size[0], player.size[1])))

            if (ob.rect.colliderect((player.x_pos + player.vx, player.y_pos + player.vy,
                                     player.size[0] + abs(player.vx * squish_factor),
                                     player.size[1] + abs(player.vy * squish_factor)))):
                bounce_counter = 100
                boop = True
                obs = ob

            if ob.rect.colliderect((player.x_pos, player.y_pos, player.size[0], player.size[1])):
                if abs(player.x_pos - ob.x_pos) > abs(player.y_pos - ob.y_pos):
                    if (player.x_pos + player.size[0]) // 2 > (ob.x_pos + ob.size[0]) // 2:
                        player.x_pos += player.vx + push_margin
                    elif (player.x_pos + player.size[0]) // 2 < (ob.x_pos + ob.size[0]) // 2:
                        player.x_pos -= player.vx + push_margin

                    if ob.rect.colliderect((player.x_pos, player.y_pos, player.size[0], player.size[1])):
                        if (player.y_pos + player.size[1]) // 2 > (ob.y_pos + ob.size[1]) // 2:
                            player.y_pos += player.vy + push_margin
                        elif (player.y_pos + player.size[1]) // 2 < (ob.y_pos + ob.size[1]) // 2:
                            player.y_pos -= player.vy + push_margin
                elif abs(player.x_pos - ob.x_pos) < abs(player.y_pos - ob.y_pos):
                    if (player.y_pos + player.size[1]) // 2 > (ob.y_pos + ob.size[1]) // 2:
                        player.y_pos += player.vx + push_margin
                    elif (player.y_pos + player.size[1]) // 2 < (ob.y_pos + ob.size[1]) // 2:
                        player.y_pos -= player.vx + push_margin

                    if ob.rect.colliderect((player.x_pos, player.y_pos, player.size[0], player.size[1])):
                        if (player.x_pos + player.size[0]) // 2 > (ob.x_pos + ob.size[0]) // 2:
                            player.x_pos += player.vy + push_margin
                        elif (player.x_pos + player.size[0]) // 2 < (ob.x_pos + ob.size[0]) // 2:
                            player.x_pos -= player.vy + push_margin
        if not gameOver:
            if not itemNameEntryMode:
                if not bounce_counter == 0:
                    movement_switch = not movement_switch
                    player.hit_wall(obs)
                    boop = False
                    if bounce_counter % 100:
                        player.update(keys)

                else:
                    movement_switch = True
                    if not player.hp <= 0:
                        player.update(keys)
                    else:
                        player_num -= 1

        # Fix this to fix object interaction ^
        if not pause:

            if itemNameEntryMode:
                text = font.render(f"{itemName}", True, WHITE)
                screen.blit(text, (0, 600))
            for ob in obs_list:
                pygame.draw.rect(screen, ob.color, ob.rect)
            for it in item_list:
                pygame.draw.rect(screen, it.color, it.rect)
            for pl in player_list:
                if not pl.hp <= 0:
                    pygame.draw.rect(screen, pl.color, pl.rect)
                    player.detect()
                else:
                    pygame.draw.rect(screen, GRAY, pl.rect)
                # pygame.draw.rect(screen, RED, player.detect_box)
            all_bullets = pygame.Surface(screen.get_size(), pygame.SRCALPHA)

            for bu in bullet_list:
                bu.update()
                pygame.draw.rect(screen, RED, bu.rect)
                all_bullets.blit(bu.surface, bu.rect.topleft)
            screen.blit(all_bullets, (0, 0))
            if gameOver:
                gameOver_text = font.render("Game Over", True, RED)
                screen.blit(gameOver_text, (400, 300))
                # pygame.draw.rect(screen, CRIMSON, bu.rect)
                """
                            if fullscreen:
                make_screen_full(screen)
                """

            pygame.display.flip()


if __name__ == "__main__":
    main()
