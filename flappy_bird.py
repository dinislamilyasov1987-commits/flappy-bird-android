
import pygame
import random
import math
import os
import array

pygame.init()

# Игровой экран
WIDTH, HEIGHT = 600, 800
GROUND = 90
GROUND_Y = HEIGHT - GROUND

display = pygame.display.set_mode(
    (0, 0), pygame.FULLSCREEN
)
pygame.display.set_caption("Полёт птицы")

DISPLAY_W, DISPLAY_H = display.get_size()
scale = min(DISPLAY_W / WIDTH, DISPLAY_H / HEIGHT)
offset_x = (DISPLAY_W - WIDTH * scale) / 2
offset_y = (DISPLAY_H - HEIGHT * scale) / 2

screen = pygame.Surface((WIDTH, HEIGHT))
clock = pygame.time.Clock()

font = pygame.font.Font(None, 42)
big = pygame.font.Font(None, 72)
small = pygame.font.Font(None, 30)

WHITE = (255, 255, 255)
GREEN = (40, 175, 65)
DARK_GREEN = (20, 120, 45)
YELLOW = (255, 220, 40)
ORANGE = (255, 130, 20)

# Птички
birds = [
    ("Жёлтая", (255, 220, 40), ORANGE),
    ("Синяя", (60, 160, 255), (20, 90, 220)),
    ("Красная", (240, 65, 65), (160, 20, 20)),
    ("Зелёная", (70, 220, 100), (20, 130, 45))
]
# Новые птички для магазина
shop_birds = [
    ("Фиолетовая", (180, 70, 230), (100, 30, 150), 30),
    ("Золотая", (255, 190, 20), (200, 100, 0), 50),
    ("Розовая", (255, 100, 180), (180, 40, 120), 75),
    ("Радужная", (100, 240, 220), (40, 120, 200), 100)
]
# Список купленных птичек
owned_file = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "flappy_owned.txt"
)

try:
    with open(owned_file, encoding="utf-8") as f:
        owned_shop = [
            int(x) for x in f.read().split(",") if x.strip()
        ]
except Exception:
    owned_shop = []


# Добавляем купленных птичек в игру
for index in owned_shop:
    if 0 <= index < len(shop_birds):
        birds.append(shop_birds[index][:3])


def save_owned():
    try:
        with open(owned_file, "w", encoding="utf-8") as f:
            f.write(",".join(map(str, owned_shop)))
    except Exception:
        pass


def buy_shop_bird():
    global coins

    if shop_index in owned_shop:
        return "Эта птичка уже куплена!"

    price = shop_birds[shop_index][3]

    if coins < price:
        return "Недостаточно монет!"

    coins -= price
    owned_shop.append(shop_index)

    birds.append(shop_birds[shop_index][:3])

    save_coins()
    save_owned()

    return "Птичка куплена!"


selected_bird = 0

# Фоны: небо, земля, трава
backgrounds = [
    ((90, 190, 245), (210, 180, 100), (80, 190, 65)),
    ((245, 160, 100), (170, 110, 75), (70, 140, 70)),
    ((35, 55, 110), (70, 65, 100), (45, 100, 80))
]

selected_bg = 0

# Звуки
sounds = {}

try:
    pygame.mixer.init()

    def make_sound(freq, duration):
        rate = 22050
        data = array.array("h")

        for i in range(int(rate * duration)):
            fade = 1 - i / (rate * duration)
            value = int(
                4500 * fade *
                math.sin(2 * math.pi * freq * i / rate)
            )
            data.append(value)

        return pygame.mixer.Sound(buffer=data.tobytes())

    sounds["jump"] = make_sound(650, 0.12)
    sounds["score"] = make_sound(900, 0.1)
    sounds["hit"] = make_sound(180, 0.3)

except Exception:
    sounds = {}


def play(name):
    if name in sounds:
        try:
            sounds[name].play()
        except Exception:
            pass


# Рекорд
record_file = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "flappy_record.txt"
)

try:
    with open(record_file, encoding="utf-8") as f:
        best = int(f.read())
except Exception:
    best = 0


def save_record():
    try:
        with open(record_file, "w", encoding="utf-8") as f:
            f.write(str(best))
    except Exception:
        pass
# Монеты игрока
coins_file = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "flappy_coins.txt"
)

