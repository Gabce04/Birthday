from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.graphics import Color, RoundedRectangle, Rectangle
from kivy.core.window import Window
from kivy.core.text import LabelBase
import sqlite3
import os
from datetime import datetime

Window.clearcolor = (0, 0, 0, 0)

DB_PATH = os.path.join(os.path.dirname(__file__), "birthdays.db")
LabelBase.register(
    name="lemon",
    fn_regular="lemonmilkregular.otf"
)

def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS birthdays (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT    NOT NULL,
            date TEXT    NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def add_birthday(name: str, date: str):
    conn = get_connection()
    conn.execute(
        "INSERT INTO birthdays (name, date) VALUES (?, ?)",
        (name, date)
    )
    conn.commit()
    conn.close()


def get_all_birthdays():
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, name, date FROM birthdays ORDER BY date"
    ).fetchall()
    conn.close()
    return rows


def delete_birthday(bid: int):
    conn = get_connection()
    conn.execute("DELETE FROM birthdays WHERE id = ?", (bid,))
    conn.commit()
    conn.close()


def check_todays_birthdays():
    today = datetime.now().strftime("%m-%d")

    conn = get_connection()
    rows = conn.execute(
        "SELECT name FROM birthdays WHERE substr(date,6,5)=?",
        (today,)
    ).fetchall()

    conn.close()

    return [r[0] for r in rows]


def styled_btn(text, bg=(0.7, 0.4, 0.9, 0.85), **kwargs):
    return Button(
        text=text,
        background_normal="",
        background_color=bg,
        color=(1, 1, 1, 1),
        font_size=16,
        bold=True,
        size_hint_y=None,
        height=50,
        **kwargs
    )


def show_popup(title, message):
    content = BoxLayout(
        orientation="vertical",
        padding=15,
        spacing=10
    )

    content.add_widget(
        Label(
            text=message,
            color=(1, 1, 1, 1),
            font_size=15
        )
    )

    ok = styled_btn("OK")

    content.add_widget(ok)

    popup = Popup(
        title=title,
        content=content,
        size_hint=(0.8, None),
        height=220,
        separator_color=(1, 0.6, 0.9, 1),
        background_color=(0.2, 0.15, 0.25, 0.95)
    )

    ok.bind(on_press=popup.dismiss)

    popup.open()

class BackgroundScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        with self.canvas.before:
            self.bg = Rectangle(
                source="background.png",
                pos=self.pos,
                size=Window.size
            )

        self.bind(pos=self.update_bg, size=self.update_bg)

    def update_bg(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size

class HomeScreen(BackgroundScreen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        root = BoxLayout(
            orientation="vertical",
            padding=25,
            spacing=18
        )

        root.add_widget(
            Label(
                text="Birthday Calendar",
                font_size=30,
                bold=True,
                color=(0.098, 0.098, 0.098, 1),
                size_hint_y=None,
                height=70,
                font_name="lemon",
            )
        )

        today = datetime.now().strftime("%B %d, %Y")

        root.add_widget(
            Label(
                text=f"Today: {today}",
                font_size=16,
                color=(0.5, 0.7, 1, 0.85),
                size_hint_y=None,
                height=35,
                bold=True
            )
        )

        self.notif = Label(
            text="",
            font_size=18,
            color=(0.098, 0.098, 0.098, 1),
            halign="center",
            size_hint_y=None,
            height=90,
            bold=True
        )

        root.add_widget(self.notif)

        btn_list = styled_btn(
            "View All Birthdays",
            bg=(0.5, 0.7, 1, 0.85)
        )

        btn_add = styled_btn(
            "Add Birthday",
            bg=(1, 0.5, 0.8, 0.85)
        )

        btn_list.bind(
            on_press=lambda x: setattr(self.manager, "current", "list")
        )

        btn_add.bind(
            on_press=lambda x: setattr(self.manager, "current", "add")
        )

        root.add_widget(btn_list)
        root.add_widget(btn_add)

        root.add_widget(Label())

        self.add_widget(root)

        self.check_birthdays()

    def on_enter(self):
        self.check_birthdays()

    def check_birthdays(self):
        names = check_todays_birthdays()

        if names:
            self.notif.text = "Today's Birthdays \n\n" + ", ".join(names)
            self.notif.color = (1, 0.5, 0.8, 0.85)
            self.notif.bold = True
        else:
            self.notif.text = "No birthdays today"
            self.notif.color = (1, 0.5, 0.8, 0.85)
            self.notif.bold = True

class AddScreen(BackgroundScreen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        root = BoxLayout(
            orientation="vertical",
            padding=25,
            spacing=15
        )

        root.add_widget(
            Label(
                text="Add Birthday",
                font_size=28,
                bold=True,
                color=(0.098, 0.098, 0.098, 1),
                size_hint_y=None,
                height=60
            )
        )

        root.add_widget(
            Label(
                text="Name",
                color=(0.098, 0.098, 0.098, 1),
                size_hint_y=None,
                height=30
            )
        )

        self.name_input = TextInput(
            multiline=False,
            hint_text="Friend name",
            font_size=16,
            size_hint_y=None,
            height=50,
            background_color=(1, 1, 1, 0.7),
            foreground_color=(0, 0, 0, 1)
        )

        root.add_widget(self.name_input)

        root.add_widget(
            Label(
                text="Birthday (YYYY-MM-DD)",
                color=(0.098, 0.098, 0.098, 1),
                size_hint_y=None,
                height=30
            )
        )

        self.date_input = TextInput(
            multiline=False,
            hint_text="2000-01-01",
            font_size=16,
            size_hint_y=None,
            height=50,
            background_color=(1, 1, 1, 0.7),
            foreground_color=(0, 0, 0, 1)
        )

        root.add_widget(self.date_input)

        save_btn = styled_btn(
            "Save Birthday",
            bg=(0.4, 1, 0.6, 0.9)
        )

        back_btn = styled_btn(
            "Back",
            bg=(0.7, 0.7, 0.7, 0.8)
        )

        save_btn.bind(on_press=self.save_data)

        back_btn.bind(
            on_press=lambda x: setattr(self.manager, "current", "home")
        )

        root.add_widget(save_btn)
        root.add_widget(back_btn)
        root.add_widget(Label())
        self.add_widget(root)

    def save_data(self, *args):

        name = self.name_input.text.strip()
        date = self.date_input.text.strip()

        if not name or not date:
            show_popup("Error", "Please fill all fields.")
            return

        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            show_popup(
                "Error",
                "Date format must be YYYY-MM-DD"
            )
            return

        add_birthday(name, date)

        self.name_input.text = ""
        self.date_input.text = ""

        show_popup(
            "Saved",
            f"{name}'s birthday saved"
        )

        self.manager.current = "home"

class ListScreen(BackgroundScreen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        root = BoxLayout(
            orientation="vertical",
            padding=18,
            spacing=12
        )

        root.add_widget(
            Label(
                text="All Birthdays",
                font_size=28,
                bold=True,
                color=(0.098, 0.098, 0.098, 1),
                size_hint_y=None,
                height=60
            )
        )

        self.scroll = ScrollView()

        self.list_box = GridLayout(
            cols=1,
            spacing=10,
            size_hint_y=None
        )

        self.list_box.bind(
            minimum_height=self.list_box.setter("height")
        )

        self.scroll.add_widget(self.list_box)

        root.add_widget(self.scroll)

        back_btn = styled_btn(
            "Back",
            bg=(0.7, 0.7, 0.7, 0.8)
        )

        back_btn.bind(
            on_press=lambda x: setattr(self.manager, "current", "home")
        )

        root.add_widget(back_btn)

        self.add_widget(root)

    def on_enter(self):
        self.refresh()

    def refresh(self):

        self.list_box.clear_widgets()

        rows = get_all_birthdays()

        if not rows:
            self.list_box.add_widget(
                Label(
                    text="No birthdays saved.",
                    color=(0.098, 0.098, 0.098, 1),
                    size_hint_y=None,
                    height=50
                )
            )
            return

        today_md = datetime.now().strftime("%m-%d")

        for bid, name, date in rows:

            is_today = date[5:] == today_md

            row = BoxLayout(
                orientation="horizontal",
                spacing=8,
                size_hint_y=None,
                height=65
            )

            bg_color = (
                (1, 0.6, 0.8, 0.85)
                if is_today else
                (1, 1, 1, 0.35)
            )

            label = Label(
                text=f"{'' if is_today else ''}{name} - {date}",
                color=(0.098, 0.098, 0.098, 1),
                font_size=16
            )

            with label.canvas.before:
                Color(*bg_color)

                label.rect = RoundedRectangle(
                    pos=label.pos,
                    size=label.size,
                    radius=[18]
                )

            label.bind(
                pos=lambda i, v: setattr(i.rect, "pos", v),
                size=lambda i, v: setattr(i.rect, "size", v)
            )

            row.add_widget(label)

            greet_btn = Button(
                text="Send",
                font_size=20,
                background_normal="",
                background_color=(0.4, 0.7, 1, 0.9),
                size_hint=(None, 1),
                width=55
            )

            greet_btn.bind(
                on_press=lambda x, n=name:
                show_popup(
                    f"Greeting sent to {n}",
                    f"Message : Happy Birthday {n}!"
                )
            )

            row.add_widget(greet_btn)

            del_btn = Button(
                text="Del",
                font_size=20,
                background_normal="",
                background_color=(1, 0.3, 0.4, 0.9),
                size_hint=(None, 1),
                width=55
            )

            del_btn.bind(
                on_press=lambda x, i=bid, n=name:
                self.delete_item(i, n)
            )

            row.add_widget(del_btn)

            self.list_box.add_widget(row)

    def delete_item(self, bid, name):

        delete_birthday(bid)

        show_popup(
            "Deleted",
            f"{name}'s birthday removed."
        )

        self.refresh()

class BirthdayApp(App):

    def build(self):

        init_db()

        sm = ScreenManager()

        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(AddScreen(name="add"))
        sm.add_widget(ListScreen(name="list"))

        return sm


if __name__ == "__main__":
    BirthdayApp().run()