import pygame
import random
import math
import array
import os

pygame.init()

# --------------------------------------------------
# НАСТРОЙКИ ЭКРАНА
# --------------------------------------------------

WIDTH = 600
HEIGHT = 800

try:
    display = pygame.display.set_mode(
        (0, 0), pygame.FULLSCREEN
    )
except Exception:
    display = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()

screen = pygame.Surface((WIDTH, HEIGHT))

GROUND = 90
GROUND_Y = HEIGHT - GROUND

WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
YELLOW = (255, 220, 40)
ORANGE = (255, 130, 20)
GREEN = (40, 175, 65)
DARK_GREEN = (25, 125, 45)
RED = (230, 50, 50)
GOLD = (255, 210, 30)

font = pygame.font.Font(None, 42)
big_font = pygame.font.Font(None, 76)
small_font = pygame.font.Font(None, 29)

# --------------------------------------------------
# ПАПКА СОХРАНЕНИЙ
# --------------------------------------------------

SAVE_DIR = os.path.dirname(os.path.abspath(__file__))


def save_path(name):
    return os.path.join(SAVE_DIR, name)


def read_number(name, default=0):
    try:
        with open(save_path(name), "r") as f:
            return int(f.read())
    except Exception:
        return default


def write_number(name, value):
    try:
        with open(save_path(name), "w") as f:
            f.write(str(value))
    except Exception:
        pass


# --------------------------------------------------
# ЗВУКИ
# --------------------------------------------------

sounds = {}

try:
    pygame.mixer.init()

    def make_sound(freq, duration):
        rate = 22050
        samples = int(rate * duration)
        data = array.array("h")

        for i in range(samples):
            fade = 1 - i / samples
            value = int(
                4500 * fade *
                math.sin(2 * math.pi * freq * i / rate)
            )
            data.append(value)

        return pygame.mixer.Sound(buffer=data.tobytes())

    sounds["jump"] = make_sound(650, 0.12)
    sounds["hit"] = make_sound(180, 0.3)
    sounds["score"] = make_sound(900, 0.1)
    sounds["buy"] = make_sound(1100, 0.15)

except Exception:
    sounds = {}


def play(name):
    try:
        if name in sounds:
            sounds[name].play()
    except Exception:
        pass


# --------------------------------------------------
# ПТИЦЫ И МАГАЗИН
# --------------------------------------------------

base_birds = [
    ("Жёлтая", (255, 220, 40), (255, 130, 20)),
    ("Голубая", (60, 190, 255), (20, 100, 220)),
    ("Красная", (255, 70, 70), (180, 20, 20)),
    ("Зелёная", (70, 220, 100), (20, 140, 50))
]

shop_birds = [
    ("Фиолетовая", (180, 70, 230), (100, 30, 150), 30),
    ("Золотая", (255, 190, 20), (200, 100, 0), 50),
    ("Розовая", (255, 100, 180), (180, 40, 120), 75),
    ("Радужная", (100, 240, 220), (40, 120, 200), 100)
]

rarity_names = [
    "ЭПИЧЕСКАЯ",
    "ЛЕГЕНДАРНАЯ",
    "МИФИЧЕСКАЯ",
    "РАДУЖНАЯ"
]

owned_file = save_path("flappy_owned.txt")

try:
    with open(owned_file, "r") as f:
        owned_shop = [
            int(x) for x in f.read().split(",") if x.strip()
        ]
except Exception:
    owned_shop = []

birds = list(base_birds)

for index in owned_shop:
    if 0 <= index < len(shop_birds):
        item = shop_birds[index]
        birds.append(item[:3])


def save_owned():
    try:
        with open(owned_file, "w") as f:
            f.write(",".join(map(str, owned_shop)))
    except Exception:
        pass


selected_bird = 0
shop_index = 0
shop_message = ""


def buy_shop_bird():
    global coins

    if shop_index in owned_shop:
        return "Эта птичка уже куплена!"

    item = shop_birds[shop_index]
    price = item[3]

    if coins < price:
        return "Недостаточно монет!"

    coins -= price
    owned_shop.append(shop_index)

    birds.append(item[:3])

    write_number("flappy_coins.txt", coins)
    save_owned()

    play("buy")

    return "Покупка успешна!"


