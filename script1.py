import pygame
import sys
import os

# 1. Инициализация движка
pygame.init()

# Настройки окна
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Project Z: Zombie Bus")

clock = pygame.time.Clock()
FPS = 60
font = pygame.font.SysFont("Arial", 24)

# Линия земли, на которой все стоят ногами
GROUND_Y = 550

# --- ЗАГРУЗКА ГРАФИКИ ---

# 1. Выжившие (Units -> survivors -> survivor.png)
if os.path.exists("Units/survivors/survivor.png"):
    player_img = pygame.image.load("Units/survivors/survivor.png").convert_alpha()
    player_w = player_img.get_width()
    player_h = player_img.get_height()
else:
    player_img = None
    player_w, player_h = 64, 64

# 2. Зараженные (Units -> infected -> Zombie_Sprite.png)
if os.path.exists("Units/infected/Zombie_Sprite.png"):
    zombie_img = pygame.image.load("Units/infected/Zombie_Sprite.png").convert_alpha()
    zombie_w = zombie_img.get_width()
    zombie_h = zombie_img.get_height()
else:
    zombie_img = None
    zombie_w, zombie_h = 26, 51

# 3. ФОН (Если нарисуешь задник, закинь его в Units/background.png)
BACKGROUND_PATH = "Units/background.png"
if os.path.exists(BACKGROUND_PATH):
    bg_img = pygame.image.load(BACKGROUND_PATH).convert()
    bg_img = pygame.transform.scale(bg_img, (SCREEN_WIDTH, SCREEN_HEIGHT))
else:
    bg_img = None

# --- СИСТЕМА ЭНЕРГИИ (БАЛАНС) ---
energy = 0.0
ENERGY_MAX = 120
# Коэффициент генерации (0.15 — плавно и без спама, можно крутить)
ENERGY_SPEED = 0.17
SUMMON_COST = 20

# --- СПИСКИ ДЛЯ ЮНИТОВ ---
blue_units = []
red_units = []

zombie_spawn_timer = 0
ZOMBIE_SPAWN_COOLDOWN = 180  # Спавн зомби каждые 3 секунды

# Главный цикл игры
running = True
while running:
    clock.tick(FPS)

    # Накопление энергии с учетом коэффициента
    if energy < ENERGY_MAX:
        energy += ENERGY_SPEED

    # 3. Обработка событий (Клики и нажатия)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Призыв по клавише "1" или по ЛКМ
        if (event.type == pygame.KEYDOWN and event.key == pygame.K_1) or \
                (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1):
            if energy >= SUMMON_COST:
                energy -= SUMMON_COST
                blue_units.append({"x": 50, "hp": 100, "speed": 3, "max_hp": 100})

    # --- АВТО-СПАВН ЗОМБИ ---
    zombie_spawn_timer += 1
    if zombie_spawn_timer >= ZOMBIE_SPAWN_COOLDOWN:
        red_units.append({"x": SCREEN_WIDTH - 50 - zombie_w, "hp": 120, "speed": 2, "max_hp": 120})
        zombie_spawn_timer = 0

    # 4. ЛОГИКА ДВИЖЕНИЯ И БОЯ
    for b in blue_units:
        b["current_speed"] = b["speed"]
    for r in red_units:
        r["current_speed"] = r["speed"]

    # Проверка столкновений
    for b in blue_units:
        b_y = GROUND_Y - player_h
        b_rect = pygame.Rect(b["x"], b_y, player_w, player_h)

        for r in red_units:
            r_y = GROUND_Y - zombie_h
            r_rect = pygame.Rect(r["x"], r_y, zombie_w, zombie_h)

            if b_rect.colliderect(r_rect):
                b["current_speed"] = 0
                r["current_speed"] = 0
                b["hp"] -= 0.4
                r["hp"] -= 0.6

                # Движение живых юнитов
    for b in blue_units:
        b["x"] += b["current_speed"]
    for r in red_units:
        r["x"] -= r["current_speed"]

    # Исчезновение погибших
    blue_units = [b for b in blue_units if b["hp"] > 0]
    red_units = [r for r in red_units if r["hp"] > 0]

    # Условия завершения
    for b in blue_units:
        if b["x"] >= SCREEN_WIDTH - player_w:
            print("ПОБЕДА!")
            running = False

    for r in red_units:
        if r["x"] <= 0:
            print("ПОРАЖЕНИЕ!")
            running = False

    # 5. ОТРИСОВКА ВНЕШНЕГО ВИДА
    if bg_img:
        screen.blit(bg_img, (0, 0))
    else:
        # Если картинки фона нет — рисуем ночное небо градиентом
        screen.fill((15, 15, 25))
        # Рисуем асфальтированную дорогу (землю)
        pygame.draw.rect(screen, (40, 40, 45), (0, GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y))
        # Разделительная полоса на дороге
        pygame.draw.line(screen, (200, 180, 50), (0, GROUND_Y + 40), (SCREEN_WIDTH, GROUND_Y + 40), 4)

    # Отрисовка Выживших
    for b in blue_units:
        b_y = GROUND_Y - player_h
        if player_img:
            screen.blit(player_img, (b["x"], b_y))
        else:
            pygame.draw.rect(screen, (0, 102, 204), (b["x"], b_y, player_w, player_h))

        # Полоска здоровья (красивая, с рамкой)
        pygame.draw.rect(screen, (30, 30, 30), (b["x"], b_y - 15, player_w, 6))
        hp_bar_width = int(player_w * (b["hp"] / b["max_hp"]))
        pygame.draw.rect(screen, (0, 255, 100), (b["x"], b_y - 15, hp_bar_width, 6))

    # Отрисовка Зараженных
    for r in red_units:
        r_y = GROUND_Y - zombie_h
        if zombie_img:
            screen.blit(zombie_img, (r["x"], r_y))
        else:
            pygame.draw.rect(screen, (204, 0, 0), (r["x"], r_y, zombie_w, zombie_h))

        # Полоска здоровья зомби
        pygame.draw.rect(screen, (30, 30, 30), (r["x"], r_y - 15, zombie_w, 6))
        hp_bar_width = int(zombie_w * (r["hp"] / r["max_hp"]))
        pygame.draw.rect(screen, (255, 50, 50), (r["x"], r_y - 15, hp_bar_width, 6))

    # Интерфейс энергии (Сделаем шрифт белым и контрастным для темного фона)
    energy_text = font.render(f"Энергия: {int(energy)} / {ENERGY_MAX}  (Призыв [ЛКМ] или [1])", True, (240, 240, 240))
    screen.blit(energy_text, (20, 20))

    pygame.display.flip()

pygame.quit()
sys.exit()