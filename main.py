import arcade
import random
import datetime
from pyglet.graphics import Batch

WIDTH       = 800
HEIGHT      = 800
CAMERA_LERP = 0.12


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
        self.center_x     = random.randint(20, WIDTH - 20)
        self.center_y     = random.randint(20, HEIGHT - 20)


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
        self.cell_size    = cell_size
        self.rows         = screen_height // cell_size
        self.cols         = screen_width // cell_size
        self.world_camera = arcade.camera.Camera2D()
        self.gui_camera   = arcade.camera.Camera2D()
        self.batch        = Batch()

    def setup(self):
        self.controls_locked = False
        tile_map          = arcade.load_tilemap("map.tmx", scaling=2.5)
        self.players      = arcade.SpriteList()
        self.enemies      = arcade.SpriteList()
        self.heals        = arcade.SpriteList()
        self.attacks      = arcade.SpriteList()
        self.walls        = tile_map.sprite_lists["walls"]
        self.collision    = tile_map.sprite_lists["collision"]
        self.exits        = tile_map.sprite_lists["out"]
        self.player       = Player()
        self.freeze_until = datetime.datetime.now() - datetime.timedelta(seconds=1)
        self.kills        = 0
        self.enemyCnt     = len(self.enemies)
        self.players.append(self.player)
        self.heals.append(Heal(590, 550))
        while len(self.enemies) < 8:
            enemy       = Enemy()
            hit_walls   = arcade.check_for_collision_with_list(enemy, self.walls)
            hit_enemies = arcade.check_for_collision_with_list(enemy, self.enemies)
            hit_player  = arcade.check_for_collision(enemy, self.player)
            if not hit_walls and not hit_enemies and not hit_player:
                self.enemies.append(enemy)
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
            batch=self.batch,
            font_name="Monocraft"
        )

    def on_draw(self):
        self.clear()
        self.world_camera.use()
        self.walls.draw(pixelated=True)
        self.heals.draw(pixelated=True)
        self.exits.draw(pixelated=True)
        self.attacks.draw()
        self.players.draw(pixelated=True)
        self.enemies.draw(pixelated=True)
        self.gui_camera.use()
        # self.hp_text.draw()
        self.batch.draw()

    def on_update(self, delta_time):
        self.player.update(delta_time, self.keys_pressed)
        self.physics_engine.update()
        if datetime.datetime.now() < self.freeze_until:
            self.player.center_x = self.p_x
            self.player.center_y = self.p_y
        hit_list = arcade.check_for_collision_with_list(self.player, self.enemies)
        heal_lst = arcade.check_for_collision_with_list(self.player, self.heals)
        exit_lst = arcade.check_for_collision_with_list(self.player, self.exits)
        if len(exit_lst) > 0 and self.kills >= self.enemyCnt:
            arcade.exit()
        for check in self.attacks:
            die_list = arcade.check_for_collision_with_list(check, self.enemies)
            if len(die_list) > 0:
                for i in die_list:
                    try:
                        self.enemies.remove(i)
                        self.kills += 1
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
        position = (
            self.player.center_x,
            self.player.center_y
        )
        self.world_camera.position = arcade.math.lerp_2d(
            self.world_camera.position,
            position,
            CAMERA_LERP,
        )


    def on_key_press(self, key, modifiers):
        if key == arcade.key.SPACE:
            p_x     = self.player.center_x
            p_y     = self.player.center_y
            attack  = Attack(p_x, p_y)
            time    = datetime.datetime.now()
            self.attacks.append(attack)
            while len(self.attacks) > 1:
                attack.remove_from_sprite_lists()
            arcade.schedule_once(lambda dt: attack.remove_from_sprite_lists(), 0.5)
            self.freeze_until = datetime.datetime.now() + datetime.timedelta(seconds=0.5)
            self.p_x = self.player.center_x
            self.p_y = self.player.center_y
        self.keys_pressed.add(key)
        
    def on_key_release(self, key, modifiers):
        if key in self.keys_pressed:
            self.keys_pressed.remove(key)


def main():
    game = Labyrinth(HEIGHT, WIDTH, 40)
    game.setup()
    arcade.run()


if __name__ == "__main__":
    main()