# --------------------------------------------------
# ФОНЫ
# --------------------------------------------------

backgrounds = [
    {
        "sky": (90, 190, 245),
        "cloud": (255, 255, 255),
        "ground": (210, 180, 100),
        "grass": (80, 190, 65)
    },
    {
        "sky": (30, 40, 100),
        "cloud": (180, 190, 230),
        "ground": (90, 75, 120),
        "grass": (70, 170, 140)
    },
    {
        "sky": (255, 160, 100),
        "cloud": (255, 230, 190),
        "ground": (180, 120, 70),
        "grass": (100, 180, 70)
    }
]

selected_bg = 0

clouds = [
    [80, 120, 1],
    [350, 190, 0.7],
    [520, 80, 1.1],
    [250, 300, 0.6]
]


def draw_cloud(x, y, color):
    pygame.draw.circle(
        screen, color, (int(x), int(y)), 22
    )
    pygame.draw.circle(
        screen, color, (int(x + 25), int(y - 10)), 28
    )
    pygame.draw.circle(
        screen, color, (int(x + 55), int(y)), 22
    )
    pygame.draw.rect(
        screen, color,
        (int(x), int(y), 55, 20)
    )


def draw_background():
    bg = backgrounds[selected_bg]

    screen.fill(bg["sky"])

    for cloud in clouds:
        draw_cloud(cloud[0], cloud[1], bg["cloud"])

    pygame.draw.rect(
        screen, bg["ground"],
        (0, GROUND_Y, WIDTH, GROUND)
    )

    pygame.draw.rect(
        screen, bg["grass"],
        (0, GROUND_Y, WIDTH, 18)
    )

    for x in range(0, WIDTH, 45):
        pygame.draw.line(
            screen, (120, 110, 75),
            (x, GROUND_Y + 35),
            (x + 20, GROUND_Y + 35), 3
        )


# --------------------------------------------------
# ТЕКСТ И КНОПКИ
# --------------------------------------------------

