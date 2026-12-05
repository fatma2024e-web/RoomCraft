# Window settings
WIDTH = 1000
HEIGHT = 700
TITLE = "RoomCraft - Room Design"

# Colors (RGB)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
WALL_BACK = (238, 229, 216)  # حائط خلفي كريمي
WALL_SIDE = (205, 190, 172)  # حائط جانبي بيج أغمق
GRID_COLOR = (150, 125, 100) # خطوط الأرضية
BACKGROUND = WHITE

FLOOR_COLORS = {
    1: (190, 145, 100),  # خشبي دافئ
    2: (160, 155, 145),  # رمادي دافئ
    3: (225, 215, 195)   # بيج فاتح
}
FLOOR_NAMES = {1: "Wooden", 2: "Gray", 3: "Light"}

DEFAULT_FLOOR = 1

# ---- Room geometry (oblique view: depth goes up and to the right) ----
X_LEFT, X_RIGHT = 250, 700   # front edge of the floor (left / right)
Y_FRONT = 480                # y of the front edge of the floor
DEPTH_X = 150                # how far the back goes to the right
DEPTH_Y = 200                # how far the back goes up   (bigger = more "from above")
WALL_H = 160                # wall height on screen       (smaller = more "from above")

Y_BACK = Y_FRONT - DEPTH_Y

BACK_WALL = [(300, 130), (800, 130), (800, 350), (300, 350)]

SIDE_WALL = [(200, 170), (300, 130), (300, 350), (200, 490)]

RIGHT_WALL = [(800, 130), (900, 170), (900, 490), (800, 350)]

FLOOR = [(200, 490), (900, 490), (800, 350), (300, 350)]

FLOOR_SEED = (550, 410)

OUTLINE_THICKNESS = 2

# A point that is surely inside the floor (start point for Flood Fill)
FLOOR_SEED = (550, 390)

# Grid density on the floor
GRID_ROWS = 9
GRID_COLS = 10