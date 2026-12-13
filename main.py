
import os
import json
import math
import random
import pygame

from heart import (
    create_heart,
    scanline_intervals,
    intersect_intervals,
    edge_distance
)

# ==================================================
# 1. SETTINGS
# ==================================================

WIDTH = 1080
HEIGHT = 1920
FPS = 120

HER_NAME = "AYUSHI"  # REPLACE WITH HER ACTUAL NAME

# IMPORTANT: Your exact folder structure
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

SONG_PATH = os.path.join(
    PROJECT_DIR,
    "song",
    "song.mp3"
)

FONT_DIR = os.path.join(PROJECT_DIR, "fonts")

FONT_CACHE_FILE = os.path.join(
    PROJECT_DIR,
    "font_faces_cache.json"
)

WHITE = (255, 255, 255)
RED = (190, 12, 45)
DARK_RED = (145, 5, 30)
LIGHT_RED = (255, 235, 239)

HEART_SCALE = 29

TARGET_WORDS = 500
FONT_POOL_SIZE = 500

INITIAL_SIZES = [19, 10, 21, 12, 13, 14]
BORDER_SIZES = [18, 9, 20, 11]
NORMAL_SIZES = [11, 13, 9, 15, 16, 14]
FILL_SIZES = [17, 8, 19, 10, 21]
CENTER_SIZES = [13, 18, 22, 27]

GAP_X = 0.25
GAP_Y = 0.25
CELL_SIZE = 20

BORDER_DEPTH = 45

BORDER_DURATION = 13.0
FILL_DURATION = 14.0
SONG_START_SECONDS = 120.0

# ==================================================
# 2. INITIALIZE PYGAME IMMEDIATELY
# ==================================================

pygame.init()

screen = pygame.display.set_mode(
    (WIDTH, HEIGHT)
)

pygame.display.set_caption(
    "A Little Surprise ❤️"
)

clock = pygame.time.Clock()
rng = random.Random()

CX = WIDTH // 2
CY = HEIGHT // 2

# Define colours BEFORE loading screen
# to prevent the previous WHITE NameError.
BG = WHITE

# ==================================================
# 3. LOADING SCREEN
# ==================================================

loading_font = pygame.font.SysFont(
    "arial", 39, bold=True
)

loading_small = pygame.font.SysFont(
    "arial", 20
)


def show_loading(message, progress=0.0):

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

    screen.fill(WHITE)

    title = loading_font.render(
        "A Little Surprise",
        True,
        RED
    )

    subtitle = loading_small.render(
        message,
        True,
        DARK_RED
    )

    screen.blit(
        title,
        title.get_rect(
            center=(CX, CY - 55)
        )
    )

    screen.blit(
        subtitle,
        subtitle.get_rect(
            center=(CX, CY + 10)
        )
    )

    bar_width = 360
    bar_height = 9

    bar_x = (WIDTH - bar_width) // 2
    bar_y = CY + 65

    pygame.draw.rect(
        screen,
        LIGHT_RED,
        (bar_x, bar_y, bar_width, bar_height),
        border_radius=5
    )

    pygame.draw.rect(
        screen,
        RED,
        (
            bar_x,
            bar_y,
            int(bar_width * max(0, min(1, progress))),
            bar_height
        ),
        border_radius=5
    )

    pygame.display.flip()
    pygame.event.pump()
    clock.tick(30)


# ==================================================
# 4. LOAD SONG FROM song/song.mp3
# ==================================================

SONG_READY = False


def load_song():

    global SONG_READY

    if not os.path.isfile(SONG_PATH):

        print("\nSONG NOT FOUND!")
        print("Expected location:", SONG_PATH)

        return

    try:

        if not pygame.mixer.get_init():
            pygame.mixer.init()

        pygame.mixer.music.load(SONG_PATH)

        pygame.mixer.music.set_volume(0.85)

        SONG_READY = True

        print("\nSong loaded successfully!")
        print("Location:", SONG_PATH)
        print("Start position: 02:00")

    except (pygame.error, OSError) as error:

        SONG_READY = False

        print("Song loading error:", error)


load_song()

# ==================================================
# 5. INTRO SCREEN
# ==================================================

question_font = pygame.font.SysFont(
    "arial", 58, bold=True
)

button_font = pygame.font.SysFont(
    "arial", 32, bold=True
)

small_font = pygame.font.SysFont(
    "arial", 22
)

yes_rect = pygame.Rect(
    0, 0, 210, 84
)

yes_rect.center = (
    CX - 125,
    CY + 170
)

