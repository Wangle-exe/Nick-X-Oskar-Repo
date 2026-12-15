# Nick-X-Oskar-Repo


import turtle

import random

from pynput import keyboard

# Screen

wn = turtle.Screen()

wn.title("Winter Dodge Game")

wn.bgcolor("lightblue")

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

    board.write("Score: " + str(score),

                align="center", font=("Arial", 20, "bold"))

show_score()

# Keyboard

keys = set()

def press(key):

    try:

        keys.add(key.char.lower())

    except:

        pass

def release(key):

    try:

        keys.discard(key.char.lower())

    except:

        pass

listener = keyboard.Listener(on_press=press, on_release=release)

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

    if "a" in keys:

        player.setx(player.xcor() - 7)

    if "d" in keys:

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

wn.tracer(0)

spawn()

game()

wn.mainloop
