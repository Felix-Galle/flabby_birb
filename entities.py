from enum import Enum
import pygame as pyg
from assets import *
import logging

import random

class Entity:
    def __init__(self, x, y, color=(255, 255, 255), texture=None):
        self.x = x
        self.y = y
        self.color = color
        self.texture = texture
        self.type = None
        
        if texture:
            self.rect = pyg.Rect(self.x, self.y, texture.get_width(), texture.get_height())
        else:
            self.rect = pyg.Rect(self.x, self.y, 50, 50)  # Default size
        logging.debug(f"Entity created at ({x}, {y}) with rect {self.rect}")

    def draw(self, surface, direction=1):
        if self.texture:
            if THUNG_TYPE.PIPE == self.type:
                big_texture = pyg.transform.scale(self.texture, (80, 500))
                self.rect = pyg.Rect(self.x, self.y, big_texture.get_width(), big_texture.get_height())
                surface.blit(big_texture, self.rect)
            else:
                self.rect = pyg.Rect(self.x, self.y, self.texture.get_width(), self.texture.get_height())
                surface.blit(self.texture, self.rect)
        

    def move(self, dx, dy):
        self.x += dx
        self.y += dy
        if self.type == THUNG_TYPE.PIPE:
            self.upper_rect.x += dx
            self.upper_rect.y += dy
            self.lower_rect.x += dx
            self.lower_rect.y += dy
        else:
            self.rect.x += dx
            self.rect.y += dy
        #logging.debug(f"Entity moved by ({dx}, {dy}) to ({self.x}, {self.y})")
    
    def collide(self, other):
        # other is another entity, get rect data
        # gets min & max x and y values of both rects
        # if they overlap, return True
        self_min_x = self.rect.x
        self_max_x = self.rect.x + self.rect.width
        self_min_y = self.rect.y
        self_max_y = self.rect.y + self.rect.height
        other_min_x = other.rect.x
        other_max_x = other.rect.x + other.rect.width
        other_min_y = other.rect.y
        other_max_y = other.rect.y + other.rect.height
        if (self_min_x < other_max_x and self_max_x > other_min_x and
            self_min_y < other_max_y and self_max_y > other_min_y):
            logging.debug(f"Collision detected between entities at ({self.type} {self.x}, {self.y}) and ({other.type} {other.x}, {other.y})")
            return True
        return False
    
    
        