no_rect = pygame.Rect(
    0, 0, 210, 84
)

no_position = pygame.Vector2(
    CX + 125,
    CY + 170
)

no_target = no_position.copy()

next_dodge_time = 0.0


def choose_no_target():

    mouse_x, mouse_y = pygame.mouse.get_pos()

    for _ in range(200):

        x = rng.randint(140, WIDTH - 140)
        y = rng.randint(650, HEIGHT - 350)

        candidate = pygame.Rect(
            0, 0, no_rect.width, no_rect.height
        )

        candidate.center = (x, y)

        if candidate.colliderect(
            yes_rect.inflate(70, 70)
        ):
            continue

        if math.hypot(
            x - mouse_x,
            y - mouse_y
        ) < 230:
            continue

        return pygame.Vector2(x, y)

    return pygame.Vector2(
        WIDTH - 150,
        HEIGHT - 400
    )


def draw_button(rect, label, filled, hovered=False):

    if filled:

        color = DARK_RED if hovered else RED

        pygame.draw.rect(
            screen,
            color,
            rect,
            border_radius=20
        )

        text_color = WHITE

    else:

        pygame.draw.rect(
            screen,
            LIGHT_RED,
            rect,
            border_radius=20
        )

        pygame.draw.rect(
            screen,
            RED,
            rect,
            width=3,
            border_radius=20
        )

        text_color = RED

    text = button_font.render(
        label,
        True,
        text_color
    )

    screen.blit(
        text,
        text.get_rect(center=rect.center)
    )


def draw_intro():

    screen.fill(WHITE)

    accent = small_font.render(
        "A LITTLE SURPRISE",
        True,
        DARK_RED
    )

    screen.blit(
        accent,
        accent.get_rect(
            center=(CX, CY - 190)
        )
    )

    line1 = question_font.render(
        "Wanna see what's",
        True,
        RED
    )

    line2 = question_font.render(
        "in my heart?",
        True,
        RED
    )

    screen.blit(
        line1,
        line1.get_rect(
            center=(CX, CY - 85)
        )
    )

    screen.blit(
        line2,
        line2.get_rect(
            center=(CX, CY - 5)
        )
    )

    mouse = pygame.mouse.get_pos()

    draw_button(
        yes_rect,
        "YES",
        True,
        yes_rect.collidepoint(mouse)
    )

    no_rect.center = (
        round(no_position.x),
        round(no_position.y)
    )

    draw_button(
        no_rect,
        "NO",
        False
    )

    pygame.display.flip()


# ==================================================
# 6. FONT DISCOVERY AND CACHE
# ==================================================

STYLES = [
    (False, False),
    (True, False),
    (False, True),
    (True, True)
]

BAD_FONT_WORDS = (
    "symbol", "wingdings", "webdings",
    "emoji", "marlett", "dingbat",
    "icon", "math", "stix", "music"
)


def validate_face(face):

    kind, source, bold, italic = face

    try:

        if kind == "file":

            if not os.path.isfile(source):
                return False

            font = pygame.font.Font(
                source,
                30
            )

            font.set_bold(bold)
            font.set_italic(italic)

        else:

            font = pygame.font.SysFont(
                source,
                30,
                bold=bold,
                italic=italic
            )

        metrics = font.metrics(HER_NAME)

        if metrics is None or len(metrics) != len(HER_NAME):
            return False

        return all(
            char == " " or metric is not None
            for char, metric in zip(HER_NAME, metrics)
        )

    except Exception:

        return False


