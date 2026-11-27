import math
from pathlib import Path

import pygame
from OpenGL.GL import *

WIDTH = 1000
HEIGHT = 700
FPS = 60

R_MAJOR = 1.0
R_MINOR = 0.38
SEGMENTS_U = 72
SEGMENTS_V = 32
TEXTURE_FILE = Path(__file__).with_name("texture.png")


def load_texture():
    if not TEXTURE_FILE.exists():
        raise FileNotFoundError(
            f"Не найден файл текстуры: {TEXTURE_FILE}"
        )

    surface = pygame.image.load(str(TEXTURE_FILE))
    data = pygame.image.tostring(surface, "RGB", True)
    texture = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texture)
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
    glTexParameteri(
        GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR
    )
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    glTexImage2D(
        GL_TEXTURE_2D,
        0,
        GL_RGB,
        surface.get_width(),
        surface.get_height(),
        0,
        GL_RGB,
        GL_UNSIGNED_BYTE,
        data,
    )
    glGenerateMipmap(GL_TEXTURE_2D)
    return texture


def torus_point(u, v):
    cos_u, sin_u = math.cos(u), math.sin(u)
    cos_v, sin_v = math.cos(v), math.sin(v)
    radius = R_MAJOR + R_MINOR * cos_v
    return (
        radius * cos_u,
        R_MINOR * sin_v,
        radius * sin_u,
        cos_v * cos_u,
        sin_v,
        cos_v * sin_u,
    )


def build_torus():
    display_list = glGenLists(1)
    glNewList(display_list, GL_COMPILE)
    glBegin(GL_QUADS)

    for i in range(SEGMENTS_U):
        u0 = 2.0 * math.pi * i / SEGMENTS_U
        u1 = 2.0 * math.pi * (i + 1) / SEGMENTS_U
        for j in range(SEGMENTS_V):
            v0 = 2.0 * math.pi * j / SEGMENTS_V
            v1 = 2.0 * math.pi * (j + 1) / SEGMENTS_V
            corners = (
                (u0, v0, i / SEGMENTS_U, j / SEGMENTS_V),
                (u0, v1, i / SEGMENTS_U, (j + 1) / SEGMENTS_V),
                (u1, v1, (i + 1) / SEGMENTS_U, (j + 1) / SEGMENTS_V),
                (u1, v0, (i + 1) / SEGMENTS_U, j / SEGMENTS_V),
            )
            for u, v, tu, tv in corners:
                x, y, z, nx, ny, nz = torus_point(u, v)
                glNormal3f(nx, ny, nz)
                glTexCoord2f(tu, tv)
                glVertex3f(x, y, z)

    glEnd()
    glEndList()
    return display_list


def set_projection():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    aspect = WIDTH / HEIGHT
    near, far = 0.1, 100.0
    top = near * math.tan(math.radians(45.0) / 2.0)
    right = top * aspect
    glFrustum(-right, right, -top, top, near, far)
    glMatrixMode(GL_MODELVIEW)


def init_gl(texture):
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_CULL_FACE)
    glCullFace(GL_BACK)
    glFrontFace(GL_CCW)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, texture)
    glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)
    glShadeModel(GL_SMOOTH)
    glClearColor(0.035, 0.05, 0.075, 1.0)
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, (0.18, 0.20, 0.25, 1.0))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (1.0, 0.96, 0.88, 1.0))
    glLightfv(GL_LIGHT0, GL_SPECULAR, (1.0, 1.0, 1.0, 1.0))
    glLightfv(GL_LIGHT1, GL_DIFFUSE, (0.25, 0.40, 0.65, 1.0))
    glLightfv(GL_LIGHT1, GL_SPECULAR, (0.20, 0.25, 0.35, 1.0))
    glMaterialfv(GL_FRONT, GL_AMBIENT_AND_DIFFUSE, (1.0, 1.0, 1.0, 1.0))
    glMaterialfv(GL_FRONT, GL_SPECULAR, (0.55, 0.55, 0.55, 1.0))
    glMaterialf(GL_FRONT, GL_SHININESS, 64.0)


def draw_scene(texture, torus, angle, yaw, pitch, distance):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glLightfv(GL_LIGHT0, GL_POSITION, (4.0, 6.0, 7.0, 1.0))
    glLightfv(GL_LIGHT1, GL_POSITION, (-5.0, -3.0, 4.0, 1.0))

    glTranslatef(0.0, 0.0, -distance)
    glRotatef(pitch, 1.0, 0.0, 0.0)
    glRotatef(yaw, 0.0, 1.0, 0.0)
    glRotatef(55.0, 1.0, 0.0, 0.0)
    glRotatef(angle, 0.0, 1.0, 0.0)

    glBindTexture(GL_TEXTURE_2D, texture)
    glCallList(torus)


def run_loop(texture, torus):
    clock = pygame.time.Clock()
    angle = 20.0
    yaw = 0.0
    pitch = 0.0
    distance = 5.8
    auto_rotate = True
    dragging = False
    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.1)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key == pygame.K_SPACE:
                    auto_rotate = not auto_rotate
                elif event.key == pygame.K_r:
                    angle = 20.0
                    yaw = 0.0
                    pitch = 0.0
                    distance = 5.8
                    auto_rotate = True
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                dragging = True
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = False
            elif event.type == pygame.MOUSEMOTION and dragging:
                yaw += event.rel[0] * 0.4
                pitch = max(-85.0, min(85.0, pitch + event.rel[1] * 0.4))
            elif event.type == pygame.MOUSEWHEEL:
                distance = max(4.0, min(12.0, distance - event.y * 0.45))

        if auto_rotate and not dragging:
            angle = (angle + 28.0 * dt) % 360.0

        draw_scene(texture, torus, angle, yaw, pitch, distance)
        pygame.display.flip()


def main():
    pygame.init()
    pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
    pygame.display.gl_set_attribute(pygame.GL_DOUBLEBUFFER, 1)
    pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 1)
    pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 4)
    pygame.display.set_mode(
        (WIDTH, HEIGHT), pygame.OPENGL | pygame.DOUBLEBUF
    )
    pygame.display.set_caption(
        "Лабораторная работа № 3 — текстура на торе"
    )

    texture = load_texture()
    init_gl(texture)
    set_projection()
    torus = build_torus()

    try:
        run_loop(texture, torus)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
