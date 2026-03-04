import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Gdk
import threading

from model import GrammarModel

class TextLy(Gtk.Window):
    def __init__(self):
        super().__init__(title="TextLy")
        self.set_default_size(1000, 800)

        self.model = GrammarModel()
        self.load_css()

        # Layout
        hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.add(hbox)

        # Input
        self.textView = Gtk.TextView()
        self.buffer = self.textView.get_buffer()
        self.buffer.connect("changed", self.on_text_change)

        scroll_left = Gtk.ScrolledWindow()
        scroll_left.set_hexpand(True)
        scroll_left.add(self.textView)
        hbox.pack_start(scroll_left, True, True, 0)

        # Output
        self.outputBox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        scroll_right = Gtk.ScrolledWindow()
        scroll_right.set_hexpand(True)
        scroll_right.add(self.outputBox)
        hbox.pack_start(scroll_right, True, True, 0)

        self.timeout = None

    def on_text_change(self, _buffer):
        if self.timeout:
            GLib.source_remove(self.timeout)
        self.timeout = GLib.timeout_add(1000, self.handle_text)

    def handle_text(self):
        start, end = self.buffer.get_bounds()
        text = self.buffer.get_text(start, end, True)

        def fetch_and_display():
            try:
                suggestions = self.model.correct(text)
                GLib.idle_add(self.display_output, suggestions)
            except Exception as e:
                print(" Fetch error:", e)
            self.timeout = None

        threading.Thread(target=fetch_and_display).start()
        return False

    def display_output(self, suggestions):
        for child in self.outputBox.get_children():
            self.outputBox.remove(child)

        for item in suggestions:
            incorrect = Gtk.Label(label=f" Incorrect: {item.get('incorrect', '')}")
            incorrect.set_xalign(0)
            correct = Gtk.Label(label=f" Correct: {item.get('correct', '')}")
            correct.set_xalign(0)
            reason = Gtk.Label(label=f" Reason: {item.get('reason', '')}")
            reason.set_xalign(0)

            for label in (incorrect, correct, reason):
                label.get_style_context().add_class("text")

            frame = Gtk.Frame()
            frame.get_style_context().add_class("highlight")

            vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
            vbox.set_margin_top(8)
            vbox.set_margin_bottom(8)
            vbox.set_margin_start(12)
            vbox.set_margin_end(12)

            vbox.pack_start(incorrect, False, False, 0)
            vbox.pack_start(correct, False, False, 0)
            vbox.pack_start(reason, False, False, 0)

            frame.add(vbox)
            self.outputBox.pack_start(frame, False, False, 8)

        self.outputBox.show_all()

    def load_css(self):
        css_provider = Gtk.CssProvider()
        css_provider.load_from_data(b"""
            .highlight {
                background-color: #FDAB9E;
                border-radius: 6px;
            }
            .text {
                color: #000;
                font-size: 13px;
                padding: 6px;
                font-weight: bold;
            }
        """)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

if __name__ == "__main__":
    win = TextLy()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
