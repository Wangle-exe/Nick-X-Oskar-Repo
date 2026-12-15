import turtle
import random
import time
import math

# WINTER DODGE
# SPACE: start/restart | WASD or arrows: move | E: switch layers in Level 4
# Levels: 1 (0-9), 2 (10-19), 3 (20-29), 4 (30-49), 5 (50+)

wn = turtle.Screen()
wn.title("Winter Dodge")
wn.bgcolor("#BFE8F5")
wn.setup(width=640, height=680)
wn.tracer(0, 0)

LEFT, RIGHT = -290, 290
BOTTOM, TOP = -290, 290
PLAYER_RADIUS = 20
PLAYER_SPEED = 360
FRAME_MS = 16

SNOW_COLORS = [
    "#FF6B6B",  # Coral red
    "#FFA94D",  # Orange
    "#FFD43B",  # Golden yellow
    "#69DB7C",  # Green
    "#38D9A9",  # Mint
    "#4DABF7",  # Sky blue
    "#9775FA",  # Purple
    "#F06595",  # Pink
    "#A9E34B",  # Lime
    "#DA77F2"   # Magenta
]
LAYER_COLORS = {
    0: ["#FFFFFF", "#DDF4FF", "#BDE8F7", "#EAFBFF"],
    1: ["#D9D7FF", "#BFC8FF", "#AAB8F2", "#ECEBFF"]
}

player = turtle.Turtle()
player.shape("circle")
player.color("white")
player.shapesize(2)
player.penup()
player.hideturtle()

hud = turtle.Turtle()
hud.hideturtle()
hud.penup()
hud.color("#173B55")

# Snow particles are decorative and make the storm visibly affect the arena.
flakes = []
for _ in range(42):
    flake = turtle.Turtle()
    flake.shape("circle")
    flake.color("#FFFFFF")
    flake.shapesize(0.12)
    flake.penup()
    flake.goto(random.uniform(LEFT, RIGHT), random.uniform(BOTTOM, TOP))
    flakes.append(flake)
    flake.hideturtle()

state = "menu"  # menu, playing, transition, game_over
level = 1
score = 0
last_frame = time.perf_counter()
next_spawn = 0.0
next_gust = 0.0
wind_until = 0.0
wind_direction = 1
next_storm = 0.0
storm_warning_until = 0.0
storm_until = 0.0
storm_active = False
storm_warning = False
next_volley = 0.0
volley_warning_until = 0.0
player_layer = 0
last_layer_switch = -100.0
invincible_until = 0.0
transition_started = 0.0
transition_duration = 1.8
transition_target = 1
transition_message = ""
keys = set()
snowballs = []

def write_center(y, message, size=18, color="#173B55"):
    hud.color(color)
    hud.goto(0, y)
    hud.write(message, align="center", font=("Arial", size, "bold"))

def clear_text():
    hud.clear()

def draw_menu():
    clear_text()
    write_center(105, "WINTER DODGE", 34)
    write_center(42, "PRESS SPACE TO START", 20)
    write_center(-20, "LEVEL 1: A / D", 15)
    write_center(-48, "LEVELS 2+: WASD OR ARROW KEYS", 15)
    write_center(-76, "LEVEL 4: E SWITCHES LAYERS", 15)
    write_center(-135, "Dodge, survive, and adapt to each new challenge!", 13)
    write_center(-190, "Good luck!", 16)

def draw_hud(extra=""):
    clear_text()
    layer_text = "  |  Layer: " + ("BLUE" if player_layer else "WHITE") if level == 4 else ""
    write_center(305, f"Score: {score}     Level: {level}{layer_text}", 15)
    if extra:
        write_center(278, extra, 12, "#245D78")

def draw_game_over():
    clear_text()
    write_center(65, "GAME OVER", 34)
    write_center(10, f"Final score: {score}", 20)
    write_center(-48, f"You reached Level {level}", 17)
    write_center(-112, "PRESS SPACE TO PLAY AGAIN", 19)

def random_radius():
    return random.randint(7, 16)

