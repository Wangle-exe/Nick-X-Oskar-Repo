
import turtle
import random
from pynput import keyboard

# Create turtle screen
wn = turtle.Screen()
wn.title("Winter Dodge Game")
wn.bgcolor("lightblue")
wn.tracer(0)

# Player
player = turtle.Turtle()
player.shape("circle")
player.color("white")
player.shapesize(2)
player.penup()
player.goto(0, -230)

# Score
score = 0

board = turtle.Turtle()
board.hideturtle()
board.penup()
board.goto(0, 250)

def show_score():
    board.clear()
    board.goto(0, 250)
    board.write("Score: " + str(score),
                align="center", font=("Arial", 20, "bold"))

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

# Snowballs
snowballs = []

def make_snowball():
    ball = turtle.Turtle()
    ball.shape("circle")
    ball.color("white")
    ball.penup()
    ball.goto(random.randint(-270, 270), 280)
    snowballs.append(ball)

# Game over
game_over = False

def end_game():
    global game_over

    game_over = True
    board.goto(0, 0)
    board.write("GAME OVER! Score: " + str(score),
                align="center", font=("Arial", 20, "bold"))

# Game movement
def game():
    global score

    if game_over:
        return

    # Move player
    if "a" in keys_pressed:
        player.setx(player.xcor() - 7)

    if "d" in keys_pressed:
        player.setx(player.xcor() + 7)

    # Stay inside screen
    if player.xcor() > 280:
        player.setx(280)

    if player.xcor() < -280:
        player.setx(-280)

    # Move snowballs
    for ball in snowballs[:]:
        ball.sety(ball.ycor() - 5)

        # Hit snowball
        if player.distance(ball) < 30:
            end_game()
            return

        # Dodge snowball
        if ball.ycor() < -280:
            ball.hideturtle()
            snowballs.remove(ball)
            score += 1
            show_score()

    wn.update()
    wn.ontimer(game, 20)

# Make snowballs appear
def spawn():
    if not game_over:
        make_snowball()
        wn.ontimer(spawn, 1200)

# Start game
show_score()
spawn()
game()

# Keep window running
wn.mainloop()
