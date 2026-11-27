#file where all the game components are held
#e.g. coins, obstacles
import pygame
from abc import ABC, abstractmethod

#abstract class
class Obstacle(ABC):
    def __init__(self, x, y, width=40, height =40):
        self.rect= pygame.Rect(x,y, width, height)
        self.location= [x,y]
        self.size= width
        self.hitbox= self.rect.copy
    
    def collidesWith(self, player):
        player= player.hitbox
        obstacle= self.hitbox

        #checking if a player and obstacle collide
        #checking y coordinates
        if obstacle.bottom > player.top and obstacle.top< player.bottom:            
            #checking x coordinates
            if(obstacle.right > player.left and obstacle.left < player.right):
                return True
            
        return False

    @abstractmethod
    def update(self, time_interval):
        pass

    @abstractmethod
    def draw(self, surface):
        pass

class Rock(Obstacle):
    def __init__(self, x,y):
        super().__init__(x,y, 90, 80)
        self.obstacleType= "Rock"
        self.image= pygame.image.load("game assets/rock.png").convert_alpha()
        self.image= pygame.transform.scale(self.image, (90,80))
        self.rect= self.image.get_rect(center= (x,y))
        self.hitbox= pygame.Rect(x,y,30,40)
        self.hitbox.center= self.rect.center
        self.speed= 0

    def update(self,time_interval):
        self.speed= time_interval
        self.hitbox.y += self.speed
        self.rect.center= self.hitbox.center
        if self.hitbox.y> 600:
            self.hitbox.y= 0
            self.rect.center= self.hitbox.center
    
    def draw(self, surface):
        surface.blit(self.image, self.rect)
        #pygame.draw.rect(surface, (255,0,0), self.rect, 2) #red outline, thickness =2
        #pygame.draw.rect(surface, (255,0,0), self.hitbox, 2) #red outline, thickness =2


class Laser(Obstacle):
    def __init__(self, x,y):
        super().__init__(x,y, 60, 10)
        self.obstacleType= "Laser"
        
        self.image= pygame.image.load("game assets/laser.png").convert_alpha()
        self.image= pygame.transform.scale(self.image, (200, 300))
        self.rect= self.image.get_rect(midtop=(x, y))
        self.hitbox= pygame.Rect(x,y,10,110)
        self.hitbox.centerx= self.rect.centerx+5 #the image of the laser is offset by 5
        self.hitbox.centery= self.rect.centery-5

        self.active= True
        self.lastswitchedOn= pygame.time.get_ticks()

    def update(self,time_interval):
        #switches off and on every time interval
        #every x seconds, draw laser rect on screen
        #then stop drawing for x seconds
        currentTime= pygame.time.get_ticks()
        if currentTime - self.lastswitchedOn >= time_interval*1000:
            self.active= not self.active #switch to True/False
            self.lastswitchedOn= currentTime
    
    def draw(self, surface):
        if self.active:
            surface.blit(self.image, self.rect)
        #pygame.draw.rect(surface, (255,0,0), self.rect, 2) #red outline, thickness =2
        #pygame.draw.rect(surface, (255,0,0), self.hitbox, 2) #red outline, thickness =2


class Spike(Obstacle):
    def __init__(self, x,y):
        super().__init__(x,y, 40, 40)
        self.obstacleType= "Spike"
        self.image= pygame.image.load("game assets/spike.png").convert_alpha()
        self.image= pygame.transform.scale(self.image,(60,60))
        self.rect= self.image.get_rect(center= (x,y))
        self.hitbox= pygame.Rect(x,y,15,10)
        self.hitbox.midbottom= self.rect.center

    def update(self,time_interval):
        #spike and saw have no time interval
        pass
    
    def draw(self, surface):
        surface.blit(self.image, self.rect)
        #pygame.draw.rect(surface, (255,0,0), self.rect, 2) #red outline, thickness =2
        #pygame.draw.rect(surface, (255,0,0), self.hitbox, 2) #red outline, thickness =2


class Saw(Obstacle):
    def __init__(self, x,y):
        super().__init__(x,y, 40, 40)
        self.obstacleType= "Saw"
        self.image= pygame.image.load("game assets/saw.png").convert_alpha()
        self.image= pygame.transform.scale(self.image, (120, 120))
        self.rect= self.image.get_rect(center=(x, y))
        self.hitbox= pygame.Rect(x,y,15,10)
        self.hitbox.center= self.rect.center

    def update(self,time_interval):
        #spike and saw have no time interval
        pass
    
    def draw(self, surface):
        surface.blit(self.image, self.rect)
        #pygame.draw.rect(surface, (255,0,0), self.rect, 2) #red outline, thickness =2
        #pygame.draw.rect(surface, (255,0,0), self.hitbox, 2) #red outline, thickness =2


class Coin():
    def __init__(self, x, y):
        self.image= pygame.image.load("game assets/Coin.png").convert_alpha()
        self.image= pygame.transform.scale(self.image, (20, 20))
        self.rect= self.image.get_rect(center=(x, y))
    
    def collidesWith(self, player):
        return self.rect.colliderect(player.hitbox)

    def draw(self, surface):
        #needs to be displayed on screen
        surface.blit(self.image, self.rect)

class Ladder():
    def __init__(self, x,y, width, height):
        self.image= pygame.image.load("game assets/ladder.png").convert_alpha()
        self.image= pygame.transform.scale(self.image, (width,height))
        self.rect= self.image.get_rect(center= (x,y))
        self.hitbox= pygame.Rect(x,y,width*0.15,height*0.5)
        self.hitbox.center= self.rect.center

    def collidesWith(self, player):
        return self.hitbox.colliderect(player.hitbox)

    def draw(self, surface):
        surface.blit(self.image, self.rect)
        #pygame.draw.rect(surface, (255,0,0), self.rect, 2) #red outline, thickness =2
        #pygame.draw.rect(surface, (255,0,0), self.hitbox, 2) #red outline, thickness =2


class exitDoor():
    def __init__(self, x,y, width, height):
        self.image= pygame.image.load("game assets/Safe.png").convert_alpha()
        self.image= pygame.transform.scale(self.image, (width,height))
        self.rect= self.image.get_rect(center= (x,y))
    
    def collidesWith(self, player):
        return self.rect.colliderect(player.hitbox)

    def draw(self, surface):
        surface.blit(self.image, self.rect)