class Birb(Entity):
    def __init__(self, x, y, texture=None):
        super().__init__(x, y, (255, 255, 255), texture)
        self.type = THUNG_TYPE.PLAYER
        self.texture = texture
        self.weight = HealthLevels.CHONKY
        self.vel_y = 0.0          # vertical velocity
        self.gravity = 0.4        # acceleration per frame
        self.jump_strength = -7   # upward impulse
        self.high = False
        self.store_jumps_temp = 0
        self.energy = 420 # ;)
        logging.info(f"Birb created at ({x}, {y})")
        
    def calc_weight(self, num_jumps):
        if num_jumps < 20:
            self.weight = HealthLevels.CHONKY
        elif num_jumps < 40:
            self.weight = HealthLevels.FAT
        elif num_jumps < 60:
            self.weight = HealthLevels.UNHEALTHY
        else:
            self.weight = HealthLevels.HEALTHY
        logging.debug(f"Birb weight calculated as {self.weight} for {num_jumps} jumps")

    def jump(self):
        
        
        # Adjust Energy Levels
        if self.weight == HealthLevels.CHONKY:
            self.energy -= 10
            self.jump_strength = -4
        elif self.weight == HealthLevels.FAT:
            self.energy -= 8
            self.jump_strength = -5
        elif self.weight == HealthLevels.UNHEALTHY:
            self.energy -= 5
            self.jump_strength = -6.5
        else:
            self.energy -= 2
            self.jump_strength = -7
        
        self.vel_y = self.jump_strength
        
        #High logic
        if self.y < -100:
            self.store_jumps_temp = 0
        if self.high:
            self.store_jumps_temp += 1
        if self.store_jumps_temp > 5:
            self.high = False
            self.store_jumps_temp = 0
        logging.debug(f"Birb jumped, vel_y set to {self.vel_y}")

    def fall(self):
        self.vel_y += self.gravity   # acceleration
        self.y += self.vel_y         # movement
        if self.y > 550:  
            self.y = 550
            self.vel_y = 0
        #logging.debug(f"Birb fell to y={self.y}, vel_y={self.vel_y}")
            

    def draw(self, surface, direction=1, num_jumps=0):
        if num_jumps < 20:
            self.texture = pyg.image.load(Assets.CHONKY_BIRB.value).convert_alpha()
            self.texture = pyg.transform.scale_by(self.texture, 2)
        elif num_jumps < 40:
            self.weight = HealthLevels.FAT
            self.texture = pyg.image.load(Assets.FAT_BIRB.value).convert_alpha()
            self.texture = pyg.transform.scale_by(self.texture, 1.8)
        elif num_jumps < 60:
            self.weight = HealthLevels.UNHEALTHY
            self.texture = pyg.image.load(Assets.UNHEALTHY_BIRB.value).convert_alpha()
            self.texture = pyg.transform.scale_by(self.texture, 1.5)
        elif num_jumps < 80:
            self.weight = HealthLevels.HEALTHY
            self.texture = pyg.image.load(Assets.HEALTHY_BIRB.value).convert_alpha()
            self.texture = pyg.transform.scale_by(self.texture, 1.2)
        else:
            self.weight = HealthLevels.HEALTHY
            self.texture = pyg.image.load(Assets.HEALTHY_BIRB.value).convert_alpha()
            self.texture = pyg.transform.scale_by(self.texture, 1.2)
        if self.y < -1000 or self.high == True:
            self.weight = HealthLevels.CHONKY
            self.high = True
            self.texture = pyg.image.load(Assets.HIGH_BIRB.value).convert_alpha()
            
        # Apple scale to birb texture size.
        if direction == -1: # Move birb to face left
            self.texture = pyg.transform.flip(self.texture, True, False)
        if direction == 1: # Move birb to face right
            self.texture = pyg.transform.flip(self.texture, False, False)

        self.texture = pyg.transform.scale_by(self.texture, 2)
        # Calculate bounding rect of non-transparent pixels (alpha > 25)
        min_x = float('inf')
        max_x = 0
        min_y = float('inf')
        max_y = 0
        for px in range(self.texture.get_width()):
            for py in range(self.texture.get_height()):
                if self.texture.get_at((px, py))[3] > 25:  # alpha > 0.1 * 255
                    min_x = min(min_x, px)
                    max_x = max(max_x, px)
                    min_y = min(min_y, py)
                    max_y = max(max_y, py)
        if min_x != float('inf'):
            width = max_x - min_x + 1
            height = max_y - min_y + 1
            self.rect = pyg.Rect(self.x + min_x, self.y + min_y, width, height)
        else:
            self.rect = pyg.Rect(self.x, self.y, 0, 0)
        if direction == 1:
            if self.vel_y < -3:
                rotated_texture = pyg.transform.rotate(self.texture, 25)
                surface.blit(rotated_texture, pyg.Rect(self.x, self.y,
                                                        rotated_texture.get_width(),
                                                        rotated_texture.get_height()))
            elif self.vel_y > 3:
                rotated_texture = pyg.transform.rotate(self.texture, -25)
                surface.blit(rotated_texture, pyg.Rect(self.x, self.y,
                                                        rotated_texture.get_width(),
                                                        rotated_texture.get_height()))
            else:
                surface.blit(
                    self.texture,
                    pyg.Rect(self.x, self.y,
                            self.texture.get_width(),
                            self.texture.get_height())
                )
        if direction == -1:
            if self.vel_y < -3:
                rotated_texture = pyg.transform.rotate(self.texture, -25)
                surface.blit(rotated_texture, pyg.Rect(self.x, self.y,
                                                        rotated_texture.get_width(),
                                                        rotated_texture.get_height()))
            elif self.vel_y > 3:
                rotated_texture = pyg.transform.rotate(self.texture, 25)
                surface.blit(rotated_texture, pyg.Rect(self.x, self.y,
                                                        rotated_texture.get_width(),
                                                        rotated_texture.get_height()))
            else:
                surface.blit(
                    self.texture,
                    pyg.Rect(self.x, self.y,
                            self.texture.get_width(),
                            self.texture.get_height())
                )
                
        
        pyg.draw.rect(surface, (255, 0, 0), self.rect, 2)
        #pyg.draw.circle(surface, (0,0,255), ((self.rect.x + (self.rect.width/2)), (self.rect.y + self.rect.height +3)), 3)
        
    def collide(self, other):
        # other is another entity, get rect data
        # gets min & max x and y values of both rects
        # if they overlap, return True
        self_min_x = self.rect.x
        self_max_x = self.rect.x + self.rect.width
        self_min_y = self.rect.y
        self_max_y = self.rect.y + self.rect.height
        other_min_x = other.rect.x
        other_max_x = other.rect.x + other.rect.width
        other_min_y = other.rect.y
        other_max_y = other.rect.y + other.rect.height
        if (self_min_x < other_max_x and self_max_x > other_min_x and
            self_min_y < other_max_y and self_max_y > other_min_y):
            logging.debug(f"Collision detected between entities at ({self.type} {self.x}, {self.y}) and ({other.type} {other.x}, {other.y})")
            return True
        return False
    
    
    
    

