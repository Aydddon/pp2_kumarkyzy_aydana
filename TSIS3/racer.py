import math
import random
from array import array

import pygame

WIDTH, HEIGHT = 400, 600
ROAD = pygame.Rect(40, 0, 320, HEIGHT)
LANES = (93, 200, 307)
BLACK = (20, 22, 27)
WHITE = (245, 245, 240)
COIN_TYPES = (
    {"weight": 1, "radius": 10, "color": (205, 127, 50), "chance": 60},
    {"weight": 2, "radius": 13, "color": (192, 192, 192), "chance": 30},
    {"weight": 3, "radius": 16, "color": (255, 215, 0), "chance": 10},
)
CAR_COLORS = {"blue": (40, 115, 235), "red": (225, 65, 55),
              "green": (55, 175, 100), "yellow": (240, 190, 45)}
DIFFICULTY = {
    "Easy": {"finish": 9000, "traffic": 2.4, "obstacle": 3.1, "speed": 240},
    "Normal": {"finish": 12000, "traffic": 1.8, "obstacle": 2.5, "speed": 300},
    "Hard": {"finish": 15000, "traffic": 1.35, "obstacle": 1.9, "speed": 360},
}


def car_surface(color, enemy=False):
    surface = pygame.Surface((46, 76), pygame.SRCALPHA)
    body = (210, 55, 48) if enemy else color
    pygame.draw.rect(surface, (25, 25, 28), (1, 12, 9, 18), border_radius=3)
    pygame.draw.rect(surface, (25, 25, 28), (36, 12, 9, 18), border_radius=3)
    pygame.draw.rect(surface, (25, 25, 28), (1, 47, 9, 18), border_radius=3)
    pygame.draw.rect(surface, (25, 25, 28), (36, 47, 9, 18), border_radius=3)
    pygame.draw.rect(surface, body, (7, 2, 32, 72), border_radius=9)
    pygame.draw.rect(surface, (135, 205, 225), (12, 15, 22, 17), border_radius=5)
    pygame.draw.rect(surface, (65, 95, 115), (12, 44, 22, 13), border_radius=4)
    pygame.draw.rect(surface, (255, 245, 190), (10, 3, 7, 4), border_radius=2)
    pygame.draw.rect(surface, (255, 245, 190), (29, 3, 7, 4), border_radius=2)
    return surface


class Player(pygame.sprite.Sprite):
    def __init__(self, color):
        super().__init__()
        self.image = car_surface(color)
        self.rect = self.image.get_rect(midbottom=(200, 570))
        self.x = float(self.rect.x)

    def move(self, dt, keys):
        direction = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(
            keys[pygame.K_LEFT] or keys[pygame.K_a])
        self.x += direction * 270 * dt
        self.rect.x = round(self.x)
        self.rect.left = max(ROAD.left + 3, self.rect.left)
        self.rect.right = min(ROAD.right - 3, self.rect.right)
        self.x = float(self.rect.x)


class Falling(pygame.sprite.Sprite):
    def __init__(self, x, y=-60, speed=0):
        super().__init__()
        self.rect = pygame.Rect(x - 18, y, 36, 36)
        self.speed = speed

    def move(self, dt, world_speed):
        self.rect.y += round((world_speed + self.speed) * dt)
        if self.rect.top > HEIGHT + 20:
            self.kill()


class Traffic(Falling):
    def __init__(self, x, speed):
        super().__init__(x, -90, speed)
        self.image = car_surface((210, 55, 48), enemy=True)
        self.rect = self.image.get_rect(midtop=(x, -90))


class Coin(Falling):
    """Practice 11 weighted coins: 60/30/10 chance and values 1/2/3."""
    def __init__(self, x):
        kind = random.choices(COIN_TYPES, weights=[item["chance"] for item in COIN_TYPES])[0]
        self.weight = kind["weight"]
        radius = kind["radius"]
        super().__init__(x, -radius * 2)
        self.image = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, kind["color"], (radius, radius), radius)
        pygame.draw.circle(self.image, BLACK, (radius, radius), radius, 2)
        font = pygame.font.SysFont("Verdana", 11, bold=True)
        self.image.blit(font.render(str(self.weight), True, BLACK), (radius - 3, radius - 7))
        self.rect = self.image.get_rect(midtop=(x, -radius * 2))


