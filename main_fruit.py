import kivy
from kivy.app import App
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.core.window import Window
from kivy.properties import NumericProperty
from kivy.properties import ObjectProperty
from kivy.properties import BooleanProperty
from kivy.properties import StringProperty
from kivy.properties import Clock
from mechanics_fruit_level import MainLayout
from kivy.graphics import Color, Rectangle

kivy.require('1.9.0')


min_ratio = 2 / 3 # height/width must not go below this
max_ratio = 2 # height/width must not go above this

min_width = 400
min_height = 400

def keep_proportion(instance, size):
    width, height = size
    ratio = width / height

    if ratio > max_ratio: # Too wide: shrink width to max allowed
        width = int(height * max_ratio)
    elif ratio < min_ratio: # Too tall: shrink height to min allowed
        height = int(width / min_ratio)

    # Avoid feedback loop by checking if correction is needed
    if (width, height) != size:
        Window.size = (width, height)

class WelcomeScreen(Screen):
    pass

class CurrentScore(FloatLayout):
    score = NumericProperty(0)

class YouPassed(FloatLayout):
    passed_level = NumericProperty(0)

class YouFailed(FloatLayout):
    def on_touch_down(self, touch):
        # Remove self from parent
        if self.parent:
            app = App.get_running_app() # get the app
            manager = app.root  # root is screen manager
            manager.current = "main" # set to main screen after click
            self.parent.remove_widget(self)
        return True  # don’t propagate this touch further

class ArcadeScreen(Screen):
    main_layout = ObjectProperty()
    image_is_added = False
    current_score = NumericProperty(0)
    game_end = False
    add_sparkle = NumericProperty(0)

    #def _on_bg_change(self, app, new_src):
     #   # This method is called whenever app.equipped_background changes
      #  self._bg_rect.source = new_src

    def on_enter(self):
        #with self.canvas:
            #self.bg = Rectangle(size=self.size,source = app.equipped_background)
        self.fruit_game = MainLayout()
        self.image_is_added = False
        #self.fruit_game.space.gravity = (App.get_running_app().gravity_h, -App.get_running_app().gravity_v)
        self.current_score = self.fruit_game.get_score()
        self.add_widget(self.fruit_game)
        self.my_only_label = CurrentScore()
        self.fail_image = YouFailed()

        # Bind main layout's current_score to CurrentScore's score
        self.bind(current_score=self.my_only_label.setter('score'))

        self.add_widget(self.my_only_label)

        Clock.schedule_interval(self.update, 1/2)

    def on_leave(self):
        self.remove_widget(self.fruit_game)
        self.remove_widget(self.my_only_label)
        main_screen = self.manager.get_screen("main")
        main_screen.current_sparkle += self.current_score
        self.current_score = 0

    def update(self, dt):
        self.current_score = self.fruit_game.get_score()
        if not self.image_is_added:
            self.game_end = self.fruit_game.get_game_end()

        if self.game_end:
            self.game_end = False
            self.remove_widget(self.fruit_game)
            self.remove_widget(self.my_only_label)
            #self.fail_image = YouFailed()
            self.add_widget(self.fail_image)
            self.image_is_added = True
         
