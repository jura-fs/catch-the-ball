

import pygame
import sys
import random

class TrashBucket:
    def __init__(self, path):
        self.sprite_bucket = pygame.transform.scale(pygame.image.load(path), (80, 100))
        self.bucket_rect = pygame.Rect(0, 500, 80, 100)

    def move_bucket(self, screen, action):
        pos = self.bucket_rect[0]
        if action == 0:
            pos = self.limitation(pos + 10)
            screen.blit(self.sprite_bucket, (pos, 500))
            self.bucket_rect = pygame.Rect(pos, 500, 80, 100)
        elif action == 2:
            pos = self.limitation(pos - 10)
            screen.blit(self.sprite_bucket, (pos, 500))
            self.bucket_rect = pygame.Rect(pos, 500, 80, 100)
        else:
            screen.blit(self.sprite_bucket, (pos, 500))
            self.bucket_rect = pygame.Rect(pos, 500, 80, 100)
                
        return self.bucket_rect
    
    def limitation(self, pos):
            if pos > 520:
                pos = 520
            elif pos < 20:
                pos = 20
            return pos
class Ball:
    def __init__(self, path):
        self.sprite_balls = pygame.transform.scale(pygame.image.load(path), (30, 30))
        self.random_coordination_X = random.randint(20, 500)
        self.coordination_Y = 0
        self.ball_rect = pygame.Rect(self.random_coordination_X, self.coordination_Y, 30, 30)

    def move_ball(self, screen):
        self.coordination_Y += 2
        screen.blit(self.sprite_balls, (self.random_coordination_X, self.coordination_Y))
        self.ball_rect = pygame.Rect(self.random_coordination_X, self.coordination_Y, 30, 30)
        return self.ball_rect