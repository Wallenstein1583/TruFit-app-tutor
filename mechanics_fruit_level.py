from kivy.config import Config
Config.set('graphics', 'width', '550')
Config.set('graphics', 'height', '600')
from kivy.app import App
from kivy.uix.widget import Widget 
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.core.window import Window
from kivy.uix.image import Image
from kivy.properties import Clock
from kivy.metrics import dp
from kivy.animation import Animation
from kivy.properties import NumericProperty
from kivy.properties import ObjectProperty
from kivy.graphics import Line
import random
import pymunk


class CurrentScore(FloatLayout):
    main_layout = ObjectProperty()

class FruitQueue:
    def __init__(self):
        self.items = []
    
    def enqueue(self, fruit_body, fruit_shape, fruit_type, fruit_image):
        """Add first body like an body, then type like a number."""
        self.items.append({
            "body": fruit_body,
            "shape": fruit_shape,
            "type": fruit_type,
            "image": fruit_image
        })
    
    def dequeue(self):
        if self.items:
            return self.items.pop(0)
        return None
    
    def delete(self, index): #delete item at particular place
        if -len(self.items) <= index < len(self.items):
            return self.items.pop(index)
        else:
            print("There is a problem with the index, out of range")

    def get_size(self, index):
        fruit_type = self.get_type(index)
        props = Fruit.fruit_properties.get(fruit_type)
        return props["size"][0]

    def is_empty(self):
        return len(self.items) == 0

    def __len__(self):
        return len(self.items)

    def __getitem__(self, index):
        return self.items[index]
    
    def get_type(self, index):
        return self.items[index]["type"]
    
    def get_pos(self, index):
        current_fruit = self.items[index]
        current_body = current_fruit["body"]
        current_pos = current_body.position
        return current_pos
    
class FruitImage(Image):
    pass

class Fruit(Image):
    fruit_properties = {
        1: {"source": "Images_fruits_play/Fruit_1.png", "size": (60, 60)},
        2: {"source": "Images_fruits_play/Fruit_2.png", "size": (90, 90)},
        3: {"source": "Images_fruits_play/Fruit_3.png", "size": (120, 120)},
        4: {"source": "Images_fruits_play/Fruit_4.png", "size": (150, 150)},
        5: {"source": "Images_fruits_play/Fruit_5.png", "size": (180, 180)},
        6: {"source": "Images_fruits_play/Fruit_6.png", "size": (210, 210)},
        7: {"source": "Images_fruits_play/Fruit_7.png", "size": (240, 240)},
        8: {"source": "Images_fruits_play/Fruit_8.png", "size": (270, 270)},
        9: {"source": "Images_fruits_play/Fruit_9.png", "size": (300, 300)},
        10: {"source": "Images_fruits_play/Fruit_10.png", "size": (330, 330)}
    }
    

    def __init__(self, fruit_type, **kwargs):
        self.fruit_type = fruit_type
        props = self.fruit_properties.get(fruit_type, {})
        # Set default attributes from the dictionary.
        kwargs.setdefault("source", props.get("source", ""))
        kwargs.setdefault("size", props.get("size", (50, 50)))
        kwargs.setdefault("size_hint", (None, None))
        super(Fruit, self).__init__(**kwargs)

class CollisionEffect(Widget):
    def __init__(self, effect_source, pos, size, **kwargs):
        super().__init__(**kwargs)
        self.size = size
        self.pos = pos

        self.effect_image = Image(source=effect_source, size=size, pos=pos)
        self.add_widget(self.effect_image)
        
        anim = Animation(opacity=0, y=self.y + 50, duration=1)
        anim.bind(on_complete=lambda *args: self.cleanup())
        anim.start(self.effect_image)
    
    def cleanup(self):
        if self.parent:
            self.parent.remove_widget(self)

