"""Snake mechanics extended from the supplied Practice 10–11 source."""
import math
import random
from array import array

import pygame

from config import (
    ARENA_HEIGHT, ARENA_WIDTH, ARENA_X, ARENA_Y, BASE_FPS, CELL_SIZE,
    FPS_STEP, FOOD_TYPES, GRID_COLUMNS, GRID_ROWS, ITEM_LIFETIME_MS,
    POINTS_PER_LEVEL, POWER_DURATION_MS, WINDOW_HEIGHT, WINDOW_WIDTH,
)

BLACK = (8, 12, 18)
WHITE = (245, 246, 240)
WALL_COLOR = (105, 115, 126)
ARENA_COLOR = (19, 28, 36)
DARK_RED = (115, 20, 34)
POWER_COLORS = {"Speed boost": (70, 190, 245), "Slow motion": (185, 115, 240), "Shield": (255, 210, 70)}
POWER_LABELS = {"Speed boost": "S", "Slow motion": "L", "Shield": "H"}
DIR_KEYS = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}


class SnakeGame:
    def __init__(self, username, settings, personal_best=None):
        self.username = username
        self.settings = settings
        self.personal_best = personal_best
        self.reset()
        self.sounds = self._make_sounds()

    def reset(self):
        self.snake = [(GRID_COLUMNS // 2, GRID_ROWS // 2)]
        self.direction = (1, 0)
        self.pending_direction = self.direction
        self.score = 0
        self.level = 1
        self.level_reached = 1
        self.fps = BASE_FPS
        self.grow = 0
        self.alive = True
        self.blocked_by_shield = False
        self.message = ""
        self.message_until = 0
        self.obstacles = set()
        self.power_food = None
        self.poison = None
        self.active_power = None
        self.power_until = 0
        now = pygame.time.get_ticks()
        self.last_move = now
        self.food = self._spawn_food(now)
        self.next_poison_at = now + random.randint(7000, 13000)
        self.next_power_at = now + random.randint(8000, 14000)

    def _make_sounds(self):
        if not self.settings.get("sound", True) or not pygame.mixer.get_init():
            return {}
        rate = 22050
        result = {}
        for name, frequency in (("eat", 660), ("power", 880), ("crash", 170)):
            samples = array("h", (int(4500 * math.sin(2 * math.pi * frequency * i / rate))
                                   for i in range(rate // 12)))
            try:
                result[name] = pygame.mixer.Sound(buffer=samples.tobytes())
            except pygame.error:
                return {}
        return result

    def _play(self, name):
        if self.settings.get("sound", True) and name in self.sounds:
            self.sounds[name].play()

    @staticmethod
    def _inside(pos):
        x, y = pos
        return 0 < x < GRID_COLUMNS - 1 and 0 < y < GRID_ROWS - 1

    def _occupied(self):
        occupied = set(self.snake) | self.obstacles
        if self.food:
            occupied.add(self.food["pos"])
        if self.poison:
            occupied.add(self.poison["pos"])
        if self.power_food:
            occupied.add(self.power_food["pos"])
        return occupied

    def _spawn_food(self, now):
        occupied = set(self.snake) | self.obstacles
        if self.poison:
            occupied.add(self.poison["pos"])
        if self.power_food:
            occupied.add(self.power_food["pos"])
        available = [(x, y) for x in range(1, GRID_COLUMNS - 1)
                     for y in range(1, GRID_ROWS - 1) if (x, y) not in occupied]
        if not available:
            return None
        kind = random.choices(FOOD_TYPES, weights=[food["chance"] for food in FOOD_TYPES])[0]
        return {"pos": random.choice(available), "weight": kind["weight"],
                "color": kind["color"], "life": kind["life"], "born": now}

    def _spawn_poison(self, now):
        occupied = self._occupied()
        available = [(x, y) for x in range(1, GRID_COLUMNS - 1)
                     for y in range(1, GRID_ROWS - 1) if (x, y) not in occupied]
        if available:
            self.poison = {"pos": random.choice(available), "born": now,
                           "life": ITEM_LIFETIME_MS}

    def _spawn_power(self, now):
        occupied = self._occupied()
        available = [(x, y) for x in range(1, GRID_COLUMNS - 1)
                     for y in range(1, GRID_ROWS - 1) if (x, y) not in occupied]
        if available:
            self.power_food = {"pos": random.choice(available),
                               "kind": random.choice(tuple(POWER_COLORS)),
                               "born": now}

    def _generate_obstacles(self):
        head = self.snake[0]
        forbidden = set(self.snake)
        if self.food:
            forbidden.add(self.food["pos"])
        if self.poison:
            forbidden.add(self.poison["pos"])
        if self.power_food:
            forbidden.add(self.power_food["pos"])
        # Keep a clear radius around the snake so newly placed blocks cannot box it in.
        candidates = [(x, y) for x in range(2, GRID_COLUMNS - 2)
                      for y in range(2, GRID_ROWS - 2)
                      if (x, y) not in forbidden and
                      abs(x - head[0]) + abs(y - head[1]) > 4]
        target_count = min(4 + (self.level - 3) * 2, 22)
        for _ in range(100):
            proposed = set(random.sample(candidates, min(target_count, len(candidates))))
            free_neighbors = sum((head[0] + dx, head[1] + dy) not in proposed and
                                 self._inside((head[0] + dx, head[1] + dy))
                                 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if free_neighbors < 2:
                continue
            if self._reachable_count(head, proposed) >= 100:
                self.obstacles = proposed
                return
        # Sparse fallback preserves open space even if randomized layouts were rejected.
        self.obstacles = set()

    def _reachable_count(self, start, blocks):
        seen = {start}
        stack = [start]
        while stack:
            x, y = stack.pop()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nxt = (x + dx, y + dy)
                if self._inside(nxt) and nxt not in blocks and nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return len(seen)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "menu"
            if event.key in DIR_KEYS:
                self._request_direction(DIR_KEYS[event.key])
        return None

    def _request_direction(self, direction):
        if self.blocked_by_shield:
            head = self.snake[0]
            target = (head[0] + direction[0], head[1] + direction[1])
            body = set(self.snake[:-1])
            if (self._inside(target) and target not in self.obstacles and target not in body):
                self.pending_direction = direction
                self.direction = direction
                self.blocked_by_shield = False
                self.message = "SHIELD USED — SAFE TURN"
            return
        if direction != (-self.direction[0], -self.direction[1]):
            self.pending_direction = direction

    def _collision(self, target, growing):
        x, y = target
        hit_border = x <= 0 or x >= GRID_COLUMNS - 1 or y <= 0 or y >= GRID_ROWS - 1
        body = self.snake if growing else self.snake[:-1]
        return hit_border or target in body

    def _hit(self):
        if self.active_power == "Shield":
            self.active_power = None
            self.power_until = 0
            self.blocked_by_shield = True
            self.message = "SHIELD BLOCKED COLLISION — TURN!"
            self.message_until = pygame.time.get_ticks() + 2500
            self._play("power")
            return
        self.alive = False
        self.message = "GAME OVER"
        self._play("crash")

    def _collect_power(self, item, now):
        self.active_power = item["kind"]
        self.power_until = (now + POWER_DURATION_MS
                            if item["kind"] != "Shield" else 0)
        self.message = item["kind"].upper() + " ACTIVATED"
        self.message_until = now + 2000
        self._play("power")

    def _current_interval(self, now):
        interval = max(75, int(1000 / self.fps))
        if self.active_power == "Speed boost" and now < self.power_until:
            interval = max(45, int(interval * 0.62))
        elif self.active_power == "Slow motion" and now < self.power_until:
            interval = int(interval * 1.55)
        return interval

    def update(self):
        now = pygame.time.get_ticks()
        if not self.alive:
            return

        if self.active_power in ("Speed boost", "Slow motion") and now >= self.power_until:
            self.active_power = None
            self.message = "POWER-UP ENDED"
            self.message_until = now + 1300
        if self.food and now - self.food["born"] >= self.food["life"]:
            self.food = self._spawn_food(now)
        if self.poison and now - self.poison["born"] >= self.poison["life"]:
            self.poison = None
        if self.power_food and now - self.power_food["born"] >= ITEM_LIFETIME_MS:
            self.power_food = None

        if self.poison is None and now >= self.next_poison_at:
            if random.random() < 0.4:
                self._spawn_poison(now)
            self.next_poison_at = now + random.randint(8000, 15000)
        if (self.power_food is None and self.active_power is None and
                now >= self.next_power_at):
            self._spawn_power(now)
            self.next_power_at = now + random.randint(9000, 15000)

        if self.food is None:
            self.food = self._spawn_food(now)
        if self.blocked_by_shield:
            return
        if now - self.last_move < self._current_interval(now):
            return
        self.last_move = now
        self.direction = self.pending_direction
        dx, dy = self.direction
        hx, hy = self.snake[0]
        head = (hx + dx, hy + dy)
        eats_food = self.food is not None and head == self.food["pos"]
        will_grow = self.grow > 0 or (eats_food and self.food["weight"] > 1)
        if self._collision(head, will_grow):
            self._hit()
            return
        if head in self.obstacles:
            self.alive = False
            self.message = "OBSTACLE HIT"
            self._play("crash")
            return

        self.snake.insert(0, head)
        if eats_food:
            kind = self.food
            self.score += kind["weight"]
            self.grow += kind["weight"] - 1
            self.food = self._spawn_food(now)
            new_level = 1 + self.score // POINTS_PER_LEVEL
            if new_level != self.level:
                self.level = new_level
                self.level_reached = new_level
                self.fps = BASE_FPS + (self.level - 1) * FPS_STEP
                if self.level >= 3:
                    self._generate_obstacles()
                self.message = f"LEVEL {self.level}!"
                self.message_until = now + 1800
            self._play("eat")
        elif self.grow > 0:
            self.grow -= 1
        else:
            self.snake.pop()

        if self.poison and head == self.poison["pos"]:
            self.poison = None
            self.grow = 0
            if len(self.snake) - 2 <= 1:
                self.alive = False
                self.message = "POISON — SNAKE TOO SHORT!"
                self._play("crash")
                return
            self.snake = self.snake[:-2]
            self.message = "POISON! -2 SEGMENTS"
            self.message_until = now + 1800

        if self.power_food and head == self.power_food["pos"]:
            item = self.power_food
            self.power_food = None
            self._collect_power(item, now)

    def draw(self, screen):
        screen.fill(BLACK)
        arena = pygame.Rect(ARENA_X, ARENA_Y, ARENA_WIDTH, ARENA_HEIGHT)
        pygame.draw.rect(screen, ARENA_COLOR, arena)

        for x in range(GRID_COLUMNS):
            for y in range(GRID_ROWS):
                if x in (0, GRID_COLUMNS - 1) or y in (0, GRID_ROWS - 1):
                    pygame.draw.rect(screen, WALL_COLOR,
                                     (ARENA_X + x * CELL_SIZE, ARENA_Y + y * CELL_SIZE,
                                      CELL_SIZE, CELL_SIZE))
        if self.settings.get("grid_overlay", True):
            grid_color = (31, 43, 52)
            for x in range(GRID_COLUMNS + 1):
                px = ARENA_X + x * CELL_SIZE
                pygame.draw.line(screen, grid_color, (px, ARENA_Y), (px, ARENA_Y + ARENA_HEIGHT))
            for y in range(GRID_ROWS + 1):
                py = ARENA_Y + y * CELL_SIZE
                pygame.draw.line(screen, grid_color, (ARENA_X, py), (ARENA_X + ARENA_WIDTH, py))

        for x, y in self.obstacles:
            rect = self._cell_rect((x, y))
            pygame.draw.rect(screen, (125, 93, 67), rect, border_radius=3)
            pygame.draw.rect(screen, (194, 151, 103), rect, 2, border_radius=3)

        if self.food:
            x, y = self.food["pos"]
            rect = self._cell_rect((x, y))
            pygame.draw.rect(screen, self.food["color"], rect.inflate(-3, -3), border_radius=5)
            label = pygame.font.SysFont("Verdana", 11, bold=True).render(
                str(self.food["weight"]), True, WHITE)
            screen.blit(label, label.get_rect(center=rect.center))
            remaining = max(0, 1 - (pygame.time.get_ticks() - self.food["born"]) / self.food["life"])
            pygame.draw.rect(screen, WHITE, (rect.x, rect.y - 4, int(CELL_SIZE * remaining), 3))

        if self.poison:
            rect = self._cell_rect(self.poison["pos"])
            pygame.draw.circle(screen, DARK_RED, rect.center, CELL_SIZE // 2 - 2)
            pygame.draw.circle(screen, (230, 70, 74), rect.center, CELL_SIZE // 2 - 2, 2)
            label = pygame.font.SysFont("Verdana", 10, bold=True).render("P", True, WHITE)
            screen.blit(label, label.get_rect(center=rect.center))

        if self.power_food:
            rect = self._cell_rect(self.power_food["pos"])
            color = POWER_COLORS[self.power_food["kind"]]
            pygame.draw.circle(screen, color, rect.center, CELL_SIZE // 2 - 2)
            label = pygame.font.SysFont("Verdana", 10, bold=True).render(
                POWER_LABELS[self.power_food["kind"]], True, BLACK)
            screen.blit(label, label.get_rect(center=rect.center))

        color = tuple(self.settings.get("snake_color", [70, 210, 130]))
        for index, cell in enumerate(self.snake):
            rect = self._cell_rect(cell).inflate(-2, -2)
            segment_color = tuple(min(255, channel + 28) for channel in color) if index == 0 else color
            pygame.draw.rect(screen, segment_color, rect, border_radius=4)
            pygame.draw.rect(screen, BLACK, rect, 1, border_radius=4)

        font = pygame.font.SysFont("Verdana", 18)
        small = pygame.font.SysFont("Verdana", 13)
        screen.blit(font.render(f"{self.username}   Score: {self.score}   Level: {self.level}",
                                True, WHITE), (ARENA_X, 17))
        best_text = "—" if self.personal_best is None else str(self.personal_best)
        screen.blit(small.render(f"Personal best: {best_text}", True, (255, 218, 105)),
                    (ARENA_X, 47))

        power_text = "Power-up: none"
        if self.active_power:
            if self.active_power == "Shield":
                power_text = "Power-up: Shield (until used)"
            else:
                seconds = max(0, self.power_until - pygame.time.get_ticks()) / 1000
                power_text = f"Power-up: {self.active_power} {seconds:.1f}s"
        screen.blit(small.render(power_text, True, (120, 210, 245)), (ARENA_X + 360, 47))
        help_line = "Arrows / WASD: move    ESC: menu"
        screen.blit(small.render(help_line, True, (170, 180, 190)), (ARENA_X, ARENA_Y + ARENA_HEIGHT + 12))

        now = pygame.time.get_ticks()
        if self.message and (self.message_until == 0 or now < self.message_until):
            banner = pygame.font.SysFont("Verdana", 17, bold=True).render(self.message, True, (255, 226, 120))
            screen.blit(banner, banner.get_rect(center=(WINDOW_WIDTH // 2, ARENA_Y - 13)))
        if not self.alive:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            title = pygame.font.SysFont("Verdana", 40, bold=True).render("GAME OVER", True, (255, 95, 95))
            screen.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)))

    @staticmethod
    def _cell_rect(pos):
        x, y = pos
        return pygame.Rect(ARENA_X + x * CELL_SIZE, ARENA_Y + y * CELL_SIZE,
                           CELL_SIZE, CELL_SIZE)