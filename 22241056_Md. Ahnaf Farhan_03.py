from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import time

camera_frozen_in_cheat = False
frozen_camera_angle = 0 

# Window configuration
WIN_WIDTH, WIN_HEIGHT = 1000, 800
ARENA_SIZE = 600
ASPECT_RATIO = WIN_WIDTH / WIN_HEIGHT

# Camera setup

cam_rotation = 0
cam_elevation = 600
cam_distance = 600

# Player configuration
hero_pos = [0, 0, 0]
hero_angle = 0
move_speed = 8
turn_rate = 5
player_health = 5
player_score = 0

# Bullets and Enemies
projectiles = []
enemy_list = []
miss_counter = 0
max_misses = 10
bullet_size = 8
bullet_velocity = 8

# Flags
first_person = False
auto_fire_enabled = False
auto_targeting = False
game_has_ended = False
cheat_mode_active = False

# Enemy dynamics
enemy_scale = 1.0
scaling_timer = 0
enemy_velocity = 0.01
max_enemies = 5
enemy_hit_threshold = 60

# Border color list
border_colors = [(0,1,0), (0,0,1), (1,1,1), (0,1,1)]

def display_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_WIDTH, 0, WIN_HEIGHT)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def initialize_enemies():
    enemy_list.clear()
    for _ in range(max_enemies):
        spawn_enemy()

def spawn_enemy():
    while True:
        ex = random.uniform(-ARENA_SIZE + 100, ARENA_SIZE - 100)
        ey = random.uniform(-ARENA_SIZE + 100, ARENA_SIZE - 100)
        if math.hypot(hero_pos[0] - ex, hero_pos[1] - ey) > 200:
            enemy_list.append([ex, ey, 0])
            break

def move_enemies():
    for enemy in enemy_list:
        dx = hero_pos[0] - enemy[0]
        dy = hero_pos[1] - enemy[1]
        distance = math.hypot(dx, dy)
        if distance != 0:
            enemy[0] += (dx / distance) * enemy_velocity * 50
            enemy[1] += (dy / distance) * enemy_velocity * 50

def update_projectiles():
    global miss_counter, game_has_ended, projectiles
    new_projectiles = []
    for proj in projectiles:
        rad = math.radians(proj[2])
        proj[0] += bullet_velocity * math.cos(rad)
        proj[1] += bullet_velocity * math.sin(rad)

        if -ARENA_SIZE <= proj[0] <= ARENA_SIZE and -ARENA_SIZE <= proj[1] <= ARENA_SIZE:
            new_projectiles.append(proj)
        elif not cheat_mode_active:  # In cheat mode, missed shots don't count
            miss_counter += 1
            print(f"Bullets Missed: {miss_counter}")
            if miss_counter >= max_misses:
                game_has_ended = True

    projectiles[:] = new_projectiles

def detect_collisions():
    global player_score, player_health, game_has_ended
    for proj in projectiles[:]:
        for enemy in enemy_list:
            if math.hypot(proj[0] - enemy[0], proj[1] - enemy[1]) < enemy_hit_threshold:
                player_score += 1
                print(f"Score: {player_score}")
                enemy_list.remove(enemy)
                spawn_enemy()
                projectiles.remove(proj)
                break
    for enemy in enemy_list:
        if math.hypot(hero_pos[0] - enemy[0], hero_pos[1] - enemy[1]) < 50:
            player_health -= 1
            print(f"Health: {player_health}")
            enemy_list.remove(enemy)
            spawn_enemy()
            if player_health <= 0:
                game_has_ended = True

def toggle_auto_shoot():
    global auto_fire_enabled
    auto_fire_enabled = not auto_fire_enabled

def fire_bullet():
    gun_length = 30  # Length of the gun
    gun_offset_distance = gun_length  # since the gun is rotated along the X-axis

    gun_tip_x = hero_pos[0] + gun_offset_distance * math.cos(math.radians(hero_angle))
    gun_tip_y = hero_pos[1] + gun_offset_distance * math.sin(math.radians(hero_angle))

    projectiles.append([gun_tip_x, gun_tip_y, hero_angle])
    print(f"Bullets Fired") 

