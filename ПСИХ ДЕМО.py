import pygame
import math
import random
import sys

# Полная инициализация движка
pygame.init()
pygame.font.init()

try:
    # Безопасное получение разрешения экрана
    win = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    WIDTH, HEIGHT = win.get_size()
    if WIDTH < 300 or HEIGHT < 300:
        WIDTH, HEIGHT = 1280, 720
        win = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
except Exception:
    WIDTH, HEIGHT = 1280, 720
    win = pygame.display.set_mode((WIDTH, HEIGHT))

# Принудительный альбомный разворот
if HEIGHT > WIDTH:
    WIDTH, HEIGHT = HEIGHT, WIDTH
    win = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)

pygame.display.set_caption("Psyco: Claustrophobia")
clock = pygame.time.Clock()

# --- БЕЗОПАСНАЯ ИНИЦИАЛИЗАЦИЯ ШРИФТОВ С ПОДДЕРЖКОЙ КИРИЛЛИЦЫ ---
def get_safe_font(size):
    try:
        return pygame.font.SysFont("sans-serif", int(size), bold=True)
    except Exception:
        return pygame.font.SysFont(None, int(size))

font_title = get_safe_font(HEIGHT * 0.11)
font_creepy = get_safe_font(HEIGHT * 0.075)
font_menu = get_safe_font(HEIGHT * 0.06)
font_ui = get_safe_font(HEIGHT * 0.045)
font_btn = get_safe_font(HEIGHT * 0.055)  # Шрифт побольше для увеличенных кнопок

# --- СИСТЕМА ЛОКАЛИЗАЦИИ ---
LANGUAGES = {
    'RU': {
        'title': 'ПСИХ', 'play': '1. ИГРАТЬ', 'settings': '2. НАСТРОЙКИ', 'quit': '3. ВЫХОД',
        'lang': 'ЯЗЫК: РУССКИЙ', 'diff': 'СЛОЖНОСТЬ: ', 'sens': 'ЧУВСТВИТЕЛЬНОСТЬ: ', 'back': 'В МЕНЮ',
        'easy': 'ЛЕГКО', 'norm': 'НОРМА', 'hard': 'ХАРД', 'low': 'НИЗКАЯ', 'med': 'СРЕДНЯЯ', 'high': 'ВЫСОКАЯ',
        'creepy_text': 'Ты думаешь это так просто?', 'lose': 'КОШМАР ПОБЕДИЛ',
        'demo_title': 'Псих(DEMO)', 'thanks': 'Спасибо за игру!'
    },
    'EN': {
        'title': 'PSYCO', 'play': '1. PLAY', 'settings': '2. SETTINGS', 'quit': '3. QUIT',
        'lang': 'LANGUAGE: EN', 'diff': 'DIFFICULTY: ', 'sens': 'SENSITIVITY: ', 'back': 'BACK TO MENU',
        'easy': 'EASY', 'norm': 'NORMAL', 'hard': 'HARD', 'low': 'LOW', 'med': 'MED', 'high': 'HIGH',
        'creepy_text': 'Do you think it is that easy?', 'lose': 'LOST IN NIGHTMARE',
        'demo_title': 'Psycho(DEMO)', 'thanks': 'Thanks for playing!'
    }
}
current_lang = 'RU'
difficulty_idx = 1
sens_idx = 1

# --- КАРТЫ УРОВНЕЙ ---
MAP_LABYRINTH = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,1,0,0,0,0,0,0,0,2,1],
    [1,0,1,1,1,0,1,0,1,1,1,1,1,0,1,1],
    [1,0,1,0,0,0,0,0,1,0,0,0,1,0,0,1],
    [1,0,1,0,1,1,1,1,1,0,1,0,1,1,0,1],
    [1,2,1,0,1,0,0,0,0,0,1,0,0,1,0,1],
    [1,1,1,0,1,0,1,1,1,1,1,1,0,1,0,1],
    [1,0,0,0,0,0,1,0,0,0,0,1,0,0,0,1],
    [1,0,1,1,1,1,1,0,1,1,0,1,1,1,1,1],
    [1,0,1,0,0,0,0,0,1,0,0,0,0,0,0,1],
    [1,0,0,0,1,1,1,0,0,0,1,1,1,1,2,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
]
MAP_LAB_COLS = 16
MAP_LAB_ROWS = 12

MAP_TUNNEL = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
]
TILE_SIZE = 64

