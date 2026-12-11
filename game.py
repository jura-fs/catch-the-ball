import pygame
import sys
from objects import TrashBucket as TB
from objects import Ball as BALL
import random
import time
import os


pygame.init()
class Game:
    def __init__(self):
        
        self.screen = pygame.display.set_mode((600, 600))
        IMAGE_DIR = 'image'


        self.path_bucket = os.path.join(IMAGE_DIR, 'trash bucket.png')

        self.path_balls = [
    os.path.join(IMAGE_DIR, 'blue ball.png'),
    os.path.join(IMAGE_DIR, 'green ball.png'),
    os.path.join(IMAGE_DIR, 'purple ball.png'),
    os.path.join(IMAGE_DIR, 'red ball.png'),
    os.path.join(IMAGE_DIR, 'yellow ball.png')
]
        self.clock = pygame.time.Clock()

        self.bucket = TB(self.path_bucket)
        self.count_cadr = 0

        self.alive = []
        self.balls = []
        self.point = 0
        self.rect_bucket = self.bucket.move_bucket(self.screen, 1)# заглушка что бы не писать большие 
        #обрацения к классам и не искать что бы понять что это 
        self.rect_ball = (0, 0) #тоже заглушка

        self.text = pygame.font.SysFont('arial', 24)

        self.is_playing = True


    def playing(self, action, playing, is_training):
        if playing and self.is_playing:
            self.count_cadr += 1
            #if self.count_cadr % 100 == 0:
                #self.point += 1 
            if is_training:
                self.point += 0.1
            
            self.screen.fill("black")

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            if self.count_cadr % 50 == 0:
                self.balls.append(BALL(self.path_balls[random.randint(0, 4)]))



            self.rect_bucket = self.bucket.move_bucket(self.screen, action)

            for ball in self.balls:
                self.rect_ball = ball.move_ball(self.screen)
                if self.rect_ball[1] > 520:
                    self.is_playing = False
                    return 
                if self.rect_bucket.colliderect(self.rect_ball):
                    self.point += 10
                    continue
                self.alive.append(ball)

            self.balls = self.alive
            self.alive = []

            text_surface = self.text.render(f"Points: {self.point:.2f}", True, (255, 255, 255))
            self.screen.blit(text_surface, (10, 10))
            
            pygame.display.flip()
            self.clock.tick(100)

    def reset(self):
        self.count_cadr = 0
        self.alive = []
        self.balls = []
        self.point = 0
        self.is_playing = True
        self.rect_bucket = self.bucket.move_bucket(self.screen, 1)
        
        
    def get_result(self):
        return {'point': self.point if self.is_playing else self.point - 10, 
              'coordinate balls': [(x.random_coordination_X, x.coordination_Y) for x in self.balls], 
              'number of balls': len(self.balls), 
            'coordinate bucket': self.rect_bucket[0]}



    

    #кол-во очков - self.point
    #координаты мяча по x, y - {(self.rect_ball[0], self.rect_ball[1])}
    #кол-во мячей - len(self.rect_ball)
    #координаты корзины - self.rect_bucket[0]


