import arcade
import random
import datetime
from pyglet.graphics import Batch

WIDTH  = 800
HEIGHT = 800


def has_path(grid: list[list[int]], start: tuple[int, int], finish: tuple[int, int]) -> bool:
    '''Проверка пути лабиринта'''
    rows = len(grid)
    cols = len(grid[0])
    for row, col in (start, finish):
        if not (0 <= row < rows and 0 <= col < cols):
            return False
        if grid[row][col] != 0:
            return False
    stack   = [start]
    visited = {start}
    while stack:
        row, col = stack.pop()
        if (row, col) == finish:
            return True
        for nr, nc in (
            (row - 1, col),
            (row + 1, col),
            (row, col - 1),
            (row, col + 1)
        ):
            if (
                0 <= nr < rows
                and 0 <= nc < cols
                and grid[nr][nc] == 0
                and (nr, nc) not in visited
            ):
                visited.add((nr, nc))
                stack.append((nr, nc))
    return False


class Player(arcade.Sprite):
    def __init__(self):
        super().__init__()
        self.scale        = 2.0
        self.health       = 100
        self.speed        = 300
        sheet_tex         = arcade.load_texture("images/dungeon_sheet.png")
        self.idle_texture = sheet_tex.crop(306, 112, 16, 16)
        self.texture      = self.idle_texture
        self.center_x     = WIDTH // 2
        self.center_y     = HEIGHT // 2

    def update(self, delta_time, keys_pressed):
        dx, dy = 0, 0
        if arcade.key.LEFT in keys_pressed or arcade.key.A in keys_pressed:
            dx -= self.speed * delta_time
        if arcade.key.RIGHT in keys_pressed or arcade.key.D in keys_pressed:
            dx += self.speed * delta_time
        if arcade.key.UP in keys_pressed or arcade.key.W in keys_pressed:
            dy += self.speed * delta_time
        if arcade.key.DOWN in keys_pressed or arcade.key.S in keys_pressed:
            dy -= self.speed * delta_time
        self.center_x += dx
        self.center_y += dy

    def set_sprite(self, texture):
        self.texture = texture


class Enemy(arcade.Sprite):
    def __init__(self):
        super().__init__()
        self.scale        = 2.0
        self.health       = 100
        self.speed        = 200
        sheet_tex         = arcade.load_texture("images/dungeon_sheet.png")
        self.idle_texture = sheet_tex.crop(354, 112, 16, 16)
        self.texture      = self.idle_texture
        self.center_x     = WIDTH // random.randint(2, 5)
        self.center_y     = HEIGHT // random.randint(2, 5)


class Attack(arcade.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.center_x = x
        self.center_y = y
        self.texture  = arcade.make_circle_texture(96, arcade.color.SKY_BLUE)


class Heal(arcade.Sprite):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.scale        = 2.0
        sheet_tex         = arcade.load_texture("images/dungeon_sheet.png")
        self.idle_texture = sheet_tex.crop(276, 98, 16, 16)
        self.texture      = self.idle_texture
        self.center_x     = x
        self.center_y     = y


class Labyrinth(arcade.Window):
    def __init__(self, screen_height, screen_width, cell_size):
        super().__init__(WIDTH, HEIGHT, "Labyrinth Game")
        arcade.set_background_color((47, 40, 58))
        self.cell_size = cell_size
        self.rows      = screen_height // cell_size
        self.cols      = screen_width // cell_size

    def setup(self):
        self.controls_locked = False
        tile_map          = arcade.load_tilemap("map.tmx", scaling=2.5)
        self.players      = arcade.SpriteList()
        self.enemies      = arcade.SpriteList()
        self.heals        = arcade.SpriteList()
        self.attacks      = arcade.SpriteList()
        self.walls        = tile_map.sprite_lists["walls"]
        self.collision    = tile_map.sprite_lists["collision"]
        self.player       = Player()
        self.freeze_until = datetime.datetime.now() - datetime.timedelta(seconds=1)
        self.players.append(self.player)
        self.heals.append(Heal(590, 550))
        for i in range(8):
            self.enemies.append(Enemy())
        self.keys_pressed   = set()
        self.physics_engine = arcade.PhysicsEngineSimple(
            self.player, self.collision
        )
        arcade.load_font("assets/Monocraft.ttf")
        self.hp_text = arcade.Text(
            "Очки здоровья: 100",
            10,
            HEIGHT - 20,
            arcade.color.WHITE,
            10,
            font_name="Monocraft"
        )

    def on_draw(self):
        self.clear()
        self.walls.draw(pixelated=True)
        self.enemies.draw(pixelated=True)
        self.heals.draw(pixelated=True)
        self.attacks.draw()
        self.players.draw(pixelated=True)
        self.hp_text.draw()

    def on_update(self, delta_time):
        self.player.update(delta_time, self.keys_pressed)
        self.physics_engine.update()
        if datetime.datetime.now() < self.freeze_until:
            self.player.center_x = self.p_x
            self.player.center_y = self.p_y
        hit_list = arcade.check_for_collision_with_list(self.player, self.enemies)
        heal_lst = arcade.check_for_collision_with_list(self.player, self.heals)
        for check in self.attacks:
            die_list = arcade.check_for_collision_with_list(check, self.enemies)
            if len(die_list) > 0:
                for i in die_list:
                    try:
                        self.enemies.remove(i)
                    except ValueError:
                        continue
        if len(hit_list) > 0:
            self.player.health -= 25
            self.hp_text.text   = f"Очки здоровья: {self.player.health}"
            sheet_tex           = arcade.load_texture("images/dungeon_sheet.png")
            new                 = sheet_tex.crop(322, 112, 16, 16)
            self.player.set_sprite(new)
            arcade.schedule_once(lambda dt: self.player.set_sprite(self.player.idle_texture), 0.5)
            for cur in hit_list:
                try:
                    self.enemies.remove(cur)
                except Exception:
                    continue
        if len(heal_lst) > 0:
            self.player.health += 75
            self.hp_text.text   = f"Очки здоровья: {self.player.health}"
            for cur in heal_lst:
                try:
                    self.heals.remove(cur)
                except Exception:
                    continue
        if self.player.health <= 0:
            self.players.remove(self.player)
            arcade.exit()


    def on_key_press(self, key, modifiers):
        self.keys_pressed.add(key)
        
    def on_key_release(self, key, modifiers):
        if key in self.keys_pressed:
            self.keys_pressed.remove(key)

    def on_mouse_press(self, x, y, button, modifiers):
        if self.controls_locked:
            return
        p_x    = self.player.center_x
        p_y    = self.player.center_y
        attack = Attack(p_x, p_y)
        time   = datetime.datetime.now()
        self.attacks.append(attack)
        while len(self.attacks) > 1:
            attack.remove_from_sprite_lists()
        arcade.schedule_once(lambda dt: attack.remove_from_sprite_lists(), 1.0)
        self.freeze_until = datetime.datetime.now() + datetime.timedelta(seconds=1)
        self.p_x = self.player.center_x
        self.p_y = self.player.center_y


def main():
    game = Labyrinth(HEIGHT, WIDTH, 40)
    game.setup()
    arcade.run()


if __name__ == "__main__":
    main()