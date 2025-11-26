import pygame
from random import randint

# кольори
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

FPS = 50
SPEED = 5

WIDTH = 1000
HEIGHT = 700

# налаштування Pygame
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))

img_player1 = pygame.transform.scale(pygame.image.load("images/player/frame_0_delay-0.22s.png"), (50, 100))
img_player2 = pygame.transform.scale(pygame.image.load("images/player/frame_1_delay-0.22s.png"), (60, 100))
img_player3 = pygame.transform.scale(pygame.image.load("images/player/frame_2_delay-0.22s.png"), (50, 100))
img_player4 = pygame.transform.scale(pygame.image.load("images/player/frame_3_delay-0.22s.png"), (60, 100))

img_tree1 = pygame.transform.scale(pygame.image.load("images/tree/tree_1.png"), (170, 300))
img_tree2 = pygame.transform.scale(pygame.image.load("images/tree/tree_2.png"), (170, 300))
img_tree3 = pygame.transform.scale(pygame.image.load("images/tree/tree_3.png"), (170, 300))

img_cloud = pygame.transform.scale(pygame.image.load("images/cloud.png"), (250, 100))
img_ground = pygame.image.load("images/bg.jpg")

wood_chop_sound = pygame.mixer.Sound("sounds/qubodupImpactStone.ogg")
pygame.mixer.music.load("sounds/Terraria.flac")
pygame.mixer.music.play(-1)

class Object:
    def __init__(self, x, y, img):
        self.img = img
        self.rect = pygame.Rect(  # один рядок
            x, y, self.img.get_width(),  # один рядок
            self.img.get_height())  # один рядок

    def draw(self, screen):
        screen.blit(self.img, (self.rect.left, self.rect.top))


class Player(Object):
    def __init__(self, x, y):
        super().__init__(x, y, img_player1)
        self.imgs = [img_player1, img_player2, img_player3, img_player4]
        self.img_number = 0
        self.anim_speed = 0.15
        self.wood = 0

    # реалізація керування і гравітації
    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_d]:
            self.animate()

    def animate(self):
        self.img_number += self.anim_speed
        if self.img_number >= len(self.imgs):
            self.img_number = 0
        self.img = self.imgs[int(self.img_number)]

class MovingObject(Object):
    def update(self, speed):
        self.rect.left -= speed
        if self.rect.right < 0:
            self.rect.x = randint(WIDTH + 100, WIDTH + 500)


class Tree(MovingObject):
    def __init__(self):
        x = randint(WIDTH + 100, WIDTH + 500)

        self.states = [img_tree1, img_tree2, img_tree3]
        self.state = 0  # 0 → перша фаза, 1 → друга, 2 → третя

        super().__init__(x, 260, self.states[self.state])

    def chop(self):
        """Рубання дерева"""
        wood_chop_sound.play()
        self.state += 1

        # Якщо tree зрубано тричі → респавн
        if self.state >= 3:
            self.state = 0
            self.rect.x = randint(WIDTH + 100, WIDTH + 500)

        self.img = self.states[self.state]


class Cloud(MovingObject):
    def __init__(self):
        x = randint(WIDTH + 100, WIDTH + 500)
        y = randint(80, 200)
        super().__init__(x, y, img_cloud)

    def update(self, speed):
        if self.rect.right <= 0:
            self.rect.y = randint(50, 300)
        super().update(speed)

class Enviroment(Object):
    def __init__(self, x, y):
        super().__init__(x, y, img_ground)
        self.cloud = Cloud()
        self.tree = Tree()

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_d]:
            self.rect.left -= SPEED
            self.tree.update(SPEED)
            self.cloud.update(SPEED * 2)
            if self.rect.right <= WIDTH:
                self.rect.left = 0
        else:
            self.cloud.update(SPEED)

    def draw(self, screen):
        screen.blit(self.img, (self.rect.left, self.rect.top))
        self.cloud.draw(screen)
        self.tree.draw(screen)


player = Player(100, 450)
enviroment = Enviroment(0, 0)
font = pygame.font.SysFont("arial", 28)
text = font.render(f"Wood collected: 0", True, BLACK)

# створення годинника
clock = pygame.time.Clock()
running = True



while running:
    # обробка подій
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_f:
                # перевірка близькості до дерева
                dist = abs(player.rect.centerx - enviroment.tree.rect.centerx)
                if dist < 120:  # якщо підбіг близько
                    enviroment.tree.chop()
                    player.wood += 1
                    text = font.render(f"Wood collected: {player.wood}", True, BLACK)


    screen.fill(WHITE)
    player.update()

    enviroment.update()
    enviroment.draw(screen)

    player.draw(screen)

    screen.blit(text, (20, 20))

    # оновлення дисплея та обмеження частоти
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()