def discover_font_faces():

    faces = []
    seen = set()

    # Try cached fonts first.
    if os.path.isfile(FONT_CACHE_FILE):

        try:

            show_loading(
                "Loading saved font collection...",
                0.18
            )

            with open(
                FONT_CACHE_FILE,
                "r",
                encoding="utf-8"
            ) as file:

                cached = json.load(file)

            for entry in cached:

                face = tuple(entry)

                if face in seen:
                    continue

                if validate_face(face):

                    faces.append(face)
                    seen.add(face)

                if len(faces) >= FONT_POOL_SIZE:
                    break

            if len(faces) >= TARGET_WORDS:

                print(
                    "Using cached font collection:",
                    len(faces)
                )

                return faces

        except Exception as error:

            print("Font cache refresh:", error)

    # Scan Windows and project font directories.
    folders = [
        FONT_DIR,
        r"C:\Windows\Fonts",
        os.path.expandvars(
            r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"
        )
    ]

    font_files = []

    for folder in folders:

        if not os.path.isdir(folder):
            continue

        for root, _, files in os.walk(folder):

            for filename in files:

                if filename.lower().endswith(
                    (".ttf", ".otf")
                ):

                    font_files.append(
                        os.path.join(root, filename)
                    )

    total_files = max(1, len(font_files))

    for index, path in enumerate(font_files):

        normalized = os.path.normcase(
            os.path.abspath(path)
        )

        for bold, italic in STYLES:

            face = (
                "file",
                normalized,
                bold,
                italic
            )

            if face in seen:
                continue

            if validate_face(face):

                faces.append(face)
                seen.add(face)

            if len(faces) >= FONT_POOL_SIZE:
                break

        if index % 30 == 0:

            progress = (
                0.20
                + 0.13 * index / total_files
            )

            show_loading(
                f"Discovering fonts... {len(faces)} found",
                progress
            )

        if len(faces) >= FONT_POOL_SIZE:
            break

    # Add system font families if required.
    if len(faces) < FONT_POOL_SIZE:

        families = sorted(
            set(pygame.font.get_fonts())
        )

        for index, family in enumerate(families):

            if any(
                bad in family.lower()
                for bad in BAD_FONT_WORDS
            ):
                continue

            for bold, italic in STYLES:

                face = (
                    "system",
                    family,
                    bold,
                    italic
                )

                if face in seen:
                    continue

                if validate_face(face):

                    faces.append(face)
                    seen.add(face)

                if len(faces) >= FONT_POOL_SIZE:
                    break

            if index % 15 == 0:

                show_loading(
                    f"Checking system fonts... {len(faces)} found",
                    0.34 + 0.12 * index / max(1, len(families))
                )

            if len(faces) >= FONT_POOL_SIZE:
                break

    if len(faces) < TARGET_WORDS:

        raise RuntimeError(
            f"Only {len(faces)} usable fonts were found. "
            "300 distinct font faces are required."
        )

    rng.shuffle(faces)

    with open(
        FONT_CACHE_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            faces,
            file
        )

    return faces


# ==================================================
# 7. WORD FONT RENDERING
# ==================================================

surface_cache = {}


def render_word(face_index, size):

    key = (
        face_index,
        size
    )

    if key in surface_cache:
        return surface_cache[key]

    kind, source, bold, italic = FONT_FACES[
        face_index
    ]

    try:

        if kind == "file":

            font = pygame.font.Font(
                source,
                size
            )

            font.set_bold(bold)
            font.set_italic(italic)

        else:

            font = pygame.font.SysFont(
                source,
                size,
                bold=bold,
                italic=italic
            )

        surface = font.render(
            HER_NAME,
            True,
            RED
        )

        surface_cache[key] = surface

        return surface

    except Exception:

        return None


# ==================================================
# 8. HEART GEOMETRY
# ==================================================

def build_geometry():

    show_loading(
        "Creating the heart...",
        0.48
    )

    polygon = create_heart(
        CX,
        CY,
        HEART_SCALE
    )

    min_y = math.floor(
        min(p[1] for p in polygon)
    )

    max_y = math.ceil(
        max(p[1] for p in polygon)
    )

    scan_cache = {
        y: scanline_intervals(polygon, y)
        for y in range(
            min_y - 35,
            max_y + 35
        )
    }

    return polygon, min_y, max_y, scan_cache


def valid_ranges(
    scan_cache,
    center_y,
    width,
    height
):

    sample_y = [
        round(center_y - height / 2 - GAP_Y),
        round(center_y),
        round(center_y + height / 2 + GAP_Y)
    ]

    intervals = scan_cache.get(
        sample_y[0],
        []
    )

    for y in sample_y[1:]:

        intervals = intersect_intervals(
            intervals,
            scan_cache.get(y, [])
        )

        if not intervals:
            return []

    half_width = width / 2 + GAP_X

    return [
        (left + half_width, right - half_width)
        for left, right in intervals
        if right - left > 2 * half_width
    ]


# ==================================================
# 9. SPATIAL COLLISION SYSTEM
# ==================================================

