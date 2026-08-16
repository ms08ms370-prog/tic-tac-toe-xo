from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.metrics import dp
from kivy.core.window import Window
import json
import os


# ============================================================
# APP COLORS
# ============================================================

BG_COLOR = (0.04, 0.06, 0.15, 1)

BLUE = (0.05, 0.55, 0.95, 1)
PURPLE = (0.55, 0.20, 0.85, 1)
PINK = (0.90, 0.20, 0.45, 1)
ORANGE = (0.95, 0.55, 0.10, 1)
GREEN = (0.10, 0.70, 0.40, 1)

X_COLOR = (0.10, 0.85, 1, 1)
O_COLOR = (1, 0.25, 0.55, 1)
WHITE = (1, 1, 1, 1)
YELLOW = (1, 0.75, 0.10, 1)


# ============================================================
# SCORE FILE
# ============================================================

def score_file():

    try:
        return os.path.join(
            App.get_running_app().user_data_dir,
            "score.json"
        )
    except Exception:
        return "score.json"


def load_score():

    default = {
        "X": 0,
        "O": 0,
        "Draw": 0
    }

    try:

        path = score_file()

        if not os.path.exists(path):
            return default

        with open(path, "r") as f:
            data = json.load(f)

        return {
            "X": int(data.get("X", 0)),
            "O": int(data.get("O", 0)),
            "Draw": int(data.get("Draw", 0))
        }

    except Exception:

        return default


def save_score(data):

    try:

        with open(score_file(), "w") as f:
            json.dump(data, f)

    except Exception:
        pass


# ============================================================
# SIMPLE COLORED BUTTON
# ============================================================

def make_button(text, color, height=60, font_size=18):

    button = Button(
        text=text,
        font_size=dp(font_size),
        size_hint_y=None,
        height=dp(height),
        background_normal="",
        background_color=color,
        color=WHITE
    )

    return button


# ============================================================
# HOME SCREEN
# ============================================================

class HomeScreen(Screen):

    def __init__(self, **kwargs):

        super().__init__(**kwargs)

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(25),
            spacing=dp(15)
        )

        layout.background_color = BG_COLOR

        # ----------------------------------------------------
        # TITLE
        # ----------------------------------------------------

        title = Label(
            text="TIC-TAC-TOE",
            font_size=dp(38),
            bold=True,
            color=X_COLOR,
            size_hint_y=None,
            height=dp(80)
        )

        layout.add_widget(title)

        subtitle = Label(
            text="CLASSIC 3 x 3 GAME",
            font_size=dp(16),
            color=YELLOW,
            size_hint_y=None,
            height=dp(35)
        )

        layout.add_widget(subtitle)

        # ----------------------------------------------------
        # X / O
        # ----------------------------------------------------

        xo_layout = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(100)
        )

        x_label = Label(
            text="X",
            font_size=dp(70),
            bold=True,
            color=X_COLOR
        )

        o_label = Label(
            text="O",
            font_size=dp(70),
            bold=True,
            color=O_COLOR
        )

        xo_layout.add_widget(x_label)
        xo_layout.add_widget(o_label)

        layout.add_widget(xo_layout)

        layout.add_widget(Label())

        # ----------------------------------------------------
        # PLAY
        # ----------------------------------------------------

        play_button = make_button(
            "PLAY 2 PLAYER",
            BLUE,
            65,
            20
        )

        play_button.bind(
            on_release=self.start_game
        )

        layout.add_widget(play_button)

        # ----------------------------------------------------
        # SCORE
        # ----------------------------------------------------

        score_button = make_button(
            "SCORE",
            PURPLE,
            60,
            19
        )

        score_button.bind(
            on_release=self.show_score
        )

        layout.add_widget(score_button)

        # ----------------------------------------------------
        # EXIT
        # ----------------------------------------------------

        exit_button = make_button(
            "EXIT",
            PINK,
            60,
            19
        )

        exit_button.bind(
            on_release=self.exit_app
        )

        layout.add_widget(exit_button)

        layout.add_widget(Label())

        self.add_widget(layout)

    # --------------------------------------------------------
    # START
    # --------------------------------------------------------

    def start_game(self, instance):

        game = self.manager.get_screen("game")

        game.new_game()

        self.manager.current = "game"

    # --------------------------------------------------------
    # SCORE
    # --------------------------------------------------------

    def show_score(self, instance):

        data = load_score()

        content = BoxLayout(
            orientation="vertical",
            padding=dp(20),
            spacing=dp(15)
        )

        label = Label(
            text=(
                "X WINS\n"
                + str(data["X"])
                + "\n\n"
                + "O WINS\n"
                + str(data["O"])
                + "\n\n"
                + "DRAWS\n"
                + str(data["Draw"])
            ),
            font_size=dp(22),
            color=WHITE
        )

        close_button = make_button(
            "CLOSE",
            BLUE,
            55,
            18
        )

        content.add_widget(label)
        content.add_widget(close_button)

        popup = Popup(
            title="SCORE",
            content=content,
            size_hint=(0.85, 0.65),
            auto_dismiss=False
        )

        close_button.bind(
            on_release=popup.dismiss
        )

        popup.open()

    # --------------------------------------------------------
    # EXIT
    # --------------------------------------------------------

    def exit_app(self, instance):

        App.get_running_app().stop()


