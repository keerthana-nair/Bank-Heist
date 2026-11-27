import pygame

class User(): #user class stores the user data
    def __init__(self, username):
        self.username= username
        #private attributes so that no one can accidentally alter the value
        self.__avatar=None #initially none is set
        self.__lastLevel= 0 #initially 0, as no level has been completed
        self.__totalTime= 0 #stores total time to complete all 3 levels, used for the leaderboard

    def setAvatar(self, avatar):
        self.__avatar= avatar
    
    def getAvatar(self):
        return self.__avatar
    
    def setlastLevel(self, level):
        self.__lastLevel= level
    
    def getlastLevel(self):
        return self.__lastLevel
    
    def addTime(self, time):
        self.__totalTime += time
    
    def getTotalTime(self):
        return self.__totalTime
    
    def setTotalTime(self, time):
        self.__totalTime= time

class Player(): #player class stores the data of the current player
    def __init__(self, username, x, y, user):
        self.username= username
        self.width= 40
        self.height= 40
        self.location= [x,y]
        self.user= user
        self.__performanceID= None 
        #stores the performance ID of the current level, used to update the level performance in the database when the level is completed
        
        self.avatar= self.user.getAvatar()
        print("Avatar value:", self.avatar)
        self.rect= pygame.Rect(x,y, self.width, self.height)
        self.hitbox= pygame.Rect(0,0,20,50)
        self.hitbox.center= self.rect.center

        self.speed= 4
        self.jumpHeight= -10
        self.gravity= 0.6
        self.vel_y= 0
        self.vel_x= 0 #added so that horizontal collisions could be dealt with
        self.onGround= False

        #direction the player is facing
        self.facing_right= True
        self.state= "idle" #idle, run, jump are the states
        self.last_moved= pygame.time.get_ticks()
        self.idle_delay= 500 #0.5 second in milliseconds

        self.loadSprites()

        self.justSpawned= True #spawning the player- prevents the player from updating immediately
        self.isAlive= True #set to false when player dies
        self.coins= 0 #initially 0, updates as coins are collected
        
    def loadSprites(self):
        #switch between the run, idle and jump images to give movement
        if self.avatar == "avatar1":
            self.idle_image= pygame.image.load("game assets/Female Sprite/idle_0.png").convert_alpha()
            self.run_images= [pygame.image.load(f"game assets/Female Sprite/run_{i}.png").convert_alpha() for i in range(4)]
            self.jump_images= [pygame.image.load(f"game assets/Female Sprite/jump_{i}.png").convert_alpha() for i in range(2)]
        else:
            self.idle_image= pygame.image.load("game assets/Male Sprite/idle_0.png").convert_alpha()
            self.run_images= [pygame.image.load(f"game assets/Male Sprite/run_{i}.png").convert_alpha() for i in range(4)]
            self.jump_images= [pygame.image.load(f"game assets/Male Sprite/jump_{i}.png").convert_alpha() for i in range(2)]
    
        self.animation_index =0 #index of the image in the list that is currently running
        self.animation_timer= 0 #time that animation runs for
         
        self.idle_image= self.scaleImage(self.idle_image)
        self.run_images= [self.scaleImage(image) for image in self.run_images]
        self.jump_images= [self.scaleImage(image) for image in self.jump_images]

        bottom= self.rect.bottom
        left= self.rect.left
        self.width= self.idle_image.get_width()
        self.height= self.idle_image.get_height()
        self.rect.size= (self.width, self.height)
        self.rect.bottom= bottom
        self.rect.left= left

    def scaleImage(self, image): #function applied to all of the images
        scale= 0.25 #reduce size of image by quarter      
        w,h= image.get_size()
        return pygame.transform.scale(image, (int(w*scale), int(h*scale)))

    def moveLeft(self):
        self.vel_x= -self.speed
        #run images are currently facing right, reflect them to face left instead
        self.facing_right= False
        self.setState("run")
        self.last_moved= pygame.time.get_ticks()

    def moveRight(self):
        self.vel_x= self.speed
        self.facing_right= True
        self.setState("run")
        self.last_moved= pygame.time.get_ticks()

    def moveUp(self, ladder):
        self.hitbox.bottom= ladder.hitbox.top
        self.rect.center= self.hitbox.center

        #ensure that it doesn't fall
        self.vel_y= 0
        self.onGround= True
        
    def jump(self):
        if self.onGround:
            self.vel_y= self.jumpHeight
            self.onGround= False
            self.setState("jump")
    
    def handleHorizontalCollisions(self, platforms):
        #iterating through the platforms to see if any have collided with the player
        for platform in platforms:
            if self.hitbox.colliderect(platform):
                if self.vel_x >0: #moving right
                    self.hitbox.right = platform.left
                elif self.vel_x <0: #moving left
                    self.hitbox.left= platform.right
    
    def handleVerticalCollisions(self, platforms):
        self.onGround= False

        for platform in platforms:
            if self.hitbox.colliderect(platform):

                #falling down
                if self.vel_y >0:
                    self.hitbox.bottom = platform.top
                    self.vel_y=0
                    self.onGround= True

                #hitting a platform when jumping upwards
                elif self.vel_y <0:
                    self.hitbox.top= platform.bottom
                    self.vel_y= 0

        
    def update(self, platforms):
        if self.justSpawned:
            self.justSpawned= False #stops updates from happening when just spawned
            return

        #need to have gravity
        self.vel_y += self.gravity

        #horizontal movement
        self.hitbox.x += self.vel_x
        self.handleHorizontalCollisions(platforms)

        #vertical movement
        self.hitbox.y += self.vel_y
        self.handleVerticalCollisions(platforms)

        self.rect.center= self.hitbox.center

        #ensure player does not fall out of the bottom of screen
        screenHeight = 450
        if self.hitbox.bottom> screenHeight:
            self.hitbox.bottom = screenHeight
            self.rect.center= self.hitbox.center
            self.vel_y= 0
            self.onGround= True

        #resetting the jumping state to idle once landed
        if self.onGround and self.state== "jump":
            self.setState("idle")

        #adding screen boundaries so player cannot escape the screen
        screenWidth= 800
        
        #player does not go above the screen
        if self.hitbox.top <0:
            self.hitbox.top = 0
            self.rect.center= self.hitbox.center
            self.vel_y=0

        #player does not exceed right end boundary
        if self.hitbox.x >= (screenWidth - 50): #hitbox width is 50px
            self.hitbox.x = (screenWidth - 50)
            self.rect.center= self.hitbox.center
        
        #player does not exceed left end boundary
        if self.hitbox.x <=0:
            self.hitbox.x = 0
            self.rect.center= self.hitbox.center

        #player does not exceed bottom and top boundaries
        if self.hitbox.y >= screenHeight - 70: #hitbox height is 70px
            self.hitbox.y = screenHeight - 70
            self.rect.center= self.hitbox.center
            self.onGround= True
            self.vel_y= 0

        #make sure run does not go on infinitely
        if self.state == "run":
            if pygame.time.get_ticks()- self.last_moved > self.idle_delay:
                self.setState("idle")


    def setState(self, newState):
        if self.state != newState:
            self.state= newState
            self.animation_index= 0
            self.animation_timer= 0
    
    def die(self):
        if self.isAlive:
            self.isAlive= False

    def setPerformanceID(self, performanceID):
        self.__performanceID= performanceID
    
    def getPerformanceID(self):
        return self.__performanceID
    
    def draw(self, surface):
        #draw running animation
        if self.state == "run":
            self.animation_timer +=1
            if self.animation_timer >=6:
                self.animation_timer = 0
                self.animation_index = (self.animation_index +1)% len(self.run_images)
            #set the image to a running image
            image= self.run_images[self.animation_index]
            
        
        #jumping animation
        elif self.state == "jump":
            self.animation_timer +=1
            if self.animation_timer >=2:
                self.animation_timer = 0
                self.animation_index = (self.animation_index +1)% len(self.jump_images)
            #set the image to a jumping image
            image=self.jump_images[self.animation_index]
        
        #idle
        else:
            image= self.idle_image

        #handle directions
        if not self.facing_right:
            image= pygame.transform.flip(image, True, False) #flips the image horizontally
        
        surface.blit(image, self.rect)
        #checking player rectangles
        #pygame.draw.rect(surface, (255,0,0), self.rect, 2) #red outline, thickness =2
        #checking player hitboxes
        #pygame.draw.rect(surface, (255,0,0), self.hitbox, 2) #hitbox
