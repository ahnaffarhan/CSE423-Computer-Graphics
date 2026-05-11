import random
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math


speed = 1
direction = 0
max_wind_speed = 5
rl = []
sky_color = (0.5, 0.8, 1.0)  
circle_color = (1.0, 1.0, 0.0)  



def draw_squares(x1, y1, x2, y2, color):
    glColor3f(*color)
    glBegin(GL_QUADS)
    glVertex2f(x1, y1)
    glVertex2f(x2, y1)
    glVertex2f(x2, y2)
    glVertex2f(x1, y2)
    glEnd()

def draw_filled_triangle(x1, y1, x2, y2, x3, y3, color):
    glColor3f(*color)
    glBegin(GL_TRIANGLES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x3, y3)
    glEnd()

def draw_circle(x, y, radius, color):
    
    glColor3f(*color)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(x, y)  
    segments = 50
    for i in range(segments + 1):
        angle = 2 * math.pi * i / segments
        dx = radius * math.cos(angle)
        dy = radius * math.sin(angle)
        glVertex2f(x + dx, y + dy)
    glEnd()

def generate_raindrops():
    global rl
    rl.clear()
    for i in range(100):
        px = random.randint(0, 500)
        py = random.randint(0, 500)
        rl.append([px, py])

def animate():
    global rl, direction
    for drop in rl:
        drop[1] -= speed
        drop[0] = (drop[0] + direction) % 500
        if drop[1] < 0:
            drop[1] = 500
            drop[0] = random.randint(0, 500)
    glutPostRedisplay()

def keyboard_listener(key, x, y):
    global sky_color, circle_color
    if key == b'd':
        sky_color = (0.5, 0.8, 1.0)  
        circle_color = (1.0, 1.0, 0.0)  
    elif key == b'n':
        sky_color = (0.0, 0.0, 0.0)  
        circle_color = (1.0, 1.0, 1.0)  
    glutPostRedisplay()

def special_key_listener(key, x, y):
    global direction
    if key == GLUT_KEY_LEFT:
        direction = max(direction - 1, -max_wind_speed)  
        
    elif key == GLUT_KEY_RIGHT:
        direction = min(direction + 1, max_wind_speed)  
        
    glutPostRedisplay()

def iterate():
    glViewport(0, 0, 500, 500)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0.0, 500, 0.0, 500, 0.0, 1.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def draw_scene():
    global rl, sky_color, circle_color

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    iterate()

    draw_squares(0, 200, 500, 500, sky_color)  

    draw_squares(0, 0, 500, 200, (0, 0.6, 0.1))  

    draw_filled_triangle(150, 250, 350, 250, 250, 350, (0.7, 0.5, 0.1))  
    draw_squares(175, 125, 325, 250, (0.9, 0.8, 0.6))  

    draw_squares(225, 125, 275, 175, (0.5, 0.3, 0.1))  

  
    draw_squares(200, 180, 230, 220, (0.2, 0.6, 0.9))  

    draw_squares(270, 180, 300, 220, (0.2, 0.6, 0.9))  

    draw_squares(280, 250, 300, 280, (0.7, 0.2, 0.2))  
    
   
    draw_circle(30, 470, 20, circle_color)

    
    for drop in rl:
        draw_squares(drop[0], drop[1], drop[0]+2 , drop[1] - 10, (0.0, 0.0, 1.0))

    glutSwapBuffers()

def initialize():
    glutInit()
    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE | GLUT_DEPTH)
    glutInitWindowSize(500, 500)
    glutInitWindowPosition(0, 0)
    glutCreateWindow("Raining")
    glutDisplayFunc(draw_scene)
    glutIdleFunc(animate)
    glutKeyboardFunc(keyboard_listener)
    glutSpecialFunc(special_key_listener)

    generate_raindrops()

    glutMainLoop()

initialize()



































# import random
# import time
# from OpenGL.GL import *
# from OpenGL.GLUT import *
# from OpenGL.GLU import *

# width, height = 500, 500
# dots = []
# stop = False
# blinking = False  

# class Particle:
#     def __init__(self, x, y):
#         self.x = x
#         self.y = y
#         self.color = (random.random(), random.random(), random.random())  
#         self.direction = [random.choice([-1, 1]) for i in range(2)]  
#         self.speed = 0.1
#         self.blink_timer = time.time()  
#         self.blink_state = False  

#     def render(self):
#         current_time = time.time()
        
#         if stop:
#             active_color = self.color  
#         elif blinking:
#             if (current_time - self.blink_timer) >= 0.5:  
#                 self.blink_state = not self.blink_state
#                 self.blink_timer = current_time  
#             active_color = self.color if not self.blink_state else (0.0, 0.0, 0.0)
#         else:
#             active_color = self.color  

#         glColor3f(*active_color)
#         glPointSize(5)
#         glBegin(GL_POINTS)
#         glVertex2f(self.x, self.y)
#         glEnd()

#     def update_position(self):
#         if not stop:  
#             self.x += self.direction[0] * self.speed
#             self.y += self.direction[1] * self.speed

#             
#             if not -250 < self.x < 250:
#                 self.direction[0] *= -1
#             if not -250 < self.y < 250:
#                 self.direction[1] *= -1


# def get_opengl_coords(mx, my):
#     return mx - (width / 2), (height / 2) - my


# def handle_mouse_click(button, state, x, y):
#     global blinking
#     if state == GLUT_DOWN:
#         if button == GLUT_LEFT_BUTTON:  
#             blinking = not blinking  
#             for p in dots:
#                 p.blink_timer = time.time() 
#         elif button == GLUT_RIGHT_BUTTON:  
#             px, py = get_opengl_coords(x, y)
#             if -250 < px < 250 and -250 < py < 250:
#                 for _ in range(5):  
#                     dots.append(Particle(px, py))
#     glutPostRedisplay()


# def process_key_inputs(key, x, y):
#     global stop
#     if key == b' ':
#         stop = not stop  
#         if stop:
#             for p in dots:
#                 p.blink_state = False 
#         else:
#             for p in dots:
#                 p.blink_timer = time.time()  
#     glutPostRedisplay()


# def handle_special_keys(key, x, y):
#     if key == GLUT_KEY_UP:
#         for p in dots:
#             p.speed += 0.1  
#     elif key == GLUT_KEY_DOWN:
#         for p in dots:
#             p.speed = max(0.05, p.speed - 0.05)  
#     glutPostRedisplay()


# def setup_display():
#     glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
#     glLoadIdentity()

#     # Render all particles
#     for p in dots:
#         p.render()

#     glutSwapBuffers()


# def animate():
#     for p in dots:
#         p.update_position() 
#     glutPostRedisplay()


# def initialize_opengl():
#     glClearColor(0, 0, 0, 0)  
#     glMatrixMode(GL_PROJECTION)
#     glLoadIdentity()
#     gluOrtho2D(-250, 250, -250, 250)
#     glMatrixMode(GL_MODELVIEW)


# def main():
#     glutInit()
#     glutInitWindowSize(width, height)
#     glutInitWindowPosition(0, 0)
#     glutInitDisplayMode(GLUT_DEPTH | GLUT_DOUBLE | GLUT_RGB)
#     glutCreateWindow(b"Particle")
#     initialize_opengl()
#     glutDisplayFunc(setup_display)
#     glutIdleFunc(animate)
#     glutMouseFunc(handle_mouse_click)
#     glutKeyboardFunc(process_key_inputs)
#     glutSpecialFunc(handle_special_keys)
#     glutMainLoop()


# if __name__ == "__main__":
#     main()