def make_ball(x, y, vx, vy, layer=0, aimed=False):
    ball = turtle.Turtle()
    ball.shape("circle")
    ball.penup()
    ball.speed(0)
    ball.radius = random_radius()
    ball.base_size = ball.radius / 10
    ball.shapesize(ball.base_size)
    ball.color(random.choice(LAYER_COLORS[layer]) if level == 4
               else random.choice(SNOW_COLORS))
    ball.goto(x, y)
    ball.vx, ball.vy = vx, vy
    ball.layer = layer
    ball.aimed = aimed
    ball.bounces = 0
    ball.exiting = False
    snowballs.append(ball)
    return ball

def spawn_level1():
    x = random.uniform(LEFT + 18, RIGHT - 18)
    speed = random.uniform(210, 285)
    make_ball(x, TOP + 15, random.uniform(-18, 18), -speed)

def spawn_from_edge(target_player=False, layer=None):
    edge = random.choice(("top", "bottom", "left", "right"))
    pad = 18
    if edge == "top":
        x, y = random.uniform(LEFT, RIGHT), TOP + pad
    elif edge == "bottom":
        x, y = random.uniform(LEFT, RIGHT), BOTTOM - pad
    elif edge == "left":
        x, y = LEFT - pad, random.uniform(BOTTOM, TOP)
    else:
        x, y = RIGHT + pad, random.uniform(BOTTOM, TOP)
    if target_player:
        tx = player.xcor() + random.uniform(-75, 75)
        ty = player.ycor() + random.uniform(-75, 75)
    else:
        tx, ty = random.uniform(-180, 180), random.uniform(-180, 180)
    dx, dy = tx - x, ty - y
    dist = math.hypot(dx, dy) or 1
    speed = random.uniform(205, 275) + max(0, level - 2) * 9
    make_ball(x, y, dx / dist * speed, dy / dist * speed,
              layer=layer if layer is not None else random.randint(0, 1),
              aimed=target_player)

def remove_ball(ball, award=True):
    if ball in snowballs:
        snowballs.remove(ball)
        ball.hideturtle()
        # Clearing hazards during a level transition never gives points.
        if award and not ball.exiting:
            award_point()

def clear_balls():
    for ball in snowballs[:]:
        remove_ball(ball, award=False)

def level_for_score(value):
    if value < 10: return 1
    if value < 20: return 2
    if value < 30: return 3
    if value < 50: return 4  # Level 4 lasts twice as long.
    return 5

def begin_transition(new_level):
    """Keep the player and animate every existing snowball out of the arena."""
    global state, transition_started, transition_target, transition_message
    global player_layer
    state = "transition"
    transition_started = time.perf_counter()
    transition_target = new_level
    transition_message = f"LEVEL {new_level}"
    keys.clear()
    player_layer = 0
    # Each hazard keeps moving, but curves outward and gradually shrinks.
    for ball in snowballs:
        if ball.exiting:
            continue
        dx, dy = ball.xcor(), ball.ycor()
        dist = math.hypot(dx, dy) or 1
        speed = max(210, math.hypot(ball.vx, ball.vy))
        ball.vx = ball.vx * 0.35 + (dx / dist) * speed * 0.85
        ball.vy = ball.vy * 0.35 + (dy / dist) * speed * 0.85
        ball.exiting = True
        ball.exit_size = ball.shapesize()[0]
    draw_hud(f"Entering Level {new_level}...")

def activate_level(new_level):
    global level, state, next_spawn, next_gust, wind_until, wind_direction
    global next_storm, storm_warning_until, storm_until, storm_active
    global storm_warning, next_volley, volley_warning_until, player_layer
    level = new_level
    state = "playing"
    now = time.perf_counter()
    next_spawn = now + 0.75
    next_gust = now + 3.5
    wind_until = 0
    wind_direction = random.choice((-1, 1))
    next_storm = now + 4.0
    storm_warning_until = storm_until = 0
    storm_active = storm_warning = False
    next_volley = now + 2.5
    volley_warning_until = 0
    player_layer = 0
    # Crucially, do not reposition the player: their last position carries over.
    if level == 1:
        draw_hud("A / D to move")
    elif level == 2:
        draw_hud("Snowballs enter from every edge!")
    elif level == 3:
        draw_hud("CROSSWINDS: paths will bend!")
    elif level == 4:
        draw_hud("TWO LAYERS: press E to switch | 0.5s shield / 3s cooldown")
    else:
        draw_hud("Aimed volleys incoming. Keep moving!")