class Obstacle(Falling):
    def __init__(self, x, kind="barrier", moving=False):
        super().__init__(x, -42)
        self.kind, self.moving = kind, moving
        self.x = float(x)
        self.direction = random.choice((-1, 1))
        if kind == "oil":
            self.image = pygame.Surface((56, 34), pygame.SRCALPHA)
            pygame.draw.ellipse(self.image, (28, 31, 38), (0, 0, 56, 34))
            pygame.draw.ellipse(self.image, (74, 84, 101), (12, 8, 22, 7))
        elif kind == "bump":
            self.image = pygame.Surface((66, 20), pygame.SRCALPHA)
            pygame.draw.rect(self.image, (240, 180, 45), (0, 0, 66, 20), border_radius=7)
            for x0 in range(4, 66, 16):
                pygame.draw.line(self.image, BLACK, (x0, 3), (x0 + 7, 17), 3)
        else:
            self.image = pygame.Surface((58, 38), pygame.SRCALPHA)
            pygame.draw.rect(self.image, (235, 125, 38), (0, 0, 58, 38), border_radius=5)
            pygame.draw.rect(self.image, WHITE, (6, 5, 46, 6), border_radius=2)
            pygame.draw.rect(self.image, WHITE, (6, 27, 46, 6), border_radius=2)
        self.rect = self.image.get_rect(center=(x, -30))

    def move(self, dt, world_speed):
        super().move(dt, world_speed)
        if self.moving and self.alive():
            self.x += self.direction * 48 * dt
            if self.x < LANES[0] or self.x > LANES[-1]:
                self.direction *= -1
            self.rect.centerx = round(self.x)


class PowerUp(Falling):
    COLORS = {"Nitro": (50, 190, 245), "Shield": (90, 220, 150), "Repair": (245, 90, 100)}
    LETTERS = {"Nitro": "N", "Shield": "S", "Repair": "+"}

    def __init__(self, x, kind):
        super().__init__(x, -44)
        self.kind = kind
        self.image = pygame.Surface((38, 38), pygame.SRCALPHA)
        pygame.draw.circle(self.image, self.COLORS[kind], (19, 19), 18)
        pygame.draw.circle(self.image, WHITE, (19, 19), 18, 2)
        font = pygame.font.SysFont("Verdana", 18, bold=True)
        label = font.render(self.LETTERS[kind], True, BLACK)
        self.image.blit(label, label.get_rect(center=(19, 19)))
        self.rect = self.image.get_rect(midtop=(x, -42))
        self.age = 0.0

    def move(self, dt, world_speed):
        self.age += dt
        super().move(dt, world_speed)
        if self.age > 8:
            self.kill()


