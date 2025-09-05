import pygame
import random
import time

# ------------------------ Pygame setup ------------------------
pygame.init()

WIDTH, HEIGHT = 1200, 800
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Squid Game - Red Light Green Light & Voting")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 0, 0)
GREEN = (0, 200, 0)
BLUE = (0, 0, 200)
GRAY = (150, 150, 150)
YELLOW = (255, 255, 0)

FONT = pygame.font.SysFont("arial", 20)
BIG_FONT = pygame.font.SysFont("arial", 40)
clock = pygame.time.Clock()
FPS = 30

FINISH_LINE = 80
VOTE_X_POS = (WIDTH//2 - 150, 200)  # X counter
VOTE_O_POS = (WIDTH//2 + 150, 200)  # O counter

# ------------------------ Player ------------------------
player = pygame.Rect(WIDTH//2, HEIGHT-40, 20, 20)
player_alive = True
player_safe = False

# ------------------------ NPCs ------------------------
TOTAL_NPCS = 456
REBELLIOUS_NPCS = 276
npcs = []
for _ in range(TOTAL_NPCS):
    x = random.randint(20, WIDTH-20)
    y = random.randint(200, HEIGHT-100)
    npcs.append({"rect": pygame.Rect(x, y, 15, 15),
                 "alive": True,
                 "safe": False,
                 "rebellious": False})
rebels = random.sample(npcs, REBELLIOUS_NPCS)
for r in rebels:
    r["rebellious"] = True

# ------------------------ Game variables ------------------------
green_light = True
light_timer = time.time()
light_interval = random.randint(2, 5)
state = "RLGL"  # RLGL = Red Light Green Light, LOBBY = voting

# Voting state vars
voting_started = False
vote_result_shown = False
ai_votes = []

# ------------------------ Functions ------------------------
def switch_light():
    global green_light, light_timer, light_interval
    if time.time() - light_timer > light_interval:
        green_light = not green_light
        light_timer = time.time()
        light_interval = random.randint(2, 5)

def draw_rlgl():
    WIN.fill(WHITE)
    
    # Finish line
    pygame.draw.line(WIN, GRAY, (0, FINISH_LINE), (WIDTH, FINISH_LINE), 5)
    
    # Doll status
    text = BIG_FONT.render("GREEN LIGHT" if green_light else "RED LIGHT", True, GREEN if green_light else RED)
    WIN.blit(text, (WIDTH//2 - text.get_width()//2, 20))
    
    # Player
    if player_alive:
        pygame.draw.rect(WIN, BLUE, player)
    elif player_safe:
        pygame.draw.rect(WIN, GREEN, player)
    else:
        pygame.draw.rect(WIN, RED, player)
    
    # NPCs
    for npc in npcs:
        if npc["alive"]:
            color = BLACK
            if npc["safe"]:
                color = GREEN
            pygame.draw.rect(WIN, color, npc["rect"])
        else:
            pygame.draw.rect(WIN, RED, npc["rect"])
    
    # Stats
    eliminated = sum(1 for npc in npcs if not npc["alive"])
    survived = sum(1 for npc in npcs if npc["safe"])
    stats_text = FONT.render(f"Eliminated: {eliminated} | Survived: {survived}", True, BLACK)
    WIN.blit(stats_text, (10, HEIGHT-30))
    
    pygame.display.update()

def draw_voting(x_count, o_count, voters, player_vote):
    WIN.fill(WHITE)
    title = BIG_FONT.render("Voting Time! Continue the Games?", True, BLACK)
    WIN.blit(title, (WIDTH//2 - title.get_width()//2, 50))
    
    # X and O counters
    pygame.draw.rect(WIN, RED, (VOTE_X_POS[0]-50, VOTE_X_POS[1]-25, 100, 50))
    pygame.draw.rect(WIN, GREEN, (VOTE_O_POS[0]-50, VOTE_O_POS[1]-25, 100, 50))
    x_text = FONT.render("X", True, WHITE)
    o_text = FONT.render("O", True, WHITE)
    WIN.blit(x_text, (VOTE_X_POS[0]-10, VOTE_X_POS[1]-10))
    WIN.blit(o_text, (VOTE_O_POS[0]-10, VOTE_O_POS[1]-10))
    
    # Show vote counts
    vote_text = FONT.render(f"Votes - X: {x_count} | O: {o_count}", True, BLACK)
    WIN.blit(vote_text, (WIDTH//2 - vote_text.get_width()//2, HEIGHT-50))
    
    # Draw NPC voters
    for v in voters:
        pygame.draw.rect(WIN, BLUE, v["rect"])
    
    # Show player's vote if chosen
    if player_vote:
        pv_text = FONT.render(f"Your Vote: {player_vote}", True, BLACK)
        WIN.blit(pv_text, (10, HEIGHT-30))
    
    pygame.display.update()

def voting_result_message(x_count, o_count, player_vote):
    WIN.fill(WHITE)

    if player_vote == "X":
        x_count += 1
    elif player_vote == "O":
        o_count += 1

    if x_count > o_count:
        msg = "We will NOT continue the games"
    else:
        msg = "We will CONTINUE the games"
    
    text = BIG_FONT.render(msg, True, YELLOW)
    WIN.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2))
    pygame.display.update()
    pygame.time.delay(3000)

# ------------------------ Main Loop ------------------------
run = True
while run:
    clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
    
    if state == "RLGL":
        switch_light()
        keys = pygame.key.get_pressed()
        if player_alive and not player_safe:
            if keys[pygame.K_UP]:
                if green_light:
                    player.y -= 3
                else:
                    player_alive = False
            if player.y < FINISH_LINE:
                player_safe = True
        
        # NPCs move
        for npc in npcs:
            if npc["alive"] and not npc["safe"]:
                if green_light:
                    if random.random() < 0.5:
                        npc["rect"].y -= 1
                else:
                    if npc["rebellious"]:
                        if random.random() < 0.01:
                            npc["alive"] = False
                if npc["rect"].y < FINISH_LINE:
                    npc["safe"] = True
        
        draw_rlgl()
        
        # If all NPCs & player finished/died → voting
        if (all(not npc["alive"] or npc["safe"] for npc in npcs) and
            (player_safe or not player_alive)):
            state = "LOBBY"
    
    elif state == "LOBBY":
        if not voting_started:
            ai_votes = []
            voting_started = True
            x_count, o_count = 0, 0
            player_vote = None
            vote_result_shown = False
            
            # Create voter NPCs
            voters = []
            for npc in npcs:
                if npc["alive"] or npc["safe"]:
                    choice = "X" if random.random() < 0.2 else "O"
                    rect = pygame.Rect(random.randint(100, WIDTH-100), HEIGHT-40, 15, 15)
                    voters.append({"rect": rect, "choice": choice, "done": False})
        
        # Move NPCs toward their vote choice
        for v in voters:
            if not v["done"]:
                target = VOTE_X_POS if v["choice"] == "X" else VOTE_O_POS
                dx = target[0] - v["rect"].centerx
                dy = target[1] - v["rect"].centery
                step = 2
                if abs(dx) > step: v["rect"].x += step if dx > 0 else -step
                if abs(dy) > step: v["rect"].y += step if dy > 0 else -step
                if abs(dx) <= step and abs(dy) <= step:
                    v["done"] = True
                    if v["choice"] == "X":
                        x_count += 1
                    else:
                        o_count += 1
        
        # Draw everything
        draw_voting(x_count, o_count, voters, player_vote)
        
        # Handle player clicking X or O
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.MOUSEBUTTONDOWN and player_vote is None:
                mx, my = pygame.mouse.get_pos()
                if VOTE_X_POS[0]-50 <= mx <= VOTE_X_POS[0]+50 and VOTE_X_POS[1]-25 <= my <= VOTE_X_POS[1]+25:
                    player_vote = "X"
                if VOTE_O_POS[0]-50 <= mx <= VOTE_O_POS[0]+50 and VOTE_O_POS[1]-25 <= my <= VOTE_O_POS[1]+25:
                    player_vote = "O"
        
        # Once all NPCs voted + player voted, show result
        if all(v["done"] for v in voters) and player_vote is not None and not vote_result_shown:
            voting_result_message(x_count, o_count, player_vote)
            vote_result_shown = True

pygame.quit()