def award_point():
    global score
    score += 1
    new_level = level_for_score(score)
    if new_level != level:
        begin_transition(new_level)
    else:
        draw_hud()

def start_game():
    global score, state, last_frame, level, last_layer_switch, invincible_until
    score = 0
    last_layer_switch = -100.0
    invincible_until = 0.0
    level = 1
    state = "playing"
    clear_balls()
    player.goto(0, -230)
    player.showturtle()
    activate_level(1)
    last_frame = time.perf_counter()

def end_game():
    global state
    state = "game_over"
    keys.clear()
    player.hideturtle()
    draw_game_over()

def press(key):
    keys.add(key)

def release(key):
    keys.discard(key)

def switch_layer():
    global player_layer, last_layer_switch, invincible_until
    now = time.perf_counter()
    if state != "playing" or level != 4:
        return
    if now - last_layer_switch < 3.0:
        remaining = 3.0 - (now - last_layer_switch)
        draw_hud(f"Layer switch cooling down: {remaining:.1f}s")
        return
    player_layer = 1 - player_layer
    last_layer_switch = now
    invincible_until = now + 0.5
    draw_hud(f"Switched to {'BLUE' if player_layer else 'WHITE'} | shield: 0.5s")

def start_or_restart():
    if state in ("menu", "game_over"):
        start_game()

wn.listen()
for key in ("a", "d", "w", "s", "Left", "Right", "Up", "Down"):
    wn.onkeypress(lambda k=key: press(k), key)
    wn.onkeyrelease(lambda k=key: release(k), key)
wn.onkeypress(switch_layer, "e")
wn.onkeypress(start_or_restart, "space")

def move_player(dt):
    dx = dy = 0
    if "a" in keys or "Left" in keys: dx -= 1
    if "d" in keys or "Right" in keys: dx += 1
    if level >= 2:
        if "w" in keys or "Up" in keys: dy += 1
        if "s" in keys or "Down" in keys: dy -= 1
    if dx or dy:
        length = math.hypot(dx, dy)
        dx, dy = dx / length, dy / length
    if level == 3 and time.perf_counter() < wind_until:
        dx += wind_direction * 0.65
    if level == 4 and storm_active:
        dx += wind_direction * 0.32
    length = math.hypot(dx, dy)
    if length:
        dx, dy = dx / length, dy / length
        player.setx(max(LEFT + PLAYER_RADIUS, min(RIGHT - PLAYER_RADIUS,
                       player.xcor() + dx * PLAYER_SPEED * dt)))
        player.sety(max(BOTTOM + PLAYER_RADIUS, min(TOP - PLAYER_RADIUS,
                       player.ycor() + dy * PLAYER_SPEED * dt)))

def update_flakes(dt, now):
    for flake in flakes:
        if state == "playing" and level == 4 and storm_active:
            flake.showturtle()
            flake.setx(flake.xcor() + (wind_direction * 100 - 25) * dt)
            flake.sety(flake.ycor() - random.uniform(100, 210) * dt)
            if flake.ycor() < BOTTOM:
                flake.goto(random.uniform(LEFT, RIGHT), TOP)
            if flake.xcor() < LEFT: flake.setx(RIGHT)
            if flake.xcor() > RIGHT: flake.setx(LEFT)
        else:
            flake.hideturtle()

