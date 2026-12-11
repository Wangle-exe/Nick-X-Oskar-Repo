# Nick-X-Oskar-Repo

import turtle
import random
from pynput import keyboard

# Create turtle screen
wn = turtle.Screen()
wn.title("Turtle Movement")



# Create turtle
sprite = turtle.Turtle()
sprite.speed(0)
sprite.shape("turtle")
sprite.penup()

sprite.setheading(90)

# Movement settings
move_speed = 5

# Track currently held keys
keys_pressed = set()

# Keyboard press detection
def on_press(key):
    try:
        keys_pressed.add(key.char.lower())
    except AttributeError:
        pass

# Keyboard release detection
def on_release(key):
    try:
        keys_pressed.discard(key.char.lower())
    except AttributeError:
        pass

# Start keyboard listener
listener = keyboard.Listener(
    on_press=on_press,
    on_release=on_release
)
listener.start()

# Continuous side-to-side movement
def move():
    x = sprite.xcor()

    if 'a' in keys_pressed:
        x -= move_speed

    if 'd' in keys_pressed:
        x += move_speed

    sprite.setx(x)

    # Repeat movement
    wn.ontimer(move, 16)

# Click event
def stamp_turtle(x, y):
    sprite.stamp()

    new_color = (
        random.random(),
        random.random(),
        random.random()
    )

    sprite.pencolor(new_color)
    sprite.color(new_color)

            # Start movement loop
move()

# Keep window running
wn.mainloop()
