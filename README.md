import turtle
import random

# Set up the game screen
wn = turtle.Screen()
wn.title("Winter Dodge Game")
wn.bgcolor("lightblue")
wn.setup(width=600, height=600)
wn.tracer(0)

# Create the player
player = turtle.Turtle()
player.shape("circle")
player.color("white")
player.shapesize(2)
player.penup()
player.goto(0, -230)
player.hideturtle()

# Store game information
score = 0
game_over = False
started = False
scores = []

# Create the score display
board = turtle.Turtle()
board.hideturtle()
board.penup()

# Display the current score
def show_score():
    board.clear()
    board.goto(0, 250)
    board.color("darkblue")

    # Change the score text
    score_text = "Score:"

    board.write(
        score_text + str(score),
        align="center",
        font=("Arial", 20, "bold")
    )

# Display the start instructions
def start_screen():
    board.goto(0, 60)
    board.color("darkblue")
    board.write(
        "WINTER DODGE",
        align="center",
        font=("Arial", 30, "bold")
    )
    #Instructions on how to play and start
    board.goto(0, 10)
    board.color("black")
    board.write(
        "Use A and D to move",
        align="center",
        font=("Arial", 15, "normal")
    )

    board.goto(0, -40)
    board.write(
        "Press SPACE to start",
        align="center",
        font=("Arial", 15, "normal")
    )

# Move the player left
def move_left():
    # Only allow movement while the game is actively running
    if started and not game_over:
        # Prevent the player from moving past the left edge of the screen
        if player.xcor() > -270:
            player.setx(player.xcor() - 20)

# Move the player right
def move_right():
    # Only allow movement while the game is actively running
    if started and not game_over:
        # Prevent the player from moving past the right edge of the screen
        if player.xcor() < 270:
            player.setx(player.xcor() + 20)

# Set up keyboard controls
wn.listen()
wn.onkeypress(move_left, "a")
wn.onkeypress(move_right, "d")

# Create a list for the snowballs that are already on the screen
snowballs = []

# Make a new falling snowball
def make_snowball():
    ball = turtle.Turtle()
    ball.shape("circle")
    ball.color(random.choice(["white", "white", "lightcyan"]))
    ball.shapesize(random.uniform(0.8, 1.3))
    ball.penup()
    ball.goto(random.randint(-270, 270), 280)
    snowballs.append(ball)

# Show the game over screen
def end_game():
    global game_over
    game_over = True

    # Save the score in the scores list
    scores.append(score)

    board.clear()
    board.goto(0, 30)
    board.color("darkblue")
    board.write(
        "GAME OVER!",
        align="center",
        font=("Arial", 30, "bold")
    )
    #Creates the text and background for score display
    board.goto(0, -20)
    board.color("black")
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

# Move snowballs and check for collisions
def game():
    global score

    # Stop the game loop if the game has not started or is over
    if game_over or not started:
        return

    # Loop through each active snowball and move it down the screen
    for ball in snowballs[:]:
        ball.sety(ball.ycor() - 5)

        # End the game if the player collides with a snowball
        if player.distance(ball) < 30:
            end_game()
            wn.update()
            return

        # Remove the snowball and add a point if it passes the bottom edge
        if ball.ycor() < -280:
            ball.hideturtle()
            snowballs.remove(ball)
            score += 1
            show_score()

    # Update the screen and repeat
    wn.update()
    wn.ontimer(game, 20)

# Create snowballs repeatedly
def spawn():
    # Spawn a new snowball every 1.2 seconds while the game is active
    if not game_over and started:
        make_snowball()
        wn.ontimer(spawn, 1200)

# Start or restart the game
def start_game():
    global score, game_over, started

    # Prevent restarting if a game is already in progress
    if started and not game_over:
        return

    # Loop through and hide all leftover snowballs from the previous round
    for ball in snowballs:
        ball.hideturtle()

    snowballs.clear()

    # Reset the game
    score = 0
    game_over = False
    started = True

    player.goto(0, -230)
    player.showturtle()

    board.clear()
    show_score()

    # Start the game functions
    spawn()
    game()

# Start the game when SPACE is pressed
def space_pressed():
    # Start a new game only if on the start screen or game over screen
    if not started or game_over:
        start_game()

# Listen for the SPACE key
wn.onkeypress(space_pressed, "space")

# Display the start screen
start_screen()
wn.update()
wn.mainloop()

