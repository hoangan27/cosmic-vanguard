import pygame
import math

class InputHandler:
    def get_movement_input(self):
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        if keys[pygame.K_a]: dx -= 1
        if keys[pygame.K_d]: dx += 1
        if keys[pygame.K_w]: dy -= 1
        if keys[pygame.K_s]: dy += 1
        return dx, dy

    def get_mouse_angle(self, player_rect):
        mouse_pos = pygame.mouse.get_pos()
        dx = mouse_pos[0] - player_rect.centerx
        dy = mouse_pos[1] - player_rect.centery
        return math.atan2(dy, dx)

    def is_shooting(self):
        keys = pygame.key.get_pressed()
        mouse_buttons = pygame.mouse.get_pressed()
        return keys[pygame.K_SPACE] or mouse_buttons[0]