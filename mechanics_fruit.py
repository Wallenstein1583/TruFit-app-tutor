from kivy.app import App
from kivy.uix.widget import Widget 
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.core.window import Window
from kivy.uix.image import Image
from kivy.properties import Clock
from kivy.metrics import dp
from kivy.properties import NumericProperty
from kivy.animation import Animation
import math
from functools import partial


class FruitQueue:
    def __init__(self):
        self.items = []
    
    def enqueue(self, fruit_widget, fruit_type):
        """Add first widget like an image, then type like a number."""
        self.items.append({
            "widget": fruit_widget,
            "type": fruit_type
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


class Fruit(Image):
    fruit_type = NumericProperty(1)
    # Centralized dictionary mapping fruit types to properties.
    fruit_properties = {
        1: {"source": "Images_fruits_play/Fruit_1.png", "size": (60, 60)},
        2: {"source": "Images_fruits_play/Fruit_2.png", "size": (90, 90)},
        3: {"source": "Images_fruits_play/Fruit_3.png", "size": (120, 120)},
        4: {"source": "Images_fruits_play/Fruit_4.png", "size": (150, 150)},
        5: {"source": "Images_fruits_play/Fruit_5.png", "size": (130, 130)},
        6: {"source": "Images_fruits_play/Fruit_6.png", "size": (150, 150)},
        7: {"source": "Images_fruits_play/Fruit_7.png", "size": (170, 170)},
        8: {"source": "Images_fruits_play/Fruit_8.png", "size": (190, 190)},
        9: {"source": "Images_fruits_play/Fruit_9.png", "size": (210, 210)},
        10: {"source": "Images_fruits_play/Fruit_10.png", "size": (230, 230)}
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
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.fruit_queue = FruitQueue()
        self.min_height = dp(50)
        self.drop_height = 660
        self.collision_counter = 0
        self.res_i = -1
        self.res_j = -1

    def spawn_fruit(self, touch, fruit_type):
        """Create and add a Fruit to the layout based on the fruit_type."""
        # Center the fruit on the touch x position.
        props = Fruit.fruit_properties.get(fruit_type) # allow for changing fruit size
        fruit = Fruit(fruit_type=fruit_type, pos=(touch.x - props["size"][0] / 2, self.drop_height))
        self.add_widget(fruit)
        self.fruit_queue.enqueue(fruit, fruit_type)
        return fruit

    def on_touch_down(self, touch):
        if self.fruit_queue: #don't remove or last item in the list is out of range
            last_fruit = self.fruit_queue.items[-1]
            last_fruit_widget = last_fruit["widget"]
        # Create a new fruit image at the touch position
        if not self.fruit_queue.items or last_fruit_widget.pos[1] == self.min_height: #don't let a new fruit fall until previous landed
           fruit_type = 1
           self.spawn_fruit(touch, fruit_type)
           return super(MainLayout, self).on_touch_down(touch)
    
    def on_touch_move(self, touch): # FIXed IT
        fruit = self.fruit_queue.items[-1]
        fruit_widget = fruit["widget"]
        fruit_size = self.fruit_queue.get_size(-1)
        if not self.fruit_queue.items or fruit_widget.pos[1] == self.drop_height:
            fruit_widget.pos = (touch.x - fruit_size / 2, 660)
        return super().on_touch_move(touch)

    def on_touch_up(self, touch):
        if len(self.fruit_queue.items) > 0:
            self.fall_event = Clock.schedule_interval(self.move_down, 1/50)
        return super().on_touch_up(touch)
        
    
    def move_down(self, dt): # DON'T REMOVE dt
            if len(self.fruit_queue) == 0:
                return False  # No fruit to move, so unschedule this event

            if self.check_collision(): # MAIN LOGIC FOR COLLISION
                if self.fruit1_type == self.fruit2_type:
                    self.merge()
                    Clock.unschedule(self.move_down)
                else:
                    Clock.schedule_interval(self.arc_movement, 1/45)
                    Clock.unschedule(self.move_down)
            else: # falling
                last_fruit = self.fruit_queue.items[-1]
                last_widget = last_fruit["widget"]
                x, y = last_widget.pos
                if y <= self.min_height: # check if reached the floor
                    y = self.min_height
                    last_widget.pos = (x, y)
                    Clock.unschedule(self.move_down)
                    return False  # Returning False stops the scheduler
                else:
                    dy = dp(6) # Define a constant falling speed
                    new_y = y - dy
                    last_widget.pos = (x, new_y) # falling
                    return True
        
    def on_fruit_collision(self, collision_pos, fruit_size):
        effect_source = "Images/hearts_circular_effect.png"
        effect_size = (fruit_size * 2, fruit_size * 2)
        
        # Create the effect widget at the collision position
        effect = CollisionEffect(effect_source, pos=collision_pos, size=effect_size)
        
        self.add_widget(effect)

    def check_collision(self):
            num_fruits = len(self.fruit_queue.items)
            #num_collision = 0
            # Use nested loops to check every unique pair of fruits.
            # i and j are indices in the fruit queue.
            # compare fruits i and j with j > i.
            for i in range(num_fruits - 1):
                for j in range(i + 1, num_fruits):
                    self.fruit1_queue_pos = i
                    self.fruit2_queue_pos = j

                    fruit1 = self.fruit_queue.items[i]
                    fruit2 = self.fruit_queue.items[j]
                    self.fruit1_type = fruit1["type"]
                    self.fruit2_type = fruit2["type"]
                    self.fruit1_widget = fruit1["widget"]
                    self.fruit2_widget = fruit2["widget"]

                    self.radius1 = self.fruit_queue.get_size(i) / 2
                    self.radius2 = self.fruit_queue.get_size(j) / 2
                    
                    center_1_x = self.fruit1_widget.pos[0] + self.radius1 # lower fruit
                    center_1_y = self.fruit1_widget.pos[1] + self.radius1
                    center_2_x = self.fruit2_widget.pos[0] + self.radius2 # higher fruit
                    center_2_y = self.fruit2_widget.pos[1] + self.radius2


                    center_dist = ((center_2_x - center_1_x)**2 + (center_2_y - center_1_y)**2) ** 0.5

                    print(self.fruit1_queue_pos != self.res_i)
                    print(self.fruit2_queue_pos != self.res_j)
                    print(center_dist < (self.radius1 + self.radius2))

                    if self.fruit1_queue_pos != self.res_i and self.fruit2_queue_pos != self.res_j and center_dist < (self.radius1 + self.radius2):
                        return True

                    # if the distance between their centres is less than sum of their radii


    def merge(self):
        merged_any = True
        while merged_any:
            merged_any = False  # Reset flag each time we start scanning
            num_fruits = len(self.fruit_queue.items)
            if num_fruits < 2:
                break
                    
            if 1 <= self.fruit1_type <= 10:
                # Compute the new x position as the average
                new_x = (self.fruit1_widget.pos[0] + self.fruit2_widget.pos[0]) / 2
                new_type = self.fruit1_type + 1  # Merged fruit is one type higher
                
                # Create the new merged fruit of class Fruit
                new_fruit = Fruit(fruit_type=new_type)
                new_fruit.pos = (new_x, self.min_height)
                
                # Remove the colliding fruits from the widget tree.
                self.remove_widget(self.fruit1_widget)
                self.remove_widget(self.fruit2_widget)
                
                # Remove them from the queue.
                # IMPORTANT: Remove the item with the higher index first,
                # so that the lower index remains valid.
                if self.fruit2_queue_pos > self.fruit1_queue_pos:
                    self.fruit_queue.delete(self.fruit2_queue_pos)
                    self.fruit_queue.delete(self.fruit1_queue_pos)
                else:
                    self.fruit_queue.delete(self.fruit1_queue_pos)
                    self.fruit_queue.delete(self.fruit2_queue_pos)
                
                # Add the new merged fruit to the widget tree and the queue.
                if new_type <= 10:
                    self.add_widget(new_fruit)
                    # CAN BE A PROBLEM
                    self.on_fruit_collision(new_fruit.pos, self.radius1)
                    self.fruit_queue.enqueue(new_fruit, new_type)
                
                #self.collision_counter -= 1

                # A merge occurred, so set the flag and break out of both loops to restart checking.
                merged_any = True
                break
            if merged_any:
                break  # Restart scanning from scratch since the queue has changed.

    def arc_movement(self, dt): # don't delete dt
        #print("in the arc begin collision counter", self.collision_counter)
        self.res_i = self.fruit1_queue_pos
        self.res_j = self.fruit2_queue_pos
        new_x, new_y = self.fruit2_widget.pos
        center_1_x = self.fruit1_widget.pos[0] + self.radius1 # lower fruit
        center_1_y = self.fruit1_widget.pos[1] + self.radius1
        center_2_x = self.fruit2_widget.pos[0] + self.radius2 # higher fruit
        center_2_y = self.fruit2_widget.pos[1] + self.radius2
        dist_x = center_2_x - center_1_x
        dist_y = center_2_y - center_1_y
        center_distance = ((center_2_x - center_1_x)**2 + (center_2_y - center_1_y)**2) ** 0.5
        sin_a = dist_y / center_distance
        cos_a = dist_x / center_distance
        new_y -= cos_a * dt * 10
        
        if new_y >= center_1_y:
            new_x += sin_a * dt * 10
            self.fruit2_widget.pos = (new_x, new_y)
            print("actually rolling")
        elif new_y <= self.min_height or self.check_collision():
            print("terminating arc")
            self.fruit2_widget.pos = (new_x, new_y)
            print(self.check_collision())
            Clock.unschedule(self.arc_movement)
        #elif dist_x <= self.radius1 + self.radius2 and dist_y <= 0:
         #   new_y -= dt
          #  self.fruit2_widget.pos = (new_x, new_y)
           # print("falling")
        else:
            new_y -= dt
            self.fruit2_widget.pos = (new_x, new_y)
            print("falling")





        """if new_y <= self.min_height:
            print("collision or min height, stopping")
            #new_y = self.min_height
            #self.fruit2_widget.pos = (new_x, new_y)
            #print("unschedule")
            Clock.unschedule(self.arc_movement)
        elif self.min_height < new_y < center_1_y:
            new_y -= dp(4)
            print("falling")
        else:
            self.fruit2_widget.pos = (new_x, new_y)
            print("actually rolling")"""


class MainMechanics(App):
    def build(self):
        Window.size = (550, 600)
        return MainLayout()


MainMechanics().run()