def text_center(text, y, color=WHITE, used_font=font):
    image = used_font.render(str(text), True, color)
    rect = image.get_rect(
        center=(WIDTH // 2, y)
    )
    screen.blit(image, rect)


def button(text, y):
    rect = pygame.Rect(
        WIDTH // 2 - 140, y, 280, 62
    )

    pygame.draw.rect(
        screen, DARK_GREEN, rect, border_radius=18
    )

    pygame.draw.rect(
        screen, WHITE, rect, 3, border_radius=18
    )

    image = font.render(text, True, WHITE)

    screen.blit(
        image, image.get_rect(center=rect.center)
    )

    return rect


def pressed(pos, y):
    rect = pygame.Rect(
        WIDTH // 2 - 140, y, 280, 62
    )
    return rect.collidepoint(pos)


# --------------------------------------------------
# ПТИЧКА
# --------------------------------------------------

def draw_bird(x, y, frame):
    name, body, wing = birds[selected_bird]

    # Искры
    if name == "Золотая":
        colors = [
            (255, 215, 0),
            (255, 240, 100)
        ]

    elif name == "Радужная":
        colors = [
            (255, 0, 0),
            (255, 150, 0),
            (0, 255, 0),
            (0, 150, 255),
            (180, 0, 255)
        ]

    elif name == "Фиолетовая":
        colors = [
            (180, 50, 255),
            (230, 150, 255)
        ]

    else:
        colors = []

    for i in range(5):
        if colors:
            color = colors[(frame + i) % len(colors)]

            sx = x - 25 - random.randint(0, 20)
            sy = int(y) + random.randint(-22, 22)

            pygame.draw.circle(
                screen, color,
                (sx, sy), random.randint(2, 4)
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
        screen, BLACK, (x + 10, int(y) - 8), 4
    )

    pygame.draw.polygon(
        screen, ORANGE,
        [
            (x + 17, int(y)),
            (x + 35, int(y) + 5),
            (x + 17, int(y) + 10)
        ]
    )


# --------------------------------------------------
# ПРЕПЯТСТВИЯ
# --------------------------------------------------

def new_pipe(x):
    gap_y = random.randint(250, GROUND_Y - 170)
    return [x, gap_y, False]


def draw_pipes(pipes):
    for x, gap_y, passed in pipes:
        top = gap_y - 100
        bottom = gap_y + 100

        pygame.draw.rect(
            screen, GREEN,
            (int(x), 0, 75, top)
        )

        pygame.draw.rect(
            screen, DARK_GREEN,
            (int(x), 0, 8, top)
        )

        pygame.draw.rect(
            screen, GREEN,
            (int(x - 6), top - 22, 87, 22)
        )

        pygame.draw.rect(
            screen, GREEN,
            (int(x), bottom, 75, GROUND_Y - bottom)
        )

        pygame.draw.rect(
            screen, DARK_GREEN,
            (int(x - 6), bottom, 87, 22)
        )


# --------------------------------------------------
# РЕКОРД, МОНЕТЫ И ЗАДАНИЯ
# --------------------------------------------------

best = read_number("flappy_record.txt", 0)
coins = read_number("flappy_coins.txt", 0)

missions_file = save_path("flappy_missions.txt")

try:
    with open(missions_file, "r") as f:
        missions_done = f.read().split(",")
except Exception:
    missions_done = []


def save_missions():
    try:
        with open(missions_file, "w") as f:
            f.write(",".join(missions_done))
    except Exception:
        pass


def save_record():
    write_number("flappy_record.txt", best)


def save_coins():
    write_number("flappy_coins.txt", coins)


# --------------------------------------------------
# СОСТОЯНИЯ ИГРЫ
# --------------------------------------------------

MENU = 0
SELECT = 1
PLAYING = 2
OVER = 3
SHOP = 4
MISSIONS = 5

state = MENU

bird_x = 140
bird_y = HEIGHT // 2
bird_speed = 0

frame = 0
pipes = []
score = 0
pipe_speed = 4


def start_game():
    global state
    global bird_y, bird_speed
    global pipes, score, frame
    global pipe_speed

    bird_y = HEIGHT // 2
    bird_speed = 0

    pipes = [
        new_pipe(WIDTH + 100)
    ]

    score = 0
    frame = 0
    pipe_speed = 4

    state = PLAYING


def jump_bird():
    global bird_speed

    bird_speed = -8
    play("jump")


def finish_game():
    global state, best, coins

    if state != PLAYING:
        return

    state = OVER
    play("hit")

    # Монеты за прохождение
    coins += score * 2 + 5

    # Награды за задания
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

    # Новый рекорд
    if score > best:
        best = score
        save_record()


# --------------------------------------------------
# ПЕРЕВОД КАСАНИЯ В КООРДИНАТЫ ИГРЫ
# --------------------------------------------------

def get_game_position(event):
    dw, dh = display.get_size()

    scale = min(
        dw / WIDTH,
        dh / HEIGHT
    )

    offset_x = (dw - WIDTH * scale) / 2
    offset_y = (dh - HEIGHT * scale) / 2

    if event.type == pygame.FINGERDOWN:
        px = event.x * dw
        py = event.y * dh
    else:
        px, py = event.pos

    x = int((px - offset_x) / scale)
    y = int((py - offset_y) / scale)

    return x, y


# --------------------------------------------------
# ГЛАВНЫЙ ЦИКЛ
# --------------------------------------------------

running = True

while running:

    clock.tick(60)
    frame += 1

    # Облака двигаются
    for cloud in clouds:
        cloud[0] -= cloud[2] * 0.5

        if cloud[0] < -80:
            cloud[0] = WIDTH + 50

    # --------------------------------------------------
    # ОБРАБОТКА СОБЫТИЙ
    # --------------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_SPACE:

                if state == PLAYING:
                    jump_bird()

                elif state == OVER:
                    start_game()

        elif event.type in (
            pygame.MOUSEBUTTONDOWN,
            pygame.FINGERDOWN
        ):

            pos = get_game_position(event)

            if state == MENU:

                if pressed(pos, 420):
                    state = SELECT

                elif pressed(pos, 490):
                    state = SHOP

                elif pressed(pos, 560):
                    state = MISSIONS

            elif state == SELECT:

                if pressed(pos, 470):
                    selected_bird = (
                        selected_bird + 1
                    ) % len(birds)

                elif pressed(pos, 535):
                    selected_bg = (
                        selected_bg + 1
                    ) % len(backgrounds)

                elif pressed(pos, 600):
                    start_game()

            elif state == SHOP:

                if pressed(pos, 470):
                    shop_index = (
                        shop_index + 1
                    ) % len(shop_birds)

                    shop_message = ""

                elif pressed(pos, 535):
                    shop_message = buy_shop_bird()

                elif pressed(pos, 600):
                    state = MENU

            elif state == MISSIONS:

                if pressed(pos, 650):
                    state = MENU

            elif state == PLAYING:
                jump_bird()

            elif state == OVER:
                start_game()

    # --------------------------------------------------
    # РИСОВАНИЕ ФОНА
    # --------------------------------------------------

    draw_background()

    # --------------------------------------------------
    # ГЛАВНОЕ МЕНЮ
    # --------------------------------------------------

    if state == MENU:

        draw_bird(140, 340, frame)

        text_center(
            "FLAPPY BIRD",
            220, WHITE, big_font
        )

        button("ИГРАТЬ", 420)
        button("МАГАЗИН", 490)
        button("ЗАДАНИЯ", 560)

        text_center(
            "Монеты: " + str(coins),
            660, GOLD, small_font
        )

        text_center(
            "Рекорд: " + str(best),
            700, WHITE, small_font
        )

    # --------------------------------------------------
    # ВЫБОР ПТИЦЫ И ФОНА
    # --------------------------------------------------

    elif state == SELECT:

        draw_bird(300, 300, frame)

        text_center(
            "ВЫБОР ПЕРСОНАЖА",
            160, WHITE, big_font
        )

        text_center(
            birds[selected_bird][0],
            370, YELLOW
        )

        text_center(
            "Фон: " + str(selected_bg + 1),
            420, WHITE, small_font
        )

        button("ДРУГАЯ ПТИЧКА", 470)
        button("ДРУГОЙ ФОН", 535)
        button("НАЧАТЬ ИГРУ", 600)

    # --------------------------------------------------
    # МАГАЗИН
    # --------------------------------------------------

    elif state == SHOP:

        name, body, wing, price = shop_birds[shop_index]

        # Свечение редких птиц
        glow_colors = [
            (180, 70, 230),
            (255, 210, 30),
            (255, 100, 180),
            (100, 240, 220)
        ]

        glow = glow_colors[shop_index]

        for radius in range(55, 15, -10):
            pygame.draw.circle(
                screen, glow,
                (300, 270), radius, 2
            )

        old_selected = selected_bird

        if shop_index in owned_shop:
            item = shop_birds[shop_index]
            birds.append(item[:3]) if item[:3] not in birds else None

            temp_index = birds.index(item[:3])
            selected_bird = temp_index

        else:
            preview = shop_birds[shop_index]
            preview_bird = (preview[0], preview[1], preview[2])
            birds.append(preview_bird)
            selected_bird = len(birds) - 1

        draw_bird(300, 270, frame)

        selected_bird = old_selected

        # Удаляем временную птицу, если она не куплена
        if shop_index not in owned_shop:
            birds.pop()

        text_center(
            "МАГАЗИН ПТИЧЕК",
            120, WHITE, big_font
        )

        text_center(
            name, 350, WHITE
        )

        text_center(
            rarity_names[shop_index],
            390, glow, small_font
        )

        text_center(
            "Цена: " + str(price) + " монет",
            430, GOLD, small_font
        )

        text_center(
            "Твои монеты: " + str(coins),
            465, WHITE, small_font
        )

        if shop_index in owned_shop:
            button("УЖЕ КУПЛЕНА", 535)
        else:
            button("КУПИТЬ", 535)

        button("СЛЕДУЮЩАЯ ПТИЧКА", 470)
        button("НАЗАД", 600)

        if shop_message:
            text_center(
                shop_message,
                700, YELLOW, small_font
            )

    # --------------------------------------------------
    # ЗАДАНИЯ
    # --------------------------------------------------

    elif state == MISSIONS:

        text_center(
            "ЗАДАНИЯ",
            170, WHITE, big_font
        )

        missions = [
            (10, 20),
            (20, 50),
            (50, 150)
        ]

        y = 300

        for target, prize in missions:

            text_center(
                str(target) + " очков — " +
                str(prize) + " монет",
                y, WHITE, small_font
            )

            if str(target) in missions_done:
                text_center(
                    "ВЫПОЛНЕНО",
                    y + 32, GREEN, small_font
                )
            else:
                text_center(
                    "НЕ ВЫПОЛНЕНО",
                    y + 32, YELLOW, small_font
                )

            y += 110

        button("НАЗАД", 650)

    # --------------------------------------------------
    # ИГРОВОЙ ПРОЦЕСС
    # --------------------------------------------------

    elif state == PLAYING:

        bird_speed += 0.4
        bird_y += bird_speed

        # Ускорение со временем
        pipe_speed = 4 + score * 0.12

        if pipe_speed > 9:
            pipe_speed = 9

        # Движение труб
        for pipe in pipes:
            pipe[0] -= pipe_speed

        # Новая труба
        if not pipes or pipes[-1][0] < WIDTH - 260:
            pipes.append(new_pipe(WIDTH + 50))

        # Удаление старых труб
        pipes = [
            pipe for pipe in pipes
            if pipe[0] > -100
        ]

        draw_pipes(pipes)

        # Проверка столкновений
        bird_rect = pygame.Rect(
            bird_x - 17,
            int(bird_y) - 17,
            34,
            34
        )

        if bird_y < 15 or bird_y > GROUND_Y - 5:
            finish_game()

        for x, gap_y, passed in pipes:

            top = gap_y - 100
            bottom = gap_y + 100

            top_rect = pygame.Rect(
                int(x), 0, 75, top
            )

            bottom_rect = pygame.Rect(
                int(x), bottom, 75,
                GROUND_Y - bottom
            )

            if bird_rect.colliderect(top_rect):
                finish_game()

            if bird_rect.colliderect(bottom_rect):
                finish_game()

            # Начисление очков
            if not passed and x + 75 < bird_x:
                pipe[2] = True
                score += 1
                play("score")

        draw_bird(
            bird_x,
            int(bird_y),
            frame
        )

        text_center(
            score,
            75, WHITE, big_font
        )

        text_center(
            "Монеты: " + str(coins),
            125, GOLD, small_font
        )

    # --------------------------------------------------
    # КОНЕЦ ИГРЫ
    # --------------------------------------------------

    elif state == OVER:

        draw_pipes(pipes)
        draw_bird(
            bird_x,
            max(30, min(bird_y, GROUND_Y - 20)),
            frame
        )

        text_center(
            "ИГРА ОКОНЧЕНА",
            200, WHITE, big_font
        )

        text_center(
            "Очки: " + str(score),
            310, YELLOW
        )

        text_center(
            "Рекорд: " + str(best),
            365, WHITE
        )

        reward = score * 2 + 5

        text_center(
            "Получено монет: " + str(reward),
            425, GOLD, small_font
        )

        if score >= 50:
            medal = "ЗОЛОТАЯ МЕДАЛЬ"
            medal_color = GOLD

        elif score >= 20:
            medal = "СЕРЕБРЯНАЯ МЕДАЛЬ"
            medal_color = (210, 210, 220)

        elif score >= 10:
            medal = "БРОНЗОВАЯ МЕДАЛЬ"
            medal_color = (190, 120, 70)

        else:
            medal = "ТРЕНИРУЙСЯ ЕЩЁ!"
            medal_color = WHITE

        text_center(
            medal,
            490, medal_color, small_font
        )

        button("ИГРАТЬ СНОВА", 570)

        text_center(
            "Коснись экрана для повтора",
            680, WHITE, small_font
        )

    # --------------------------------------------------
    # МАСШТАБИРОВАНИЕ ЭКРАНА
    # --------------------------------------------------

    dw, dh = display.get_size()

    scale = min(
        dw / WIDTH,
        dh / HEIGHT
    )

    new_width = int(WIDTH * scale)
    new_height = int(HEIGHT * scale)

    offset_x = (dw - new_width) // 2
    offset_y = (dh - new_height) // 2

    display.fill((0, 0, 0))

    scaled = pygame.transform.scale(
        screen,
        (new_width, new_height)
    )

    display.blit(
        scaled,
        (offset_x, offset_y)
    )

    pygame.display.flip()


pygame.quit()