import math
import random
import sqlite3
import arcade
from arcade.camera import Camera2D
from arcade.camera.grips import ScreenShake2D


# 38 секторов
SECTORS = ["green"] + ["red", "black"] * 9 + ["green"] + ["black", "red"] * 9

MULTIPLIERS = {"red": 2, "black": 2, "green": 10}
COLORS_RU = {"red": "КРАСНОЕ", "black": "ЧЁРНОЕ", "green": "ЗЕЛЁНОЕ"}

# Слоганы
SLOGANS = [
    "Красное открывается — бабло сливается",
    "Чёрное открывается — кошелёк сдувается",
    "Красное, чёрное крутится — бабло улетучится",
    "На красное ставится — бюджет плавится",
    "Чёрное ложится — бабло испарится",
    "Красное, чёрное — бабло обречённое",
    "Ставишь на красное — сгорает напрасно",
    "Чёрное, красное — трата напрасная",
    "Чёрное выпадает — бабло пропадает",
    "Красное мелькает — баланс исчезает",
]

def Load_Balance():
    try:
        with open("user_balance.txt", "r", encoding="utf-8") as f:
            return int(f.read().strip())
    except Exception:
        return 0


def Save_Balance(balance):
    with open("user_balance.txt", "w", encoding="utf-8") as f:
        f.write(str(balance))


def Check_Click(x, y, rect):
    rx, ry, rw, rh = rect
    return rx <= x <= rx + rw and ry <= y <= ry + rh