def find_target_enemy():
    """Find an enemy that is approximately aligned with the current hero angle"""
    for enemy in enemy_list:
        dx = enemy[0] - hero_pos[0]
        dy = enemy[1] - hero_pos[1]
        
        # Calculate the angle to the enemy
        angle_to_enemy = math.degrees(math.atan2(dy, dx)) % 360
        
        # Compare with current hero angle (considering the circular nature of angles)
        angle_diff = abs((angle_to_enemy - hero_angle + 180) % 360 - 180)
        
        # If the difference is small enough, this enemy is aligned with gun direction
        if angle_diff < 4:  # 2 degrees tolerance
            return True
    
    return False

def setup_camera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(120, ASPECT_RATIO, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person:
        if cheat_mode_active and camera_frozen_in_cheat:
            rad = math.radians(frozen_camera_angle)
            eye_x = hero_pos[0] - 20 * math.cos(rad)
            eye_y = hero_pos[1] - 20 * math.sin(rad)
            eye_z = hero_pos[2] + 90

            target_x = hero_pos[0] + 50 * math.cos(rad)
            target_y = hero_pos[1] + 50 * math.sin(rad)
            target_z = hero_pos[2] + 90

            gluLookAt(eye_x, eye_y, eye_z,
                      target_x, target_y, target_z,
                      0, 0, 1)
        else:
            rad = math.radians(hero_angle)
            ex = hero_pos[0] + 10 * math.cos(rad)
            ey = hero_pos[1] + 10 * math.sin(rad)
            gluLookAt(ex, ey, 80,
                      hero_pos[0] + 50 * math.cos(rad),
                      hero_pos[1] + 50 * math.sin(rad),
                      80,
                      0, 0, 1)
    else:
        rad = math.radians(cam_rotation)
        ey = cam_distance * math.sin(rad)
        ex = cam_distance * math.cos(rad)
        gluLookAt(ex, ey, cam_elevation,
                  0, 0, 0,
                  0, 0, 1)

last_cheat_fire_time = 0 

def draw_scene():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glViewport(0, 0, WIN_WIDTH, WIN_HEIGHT)
    setup_camera()

    draw_arena()
    draw_borders()

    if game_has_ended:
        # Draw player lying down when dead
        glPushMatrix()
        glTranslatef(hero_pos[0], hero_pos[1], hero_pos[2])
        glRotatef(90, 1, 0, 0)  # Rotate along X-axis to make player lie down
        draw_player()
        glPopMatrix()
    else:
        # Draw player normally
        glPushMatrix()
        glTranslatef(hero_pos[0], hero_pos[1], hero_pos[2])
        glRotatef(hero_angle, 0, 0, 1)
        draw_player()
        glPopMatrix()

    draw_enemies()
    draw_bullets()

    if game_has_ended:
        display_text(10, 750, "Game is Over. Your Score is {}.".format(player_score))
        display_text(10, 720, "Press 'R' to RESTART the Game.")
    else:
        display_text(10, 750, f"Life: {player_health}")
        display_text(10, 720, f"Score: {player_score}")
        display_text(10, 690, f"Missed: {miss_counter}")
        if cheat_mode_active:
            display_text(10, 660, "CHEAT MODE ACTIVE")

    glutSwapBuffers()

def enforce_arena_bounds():
    # Keep player within arena bounds
    hero_pos[0] = max(min(hero_pos[0], ARENA_SIZE - 50), -ARENA_SIZE + 50)
    hero_pos[1] = max(min(hero_pos[1], ARENA_SIZE - 50), -ARENA_SIZE + 50)

def key_handler(key, x, y):
    global hero_angle, first_person, cheat_mode_active, miss_counter, camera_frozen_in_cheat, frozen_camera_angle
    
    if game_has_ended:
        if key == b'r':
            reset_game()
        return
    
    if key == b'w':
        hero_pos[0] += move_speed * math.cos(math.radians(hero_angle))
        hero_pos[1] += move_speed * math.sin(math.radians(hero_angle))
        enforce_arena_bounds()  # Keep player within bounds
        
    elif key == b's':
        hero_pos[0] -= move_speed * math.cos(math.radians(hero_angle))
        hero_pos[1] -= move_speed * math.sin(math.radians(hero_angle))
        enforce_arena_bounds()  # Keep player within bounds
        
    elif key == b'a':
        hero_angle += turn_rate
        
    elif key == b'd':
        hero_angle -= turn_rate
        
    elif key == b'c' or key == b'C':
        cheat_mode_active = not cheat_mode_active
        
    elif key == b'v' and cheat_mode_active and first_person:
        camera_frozen_in_cheat = not camera_frozen_in_cheat
        if camera_frozen_in_cheat:
            frozen_camera_angle = hero_angle 
            
    elif key == b'r':
        reset_game()

def special_key_handler(key, x, y):
    global cam_rotation, cam_elevation
    if key == GLUT_KEY_LEFT:
        cam_rotation -= 5
    elif key == GLUT_KEY_RIGHT:
        cam_rotation += 5
    elif key == GLUT_KEY_UP:
        cam_elevation += 10
    elif key == GLUT_KEY_DOWN:
        cam_elevation -= 10

def mouse_handler(button, state, x, y):
    global first_person
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN and not game_has_ended:
        fire_bullet()
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        first_person = not first_person

def reset_game():
    global hero_pos, hero_angle, projectiles, enemy_list, player_health, player_score, miss_counter, game_has_ended
    global cheat_mode_active, camera_frozen_in_cheat
    
    hero_pos = [0, 0, 0]
    hero_angle = 0
    projectiles.clear()
    enemy_list.clear()
    initialize_enemies()
    player_health = 5
    player_score = 0
    miss_counter = 0
    game_has_ended = False
    cheat_mode_active = False
    camera_frozen_in_cheat = False

def draw_arena():
    glBegin(GL_QUADS)
    for i in range(-ARENA_SIZE, ARENA_SIZE, 100):
        for j in range(-ARENA_SIZE, ARENA_SIZE, 100):
            if (i//100 + j//100) % 2 == 0:
                glColor3f(1, 1, 1)
            else:
                glColor3f(0.7, 0.5, 0.95)
            glVertex3f(i, j, 0)
            glVertex3f(i+100, j, 0)
            glVertex3f(i+100, j+100, 0)
            glVertex3f(i, j+100, 0)
    glEnd()

def draw_borders():
    glBegin(GL_QUADS)
    # Left Wall
    glColor3f(*border_colors[0])
    glVertex3f(-ARENA_SIZE, -ARENA_SIZE, 0)
    glVertex3f(-ARENA_SIZE, ARENA_SIZE, 0)
    glVertex3f(-ARENA_SIZE, ARENA_SIZE, 100)
    glVertex3f(-ARENA_SIZE, -ARENA_SIZE, 100)

    # Right Wall
    glColor3f(*border_colors[2])
    glVertex3f(ARENA_SIZE, -ARENA_SIZE, 0)
    glVertex3f(ARENA_SIZE, ARENA_SIZE, 0)
    glVertex3f(ARENA_SIZE, ARENA_SIZE, 100)
    glVertex3f(ARENA_SIZE, -ARENA_SIZE, 100)

    # Top Wall
    glColor3f(*border_colors[1])
    glVertex3f(-ARENA_SIZE, ARENA_SIZE, 0)
    glVertex3f(ARENA_SIZE, ARENA_SIZE, 0)
    glVertex3f(ARENA_SIZE, ARENA_SIZE, 100)
    glVertex3f(-ARENA_SIZE, ARENA_SIZE, 100)

    # Bottom Wall
    glColor3f(*border_colors[3])
    glVertex3f(-ARENA_SIZE, -ARENA_SIZE, 0)
    glVertex3f(ARENA_SIZE, -ARENA_SIZE, 0)
    glVertex3f(ARENA_SIZE, -ARENA_SIZE, 100)
    glVertex3f(-ARENA_SIZE, -ARENA_SIZE, 100)
    glEnd()

def draw_player():

    if game_has_ended: 
        glRotatef(90,0,0,1)
    glPushMatrix()


    #hand
    glPushMatrix()
    glColor3f(0,0,1)
    glTranslatef(0,-15,25)
    glRotatef(0,0,0,1)
    gluCylinder(gluNewQuadric(),5,5,20,20,20)
    glPopMatrix()
    
    glPushMatrix()
    glColor3f(0,0,1)
    glTranslatef(0,15,25)
    glRotatef(0,0,0,1)
    gluCylinder(gluNewQuadric(),5,5,20,20,20)
    glPopMatrix()

    #body
    glPushMatrix()
    glColor3f(0.5,0.7,0.4)
    glTranslatef(0,0,65)
    glScalef(1,1.5,2)
    glutSolidCube(20)
    glPopMatrix()

    glPushMatrix(); glColor3f(0,0,0) 
    glTranslatef(0,0,95)
    glutSolidSphere(10,20,25) 
    glPopMatrix()

    #legs
    glPushMatrix()
    glColor3f(0.96,0.8,0.69)
    glTranslatef(0,-20,60)
    glRotatef(90,0,1,0)
    gluCylinder(gluNewQuadric(),5,5,20,20,20)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0.96,0.8,0.69)
    glTranslatef(0,20,60)
    glRotatef(90,0,1,0)
    gluCylinder(gluNewQuadric(),5,5,20,20,20)
    glPopMatrix()






    glPushMatrix() 
    glColor3f(0.3,0.3,0.3)
    glTranslatef(0,0,65) 
    glRotatef(90,0,1,0)
    gluCylinder(gluNewQuadric(),3,3,30,10,10); glPopMatrix()
    glPopMatrix()

def draw_enemies():
    if not game_has_ended:
        for enemy in enemy_list:
            glPushMatrix()

            # Calculate pulsating scale factor based on time
            scale_factor = 1 + 0.2 * math.sin(glutGet(GLUT_ELAPSED_TIME) * 0.003)

            glTranslatef(enemy[0], enemy[1], enemy[2] + 25)
            glScalef(scale_factor, scale_factor, scale_factor)

            # Draw Body (large red sphere)
            glColor3f(1, 0, 0)
            glutSolidSphere(25, 20, 20)

            # Draw Head (small black sphere)
            glPushMatrix()
            glTranslatef(0, 0, 30)  # Slightly above body
            glColor3f(0, 0, 0)
            glutSolidSphere(12, 20, 20)
            glPopMatrix()

            glPopMatrix()

def draw_bullets():

    glColor3f(1, 0, 0)  # Red color
    if not game_has_ended:
        for proj in projectiles:
            glPushMatrix()
            glTranslatef(proj[0], proj[1], 80)  # Consistent z-height for bullets
            glutSolidCube(bullet_size)
            glPopMatrix()

def idle_func():
    global hero_angle, last_cheat_fire_time

    if not game_has_ended:
        if cheat_mode_active:
            # Continuously rotate in cheat mode
            hero_angle += 8
            hero_angle %= 360
            
            # Auto-fire when aligned with an enemy in cheat mode
            # current_time = time.time()
            # if current_time - last_cheat_fire_time > 0.01:  # Limit firing rate
                # Check if we're aligned with an enemy
            if find_target_enemy():
                fire_bullet()
                # last_cheat_fire_time = current_time

        move_enemies()
        update_projectiles()
        detect_collisions()

        if len(projectiles) > 100:
            del projectiles[:len(projectiles) - 100]
    
    glutPostRedisplay()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIN_WIDTH, WIN_HEIGHT)
    glutCreateWindow(b"Bullet Frenzy")
    glEnable(GL_DEPTH_TEST)
    initialize_enemies()

    glutDisplayFunc(draw_scene)
    glutIdleFunc(idle_func)
    glutKeyboardFunc(key_handler)
    glutSpecialFunc(special_key_handler)
    glutMouseFunc(mouse_handler)

    glutMainLoop()

if __name__ == "__main__":
    main()