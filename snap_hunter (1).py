import random
import string
from kivy.app import App
from kivy.lang import Builder
from kivy.core.clipboard import Clipboard
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button

KV = """
BoxLayout:
    orientation: "vertical"
    padding: "16dp"
    spacing: "10dp"
    canvas.before:
        Color:
            rgba: (0.045, 0.055, 0.09, 1)
        Rectangle:
            pos: self.pos
            size: self.size

    Label:
        text: "[b]SNAP HUNTER[/b]"
        markup: True
        font_size: "27sp"
        color: (0.35, 0.85, 1, 1)
        size_hint_y: None
        height: "55dp"

    Label:
        text: "مولّد اقتراحات أسماء المستخدمين"
        color: (0.85, 0.88, 0.95, 1)
        size_hint_y: None
        height: "28dp"

    GridLayout:
        cols: 2
        size_hint_y: None
        height: "92dp"
        spacing: "8dp"

        Label:
            text: "طول اليوزر (3 إلى 15)"
            color: (1, 1, 1, 1)
        TextInput:
            id: length_input
            text: "5"
            multiline: False
            input_filter: "int"
            background_color: (0.12, 0.15, 0.22, 1)
            foreground_color: (1, 1, 1, 1)

        Label:
            text: "عدد الاقتراحات"
            color: (1, 1, 1, 1)
        TextInput:
            id: count_input
            text: "30"
            multiline: False
            input_filter: "int"
            background_color: (0.12, 0.15, 0.22, 1)
            foreground_color: (1, 1, 1, 1)

    Button:
        text: "توليد اليوزرات"
        size_hint_y: None
        height: "50dp"
        background_normal: ""
        background_color: (0.08, 0.48, 0.72, 1)
        on_release: app.generate()

    Label:
        id: status
        text: "النتائج المقترحة تظهر بالأسفل"
        color: (0.65, 0.8, 0.9, 1)
        size_hint_y: None
        height: "28dp"

    ScrollView:
        do_scroll_x: False
        GridLayout:
            id: results
            cols: 1
            spacing: "5dp"
            size_hint_y: None
            height: self.minimum_height

    GridLayout:
        cols: 2
        size_hint_y: None
        height: "48dp"
        spacing: "8dp"
        Button:
            text: "نسخ الكل"
            on_release: app.copy_all()
        Button:
            text: "حفظ TXT"
            on_release: app.save_results()
"""

class SnapHunterApp(App):
    usernames = []

    def build(self):
        self.title = "Snap Hunter"
        return Builder.load_string(KV)

    def message(self, text):
        box = BoxLayout(orientation="vertical", padding=12)
        box.add_widget(Label(text=text))
        close = Button(text="حسناً", size_hint_y=None, height="44dp")
        popup = Popup(title="Snap Hunter", content=box,
                      size_hint=(0.8, 0.35), auto_dismiss=False)
        close.bind(on_release=popup.dismiss)
        box.add_widget(close)
        popup.open()

    def generate(self):
        try:
            length = int(self.root.ids.length_input.text)
            count = int(self.root.ids.count_input.text)
            if not 3 <= length <= 15:
                raise ValueError("طول اليوزر يجب أن يكون بين 3 و15.")
            if not 1 <= count <= 500:
                raise ValueError("عدد النتائج يجب أن يكون بين 1 و500.")
        except ValueError as error:
            self.message(str(error) or "أدخل أرقاماً صحيحة.")
            return

        alphabet = string.ascii_lowercase + string.digits
        found = set()
        while len(found) < count:
            # يبدأ بحرف، وينتهي بحرف أو رقم
            name = random.choice(string.ascii_lowercase)
            middle_len = length - 2
            if middle_len:
                name += ''.join(random.choices(alphabet, k=middle_len))
            name += random.choice(alphabet)
            found.add(name)

        self.usernames = sorted(found)
        results = self.root.ids.results
        results.clear_widgets()
        for name in self.usernames:
            row = BoxLayout(size_hint_y=None, height="42dp", spacing="6dp")
            row.add_widget(Label(text=name, color=(1, 1, 1, 1)))
            button = Button(text="نسخ", size_hint_x=0.3)
            button.bind(on_release=lambda _btn, value=name: self.copy_one(value))
            row.add_widget(button)
            results.add_widget(row)

        self.root.ids.status.text = f"تم إنشاء {len(self.usernames)} اقتراحاً"

    def copy_one(self, name):
        Clipboard.copy(name)
        self.root.ids.status.text = f"تم نسخ: {name}"

    def copy_all(self):
        if not self.usernames:
            self.message("ولّد اقتراحات أولاً.")
            return
        Clipboard.copy("\n".join(self.usernames))
        self.root.ids.status.text = "تم نسخ جميع الاقتراحات"

    def save_results(self):
        if not self.usernames:
            self.message("ولّد اقتراحات أولاً.")
            return
        try:
            with open("snap_usernames.txt", "w", encoding="utf-8") as file:
                file.write("\n".join(self.usernames))
            self.message("تم حفظ الملف باسم snap_usernames.txt")
        except OSError:
            self.message("تعذر حفظ الملف في هذا المجلد.")

if __name__ == "__main__":
    SnapHunterApp().run()
