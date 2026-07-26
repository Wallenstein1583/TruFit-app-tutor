from kivy.app import App
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.core.window import Window
from kivy.factory import Factory
from kivy.uix.button import Button
from kivy.metrics import dp
from kivy.uix.widget import Widget

class StoryTab(AnchorLayout):
    pass

class Texts():
    pass

class Frame():
    pass

class FrameText():
    def __init__(self, **kwargs):
        pass

class FrameCharText(FrameText):
    pass

class StorylineMain(App):
    def build(self):
        Window.size = (550, 600)

StorylineMain().run()