class MainLayout(FloatLayout):
    current_score = NumericProperty(0)
    game_end = False
    gravity_vert = NumericProperty(0)
    gravity_horz = NumericProperty(0)
    max_height = 0.88 * Window.height

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas:
            Line(points=(0, self.max_height, Window.width, self.max_height))

        self.min_height = dp(50)
        self.drop_height = 0.88 * Window.height
        self.left_wall_spacing = 0.075 * Window.width
        self.right_wall_spacing = 0.965 * Window.width

        self.space = pymunk.Space()
        #self.space.gravity = 0, -900  # pixels per second squared
        self.space.gravity = App.get_running_app().gravity_h, -App.get_running_app().gravity_v

        # Create a static floor so the balls will eventually come to rest.
        floor = pymunk.Segment(self.space.static_body, (0, Window.height * 0.075), (Window.width, Window.height * 0.075), 1)
        floor.friction = 0.8
        self.space.add(floor)
        
        wall_left = pymunk.Segment(self.space.static_body, (self.left_wall_spacing, 0), (self.left_wall_spacing, Window.height), 1)
        wall_left.friction = 0.7
        self.space.add(wall_left)
        
        wall_right = pymunk.Segment(self.space.static_body, (self.right_wall_spacing, 0), (self.right_wall_spacing, Window.height), 1)
        wall_right.friction = 0.7
        self.space.add(wall_right)

        self.fruit_queue = FruitQueue()
        self.can_add_fruit = True
        Clock.schedule_interval(self.update_game, 1/60)

    def get_score(self):
        return self.current_score
    
    def get_game_end(self):
        return self.game_end

    def update_game(self, dt):
        self.space.step(dt)

        for item in self.fruit_queue.items:
            pos_y = item["body"].position[1]
            radius = item["image"].size[0] / 2
            bottom_pos = pos_y - radius
            if bottom_pos >= self.max_height:
                self.game_end = True
            
        # update each Image widget's pos based on its physics body's position
        for item in self.fruit_queue.items:
            pos = item["body"].position
            radius = item["image"].size[0] / 2
            # Update the image's position so that its center matches the physics body position
            item["image"].pos = (pos.x - radius, pos.y - radius)

        if self.check_collision() != False:
            same_type, i_index, j_index = self.check_collision()
            if same_type: # MAIN LOGIC FOR COLLISION
                self.merge(i_index, j_index)

    def add_body(self, type, mass_passed, pos_x, pos_y):
        radius = Fruit.fruit_properties[type]["size"][0] / 2 # access dictionary, type 1, size, width / 2
        mass = mass_passed
        pos_x = pos_x
        pos_y = pos_y
        moment = pymunk.moment_for_circle(mass, 0, radius)
        body = pymunk.Body(mass, moment)
        body.position = pos_x, pos_y
        shape = pymunk.Circle(body, radius)
        shape.friction = 0.99
        self.space.add(body, shape)

        fruit_source = Fruit.fruit_properties[type]["source"]

        fruit_image = FruitImage(source=fruit_source, size_hint=(None, None), size=(radius*2, radius*2))
        fruit_image.pos = (body.position.x - radius, body.position.y - radius)
        self.add_widget(fruit_image)

        self.fruit_queue.enqueue(body, shape, type, fruit_image)

    def on_touch_down(self, touch):
        if self.can_add_fruit: # if the time has passed
            if self.left_wall_spacing < touch.x < self.right_wall_spacing:
                # check the tocuh is inside the walls
                pos_x = touch.x
                type = random.randint(1, 3)
                mass = type * 100
                self.add_body(type, mass, pos_x, self.drop_height)
                self.can_add_fruit = False # don't add fruits right after it
                Clock.schedule_once(self.reset_fruit_call, 0.5) # time between touches
                return super(MainLayout, self).on_touch_down(touch)
                 
    def reset_fruit_call(self, dt):
        self.can_add_fruit = True

    def check_collision(self):
        num_fruits = len(self.fruit_queue.items)
        # Use nested loops to check every unique pair of fruits.
        # i and j are indices in the fruit queue.
        # compare fruits i and j with j > i.
        if num_fruits >= 2:
            for i in range(num_fruits - 1):
                for j in range(i + 1, num_fruits):

                    fruit_body1 = self.fruit_queue.items[i]["body"]
                    fruit_body2 = self.fruit_queue.items[j]["body"]
                    type1 = self.fruit_queue.items[i]["type"]
                    type2 = self.fruit_queue.items[j]["type"]
                    radius1 = Fruit.fruit_properties[type1]["size"][0] / 2
                    radius2 = Fruit.fruit_properties[type2]["size"][0] / 2

                    center_dist = ((fruit_body1.position[0] - fruit_body2.position[0])**2 + (fruit_body1.position[1] - fruit_body2.position[1])**2) ** 0.5

                    if center_dist < (radius1 + radius2): # if the distance between their centres is less than sum of their radii
                        if type1 == type2:
                            same_type = True
                            self.current_score += type1
                            return same_type, i, j
            return False
        else:
            return False


    def merge(self, i, j):
        if 1 <= self.fruit_queue.items[i]["type"] <= 10:
            fruit_body1 = self.fruit_queue.items[i]["body"]
            fruit_body2 = self.fruit_queue.items[j]["body"]
            fruit_shape1 = self.fruit_queue.items[i]["shape"]
            fruit_shape2 = self.fruit_queue.items[j]["shape"]
            # Compute the new x position as the average
            new_x = (fruit_body1.position[0] + fruit_body2.position[0]) / 2 # its CENTER!!!!!!
            new_y = (fruit_body1.position[1] + fruit_body2.position[1]) / 2
            new_type = self.fruit_queue.items[i]["type"] + 1  # Merged fruit is one type higher
            
            # Create the new merged fruit of class Fruit
            new_fruit = Fruit(fruit_type=new_type)
            new_fruit.pos = (new_x, new_y) # its radius of the new type fruit
            mass = new_type * 100

            # Remove the colliding fruits from the widget tree.
            self.remove_widget(self.fruit_queue.items[i]["image"])
            self.remove_widget(self.fruit_queue.items[j]["image"])

            self.space.remove(fruit_body1, fruit_shape1) #remove body and shape from space
            self.space.remove(fruit_body2, fruit_shape2)
            
            # Remove them from the queue.
            # IMPORTANT: Remove the item with the higher index first,
            # so that the lower index remains valid.
            if j > i:
                self.fruit_queue.delete(j)
                self.fruit_queue.delete(i)
            else:
                self.fruit_queue.delete(i)
                self.fruit_queue.delete(j)
            
            # Add the new merged fruit to the widget tree and the queue
            if new_type <= 10:
                self.add_body(new_type, mass, new_x, new_y)


class MechanicsLevels(App):
    def build(self):
        return MainLayout()


#MechanicsLevels().run()