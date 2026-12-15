
import turtle
import random

# Screen
wn = turtle.Screen()
wn.title("Winter Dodge Game")
wn.bgcolor("lightblue")
wn.setup(width=600, height=600)
wn.tracer(0)

# Player
player = turtle.Turtle()
player.shape("circle")
player.color("white")
player.shapesize(2)
player.penup()
player.goto(0, -230)
player.hideturtle()

# Score
score = 0
game_over = False
started = False

board = turtle.Turtle()
board.hideturtle()
board.penup()

# Show score
def show_score():
    board.clear()
    board.goto(0, 250)
    board.color("black")
    board.write(
        "Score: " + str(score),
        align="center",
        font=("Arial", 20, "bold")
    )

# Start screen
def start_screen():
    board.goto(0, 50)
    board.write(
        "WINTER DODGE",
        align="center",
        font=("Arial", 30, "bold")
    )

    board.goto(0, -20)
    board.write(
        "Use A and D to move",
        align="center",
        font=("Arial", 15, "normal")
    )

    board.goto(0, -70)
    board.write(
        "Press SPACE to start",
        align="center",
        font=("Arial", 15, "normal")
    )

# Movement
def move_left():
    if started and not game_over:
        if player.xcor() > -270:
            player.setx(player.xcor() - 20)

def move_right():
    if started and not game_over:
        if player.xcor() < 270:
            player.setx(player.xcor() + 20)

wn.listen()
wn.onkeypress(move_left, "a")
wn.onkeypress(move_right, "d")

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
def end_game():
    global game_over
    game_over = True

    board.clear()
    board.goto(0, 30)
    board.write(
        "GAME OVER!",
        align="center",
        font=("Arial", 30, "bold")
    )

    board.goto(0, -20)
    board.write(
        "Final Score: " + str(score),
        align="center",
        font=("Arial", 20, "normal")
    )

    board.goto(0, -70)
    board.write(
        "Press SPACE to restart",
        align="center",
        font=("Arial", 15, "normal")
    )

# Game movement
def game():
    global score

    if game_over or not started:
        return

    for ball in snowballs[:]:
        ball.sety(ball.ycor() - 5)

        # Check if player hits snowball
        if player.distance(ball) < 30:
            end_game()
            wn.update()
            return

        # Check if snowball is dodged
        if ball.ycor() < -280:
            ball.hideturtle()
            snowballs.remove(ball)
            score += 1
            show_score()

    wn.update()
    wn.ontimer(game, 20)

# Spawn snowballs
def spawn():
    if not game_over and started:
        make_snowball()
        wn.ontimer(spawn, 1200)

# Start game
def start_game():
    global score, game_over, started

    if started and not game_over:
        return

    for ball in snowballs:
        ball.hideturtle()

    snowballs.clear()

    score = 0
    game_over = False
    started = True

    player.goto(0, -230)
    player.showturtle()

    board.clear()
    show_score()

    spawn()
    game()

# Start or restart with space
def space_pressed():
    if not started or game_over:
        start_game()

wn.onkeypress(space_pressed, "space")

# Run
start_screen()
wn.update()
wn.mainloop()

wn.mainloop
