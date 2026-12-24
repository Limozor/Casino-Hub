# Стартовое окно приложения
import arcade
from roulette_game import RouletteView

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_TITLE = "Casino Hub"


class StartView(arcade.View):
    def on_show_view(self):
        self.window.background_color = (16, 16, 20)

    def on_draw(self):
        self.clear()
        arcade.draw_text(
            "ГЛАВНОЕ МЕНЮ",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 + 40,
            (238, 238, 242),
            font_size=40,
            bold=True,
            anchor_x="center",
            anchor_y="center",
        )
        arcade.draw_text(
            "Нажмите в любое место экрана, чтобы запустить игру",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 - 25,
            (155, 155, 170),
            font_size=20,
            anchor_x="center",
            anchor_y="center",
        )

    def on_mouse_press(self, x: int, y: int, button: int, modifiers: int):
        if button == arcade.MOUSE_BUTTON_LEFT:
            self.window.show_view(RouletteView())


def main():
    window = arcade.Window(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)
    window.show_view(StartView())
    arcade.run()


if __name__ == "__main__":
    main()