try:
    with open(coins_file, encoding="utf-8") as f:
        coins = int(f.read())
except Exception:
    coins = 0


def save_coins():
    try:
        with open(coins_file, "w", encoding="utf-8") as f:
            f.write(str(coins))
    except Exception:
        pass
MISSIONS_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "flappy_missions.txt"
)

if os.path.exists(MISSIONS_FILE):
    with open(MISSIONS_FILE, "r") as f:
        missions_done = f.read().split(",")
else:
    missions_done = []


def save_missions():
    with open(MISSIONS_FILE, "w") as f:
        f.write(",".join(missions_done))       
# Облака
clouds = [
    [70, 120, 0.7],
    [330, 200, 0.5],
    [520, 90, 0.8]
]


def draw_cloud(x, y):
    pygame.draw.circle(
        screen, WHITE, (int(x), int(y)), 22
    )
    pygame.draw.circle(
        screen, WHITE, (int(x + 25), int(y - 8)), 28
    )
    pygame.draw.circle(
        screen, WHITE, (int(x + 55), int(y)), 22
    )
    pygame.draw.rect(
        screen, WHITE, (int(x), int(y), 55, 20)
    )


def background():
    sky, earth, grass = backgrounds[selected_bg]
    screen.fill(sky)

    for c in clouds:
        draw_cloud(c[0], c[1])

    pygame.draw.rect(
        screen, earth, (0, GROUND_Y, WIDTH, GROUND)
    )
    pygame.draw.rect(
        screen, grass, (0, GROUND_Y, WIDTH, 18)
    )


