import pygame
import sys


from config import (
    WIDTH, HEIGHT, TITLE, WHITE, BLACK, FLOOR_COLORS, FLOOR_NAMES, DEFAULT_FLOOR
)
from room_design import (
    new_room, change_floor_color, build_scene, draw_furniture_item,
    snap_to_walls, validate_placement
)
from furniture import FURNITURE_CATALOG, create_furniture, create_initial_furniture
pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(TITLE)

clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 20)
small_font = pygame.font.SysFont("arial", 16)

# ---------- Buttons ----------
BTN_Y = 560
BTN_W, BTN_H, GAP = 130, 46, 20

color_buttons = {}
x = 250
for key in (1, 2, 3):
    color_buttons[key] = pygame.Rect(x, BTN_Y, BTN_W, BTN_H)
    x += BTN_W + GAP

reset_button = pygame.Rect(x + 30, BTN_Y, BTN_W, BTN_H)

furniture_buttons = {}
button_x = 20

for kind in FURNITURE_CATALOG:
    furniture_buttons[kind] = pygame.Rect(button_x, 42, 120, 38)
    button_x += 130

# Contextual control panel for selected furniture (top-right)
context_panel = pygame.Rect(685, 16, 295, 76)
rotate_button = pygame.Rect(695, 48, 92, 34)
delete_button = pygame.Rect(795, 48, 86, 34)
deselect_button = pygame.Rect(889, 48, 82, 34)

# ---------- State ----------
base = new_room()                 # room without grid (Flood Fill works on it)
scene = build_scene(base)         # room + grid (what we show)
current_key = DEFAULT_FLOOR
placed_furniture = create_initial_furniture()
selected_furniture = None
dragging = False
drag_offset = (0, 0)

def set_floor(key):
    global scene, current_key
    if key == current_key:
        return
    change_floor_color(base, FLOOR_COLORS[key])     # Flood Fill
    scene = build_scene(base)
    current_key = key


def reset_room():
    global base, scene, current_key, placed_furniture, selected_furniture, dragging, drag_offset
    base = new_room()
    scene = build_scene(base)
    current_key = DEFAULT_FLOOR
    placed_furniture = create_initial_furniture()
    selected_furniture = None
    dragging = False
    drag_offset = (0, 0)


def get_item_rect(item):
    return pygame.Rect(item.x, item.y, item.width, item.height)


def rotate_selected():
    if not selected_furniture:
        return
    prev = (
        selected_furniture.x,
        selected_furniture.y,
        selected_furniture.width,
        selected_furniture.height,
        selected_furniture.rotation,
    )
    selected_furniture.rotate_90()
    if not validate_placement(selected_furniture, placed_furniture):
        snap_to_walls(selected_furniture, tolerance=16)
        if not validate_placement(selected_furniture, placed_furniture):
            (
                selected_furniture.x,
                selected_furniture.y,
                selected_furniture.width,
                selected_furniture.height,
                selected_furniture.rotation,
            ) = prev


def find_valid_spawn(kind):
    """Find a valid, non-overlapping spot inside the room for a new furniture item."""
    for try_y in range(260, 440, 15):
        for try_x in range(220, 700, 10):
            candidate = create_furniture(kind, try_x, try_y)
            if validate_placement(candidate, placed_furniture):
                return candidate
    return None


def delete_selected():
    global selected_furniture, dragging
    if selected_furniture and selected_furniture in placed_furniture:
        placed_furniture.remove(selected_furniture)
        selected_furniture = None
        dragging = False


def deselect_selected():
    global selected_furniture, dragging
    selected_furniture = None
    dragging = False