def build_word_placements(
    polygon,
    min_y,
    max_y,
    scan_cache
):

    spatial_grid = {}
    occupied = []
    placements = []

    used_fonts = set()

    def get_cells(rect):

        left, top, right, bottom = rect

        for gx in range(
            math.floor((left - GAP_X) / CELL_SIZE),
            math.floor((right + GAP_X) / CELL_SIZE) + 1
        ):

            for gy in range(
                math.floor((top - GAP_Y) / CELL_SIZE),
                math.floor((bottom + GAP_Y) / CELL_SIZE) + 1
            ):

                yield gx, gy

    def collides(bounds):

        left, top, right, bottom = bounds

        nearby = set()

        for cell in get_cells(bounds):

            nearby.update(
                spatial_grid.get(cell, [])
            )

        for index in nearby:

            old = occupied[index]

            separated = (
                right + GAP_X <= old[0]
                or left >= old[2] + GAP_X
                or bottom + GAP_Y <= old[1]
                or top >= old[3] + GAP_Y
            )

            if not separated:
                return True

        return False

    def place(face_index, surface, x, y, category):

        if face_index in used_fonts:
            return False

        ranges = valid_ranges(
            scan_cache,
            y,
            surface.get_width(),
            surface.get_height()
        )

        if not any(
            left <= x <= right
            for left, right in ranges
        ):
            return False

        rect = surface.get_rect(
            center=(round(x), round(y))
        )

        bounds = (
            rect.left,
            rect.top,
            rect.right,
            rect.bottom
        )

        if collides(bounds):
            return False

        index = len(occupied)

        occupied.append(bounds)

        for cell in get_cells(bounds):

            spatial_grid.setdefault(
                cell,
                []
            ).append(index)

        placements.append({
            "surface": surface,
            "rect": rect,
            "x": rect.centerx,
            "y": rect.centery,
            "category": category,
            "font_face_index": face_index
        })

        used_fonts.add(face_index)

        return True

    # ----------------------------------------------
    # THREE CENTRE WORDS
    # ----------------------------------------------

    show_loading(
        "Placing special words...",
        0.51
    )

    for face_index, size, offset in zip(
        range(3),
        CENTER_SIZES,
        [-25, 0, 25]
    ):

        surface = render_word(
            face_index,
            size
        )

        if surface is None:
            continue

        place(
            face_index,
            surface,
            CX,
            CY + offset,
            "center"
        )

    # ----------------------------------------------
    # RANDOM 2D WORD PACKING
    # ----------------------------------------------

    faces = list(range(len(FONT_FACES)))

    rng.shuffle(faces)

    attempts_per_font = 70

    for face_number, face_index in enumerate(faces):

        if len(placements) >= TARGET_WORDS:
            break

        if face_index in used_fonts:
            continue

        success = False

        for attempt in range(attempts_per_font):

            y = rng.uniform(
                min_y + 12,
                max_y - 12
            )

            intervals = scan_cache.get(
                round(y),
                []
            )

            if not intervals:
                continue

            left, right = rng.choices(
                intervals,
                weights=[
                    max(1, b - a)
                    for a, b in intervals
                ],
                k=1
            )[0]

            probe_x = rng.uniform(
                left + 5,
                right - 5
            )

            clearance = min(
                probe_x - left,
                right - probe_x,
                y - min_y,
                max_y - y
            )

            if clearance < BORDER_DEPTH:

                sizes = BORDER_SIZES + [7]

                category = "border"

            else:

                sizes = NORMAL_SIZES + FILL_SIZES

                category = "normal"

            rng.shuffle(sizes)

            for size in sizes:

                surface = render_word(
                    face_index,
                    size
                )

                if surface is None:
                    continue

                ranges = valid_ranges(
                    scan_cache,
                    y,
                    surface.get_width(),
                    surface.get_height()
                )

                if not ranges:
                    continue

                for range_left, range_right in ranges:

                    x_options = [
                        max(
                            range_left,
                            min(probe_x, range_right)
                        ),
                        (range_left + range_right) / 2,
                        rng.uniform(range_left, range_right)
                    ]

                    rng.shuffle(x_options)

                    for x in x_options:

                        if place(
                            face_index,
                            surface,
                            x,
                            y,
                            category
                        ):

                            success = True
                            break

                    if success:
                        break

                if success:
                    break

            if success:
                break

        if face_number % 8 == 0:

            progress = (
                0.53
                + 0.42 * len(placements) / TARGET_WORDS
            )

            show_loading(
                f"Building heart... {len(placements)}/{TARGET_WORDS}",
                progress
            )

    # ----------------------------------------------
    # PRINT ACTUAL WORD COUNT
    # ----------------------------------------------

    print("\n================================")
    print("HEART GENERATION")
    print("================================")

    print("Total words:", len(placements))

    print(
        "Unique font faces:",
        len(used_fonts)
    )

    print("Target:", TARGET_WORDS)

    print("================================\n")

    return placements


# ==================================================
# 10. PREPARE COMPLETE HEART
# ==================================================