def text_center(message, y, color=WHITE, use_font=None):
    f = use_font or font
    image = f.render(message, True, color)
    screen.blit(
        image,
        image.get_rect(center=(WIDTH // 2, y))
    )


def button(message, y):
    rect = pygame.Rect(
        WIDTH // 2 - 145, y, 290, 58
    )

    pygame.draw.rect(
        screen, DARK_GREEN, rect, border_radius=16
    )
    pygame.draw.rect(
        screen, WHITE, rect, 3, border_radius=16
    )

    text_center(message, y + 29)
    return rect


def draw_bird(x, y, frame):
    name, body, wing = birds[selected_bird]
    # Искры за птичкой
    if name == "Золотая":
        colors = [(255, 215, 0), (255, 240, 100)]
    elif name == "Радужная":
        colors = [
            (255, 0, 0), (255, 150, 0),
            (0, 255, 0), (0, 150, 255),
            (180, 0, 255)
        ]
    elif name == "Фиолетовая":
        colors = [(180, 50, 255), (230, 150, 255)]
    else:
        colors = []

    for i in range(5):
        sx = x - 25 - random.randint(0, 20)
        sy = int(y) + random.randint(-22, 22)
        color = colors[(frame + i) % len(colors)] if colors else None

        if color:
            pygame.draw.circle(
                screen, color, (sx, sy), random.randint(2, 4)
            )

    # Радужная птичка меняет цвет
    if name == "Радужная":
        body = (
            int(127 + 127 * math.sin(frame * 0.08)),
            int(127 + 127 * math.sin(frame * 0.08 + 2)),
            int(127 + 127 * math.sin(frame * 0.08 + 4))
        )

    # Золотое сияние
    if name == "Золотая":
        pulse = int(5 + math.sin(frame * 0.15) * 5)

        pygame.draw.circle(
            screen, (255, 215, 0),
            (x, int(y)), 32 + pulse, 3
        )

        for i in range(4):
            angle = frame * 0.08 + i * math.pi / 2
            sx = int(x + math.cos(angle) * 40)
            sy = int(y + math.sin(angle) * 40)

            pygame.draw.circle(
                screen, YELLOW, (sx, sy), 4
            )

    wing_y = int(y + math.sin(frame * 0.25) * 5)

    pygame.draw.ellipse(
        screen, wing,
        (x - 13, wing_y - 4, 25, 17)
    )

    pygame.draw.circle(
        screen, body, (x, int(y)), 21
    )

    pygame.draw.circle(
        screen, WHITE, (x + 8, int(y) - 8), 8
    )

    pygame.draw.circle(
        screen, (20, 20, 20),
        (x + 10, int(y) - 8), 4
    )

    pygame.draw.polygon(
        screen, ORANGE,
        [
            (x + 17, int(y)),
            (x + 35, int(y) + 5),
            (x + 17, int(y) + 10)
        ]
    )


def new_pipe(x):
    return [x, random.randint(250, GROUND_Y - 170), False]


def draw_pipes():
    for x, gap, passed in pipes:
        top = gap - 95
        bottom = gap + 95

        pygame.draw.rect(
            screen, GREEN, (x, 0, 75, top)
        )
        pygame.draw.rect(
            screen, DARK_GREEN, (x, 0, 8, top)
        )
        pygame.draw.rect(
            screen, GREEN, (x - 6, top - 22, 87, 22)
        )

        pygame.draw.rect(
            screen, GREEN,
            (x, bottom, 75, GROUND_Y - bottom)
        )
        pygame.draw.rect(
            screen, DARK_GREEN,
            (x - 6, bottom, 87, 22)
        )


# Состояния игры
MENU = 0
SELECT = 1
PLAYING = 2
OVER = 3
SHOP = 4
MISSIONS = 5

state = MENU
# Выбранная птичка в магазине
shop_index = 0
shop_message = ""

bird_x = 140
bird_y = HEIGHT // 2
bird_speed = 0

frame = 0
score = 0
pipes = []
speed = 4


def start_game():
    global state, bird_y, bird_speed
    global score, pipes, speed

    bird_y = HEIGHT // 2
    bird_speed = 0
    score = 0
    speed = 4

    pipes = [new_pipe(WIDTH + 100)]
    state = PLAYING


def finish_game():
    global state, best, coins

    if state != PLAYING:
        return

    state = OVER
    play("hit")

    reward = score * 2 + 5
    coins += reward

    missions = [
        (10, 20),
        (20, 50),
        (50, 150)
    ]

    for target, prize in missions:
        if score >= target and str(target) not in missions_done:
            coins += prize
            missions_done.append(str(target))

    save_coins()
    save_missions()

    if score > best:
        best = score
        save_record()

    

    if score > best:
        best = score
        save_record()


def get_game_position(event):
    if event.type == pygame.FINGERDOWN:
        px = event.x * DISPLAY_W
        py = event.y * DISPLAY_H
    else:
        px, py = event.pos

    x = int((px - offset_x) / scale)
    y = int((py - offset_y) / scale)

    return x, y


running = True

while running:
    clock.tick(60)
    frame += 1

    # Движение облаков
    for c in clouds:
        c[0] -= c[2]

        if c[0] < -80:
            c[0] = WIDTH + 50

    # Обработка событий
    tap_handled = False


    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.QUIT:
            running = False

            if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

               if event.key == pygame.K_SPACE:
                if state == PLAYING:
                    bird_speed = -8
                    play("jump")
                elif state == OVER:
                    start_game()

                if event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
            pos = get_game_position(event)

                if state == MENU:
                if 420 <= pos[1] <= 480:
                    state = SELECT
                elif 490 <= pos[1] <= 550:
                    state = SHOP
                elif 560 <= pos[1] <= 620:
                    state = MISSIONS

                elif state == SELECT:
                if 470 <= pos[1] <= 530:
                    selected_bird = (selected_bird + 1) % len(birds)
                elif 535 <= pos[1] <= 595:
                    selected_bg = (selected_bg + 1) % len(backgrounds)
                elif 600 <= pos[1] <= 660:
                    start_game()

                elif state == MISSIONS:
                if 620 <= pos[1] <= 680:
                    state = MENU

               elif state == SHOP:
                if 470 <= pos[1] <= 530:
                    shop_index = (shop_index + 1) % len(shop_birds)
                elif 535 <= pos[1] <= 595:
                    shop_message = buy_shop_bird()
                elif 600 <= pos[1] <= 660:
                    state = MENU

                elif state == PLAYING:
                bird_speed = -8
                play("jump")

                elif state == OVER:
                start_game()

              if event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
             if event.type == pygame.FINGERDOWN:
                pos = (int(event.x * WIDTH), int(event.y * HEIGHT))
            else:
                pos = event.pos

            if state == MENU:
            if 420 <= pos[1] <= 480:
                    state = SELECT
                 elif 490 <= pos[1] <= 550:
                    state = SHOP
                 elif 560 <= pos[1] <= 620:
                    state = MISSIONS

                  elif state == SELECT:
                if 470 <= pos[1] <= 530:
                    selected_bird = (selected_bird + 1) % len(birds)
                elif 535 <= pos[1] <= 595:
                    selected_bg = (selected_bg + 1) % len(backgrounds)
                elif 600 <= pos[1] <= 660:
                    start_game()

            elif state == MISSIONS:
                if 620 <= pos[1] <= 680:
                    state = MENU

            elif state == SHOP:
                if 470 <= pos[1] <= 530:
                    shop_index = (shop_index + 1) % len(shop_birds)
                elif 535 <= pos[1] <= 595:
                    shop_message = buy_shop_bird()
                elif 600 <= pos[1] <= 660:
                    state = MENU

            elif state == PLAYING:
                bird_speed = -8
                play("jump")

            elif state == OVER:
                start_game()

        if event.type in (
            pygame.MOUSEBUTTONDOWN,
            pygame.FINGERDOWN
        ) and not tap_handled:

            tap_handled = True
            pos = get_game_position(event)

            if state == MENU:

                if 450 <= pos[1] <= 510:
                    state = SELECT

            elif state == SELECT:

                if 470 <= pos[1] <= 530:
                    selected_bird = (
                        selected_bird + 1
                    ) % len(birds)

                elif 535 <= pos[1] <= 595:
                    selected_bg = (
                        selected_bg + 1
                    ) % len(backgrounds)

                elif 600 <= pos[1] <= 660:
                    start_game()

                elif state == MISSIONS:
                if 620 <= pos[1] <= 680:
                    state = MENU

                elif state == SHOP:

                if 470 <= pos[1] <= 530:
                    shop_index = (
                        shop_index + 1
                    ) % len(shop_birds)

             elif 535 <= pos[1] <= 595:
                    shop_message = buy_shop_bird()

             elif 600 <= pos[1] <= 660:
                    state = MENU

            elif state == PLAYING:
                bird_speed = -8
                play("jump")

            elif state == OVER:
                start_game()


            elif state == OVER:
                start_game()

     # Рисование фона
    background()

    # Главное меню
    if state == MENU:
        draw_bird(140, 340, frame)

        text_center("FLAPPY BIRD", 220, WHITE, big)

        button("ИГРАТЬ", 420)
        button("МАГАЗИН", 490)
        button("ЗАДАНИЯ", 560)

        text_center("Монеты: " + str(coins), 630, YELLOW, small)
        text_center("Рекорд: " + str(best), 675, WHITE, small)

    # Выбор персонажа и фона
    elif state == SELECT:

        text_center(
            "ВЫБОР", 145, WHITE, big
        )

        draw_bird(WIDTH // 2, 270, frame)

        text_center(
            birds[selected_bird][0],
            325
        )

        text_center(
            "Фон: " + str(selected_bg + 1) + " / 3",
            390, WHITE, small
        )

        button("ДРУГАЯ ПТИЧКА", 470)
        button("ДРУГОЙ ФОН", 535)
        button("НАЧАТЬ ИГРУ", 600)
    # Экран заданий
    elif state == MISSIONS:
        text_center("ЗАДАНИЯ", 180, WHITE, big)

        text_center("10 очков — 20 монет", 300)
        text_center("20 очков — 50 монет", 370)
        text_center("50 очков — 150 монет", 440)

        for target in [10, 20, 50]:
            if str(target) in missions_done:
                index = [10, 20, 50].index(target)
                text_center(
                    "ВЫПОЛНЕНО",
                    510 + index * 40,
                    GREEN,
                    small
                )

        button("НАЗАД", 650)        
    # Магазин птичек
    elif state == SHOP:

        name, body, wing, price = shop_birds[shop_index]

        text_center("МАГАЗИН ПТИЧЕК", 130, WHITE, big)

        # Анимированное свечение птички
        rarity_colors = [
            (170, 80, 255),
            (255, 210, 40),
            (255, 90, 180),
            (50, 240, 220)
        ]

        rarity_names = [
            "ЭПИЧЕСКАЯ",
            "ЛЕГЕНДАРНАЯ",
            "МИФИЧЕСКАЯ",
            "РАДУЖНАЯ"
        ]

        glow = rarity_colors[shop_index]
        pulse = int(5 + math.sin(frame * 0.1) * 5)

        pygame.draw.circle(
            screen, glow,
            (WIDTH // 2, 260),
            65 + pulse, 4
        )

        pygame.draw.circle(
            screen, glow,
            (WIDTH // 2, 260),
            55, 2
        )

        # Птичка
        pygame.draw.ellipse(
            screen, wing,
            (WIDTH // 2 - 35, 270, 45, 25)
        )

        pygame.draw.circle(
            screen, body,
            (WIDTH // 2, 260), 45
        )

        pygame.draw.circle(
            screen, WHITE,
            (WIDTH // 2 + 17, 245), 13
        )

        pygame.draw.circle(
            screen, (20, 20, 20),
            (WIDTH // 2 + 20, 245), 6
        )

        pygame.draw.polygon(
            screen, ORANGE,
            [(WIDTH // 2 + 38, 260),
             (WIDTH // 2 + 65, 270),
             (WIDTH // 2 + 38, 280)]
        )

        text_center(name, 340)
        text_center(
            rarity_names[shop_index],
            365, glow, small
        )
        text_center("Цена: " + str(price) + " монет", 390, YELLOW, small)
        text_center("Твои монеты: " + str(coins), 430, WHITE, small)

        if shop_index in owned_shop:
            button("УЖЕ КУПЛЕНА", 535)
        else:
            button("КУПИТЬ", 535)

        button("СЛЕДУЮЩАЯ ПТИЧКА", 470)
        button("НАЗАД", 600)

        if shop_message:
            text_center(shop_message, 690, YELLOW, small)
    # Игра
    elif state == PLAYING:

        bird_speed += 0.45
        bird_y += bird_speed

        speed = 4 + min(score // 3, 5)

        for p in pipes:
            p[0] -= speed

        if pipes and pipes[-1][0] < WIDTH - 250:
            pipes.append(new_pipe(WIDTH + 50))

        pipes = [
            p for p in pipes if p[0] > -100
        ]

        bird_rect = pygame.Rect(
            bird_x - 17,
            int(bird_y) - 17,
            34, 34
        )

        for p in pipes:
            x, gap, passed = p

            top = gap - 95
            bottom = gap + 95

            if bird_rect.colliderect(
                pygame.Rect(x, 0, 75, top)
            ):
                finish_game()
                break

            if bird_rect.colliderect(
                pygame.Rect(
                    x, bottom, 75, GROUND_Y - bottom
                )
            ):
                finish_game()
                break

            if not p[2] and x + 75 < bird_x:
                p[2] = True
                score += 1
                play("score")

        if state == PLAYING:
            if bird_y < 15 or bird_y + 20 > GROUND_Y:
                finish_game()

        draw_pipes()
        draw_bird(bird_x, bird_y, frame)

        text_center(
            "Счёт: " + str(score), 55
        )

        text_center(
            "Скорость: " + str(speed),
            95, WHITE, small
        )

    # Конец игры
    elif state == OVER:

        draw_pipes()
        draw_bird(bird_x, bird_y, frame)

        shade = pygame.Surface(
            (WIDTH, HEIGHT), pygame.SRCALPHA
        )
        shade.fill((0, 0, 0, 140))
        screen.blit(shade, (0, 0))

        text_center(
            "ИГРА ОКОНЧЕНА",
            250, WHITE, big
        )

        text_center(
            "Счёт: " + str(score), 340
        )

        text_center(
            "Рекорд: " + str(best), 395
        )
        text_center(
    "Монеты: " + str(coins),
    430, YELLOW, small
)
       

        medal = (
            "ЗОЛОТО" if score >= 15 else
            "СЕРЕБРО" if score >= 8 else
            "БРОНЗА" if score >= 3 else
            "НЕТ"
        )

        text_center(
            "МЕДАЛЬ: " + medal,
            460, WHITE, small
        )

        button("ИГРАТЬ СНОВА", 540)

        text_center(
            "Коснись экрана",
            640, WHITE, small
        )

    # Подгонка под реальный экран телефона
    display.fill((0, 0, 0))

    scaled_w = int(WIDTH * scale)
    scaled_h = int(HEIGHT * scale)

    picture = pygame.transform.scale(
        screen, (scaled_w, scaled_h)
    )

    display.blit(
        picture,
        (int(offset_x), int(offset_y))
    )

    pygame.display.flip()

pygame.quit()