# --- ИГРОВЫЕ ПЕРЕМЕННЫЕ ---
player_x, player_y = 1.5 * TILE_SIZE, 1.5 * TILE_SIZE
player_angle = 0.0
FOV = math.pi / 3
HALF_FOV = FOV / 2
NUM_RAYS = 65 
SCALE = WIDTH / NUM_RAYS
MAX_DEPTH = 900
STEP_ANGLE = FOV / NUM_RAYS

hp = 100.0
oxygen = 100.0

game_state = "MENU"
white_room_timer = 0
tunnel_light_timer = 0
tunnel_light_on = True

camera_height_modifier = 0 
suffocation_timer = 0
darkness_alpha = 0

# --- СУПЕР УВЕЛИЧЕННЫЕ СЕНСОРНЫЕ ЗОНЫ КНОПОК (СИНИЙ СТИЛЬ) ---
# Кнопки движения сделаны крупнее (ширина 95, высота 75)
btn_w = pygame.Rect(140, HEIGHT - 230, 95, 75)
btn_s = pygame.Rect(140, HEIGHT - 80, 95, 75)
btn_a = pygame.Rect(35, HEIGHT - 155, 95, 75)
btn_d = pygame.Rect(245, HEIGHT - 155, 95, 75)

# Кнопки поворота камеры (осмотра) тоже увеличены (ширина 140, высота 95)
btn_rot_l = pygame.Rect(WIDTH - 310, HEIGHT - 130, 140, 95)
btn_rot_r = pygame.Rect(WIDTH - 155, HEIGHT - 130, 140, 95)

btn_menu_back = pygame.Rect(20, 20, 160, 45)