class RouletteView(arcade.View):
    def __init__(self):
        super().__init__()

        # Тряска при проигрыше
        self.camera = Camera2D()
        self.camera_shake = ScreenShake2D(self.camera.view_data)

        # Спрайт колеса загружается из фото
        self.wheel_list = arcade.SpriteList()
        wheel = arcade.Sprite("roulette.png", scale=0.8)
        wheel.center_x = 360
        wheel.center_y = 360
        self.wheel_list.append(wheel)

        # Параметры шарика
        self.ball_angle = 90.0
        self.remaining_angle = 0.0

        # Состояние игры
        self.balance = Load_Balance()
        self.selected_color = "red"
        self.bet_text = ""

        self.slogan = random.choice(SLOGANS)

        self.spinning = False
        self.pending_win = False
        self.target_color = "green"
        self.show_result = False

        # Координаты кнопок
        self.btn_menu = (1110, 650, 140, 44)
        self.btn_colors = {
            "red": (710, 420, 165, 64),
            "black": (890, 420, 165, 64),
            "green": (1070, 420, 165, 64),
        }
        self.btn_spin = (710, 195, 525, 64)
        self.btn_again = (425, 240, 200, 52)
        self.btn_over_menu = (655, 240, 200, 52)

    def on_show_view(self):
        self.window.background_color = (16, 16, 20)
        self.balance = Load_Balance()

    def Start_Spin(self):
        if self.spinning == True or self.show_result == True:
            return
        if self.bet_text.isdigit() == False:
            return

        self.balance = Load_Balance()
        bet = int(self.bet_text)
        if bet <= 0 or bet > self.balance:
            return

        self.balance -= bet
        Save_Balance(self.balance)

        # Расчет выигрыша
        coef = 0.5
        try:
            conn = sqlite3.connect("database.db")
            row = conn.execute("SELECT coeff FROM coeffcients WHERE game = 'rb'").fetchone()
            conn.close()
            if row is not None:
                coef = float(str(row[0]).replace(",", "."))
        except Exception:
            pass
        self.pending_win = random.random() < coef
        self.slogan = random.choice(SLOGANS)

        # Проверка секторов
        candidates = []
        for i, col in enumerate(SECTORS):
            if self.pending_win == True and col == self.selected_color:
                candidates.append(i)
            elif self.pending_win == False and col != self.selected_color:
                candidates.append(i)

        target_idx = random.choice(candidates)
        self.target_color = SECTORS[target_idx]
        target_angle = (90.0 - target_idx * (360.0 / len(SECTORS))) % 360.0

        # Задаем общий путь шарика до нужного сектора (3 оборота + остаток)
        delta = (self.ball_angle - target_angle) % 360.0
        self.remaining_angle = 3 * 360.0 + delta
        self.spinning = True

    def Go_To_Menu(self):
        try:
            from start_window import StartView
            self.window.show_view(StartView())
        except Exception:
            pass

    def on_update(self, delta_time):
        self.camera_shake.update(delta_time)

        if self.spinning == True:
            # Каждый кадр шарик проходит часть оставшегося пути с учетом delta_time
            step = self.remaining_angle * 1.6 * delta_time
            if step > self.remaining_angle:
                step = self.remaining_angle

            self.ball_angle -= step
            self.remaining_angle -= step

            if self.remaining_angle < 1.5:
                self.ball_angle = (self.ball_angle - self.remaining_angle) % 360.0
                self.spinning = False
                if self.pending_win == True:
                    self.balance += int(self.bet_text) * MULTIPLIERS[self.selected_color]
                    Save_Balance(self.balance)
                else:
                    self.camera_shake.start()
                self.show_result = True

    def on_draw(self):
        self.clear()
        self.camera_shake.update_camera()
        self.camera.use()

        # Колесо и шарик
        self.wheel_list.draw()
        rad = math.radians(self.ball_angle)
        bx = 360 + 185 * math.cos(rad)
        by = 360 + 185 * math.sin(rad)
        arcade.draw_circle_filled(bx, by, 9, (245, 245, 250))

        # Кнопки выбора цвета
        arcade.draw_text(
            "КРАСНОЕ / ЧЁРНОЕ", 972, 540, (238, 238, 242),
            font_size=26, bold=True, anchor_x="center", anchor_y="center",
        )
        btn_fills = {"red": (205, 36, 36), "black": (24, 24, 28), "green": (24, 150, 48)}
        for key, rect in self.btn_colors.items():
            border = (0, 110, 255) if self.selected_color == key else (70, 70, 85)
            text = f"{COLORS_RU[key]} ({MULTIPLIERS[key]}x)"
            self.Draw_Button(rect, text, btn_fills[key], border, 13)

        # Поле ставки и кнопка запуска
        arcade.draw_lbwh_rectangle_filled(710, 295, 525, 56, (24, 24, 30))
        arcade.draw_lbwh_rectangle_outline(710, 295, 525, 56, (0, 110, 255), 2)
        bet_show = self.bet_text if self.bet_text else "Введите ставку"
        arcade.draw_text(bet_show, 726, 323, (238, 238, 242), font_size=18, anchor_y="center")

        spin_col = (60, 60, 70) if self.spinning == True else (190, 42, 42)
        spin_txt = self.slogan if self.spinning == True else "КРУТИТЬ"
        self.Draw_Button(self.btn_spin, spin_txt, spin_col, (0, 110, 255))

        # Окно результата поверх игры
        if self.show_result == True:
            arcade.draw_lbwh_rectangle_filled(0, 0, 1280, 720, (0, 0, 0, 175))
            border = (24, 150, 48) if self.pending_win == True else (205, 36, 36)
            title = "ВЫИГРЫШ!" if self.pending_win == True else "ПРОИГРЫШ"

            arcade.draw_lbwh_rectangle_filled(390, 210, 500, 300, (26, 26, 33))
            arcade.draw_lbwh_rectangle_outline(390, 210, 500, 300, (0, 110, 255), 3)
            arcade.draw_text(title, 640, 455, border, font_size=32, bold=True, anchor_x="center")
            arcade.draw_text(
                f"Выпало: {COLORS_RU[self.target_color]}      Баланс: ${self.balance}",
                640, 375, (238, 238, 242), font_size=18, anchor_x="center",
            )
            self.Draw_Button(self.btn_again, "Играть снова", (40, 130, 60), (0, 110, 255))
            self.Draw_Button(self.btn_over_menu, "В меню", (45, 45, 55), (0, 110, 255))
            arcade.draw_text(self.slogan, 640, 330, (0, 110, 255), font_size=18, bold=True, anchor_x="center")

        arcade.draw_text(
            f"Баланс: ${self.balance}", 1085, 672, (0, 110, 255),
            font_size=22, bold=True, anchor_x="right", anchor_y="center",
        )
        self.Draw_Button(self.btn_menu, "В меню", (30, 30, 38), (70, 70, 85))
        self.camera_shake.readjust_camera()

    def Draw_Button(self, rect, text, fill, border, font_size=18):
        x, y, w, h = rect
        arcade.draw_lbwh_rectangle_filled(x, y, w, h, fill)
        arcade.draw_lbwh_rectangle_outline(x, y, w, h, border, 2)
        arcade.draw_text(
            text, x + w / 2, y + h / 2, (238, 238, 242),
            font_size=font_size, bold=True, anchor_x="center", anchor_y="center",
        )

    def on_mouse_press(self, x, y, button, modifiers):
        if button != arcade.MOUSE_BUTTON_LEFT:
            return

        if self.show_result == True:
            if Check_Click(x, y, self.btn_again):
                self.show_result = False
            elif Check_Click(x, y, self.btn_over_menu):
                self.Go_To_Menu()
            return

        if Check_Click(x, y, self.btn_menu):
            self.Go_To_Menu()
            return

        if self.spinning == False:
            for key, rect in self.btn_colors.items():
                if Check_Click(x, y, rect):
                    self.selected_color = key
                    return
            if Check_Click(x, y, self.btn_spin):
                self.Start_Spin()

    def on_key_press(self, symbol, modifiers):
        if self.show_result == True:
            if symbol in (arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
                self.show_result = False
            return

        if self.spinning == True:
            return

        if symbol == arcade.key.BACKSPACE:
            self.bet_text = self.bet_text[:-1]
        elif symbol in (arcade.key.ENTER, arcade.key.RETURN, arcade.key.NUM_ENTER):
            self.Start_Spin()
        elif arcade.key.KEY_0 <= symbol <= arcade.key.KEY_9 and len(self.bet_text) < 10:
            self.bet_text += chr(symbol)
        elif arcade.key.NUM_0 <= symbol <= arcade.key.NUM_9 and len(self.bet_text) < 10:
            self.bet_text += str(symbol - arcade.key.NUM_0)