def handle_events(now):
    global next_spawn, next_gust, wind_until, wind_direction
    global next_storm, storm_warning_until, storm_until, storm_active
    global storm_warning, next_volley, volley_warning_until

    if level == 1:
        if now >= next_spawn:
            spawn_level1()
            next_spawn = now + max(0.48, 1.05 - score * 0.012)
    elif level == 2:
        if now >= next_spawn:
            spawn_from_edge()
            next_spawn = now + max(0.38, 0.85 - (score - 10) * 0.018)
    elif level == 3:
        if now >= next_spawn:
            spawn_from_edge()
            next_spawn = now + 0.68
        if now >= next_gust:
            wind_direction = random.choice((-1, 1))
            wind_until = now + 2.4
            next_gust = now + random.uniform(5, 7)
            draw_hud("CROSSWIND! Watch your movement!")
    elif level == 4:
        # A clear warning precedes each storm; the storm then lasts five seconds.
        if now >= next_storm and not storm_warning and not storm_active:
            storm_warning = True
            storm_warning_until = now + 3.0
            draw_hud("SNOWSTORM WARNING! Get ready to switch layers!")
        if storm_warning and now >= storm_warning_until:
            storm_warning = False
            storm_active = True
            storm_until = now + 5.0
            wind_direction = random.choice((-1, 1))
            draw_hud("SNOWSTORM! Visibility is low - use E to change layers!")
        if storm_active and now >= storm_until:
            storm_active = False
            next_storm = now + random.uniform(7.0, 9.0)
            draw_hud("Storm cleared. Watch for the next warning.")
        if now >= next_spawn:
            spawn_from_edge(layer=random.randint(0, 1))
            next_spawn = now + (0.52 if storm_active else 0.72)
    elif level >= 5:
        if now >= next_volley:
            volley_warning_until = now + 1.4
            next_volley = now + 5.4
            draw_hud("INCOMING VOLLEY! MOVE!")
        if volley_warning_until and now >= volley_warning_until:
            for _ in range(3):
                spawn_from_edge(target_player=True)
            volley_warning_until = 0
            draw_hud("Volley launched!")
        if now >= next_spawn:
            spawn_from_edge()
            next_spawn = now + 0.72

def update_balls(dt, now):
    for ball in snowballs[:]:
        if ball.exiting:
            ball.setx(ball.xcor() + ball.vx * dt)
            ball.sety(ball.ycor() + ball.vy * dt)
            elapsed = now - transition_started
            scale = max(0.03, ball.exit_size * (1 - elapsed / transition_duration))
            ball.shapesize(scale)
            if (elapsed >= transition_duration or abs(ball.xcor()) > RIGHT + 50 or
                    abs(ball.ycor()) > TOP + 50):
                remove_ball(ball)
            continue

        if level == 3 and now < wind_until:
            ball.vx += wind_direction * 38 * dt
        if level == 4 and storm_active:
            ball.vx += wind_direction * 24 * dt
        ball.setx(ball.xcor() + ball.vx * dt)
        ball.sety(ball.ycor() + ball.vy * dt)

        if level == 3:
            if ball.xcor() < LEFT or ball.xcor() > RIGHT:
                ball.vx *= -1
                ball.bounces += 1
                ball.setx(max(LEFT, min(RIGHT, ball.xcor())))
            if ball.ycor() < BOTTOM or ball.ycor() > TOP:
                ball.vy *= -1
                ball.bounces += 1
                ball.sety(max(BOTTOM, min(TOP, ball.ycor())))
            if ball.bounces >= 3:
                remove_ball(ball, award=True)
                if state != "playing":
                    return
                continue

        shielded = now < invincible_until and level == 4
        layer_matches = level != 4 or ball.layer == player_layer
        if not shielded and layer_matches and player.distance(ball) < PLAYER_RADIUS + ball.radius:
            end_game()
            return

        margin = ball.radius + 20
        if (ball.xcor() < LEFT - margin or ball.xcor() > RIGHT + margin or
                ball.ycor() < BOTTOM - margin or ball.ycor() > TOP + margin):
            remove_ball(ball, award=True)
            if state != "playing":
                return

def game_loop():
    global last_frame, state
    now = time.perf_counter()
    dt = min(now - last_frame, 0.05)
    last_frame = now

    if state == "playing":
        move_player(dt)
        handle_events(now)
        if state == "playing":
            update_balls(dt, now)
    elif state == "transition":
        update_balls(dt, now)
        if now - transition_started >= transition_duration and not snowballs:
            activate_level(transition_target)

    update_flakes(dt, now)
    if state == "transition":
        clear_text()
        write_center(40, transition_message, 30)
        write_center(-8, "The old snowballs are clearing...", 14)
    wn.update()
    wn.ontimer(game_loop, FRAME_MS)

player.hideturtle()
draw_menu()
wn.update()
wn.ontimer(game_loop, FRAME_MS)
wn.mainloop()