class GameSession:
    def __init__(self, player_name, settings):
        self.name = player_name
        self.settings = settings
        self.config = DIFFICULTY.get(settings.get("difficulty"), DIFFICULTY["Normal"])
        self.player = Player(CAR_COLORS.get(settings.get("car_color"), CAR_COLORS["blue"]))
        self.traffic = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        self.obstacles = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.world_distance = 0.0
        self.coins_value = 0
        self.passed_traffic = 0
        self.speed = float(self.config["speed"])
        self.next_speedup = 5
        self.lives = 2
        self.max_lives = 2
        self.active_power = None
        self.power_time = 0.0
        self.repair_bonus = 0
        self.nitro_bonus = 0
        self.finished = False
        self.finish_distance = float(self.config["finish"])
        self.coin_timer = 1.2
        self.traffic_timer = 1.3
        self.obstacle_timer = 2.2
        self.power_timer = 7.0
        self.event_timer = 9.0
        self.road_offset = 0.0
        self.event_text = ""
        self.event_time = 0.0
        self.last_hit = 0.0
        self.sound = self._make_beep() if settings.get("sound", True) else None

    @staticmethod
    def _make_beep():
        if not pygame.mixer.get_init():
            return None
        sample_rate = 22050
        samples = array("h", (int(5000 * math.sin(2 * math.pi * 240 * i / sample_rate))
                               for i in range(sample_rate // 7)))
        try:
            return pygame.mixer.Sound(buffer=samples.tobytes())
        except pygame.error:
            return None

    def handle_event(self, event):
        pass

    def _safe_lane(self):
        choices = list(LANES)
        random.shuffle(choices)
        for x in choices:
            candidate = pygame.Rect(x - 30, -105, 60, 100)
            if any(candidate.colliderect(item.rect) for group in
                   (self.traffic, self.obstacles, self.coins, self.powerups) for item in group):
                continue
            if abs(x - self.player.rect.centerx) < 56:
                continue
            return x
        return None

    def _spawn_traffic(self):
        x = self._safe_lane()
        if x is not None:
            self.traffic.add(Traffic(x, random.uniform(20, 80) + self.speed * 0.15))

    def _spawn_obstacle(self, event=False):
        x = self._safe_lane()
        if x is not None:
            kind = random.choice(("barrier", "barrier", "oil", "bump"))
            self.obstacles.add(Obstacle(x, kind, moving=event and kind == "barrier"))

    def _activate_power(self, item):
        if item.kind == "Repair":
            if self.lives < self.max_lives:
                self.lives += 1
                self.repair_bonus += 40
                self.event_text = "REPAIR: CRASH RESTORED"
            else:
                nearest = min(self.obstacles, key=lambda obstacle: abs(obstacle.rect.y - self.player.rect.y), default=None)
                if nearest:
                    nearest.kill()
                self.repair_bonus += 25
                self.event_text = "REPAIR: ROAD CLEARED"
            self.event_time = 2.0
            return
        if self.active_power is not None:
            return
        self.active_power = item.kind
        self.power_time = 4.0 if item.kind == "Nitro" else 0.0
        if item.kind == "Nitro":
            self.nitro_bonus += 50
        self.event_text = item.kind.upper() + " ACTIVATED"
        self.event_time = 2.0

    def _collision(self):
        if self.active_power == "Shield":
            self.active_power = None
            self.event_text, self.event_time = "SHIELD BLOCKED A HIT", 2.0
            return False
        self.lives -= 1
        if self.sound:
            self.sound.play()
        self.last_hit = 1.0
        self.event_text, self.event_time = "CRASH!", 1.0
        return self.lives <= 0

    def update(self, dt):
        if self.finished:
            return
        self.last_hit = max(0.0, self.last_hit - dt)
        self.event_time = max(0.0, self.event_time - dt)
        self.coin_timer -= dt
        self.traffic_timer -= dt
        self.obstacle_timer -= dt
        self.power_timer -= dt
        self.event_timer -= dt
        if self.active_power == "Nitro":
            self.power_time -= dt
            if self.power_time <= 0:
                self.active_power = None

        # Retains Practice 11's weighted coin values and coin-triggered speed-up.
        self.player.move(dt, pygame.key.get_pressed())
        self.world_distance += self.speed * dt
        ramp = min(1.0 + self.world_distance / self.finish_distance * 0.6, 1.8)
        world_speed = self.speed * ramp * (1.65 if self.active_power == "Nitro" else 1.0)
        self.road_offset = (self.road_offset + world_speed * dt) % 80

        if self.coin_timer <= 0:
            self.coin_timer = 1.2
            if random.random() < 0.75:
                x = self._safe_lane()
                if x is not None:
                    self.coins.add(Coin(x))
        if self.traffic_timer <= 0:
            self.traffic_timer = max(0.55, self.config["traffic"] - self.world_distance / self.finish_distance * 0.6)
            self._spawn_traffic()
        if self.obstacle_timer <= 0:
            self.obstacle_timer = max(0.7, self.config["obstacle"] - self.world_distance / self.finish_distance * 0.9)
            self._spawn_obstacle()
        if self.power_timer <= 0:
            self.power_timer = random.uniform(8, 12)
            x = self._safe_lane()
            if x is not None:
                self.powerups.add(PowerUp(x, random.choice(("Nitro", "Shield", "Repair"))))
        if self.event_timer <= 0:
            self.event_timer = random.uniform(9, 14)
            self._spawn_obstacle(event=True)
            if random.random() < 0.65:
                self.event_text, self.event_time = "MOVING BARRIER AHEAD", 2.5

        for group in (self.traffic, self.coins, self.obstacles, self.powerups):
            for item in list(group):
                if isinstance(item, Coin):
                    item.move(dt, 300)  # Practice 11 coins keep their own 5 px/frame speed.
                else:
                    item.move(dt, world_speed)

        for coin in pygame.sprite.spritecollide(self.player, self.coins, True):
            self.coins_value += coin.weight
        while self.coins_value >= self.next_speedup:
            self.speed += 60  # +1 px/frame at 60 FPS, the Practice 11 speed step
            self.next_speedup += 5
        for power in pygame.sprite.spritecollide(self.player, self.powerups, True):
            self._activate_power(power)

        if pygame.sprite.spritecollideany(self.player, self.traffic):
            for car in pygame.sprite.spritecollide(self.player, self.traffic, True):
                self.passed_traffic += 1
            if self._collision():
                self.finished = True
        for obstacle in pygame.sprite.spritecollide(self.player, self.obstacles, False):
            if obstacle.kind == "oil":
                # Oil is a slow-down zone; it does not end a run.
                self.speed = max(self.config["speed"] * 0.7, self.speed - 4)
                obstacle.kill()
                self.event_text, self.event_time = "OIL: SLOWED DOWN", 1.5
            elif self._collision():
                obstacle.kill()
                self.finished = True
            else:
                obstacle.kill()
        if self.world_distance >= self.finish_distance:
            self.world_distance = self.finish_distance
            self.finished = True

    def result(self):
        distance = int(self.world_distance)
        score = int(self.coins_value * 100 + distance + self.passed_traffic * 50 +
                    self.repair_bonus + self.nitro_bonus)
        return {"name": self.name or "Player", "score": score, "distance": distance,
                "coins": self.coins_value, "finished": distance >= self.finish_distance}

    def draw(self, screen):
        screen.fill((35, 130, 62))
        pygame.draw.rect(screen, (57, 60, 66), ROAD)
        pygame.draw.rect(screen, (235, 235, 220), (ROAD.left, 0, 5, HEIGHT))
        pygame.draw.rect(screen, (235, 235, 220), (ROAD.right - 5, 0, 5, HEIGHT))
        for x in (146, 253):
            for y in range(-80, HEIGHT + 80, 80):
                pygame.draw.rect(screen, (220, 220, 210), (x, int(y + self.road_offset), 5, 42))
        for group in (self.coins, self.obstacles, self.powerups, self.traffic):
            group.draw(screen)
        if self.active_power == "Shield":
            pygame.draw.ellipse(screen, (75, 220, 255), self.player.rect.inflate(14, 12), 3)
        screen.blit(self.player.image, self.player.rect)
        font = pygame.font.SysFont("Verdana", 14, bold=True)
        small = pygame.font.SysFont("Verdana", 11)
        pygame.draw.rect(screen, (21, 25, 32), (0, 0, WIDTH, 62))
        self._text(screen, font, f"{self.name}   Score {self.result()['score']}", WHITE, (10, 7))
        self._text(screen, small, f"Coins {self.coins_value}   Speed {self.speed / 60:.1f}", (255, 220, 90), (10, 29))
        self._text(screen, small, f"Distance {int(self.world_distance)} / {int(self.finish_distance)} m", WHITE, (10, 45))
        self._text(screen, small, f"Crash saves {self.lives - 1}", (255, 145, 145), (292, 29))
        progress = self.world_distance / self.finish_distance
        pygame.draw.rect(screen, (80, 80, 80), (282, 47, 108, 8), border_radius=4)
        pygame.draw.rect(screen, (70, 220, 130), (282, 47, int(108 * progress), 8), border_radius=4)
        power = self.active_power or "None"
        detail = f"{power}" + (f" {self.power_time:.1f}s" if power == "Nitro" else " (until hit)" if power == "Shield" else "")
        self._text(screen, small, "Power: " + detail, (125, 225, 250), (10, 70))
        if self.event_time > 0 and self.event_text:
            label = pygame.font.SysFont("Verdana", 13, bold=True).render(self.event_text, True, (255, 245, 180))
            screen.blit(label, label.get_rect(center=(200, 100)))
        if self.last_hit > 0:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((255, 20, 20, int(45 * self.last_hit)))
            screen.blit(overlay, (0, 0))

    @staticmethod
    def _text(screen, font, text, color, pos):
        screen.blit(font.render(text, True, color), pos)