def prepare_heart():

    global FONT_FACES

    show_loading(
        "Preparing your surprise...",
        0.12
    )

    FONT_FACES = discover_font_faces()

    print(
        "Font options available:",
        len(FONT_FACES)
    )

    polygon, min_y, max_y, scan_cache = build_geometry()

    placements = build_word_placements(
        polygon,
        min_y,
        max_y,
        scan_cache
    )

    border_words = []
    inside_words = []

    short_polygon = polygon[::4]

    for item in placements:

        distance = edge_distance(
            item["x"],
            item["y"],
            short_polygon
        )

        if distance <= BORDER_DEPTH:
            border_words.append(item)

        else:
            inside_words.append(item)

    # Outline order
    border_words.sort(
        key=lambda item: math.atan2(
            item["y"] - CY,
            item["x"] - CX
        )
    )

    # Inside-out reveal
    inside_words.sort(
        key=lambda item: (
            (item["x"] - CX) ** 2
            + (item["y"] - CY) ** 2
        )
    )

    show_loading(
        "Your heart is ready...",
        1.0
    )

    return border_words, inside_words


# ==================================================
# 11. APPLICATION STATES
# ==================================================

STATE_INTRO = "intro"
STATE_ANIMATION = "animation"

state = STATE_INTRO

border_words = []
inside_words = []

animation_start = 0

# ==================================================
# 12. START REVEAL AND SONG TOGETHER
# ==================================================

def start_reveal():

    global state
    global animation_start
    global border_words
    global inside_words

    state = "loading"

    # Prepare words while showing a loading screen.
    border_words, inside_words = prepare_heart()

    # Start music immediately before animation.
    if SONG_READY:

        try:

            pygame.mixer.music.stop()

            pygame.mixer.music.play(
                loops=0,
                start=SONG_START_SECONDS
            )

            print("Song started at 02:00.")

        except pygame.error as error:

            print("Song seeking error:", error)

    else:

        print(
            "Song unavailable. Running animation silently."
        )

    animation_start = pygame.time.get_ticks()

    state = STATE_ANIMATION


# ==================================================
# 13. MAIN LOOP
# ==================================================

running = True

previous_frame = pygame.time.get_ticks()

while running:

    now = pygame.time.get_ticks()

    dt = min(
        (now - previous_frame) / 1000,
        0.05
    )

    previous_frame = now

    # ----------------------------------------------
    # EVENTS
    # ----------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                if state == STATE_ANIMATION:

                    pygame.mixer.music.stop()

                    state = STATE_INTRO

            if event.key == pygame.K_r:

                if state == STATE_ANIMATION:

                    start_reveal()

        if (
            state == STATE_INTRO
            and event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
        ):

            if yes_rect.collidepoint(event.pos):

                start_reveal()

    # ----------------------------------------------
    # INTRO
    # ----------------------------------------------

    if state == STATE_INTRO:

        current_time = now / 1000

        mouse_pos = pygame.mouse.get_pos()

        if (
            no_rect.inflate(100, 75).collidepoint(mouse_pos)
            and current_time >= next_dodge_time
        ):

            no_target = choose_no_target()

            next_dodge_time = current_time + 0.30

        # Smooth NO button slide
        difference = no_target - no_position

        no_position += difference * min(
            1.0,
            dt * 9.0
        )

        no_rect.center = (
            round(no_position.x),
            round(no_position.y)
        )

        draw_intro()

    # ----------------------------------------------
    # HEART ANIMATION
    # ----------------------------------------------

    elif state == STATE_ANIMATION:

        elapsed = (
            pygame.time.get_ticks()
            - animation_start
        ) / 1000

        screen.fill(WHITE)

        # OUTLINE
        border_progress = min(
            1.0,
            elapsed / BORDER_DURATION
        )

        border_count = int(
            len(border_words) * border_progress
        )

        for item in border_words[:border_count]:

            screen.blit(
                item["surface"],
                item["rect"]
            )

        # INTERIOR
        if elapsed >= BORDER_DURATION:

            fill_progress = min(
                1.0,
                (elapsed - BORDER_DURATION)
                / FILL_DURATION
            )

            fill_count = int(
                len(inside_words) * fill_progress
            )

            for item in inside_words[:fill_count]:

                screen.blit(
                    item["surface"],
                    item["rect"]
                )

        pygame.display.flip()

    clock.tick(FPS)


# ==================================================
# CLEANUP
# ==================================================

pygame.mixer.music.stop()

pygame.quit()