rect_play = pygame.Rect(WIDTH // 2 - 150, int(HEIGHT * 0.42), 300, 60)
rect_settings = pygame.Rect(WIDTH // 2 - 150, int(HEIGHT * 0.55), 300, 60)
rect_quit = pygame.Rect(WIDTH // 2 - 150, int(HEIGHT * 0.68), 300, 60)

rect_lang = pygame.Rect(WIDTH // 2 - 250, int(HEIGHT * 0.30), 500, 55)
rect_diff = pygame.Rect(WIDTH // 2 - 250, int(HEIGHT * 0.43), 500, 55)
rect_sens = pygame.Rect(WIDTH // 2 - 250, int(HEIGHT * 0.56), 500, 55)
rect_sett_back = pygame.Rect(WIDTH // 2 - 150, int(HEIGHT * 0.73), 300, 55)

def init_level(level_type):
    global player_x, player_y, player_angle, hp, oxygen, tunnel_light_on, tunnel_light_timer, camera_height_modifier, darkness_alpha
    hp = 100.0
    oxygen = 100.0
    camera_height_modifier = 0
    darkness_alpha = 0
    if level_type == "LAB":
        player_x, player_y = 1.5 * TILE_SIZE, 1.5 * TILE_SIZE
        player_angle = 0.0
    elif level_type == "TUNNEL":
        player_x, player_y = 1.5 * TILE_SIZE, 1.5 * TILE_SIZE
        player_angle = 0.0
        tunnel_light_timer = 0
        tunnel_light_on = True

def draw_custom_button(surface, rect, text):
    # Рисует синюю кнопку управления с текстом по центру
    pygame.draw.rect(surface, (0, 100, 255), rect, 2)
    txt_surf = font_btn.render(text, True, (0, 150, 255))
    surface.blit(txt_surf, (rect.x + (rect.width // 2 - txt_surf.get_width() // 2), 
                           rect.y + (rect.height // 2 - txt_surf.get_height() // 2)))

run = True
while run:
    texts = LANGUAGES[current_lang]
    mouse_pos = pygame.mouse.get_pos()
    is_clicked = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            is_clicked = True

    # ==========================================
    # ГЛАВНОЕ МЕНЮ
    # ==========================================
    if game_state == "MENU":
        win.fill((10, 15, 30)) # Слегка синеватый фон для меню
        
        title_surf = font_title.render(texts['title'], True, (0, 150, 255))
        win.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, int(HEIGHT * 0.12)))
        
        pygame.draw.rect(win, (0, 120, 255), rect_play, 2)
        pygame.draw.rect(win, (0, 120, 255), rect_settings, 2)
        pygame.draw.rect(win, (0, 120, 255), rect_quit, 2)
        
        win.blit(font_menu.render(texts['play'], True, (0, 150, 255)), (rect_play.x + 20, rect_play.y + 12))
        win.blit(font_menu.render(texts['settings'], True, (0, 150, 255)), (rect_settings.x + 20, rect_settings.y + 12))
        win.blit(font_menu.render(texts['quit'], True, (0, 150, 255)), (rect_quit.x + 20, rect_quit.y + 12))
        
        if is_clicked:
            if rect_play.collidepoint(mouse_pos):
                init_level("LAB")
                game_state = "GAME_LAB"
            elif rect_settings.collidepoint(mouse_pos):
                game_state = "SETTINGS"
            elif rect_quit.collidepoint(mouse_pos):
                run = False

    elif game_state == "SETTINGS":
        win.fill((10, 15, 30))
        diff_labels = [texts['easy'], texts['norm'], texts['hard']]
        sens_labels = [texts['low'], texts['med'], texts['high']]
        
        win.blit(font_menu.render(texts['lang'], True, (0, 150, 255)), (rect_lang.x, rect_lang.y))
        win.blit(font_menu.render(texts['diff'] + diff_labels[difficulty_idx], True, (0, 150, 255)), (rect_diff.x, rect_diff.y))
        win.blit(font_menu.render(texts['sens'] + sens_labels[sens_idx], True, (0, 150, 255)), (rect_sens.x, rect_sens.y))
        win.blit(font_menu.render(texts['back'], True, (0, 120, 255)), (rect_sett_back.x, rect_sett_back.y))
        
        if is_clicked:
            if rect_lang.collidepoint(mouse_pos): current_lang = 'EN' if current_lang == 'RU' else 'RU'
            elif rect_diff.collidepoint(mouse_pos): difficulty_idx = (difficulty_idx + 1) % 3
            elif rect_sens.collidepoint(mouse_pos): sens_idx = (sens_idx + 1) % 3
            elif rect_sett_back.collidepoint(mouse_pos): game_state = "MENU"

    # ==========================================
    # УРОВЕНЬ 1: ЛАБИРИНТ (3 ВЫХОДА)
    # ==========================================
    elif game_state == "GAME_LAB":
        oxy_mod = [0.1, 0.2, 0.35][difficulty_idx]
        rot_speed = [0.04, 0.06, 0.085][sens_idx]

        min_wall_dist = MAX_DEPTH
        p_grid_x, p_grid_y = int(player_x // TILE_SIZE), int(player_y // TILE_SIZE)
        for i in range(-2, 3):
            for j in range(-2, 3):
                cx, cy = p_grid_x + i, p_grid_y + j
                if 0 <= cx < MAP_LAB_COLS and 0 <= cy < MAP_LAB_ROWS:
                    if MAP_LABYRINTH[cy][cx] == 1:
                        dist = math.hypot(player_x - (cx * TILE_SIZE + 32), player_y - (cy * TILE_SIZE + 32))
                        if dist < min_wall_dist: min_wall_dist = dist

        if min_wall_dist < 85:
            oxygen = min(100.0, oxygen + 0.4)
        else:
            oxygen -= oxy_mod

        if oxygen <= 0: oxygen = 0; hp -= 0.3
        if hp <= 0: game_state = "LOSE"

        is_touching = pygame.mouse.get_pressed()[0]
        step_x, step_y = player_x, player_y
        if is_touching:
            if btn_w.collidepoint(mouse_pos):
                step_x += math.cos(player_angle) * 4.2
                step_y += math.sin(player_angle) * 4.2
            if btn_s.collidepoint(mouse_pos):
                step_x -= math.cos(player_angle) * 4.2
                step_y -= math.sin(player_angle) * 4.2
            if btn_a.collidepoint(mouse_pos):
                step_x += math.sin(player_angle) * 4.2
                step_y -= math.cos(player_angle) * 4.2
            if btn_d.collidepoint(mouse_pos):
                step_x -= math.sin(player_angle) * 4.2
                step_y += math.cos(player_angle) * 4.2
            if btn_rot_l.collidepoint(mouse_pos): player_angle -= rot_speed
            if btn_rot_r.collidepoint(mouse_pos): player_angle += rot_speed
            if btn_menu_back.collidepoint(mouse_pos) and is_clicked: game_state = "MENU"

        g_x, g_y = int(step_x // TILE_SIZE), int(step_y // TILE_SIZE)
        if 0 <= g_x < MAP_LAB_COLS and 0 <= g_y < MAP_LAB_ROWS:
            cell = MAP_LABYRINTH[g_y][g_x]
            if cell == 0: player_x, player_y = step_x, step_y
            elif cell == 2:
                game_state = "WHITE_ROOM"
                white_room_timer = pygame.time.get_ticks()

        win.fill((0, 0, 0))

        # 3D Рендеринг Лабиринта (Стены чисто зеленые)
        r_angle = player_angle - HALF_FOV
        for ray in range(NUM_RAYS):
            cos_r, sin_r = math.cos(r_angle), math.sin(r_angle)
            for depth in range(1, MAX_DEPTH, 5):
                tx = player_x + depth * cos_r
                ty = player_y + depth * sin_r
                mx, my = int(tx // TILE_SIZE), int(ty // TILE_SIZE)
                if 0 <= mx < MAP_LAB_COLS and 0 <= my < MAP_LAB_ROWS:
                    tile = MAP_LABYRINTH[my][mx]
                    if tile in [1, 2]:
                        depth *= math.cos(player_angle - r_angle)
                        w_height = min(int((TILE_SIZE * HEIGHT) / (depth + 0.001)), HEIGHT)
                        w_y = (HEIGHT // 2) - (w_height // 2)
                        fog = 1 + depth * depth * 0.00006
                        
                        if tile == 2:
                            c = max(0, min(int(255 / fog), 255))
                            color = (c, c, c)
                        else:
                            color = (0, max(0, min(int(220 / fog), 255)), 0)
                            
                        pygame.draw.rect(win, color, (ray * SCALE, w_y, SCALE + 1, w_height))
                        break
            r_angle += STEP_ANGLE

        # Интерфейс здоровья и кислорода
        pygame.draw.rect(win, (230, 30, 30), (WIDTH // 2 - 170, 20, int(1.5 * hp), 25))
        pygame.draw.rect(win, (30, 160, 230), (WIDTH // 2 + 20, 20, int(1.5 * oxygen), 25))
        
        # Отрисовка больших синих кнопок ходьбы
        draw_custom_button(win, btn_w, "W")
        draw_custom_button(win, btn_s, "S")
        draw_custom_button(win, btn_a, "A")
        draw_custom_button(win, btn_d, "D")
        
        # Отрисовка больших синих кнопок осмотра (поворота)
        draw_custom_button(win, btn_rot_l, "Rot L")
        draw_custom_button(win, btn_rot_r, "Rot R")

    # ==========================================
    # СЦЕНА: БЕЛАЯ КОМНАТА-ЛОВУШКА
    # ==========================================
    elif game_state == "WHITE_ROOM":
        win.fill((240, 240, 240))
        creepy_surf = font_creepy.render(texts['creepy_text'], True, (15, 15, 15))
        win.blit(creepy_surf, (WIDTH // 2 - creepy_surf.get_width() // 2, HEIGHT // 2 - 30))
        
        if pygame.time.get_ticks() - white_room_timer > 3000:
            init_level("TUNNEL")
            game_state = "GAME_TUNNEL"

    # ==========================================
    # УРОВЕНЬ 2: БЕСКОНЕЧНЫЙ ТУННЕЛЬ В 1 БЛОК
    # ==========================================
    elif game_state == "GAME_TUNNEL":
        rot_speed = [0.04, 0.06, 0.085][sens_idx]
        
        tunnel_light_timer += 1
        if tunnel_light_timer % 75 == 0:
            tunnel_light_on = random.choice([True, True, False])

        oxygen = min(100.0, oxygen + 0.1) if tunnel_light_on else max(0.0, oxygen - 0.3)
        if oxygen <= 0: hp -= 0.3
        if hp <= 0: game_state = "LOSE"

        is_touching = pygame.mouse.get_pressed()[0]
        step_x, step_y = player_x, player_y
        if is_touching:
            if btn_w.collidepoint(mouse_pos):
                step_x += math.cos(player_angle) * 4.5
                step_y += math.sin(player_angle) * 4.5
            if btn_s.collidepoint(mouse_pos):
                step_x -= math.cos(player_angle) * 4.5
                step_y -= math.sin(player_angle) * 4.5
            if btn_rot_l.collidepoint(mouse_pos): player_angle -= rot_speed
            if btn_rot_r.collidepoint(mouse_pos): player_angle += rot_speed

        g_x, g_y = int(step_x // TILE_SIZE), int(step_y // TILE_SIZE)
        if 0 <= g_x < 30 and 0 <= g_y < 3:
            cell = MAP_TUNNEL[g_y][g_x]
            if cell == 0: 
                player_x, player_y = step_x, step_y
            elif cell == 4:
                game_state = "SUFFOCATION"
                suffocation_timer = pygame.time.get_ticks()

        win.fill((10, 6, 2)) if not tunnel_light_on else win.fill((30, 18, 5))

        # Отрисовка Узкого Коридора
        r_angle = player_angle - HALF_FOV
        for ray in range(NUM_RAYS):
            cos_r, sin_r = math.cos(r_angle), math.sin(r_angle)
            for depth in range(1, MAX_DEPTH, 5):
                tx = player_x + depth * cos_r
                ty = player_y + depth * sin_r
                mx, my = int(tx // TILE_SIZE), int(ty // TILE_SIZE)
                if 0 <= mx < 30 and 0 <= my < 3:
                    tile = MAP_TUNNEL[my][mx]
                    if tile in [1, 4]:
                        depth *= math.cos(player_angle - r_angle)
                        w_height = min(int((TILE_SIZE * HEIGHT) / (depth + 0.001)), HEIGHT)
                        w_y = (HEIGHT // 2) - (w_height // 2)
                        fog = 1 + depth * depth * 0.00004
                        
                        r = max(0, min(int(125 / fog), 255))
                        g = max(0, min(int(70 / fog), 255))
                        b = max(0, min(int(32 / fog), 255))
                        if not tunnel_light_on: r, g, b = r//4, g//4, b//4
                        
                        pygame.draw.rect(win, (r, g, b), (ray * SCALE, w_y, SCALE + 1, w_height))
                        break
            r_angle += STEP_ANGLE

        pygame.draw.rect(win, (230, 30, 30), (WIDTH // 2 - 170, 20, int(1.5 * hp), 25))
        pygame.draw.rect(win, (30, 160, 230), (WIDTH // 2 + 20, 20, int(1.5 * oxygen), 25))
        
        # Синие кнопки на 2 уровне
        draw_custom_button(win, btn_w, "W")
        draw_custom_button(win, btn_s, "S")
        draw_custom_button(win, btn_rot_l, "Rot L")
        draw_custom_button(win, btn_rot_r, "Rot R")

    # ==========================================
    # ФИНАЛЬНЫЙ ТУПИК: СВЕТ ПОЛНОСТЬЮ ПОГАС
    # ==========================================
    elif game_state == "SUFFOCATION":
        elapsed = pygame.time.get_ticks() - suffocation_timer
        tunnel_light_on = False
        
        if camera_height_modifier < HEIGHT // 2.8:
            camera_height_modifier += 7
            
        oxygen = 0.0
        hp = max(0.0, hp - 1.5)
        darkness_alpha = min(255, int(elapsed * 0.09))

        win.fill((0, 0, 0))
        
        black_surf = pygame.Surface((WIDTH, HEIGHT))
        black_surf.set_alpha(darkness_alpha)
        win.blit(black_surf, (0,0))

        if elapsed >= 3000 or darkness_alpha >= 255:
            game_state = "DEMO_END"

    # ==========================================
    # НАСТОЯЩИЙ ФИНАЛЬНЫЙ ЭКРАН ТИТРОВ
    # ==========================================
    elif game_state == "DEMO_END":
        win.fill((0, 0, 0))
        
        surf_demo = font_title.render(texts['demo_title'], True, (255, 30, 30))
        win.blit(surf_demo, (WIDTH // 2 - surf_demo.get_width() // 2, HEIGHT // 3 - 30))
        
        surf_thanks = font_creepy.render(texts['thanks'], True, (220, 220, 220))
        win.blit(surf_thanks, (WIDTH // 2 - surf_thanks.get_width() // 2, HEIGHT // 2 + 10))
        
        rect_end_back = pygame.Rect(WIDTH // 2 - 150, int(HEIGHT * 0.78), 300, 55)
        pygame.draw.rect(win, (100, 100, 100), rect_end_back, 1)
        win.blit(font_ui.render(texts['back'], True, (150, 150, 150)), (rect_end_back.x + 65, rect_end_back.y + 12))
        
        if is_clicked and rect_end_back.collidepoint(mouse_pos):
            game_state = "MENU"

    elif game_state == "LOSE":
        win.fill((10, 10, 10))
        rendered_end = font_title.render(texts['lose'], True, (255, 40, 40))
        win.blit(rendered_end, (WIDTH // 2 - rendered_end.get_width() // 2, HEIGHT // 3))
        rect_end_back = pygame.Rect(WIDTH // 2 - 150, HEIGHT * 0.62, 300, 55)
        pygame.draw.rect(win, (200, 200, 200), rect_end_back, 1)
        if is_clicked and rect_end_back.collidepoint(mouse_pos):
            game_state = "MENU"

    pygame.display.flip()
    clock.tick(30)

pygame.quit()