class LevelScreen(Screen):
    main_layout = ObjectProperty()
    pass_scores = [20, 40, 100, 200, 500, 1000, 5000, 10000]
    image_is_added = False
    current_score = NumericProperty(0)
    current_level = NumericProperty(1)
    add_sparkle = NumericProperty(0)
    add_essence = NumericProperty(0)
    game_end = False
    current_score_to_pass = NumericProperty(pass_scores[0])

    def on_enter(self):
        #self.current_level = App.get_running_app().current_level
        self.fruit_game = MainLayout()
        self.current_score = self.fruit_game.get_score()
        self.add_widget(self.fruit_game)
        self.my_only_label = CurrentScore()
        self.passed_image = YouPassed()

        # Bind main layout's current_score to CurrentScore's score
        self.bind(current_score=self.my_only_label.setter('score'))
        self.bind(current_level=self.passed_image.setter('passed_level'))

        self.add_widget(self.my_only_label)
        Clock.schedule_interval(self.update, 1/2)

    def update(self, dt):
        self.game_end = self.fruit_game.get_game_end()
        self.current_score_to_pass = self.pass_scores[self.current_level- 1]
        if self.game_end:
            self.current_score = 0
            self.game_end = False
            self.remove_widget(self.fruit_game)
            self.remove_widget(self.my_only_label)
            self.fail_image = YouFailed()
            self.add_widget(self.fail_image)
            self.image_is_added = True

        self.current_score = self.fruit_game.get_score()
        if self.current_score >= self.pass_scores[self.current_level - 1]:
            #print("you passed the level!")
            self.remove_widget(self.fruit_game)
            self.remove_widget(self.my_only_label)
            self.add_widget(self.passed_image)
            self.image_is_added = True
            main_screen = self.manager.get_screen("main")
            main_screen.current_sparkle += self.current_score
            main_screen.current_essence += 1
            self.current_score = 0
            self.current_level += 1
        #    app = App.get_running_app()
         #   app.set_current_level(self.current_level)

    def on_touch_down(self, touch):
        if self.image_is_added:
            self.remove_widget(self.passed_image)
            self.image_is_added = False
            self.fruit_game = MainLayout()
            self.current_score = self.fruit_game.get_score()
            self.add_widget(self.my_only_label)
            self.add_widget(self.fruit_game)
        return super(LevelScreen, self).on_touch_down(touch)
    
    def on_leave(self):
        self.remove_widget(self.fruit_game)
        self.remove_widget(self.my_only_label)
        main_screen = self.manager.get_screen("main")
        main_screen.current_sparkle += self.current_score
        self.current_score = 0

class SettingsScreen(Screen):
    #horizontal_gravity = gr_hr_slider.value
    def on_slider_h(self, widget):
        horizontal_gravity = widget.value
        
    def on_slider_v(self, widget):
        vertical_gravity = widget.value
        test_var = self.vertical_gravity_slider

class ShopScreen(Screen):
    pass

class MainScreen(Screen):
    current_sparkle = NumericProperty(0)
    current_essence = NumericProperty(0)
    equipped_background = StringProperty("Images_fruits_play/Background_play_1.jpg")

    def set_sparkle_add(self, add_sparkle):
        self.current_sparkle += add_sparkle

    def set_essence_add(self, essence):
        self.current_essence = essence

    def get_sparkle(self):
        return self.current_sparkle

class StorylineManagerScreen(Screen):
    pass

class FruitMergeApp(App):
    equipped_background = StringProperty("Images_fruits_play/Background_play_1.jpg")
    large_text = BooleanProperty(False)
    gravity_v = NumericProperty(900)
    gravity_h = NumericProperty(900)
    cave_disabled = BooleanProperty(False)

    def buy_background(self, background_name, cost):
        app = App.get_running_app() # get the app
        manager = app.root  # root is screen manager
        main_screen = manager.get_screen("main")
        self.sparkles = main_screen.get_sparkle()
        if self.sparkles >= cost:
            main_screen.set_sparkle_add(-cost)
            self.equipped_background = background_name
            self.cave_disabled = True
        else:
            print("Not enough sparkles!")

    def build(self):
        Window.size = (550, 600)

        Window.bind(size=keep_proportion)

        sm = ScreenManager()
        sm.add_widget(WelcomeScreen(name='welcome'))
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(ShopScreen(name='shop'))
        sm.add_widget(SettingsScreen(name='settings'))
        sm.add_widget(StorylineManagerScreen(name='storyscreen'))
        sm.add_widget(ArcadeScreen(name='arcadescreen'))
        sm.add_widget(LevelScreen(name='levelscreen'))

        return sm


FruitMergeApp().run()