# ============================================================
# GAME SCREEN
# ============================================================

class GameScreen(Screen):

    def __init__(self, **kwargs):

        super().__init__(**kwargs)

        self.board = [""] * 9

        self.current_player = "X"

        self.game_over = False

        self.score = load_score()

        # ----------------------------------------------------
        # MAIN LAYOUT
        # ----------------------------------------------------

        main = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(10)
        )

        # ----------------------------------------------------
        # TOP BAR
        # ----------------------------------------------------

        top = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(55),
            spacing=dp(8)
        )

        home_button = make_button(
            "HOME",
            BLUE,
            55,
            14
        )

        home_button.bind(
            on_release=self.go_home
        )

        top.add_widget(home_button)

        self.turn_label = Label(
            text="PLAYER X TURN",
            font_size=dp(18),
            bold=True,
            color=X_COLOR
        )

        top.add_widget(self.turn_label)

        restart_button = make_button(
            "RESTART",
            ORANGE,
            55,
            14
        )

        restart_button.bind(
            on_release=self.new_game
        )

        top.add_widget(restart_button)

        main.add_widget(top)

        # ----------------------------------------------------
        # SCORE
        # ----------------------------------------------------

        self.score_label = Label(
            text="",
            font_size=dp(16),
            size_hint_y=None,
            height=dp(45),
            color=WHITE
        )

        main.add_widget(self.score_label)

        # ----------------------------------------------------
        # BOARD
        # ----------------------------------------------------

        self.board_grid = GridLayout(
            cols=3,
            rows=3,
            spacing=dp(6),
            padding=dp(5)
        )

        self.cells = []

        cell_colors = [
            BLUE,
            PURPLE,
            PINK,
            GREEN,
            BLUE,
            PURPLE,
            PINK,
            GREEN,
            BLUE
        ]

        for i in range(9):

            cell = Button(
                text="",
                font_size=dp(42),
                bold=True,
                background_normal="",
                background_color=cell_colors[i],
                color=WHITE
            )

            cell.bind(
                on_release=lambda button, index=i:
                self.make_move(index)
            )

            self.cells.append(cell)

            self.board_grid.add_widget(cell)

        main.add_widget(self.board_grid)

        # ----------------------------------------------------
        # STATUS
        # ----------------------------------------------------

        self.status_label = Label(
            text="PLAYER X TURN",
            font_size=dp(20),
            bold=True,
            color=X_COLOR,
            size_hint_y=None,
            height=dp(50)
        )

        main.add_widget(self.status_label)

        # ----------------------------------------------------
        # NEW GAME
        # ----------------------------------------------------

        new_button = make_button(
            "NEW GAME",
            PURPLE,
            60,
            19
        )

        new_button.bind(
            on_release=self.new_game
        )

        main.add_widget(new_button)

        self.add_widget(main)

        self.update_score()

    # ========================================================
    # NEW GAME
    # ========================================================

    def new_game(self, instance=None):

        self.board = [""] * 9

        self.current_player = "X"

        self.game_over = False

        colors = [
            BLUE,
            PURPLE,
            PINK,
            GREEN,
            BLUE,
            PURPLE,
            PINK,
            GREEN,
            BLUE
        ]

        for i in range(9):

            self.cells[i].text = ""

            self.cells[i].disabled = False

            self.cells[i].background_color = colors[i]

            self.cells[i].color = WHITE

        self.turn_label.text = "PLAYER X TURN"

        self.turn_label.color = X_COLOR

        self.status_label.text = "PLAYER X TURN"

        self.status_label.color = X_COLOR

        self.update_score()

    # ========================================================
    # MOVE
    # ========================================================

    def make_move(self, index):

        if self.game_over:
            return

        if self.board[index] != "":
            return

        player = self.current_player

        self.board[index] = player

        self.cells[index].text = player

        # X COLOR
        if player == "X":

            self.cells[index].color = X_COLOR

            self.cells[index].background_color = (
                0.03,
                0.30,
                0.60,
                1
            )

        # O COLOR
        else:

            self.cells[index].color = O_COLOR

            self.cells[index].background_color = (
                0.60,
                0.08,
                0.28,
                1
            )

        result = self.check_game()

        if result is not None:

            self.finish_game(result)

            return

        # SWITCH PLAYER
        if self.current_player == "X":

            self.current_player = "O"

            next_color = O_COLOR

        else:

            self.current_player = "X"

            next_color = X_COLOR

        self.turn_label.text = (
            "PLAYER "
            + self.current_player
            + " TURN"
        )

        self.turn_label.color = next_color

        self.status_label.text = (
            "PLAYER "
            + self.current_player
            + " TURN"
        )

        self.status_label.color = next_color

    # ========================================================
    # CHECK GAME
    # ========================================================

    def check_game(self):

        winning_lines = [

            (0, 1, 2),
            (3, 4, 5),
            (6, 7, 8),

            (0, 3, 6),
            (1, 4, 7),
            (2, 5, 8),

            (0, 4, 8),
            (2, 4, 6)
        ]

        for a, b, c in winning_lines:

            if (
                self.board[a] != ""
                and self.board[a] == self.board[b]
                and self.board[b] == self.board[c]
            ):

                self.highlight_winner(a, b, c)

                return self.board[a]

        if all(
            cell != ""
            for cell in self.board
        ):

            return "Draw"

        return None

    # ========================================================
    # HIGHLIGHT WINNING CELLS
    # ========================================================

    def highlight_winner(self, a, b, c):

        for index in [a, b, c]:

            self.cells[index].background_color = YELLOW

            self.cells[index].color = (
                0.05,
                0.05,
                0.05,
                1
            )

    # ========================================================
    # FINISH
    # ========================================================

    def finish_game(self, result):

        self.game_over = True

        for cell in self.cells:

            cell.disabled = True

        if result == "X":

            self.score["X"] += 1

            message = "PLAYER X WINS!"

        elif result == "O":

            self.score["O"] += 1

            message = "PLAYER O WINS!"

        else:

            self.score["Draw"] += 1

            message = "GAME DRAW!"

        save_score(self.score)

        self.update_score()

        self.status_label.text = message

        self.status_label.color = YELLOW

        self.show_result(message)

    # ========================================================
    # RESULT POPUP
    # ========================================================

    def show_result(self, message):

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(20),
            spacing=dp(15)
        )

        result_label = Label(
            text=message,
            font_size=dp(26),
            bold=True,
            color=YELLOW
        )

        play_button = make_button(
            "PLAY AGAIN",
            BLUE,
            55,
            18
        )

        home_button = make_button(
            "HOME",
            PURPLE,
            55,
            18
        )

        layout.add_widget(result_label)

        layout.add_widget(play_button)

        layout.add_widget(home_button)

        popup = Popup(
            title="GAME OVER",
            content=layout,
            size_hint=(0.85, 0.55),
            auto_dismiss=False
        )

        def play_again(instance):

            popup.dismiss()

            self.new_game()

        def go_home(instance):

            popup.dismiss()

            self.go_home()

        play_button.bind(
            on_release=play_again
        )

        home_button.bind(
            on_release=go_home
        )

        popup.open()

    # ========================================================
    # SCORE
    # ========================================================

    def update_score(self):

        self.score_label.text = (
            "X: "
            + str(self.score["X"])
            + "     O: "
            + str(self.score["O"])
            + "     DRAW: "
            + str(self.score["Draw"])
        )

    # ========================================================
    # HOME
    # ========================================================

    def go_home(self, instance=None):

        self.manager.current = "home"


# ============================================================
# APP
# ============================================================

class TicTacToeApp(App):

    def build(self):

        Window.clearcolor = BG_COLOR

        self.title = "Tic-Tac-Toe"

        manager = ScreenManager()

        manager.add_widget(
            HomeScreen(name="home")
        )

        manager.add_widget(
            GameScreen(name="game")
        )

        return manager


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    TicTacToeApp().run()