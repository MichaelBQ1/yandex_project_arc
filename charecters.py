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