class Pipe(Entity):
    def __init__(self, x, y=0, texture=None):
        super().__init__(x, y, (0, 255, 0), texture)
        self.type = THUNG_TYPE.PIPE
        self.texture = texture
        self.scale = 5
        self.rand_y = random.randint(-350, 0) # Random y position for upper pipe, keep space at 450
        self.space = self.scale * 130 #random.randint(350, 500) # Space between upper and lower pipes
        # Load texture to get size
        self.texture = pyg.image.load(Assets.GOOD_PIPE.value).convert_alpha()
        self.texture = pyg.transform.scale_by(self.texture, self.scale)
        # Calculate bounding rect of non-transparent pixels (alpha > 25)
        min_x = float('inf')
        max_x = 0
        min_y = float('inf')
        max_y = 0
        for px in range(self.texture.get_width()):
            for py in range(self.texture.get_height()):
                if self.texture.get_at((px, py))[3] > 25:  # alpha > 0.1 * 255
                    min_x = min(min_x, px)
                    max_x = max(max_x, px)
                    min_y = min(min_y, py)
                    max_y = max(max_y, py)
        if min_x != float('inf'):
            width = max_x - min_x + 1
            height = max_y - min_y + 1
            self.upper_rect = pyg.Rect(self.x + min_x, self.rand_y + min_y, width, height)
            self.lower_rect = pyg.Rect(self.x + min_x, self.rand_y + self.space + min_y, width, height)
        else:
            self.upper_rect = pyg.Rect(self.x, self.rand_y, 0, 0)
            self.lower_rect = pyg.Rect(self.x, self.rand_y + self.space, 0, 0)
        logging.debug(f"Pipe created at ({x}, {y}) with rand_y={self.rand_y}, space={self.space}")
    
    def draw(self, surface):

        # Draw Upper Pipes
        surface.blit(
                    self.texture,
                    self.upper_rect
                )
        # Draw Hotbox, empty rectangle with red border at origin point for debugging
        #pyg.draw.rect(surface, (255, 0, 0), self.upper_rect, 2)
        
        # Draw Lower Pipes
        flipped_texture = pyg.transform.flip(self.texture, False, True)
        surface.blit(
                    flipped_texture,
                    self.lower_rect
                )
        #pyg.draw.rect(surface, (255, 0, 0), self.lower_rect, 2)
        
    def collide(self, other):
        # Check collision with upper pipe
        upper_min_x = self.upper_rect.x
        upper_max_x = self.upper_rect.x + self.upper_rect.width
        upper_min_y = self.upper_rect.y
        upper_max_y = self.upper_rect.y + self.upper_rect.height
        other_min_x = other.rect.x
        other_max_x = other.rect.x + other.rect.width
        other_min_y = other.rect.y
        other_max_y = other.rect.y + other.rect.height
        if (upper_min_x < other_max_x and upper_max_x > other_min_x and
            upper_min_y < other_max_y and upper_max_y > other_min_y):
            logging.debug(f"Collision detected with upper pipe")
            return True
        # Check collision with lower pipe
        lower_min_x = self.lower_rect.x
        lower_max_x = self.lower_rect.x + self.lower_rect.width
        lower_min_y = self.lower_rect.y
        lower_max_y = self.lower_rect.y + self.lower_rect.height
        if (lower_min_x < other_max_x and lower_max_x > other_min_x and
            lower_min_y < other_max_y and lower_max_y > other_min_y):
            logging.debug(f"Collision detected with lower pipe")
            return True
        return False
        
        
class Beverage(Entity):
    def __init__(self, x, y=0, texture=None):
        super().__init__(x, y, (0, 255, 0), texture)
        self.type = THUNG_TYPE.BEVERAGE
        self.texture = texture
        self.scale = 0.05
        # Load texture to get size
        self.texture = pyg.image.load(Assets.BEVERAGE.value).convert_alpha()
        self.texture = pyg.transform.scale_by(self.texture, self.scale)
        # Calculate bounding rect of non-transparent pixels (alpha > 25)
        min_x = float('inf')
        max_x = 0
        min_y = float('inf')
        max_y = 0
        for px in range(self.texture.get_width()):
            for py in range(self.texture.get_height()):
                if self.texture.get_at((px, py))[3] > 25:  # alpha > 0.1 * 255
                    min_x = min(min_x, px)
                    max_x = max(max_x, px)
                    min_y = min(min_y, py)
                    max_y = max(max_y, py)
        if min_x != float('inf'):
            width = max_x - min_x + 1
            height = max_y - min_y + 1
            self.rect = pyg.Rect(self.x + min_x, self.y + min_y, width, height)
        else:
            self.rect = pyg.Rect(self.x, self.y, 0, 0)  # No solid pixels
    
    def draw(self, surface):
        surface.blit(
            self.texture,
            pyg.Rect(self.x, self.y,
                    self.texture.get_width(),
                    self.texture.get_height())
        ) 
        #pyg.draw.rect(surface, (255,0,0), self.rect, 2) # Beverage Hitbox
    