def draw_label(text, rect, fnt):
    img = fnt.render(text, True, BLACK)
    screen.blit(img, (rect.x + (rect.width - img.get_width()) // 2,
                      rect.y + (rect.height - img.get_height()) // 2))


def draw_ui():
    title = font.render("Floor color:  [1] Wooden   [2] Gray   [3] Light   |   [R] Reset",
                        True, BLACK)
    screen.blit(title, (250, 510))
    
    
    menu_title = small_font.render("Furniture", True, BLACK)
    screen.blit(menu_title, (20, 18))

    for kind, rect in furniture_buttons.items():
        pygame.draw.rect(screen, (235, 229, 216), rect)
        pygame.draw.rect(screen, BLACK, rect, 1)
        draw_label(kind, rect, small_font)

    for key, rect in color_buttons.items():
        pygame.draw.rect(screen, FLOOR_COLORS[key], rect)
        border = 4 if key == current_key else 1
        pygame.draw.rect(screen, BLACK, rect, border)
        draw_label(f"{key}. {FLOOR_NAMES[key]}", rect, font)

    pygame.draw.rect(screen, (235, 235, 235), reset_button)
    pygame.draw.rect(screen, BLACK, reset_button, 1)
    draw_label("Reset", reset_button, font)

    if selected_furniture is not None:
        pygame.draw.rect(screen, (245, 240, 230), context_panel, border_radius=6)
        pygame.draw.rect(screen, (140, 110, 75), context_panel, 2, border_radius=6)
        header = small_font.render(
            f"Selected: {selected_furniture.kind} ({selected_furniture.rotation}°) - Drag to Move",
            True, BLACK
        )
        screen.blit(header, (context_panel.x + 10, context_panel.y + 6))

        for rect, label, fill in [
            (rotate_button, "Rotate 90°", (222, 232, 242)),
            (delete_button, "Delete", (244, 214, 214)),
            (deselect_button, "Deselect", (235, 235, 235)),
        ]:
            pygame.draw.rect(screen, fill, rect, border_radius=4)
            pygame.draw.rect(screen, BLACK, rect, 1, border_radius=4)
            draw_label(label, rect, small_font)


running = True

furniture_colors = {
    "Bed": (150, 105, 75),
    "Desk": (175, 135, 95),
    "Chair": (190, 119, 128),
    "Sofa": (105, 137, 155),
    "Wardrobe": (205, 180, 145),
}

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                set_floor(1)
            elif event.key == pygame.K_2:
                set_floor(2)
            elif event.key == pygame.K_3:
                set_floor(3)
            elif event.key == pygame.K_r:
                reset_room()
            elif event.key in (pygame.K_SPACE, pygame.K_e) and selected_furniture:
                rotate_selected()
            elif event.key in (pygame.K_DELETE, pygame.K_BACKSPACE) and selected_furniture:
                delete_selected()
            elif event.key == pygame.K_ESCAPE and selected_furniture:
                deselect_selected()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            for item in reversed(placed_furniture):
                if get_item_rect(item).collidepoint(event.pos):
                    selected_furniture = item
                    rotate_selected()
                    break

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            button_clicked = False

            if selected_furniture is not None:
                if rotate_button.collidepoint(event.pos):
                    rotate_selected()
                    button_clicked = True
                elif delete_button.collidepoint(event.pos):
                    delete_selected()
                    button_clicked = True
                elif deselect_button.collidepoint(event.pos):
                    deselect_selected()
                    button_clicked = True

            if not button_clicked:
                for kind, rect in furniture_buttons.items():
                    if rect.collidepoint(event.pos):
                        item = find_valid_spawn(kind)
                        if item is not None:
                            placed_furniture.append(item)
                            selected_furniture = item
                        button_clicked = True
                        break

            if not button_clicked:
                for key, rect in color_buttons.items():
                    if rect.collidepoint(event.pos):
                        set_floor(key)
                        button_clicked = True
                        break

            if not button_clicked and reset_button.collidepoint(event.pos):
                reset_room()
                button_clicked = True

            if not button_clicked:
                selected_furniture = None
                for item in reversed(placed_furniture):
                    if get_item_rect(item).collidepoint(event.pos):
                        selected_furniture = item
                        drag_offset = (
                            event.pos[0] - item.x,
                            event.pos[1] - item.y
                        )
                        dragging = True
                        break

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            dragging = False

        if event.type == pygame.MOUSEMOTION and dragging and selected_furniture:
            prev_x, prev_y = selected_furniture.x, selected_furniture.y
            target_x = event.pos[0] - drag_offset[0]
            target_y = event.pos[1] - drag_offset[1]

            selected_furniture.x = target_x
            selected_furniture.y = target_y
            snap_to_walls(selected_furniture)
            if not validate_placement(selected_furniture, placed_furniture):
                # Try sliding along X only, then Y only, else restore last valid position
                selected_furniture.x, selected_furniture.y = target_x, prev_y
                snap_to_walls(selected_furniture)
                if not validate_placement(selected_furniture, placed_furniture):
                    selected_furniture.x, selected_furniture.y = prev_x, target_y
                    snap_to_walls(selected_furniture)
                    if not validate_placement(selected_furniture, placed_furniture):
                        selected_furniture.x, selected_furniture.y = prev_x, prev_y

    screen.fill(WHITE)
    screen.blit(scene, (-50, 0))

    for item in placed_furniture:
        draw_furniture_item(screen, item)

        if item is selected_furniture:
            item_rect = get_item_rect(item)
            pygame.draw.rect(screen, (255, 215, 0), item_rect, 3)
            for cx, cy in [item_rect.topleft, item_rect.topright,
                           item_rect.bottomleft, item_rect.bottomright]:
                pygame.draw.rect(screen, (255, 215, 0), (cx - 4, cy - 4, 8, 8))
    draw_ui()
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()