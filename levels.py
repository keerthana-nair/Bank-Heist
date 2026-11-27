import pygame
import time
from player import Player, User
from screen import Screen
from gamecomponents import Coin, Rock, Spike, Saw, Laser, Ladder, exitDoor
import random
#level 1 screen
class Level1(Screen):
    def __init__(self, screenManager, database, network):
        super().__init__(screenManager)
        self.database= database
        self.network= network
        self.number= 1

        #players
        self.player1= None
        self.player2= None
        self.otherPlayeratExit= False
        self.playerAtExit= False
        self.sentDeadMessage= False

        #obstacles
        self.obstacles= []

        #coin
        self.coin= Coin(30,260)
        self.coinCollected= False #check if coin is collected

        #platforms
        self.platforms = [] 

        #ladders
        self.ladder1= Ladder(50, 150, 250, 250)
        self.ladder2= Ladder(750, 300, 350, 350)
        self.ladders=[self.ladder1, self.ladder2]

        #exit door
        self.exit= exitDoor(330, 50, 60, 100)

        #initialising timer and attempts
        self.timeStarted= False
        self.startTime= None
        self.timeTaken= 0
        self.attempts = 0

        self.bg_colour= (92, 83, 161) #dark purple

        self.levelCompleted= False

    def displayLevel(self):
        self.sessionID= self.screenManager.sessionID
        #create player
        #match sprite to the avatar that is selected
        self.player1= Player(self.screenManager.currentUser.username, 20, 410, self.screenManager.currentUser)
        if self.sessionID:
            otherUsername= self.screenManager.otherPlayerUsername
            otherAvatar= self.screenManager.otherPlayerAvatar
            otherUser= User(otherUsername)
            otherUser.setAvatar(otherAvatar)
            self.player2= Player(otherUsername, 20, 410, otherUser)
        self.player2isVisible= False


        self.screenManager.currentUser.setTotalTime(0) #reset total time when starting level 1
        self.respawn() #call respawn method to set player to starting position and reset the level

        #call the loadBaseLayout method
        self.loadBaseLayout()

    def addPlatform(self, x,y, width, height):
        rect= pygame.Rect(x,y,width,height)
        self.platforms.append(rect)

    def loadBaseLayout(self):
        #adding fixed platforms and fixed obstacles
        #adding the fixed obstacles first

        #lasers
        self.obstacles.append(Laser(350, 215))
        self.obstacles.append(Laser(200, 110))

        #spikes
        self.obstacles.append(Spike(200, 410))
        self.obstacles.append(Spike(490, 285))


        #saws
        self.obstacles.append(Saw(575, 270))


        #falling rock
        self.obstacles.append(Rock(675, 0))

        #adding fixed platforms
        self.addPlatform(0, 90, 360, 30) #top left long
        self.addPlatform(0, 200, 260, 30) #middle left 
        self.addPlatform(320, 210, 80, 30) #small centre floating
        self.addPlatform(0, 280, 650, 30) #long middle
        self.addPlatform(700, 220, 100, 30) #right side
        self.addPlatform(0, 410, 800, 40) #bottom floor
        self.addPlatform(500, 390, 100, 30) #bottom right
        self.addPlatform(660, 360, 150, 30) #small right floating

    def AdaptiveDifficulty(time, attempts):
        obstacleNum= 4 #default number of obstacles
        #adjust based on time taken and attempts to complete last level
        #not applicable for level 1
        pass
    
    def respawn(self):
        self.player1.hitbox.x= 20
        self.player1.hitbox.y= 410
        self.player1.hitbox.bottom= 410
        self.player1.rect.center= self.player1.hitbox.center
        self.player1.vel_y= 0
        self.player1.onGround= True
        self.player1.justSpawned= True
        self.player1.isAlive= True
        self.player1.setState("idle")

    def update(self, events):
        self.lastSendTime= getattr(self, "lastSendTime", 0)
        currentTime= time.time()
        if self.player1 is None:
            return

        #start timer on first key press
        if not self.timeStarted:
            for event in events:
                if event.type== pygame.KEYDOWN and event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP,pygame.K_SPACE):
                    if self.player2 and self.network:
                        try:
                            self.network.send({"type": "timerstart", "sessionID": self.sessionID})
                        except Exception as e:
                            print("Send error:", e)
                    else:
                        self.timeStarted= True
                        self.startTime= time.time()
                        print("Timer started")


        #controls of the player
        keys= pygame.key.get_pressed()

        self.player1.vel_x= 0 #if not moving, reset back to idle
    
        if keys[pygame.K_LEFT]:
            self.player1.moveLeft()

        if keys[pygame.K_RIGHT]:
            self.player1.moveRight()

        if keys[pygame.K_UP]:
            #should only work if in contact with a ladder
            for ladder in self.ladders:
               if ladder.collidesWith(self.player1):
                   self.player1.moveUp(ladder)
                   break

        if keys[pygame.K_SPACE]: 
        #changed from pygame.KEYDOWN so that when pressing both horizontal arrow keys and space, the movement would be smoother
            self.player1.jump()

        self.player1.update(self.platforms)

        #updating the obstacles and checking for collisions
        for obstacle in self.obstacles:
            if obstacle.obstacleType== "Rock":
                obstacle.update(3)
            elif obstacle.obstacleType== "Laser":
                obstacle.update(2)
            else:
                obstacle.update(0)

            if obstacle.obstacleType == "Laser" and not obstacle.active:
                continue #this exits the for loop if inactive laser

            if obstacle.collidesWith(self.player1):
                self.playerDies() 
            #deleted the return as it sometimes made inactive lasers kill the player in multiplayer mode

        #collecting coins
        if not self.coinCollected and self.coin.collidesWith(self.player1):
            if self.player2:
                if self.network:
                    try:
                        self.network.send({"type": "coin", "sessionID": self.sessionID})
                        self.coinCollected= True
                    except Exception as e:
                        print("Send error", e)
            else:
                 self.coinCollected= True
                 self.player1.coins +=1

        #completing the level
        if self.exit.collidesWith(self.player1):
            if self.player2:
                if self.network and not self.playerAtExit:
                    try:
                        self.network.send({"type": "exit", "sessionID": self.sessionID})
                        self.playerAtExit= True
                    except Exception as e:
                        print("Send error", e)
            else:
                self.completeLevel()
        if self.playerAtExit and self.otherPlayeratExit:
            self.completeLevel()

        #receiving network messages
        message= self.network.getLastMessage()
        if message:
            if message["type"] == "player_pos":
                self.player2.hitbox.x= message["x"]
                self.player2.hitbox.y= message["y"]
                self.player2.rect.center= self.player2.hitbox.center
                self.player2isVisible= True
            
            elif message["type"] == "respawn":
                self.respawn()
                self.sentDeadMessage= False
                if hasattr(self, "player2"):
                    self.player2.hitbox.x = 20
                    self.player2.hitbox.y= 410
                    self.player2.hitbox.bottom= 410
                    self.player2.rect.center= self.player2.hitbox.center
                    self.player2isVisible= True

            elif message["type"] == "coin":
                self.coinCollected= True
                self.player1.coins+=1

            elif message["type"] == "exit":
                self.otherPlayeratExit= True

            elif message["type"] == "timerstart":
                self.timeStarted= True
                self.startTime= time.time()
                print("Timer started")
            
        #send the position of the player currently
        #slowing down network send times to 10 times a second
        if currentTime- self.lastSendTime >0.1: #100 ms
            if self.player2:
                if self.network:
                    try:
                        self.network.send({"type": "update_pos", "sessionID": self.sessionID, "x":self.player1.hitbox.x, "y": self.player1.hitbox.y})
                    except Exception as e:
                        print("Network send error:", e)
                self.lastSendTime= currentTime

    def playerDies(self):
        if self.player1.isAlive:
            self.attempts+=1
            print("Player died. Attempts:", self.attempts)
            self.player1.die() #calling player method so that player updates as well.
            self.respawn()
            self.sentDeadMessage= False
            if self.player2 and self.network:
                try:
                    if self.sentDeadMessage==False:
                        self.network.send({"type": "player_dead", "sessionID": self.sessionID})
                        self.sentDeadMessage= True
                except Exception as e:
                    print("Send error", e)
            else:
                self.respawn()
            

    def completeLevel(self):
        self.timeTaken= round(time.time() - self.startTime, 2) #rounding time to 2dp

        username= self.screenManager.currentUser.username
        self.database.storeLevelPerformance(username, self.number, self.attempts, self.timeTaken)
        self.database.storeCoins(username, self.player1.coins)
        self.screenManager.currentUser.setlastLevel(self.number)
        self.database.updateLastLevel(username, self.number)
        self.performanceID= self.database.getPerformanceID(username, self.number)
        self.player1.setPerformanceID(self.performanceID)
        self.screenManager.currentUser.addTime(self.timeTaken) 
        #add time taken for level 1 to total time in player class
        print("Level 1 completed. Total time:", self.screenManager.currentUser.getTotalTime())
        if self.player2: 
           #store the same values in database as player1
           otherUsername= self.screenManager.otherPlayerUsername
           self.database.storeLevelPerformance(otherUsername, self.number, self.attempts, self.timeTaken)
           self.database.storeCoins(otherUsername, self.player1.coins)
           self.database.updateLastLevel(otherUsername, self.number)
            #no need to store any performance metrics as player 1 should have the same metrics
        print(f"Level completed in {self.timeTaken} seconds with {self.attempts} attempts. Performance ID: {self.performanceID}")
        self.screenManager.changeScreen("level2")#change to level 2

    def draw(self, surface):
        if self.player1 is None:
            return
        surface.fill(self.bg_colour)

        #drawing the platforms
        for platform in self.platforms:
            pygame.draw.rect(surface, (173, 216, 230), platform)
            #checking platform hitboxes
            #pygame.draw.rect(surface, (255,0,0), platform, 2) #red outline, thickness =2

        for obstacle in self.obstacles:
            obstacle.draw(surface)

        for ladder in self.ladders:
            ladder.draw(surface)

        if not self.coinCollected:
            self.coin.draw(surface) #coin disappears once collected

        self.exit.draw(surface)

        self.player1.draw(surface)

        #draw other player
        if self.player2isVisible:
            self.player2.draw(surface)

    def isColliding():
        pass #only implemented in levels 2 and 3

class Level2(Screen):
    def __init__(self, screenManager, database, network):
        super().__init__(screenManager)
        self.database= database
        self.network= network
        self.number= 2

        #players
        self.player1= None
        self.player2= None
        self.otherPlayeratExit= False
        self.playerAtExit= False
        self.sentDeadMessage= False

        #obstacles
        self.obstacles= []

        #coin
        self.coin= Coin(580, 80)
        self.coinCollected= False #check if coin is collected

        #platforms
        self.platforms = [] 

        #ladders
        self.ladder1= Ladder(50, 170, 350, 350) #exit ladder
        self.ladder2= Ladder(700, 370, 350, 350) #floor ladder
        self.ladder3= Ladder(790, 230, 350, 350) #coin ladder
        self.ladders=[self.ladder1, self.ladder2, self.ladder3]

        #exit door
        self.exit= exitDoor(330, 50, 60, 100) #same location for exit door in level 2

        #initialising timer and attempts
        self.timeStarted= False
        self.startTime= None
        self.timeTaken= 0
        self.attempts = 0

        self.bg_colour= (92, 83, 161) #dark purple

        self.levelCompleted= False

    def displayLevel(self):
        self.sessionID= self.screenManager.sessionID
        #create player
        #match sprite to the avatar that is selected
        self.player1= Player(self.screenManager.currentUser.username, 20, 410, self.screenManager.currentUser)
        if self.sessionID:
            otherUsername= self.screenManager.otherPlayerUsername
            otherAvatar= self.screenManager.otherPlayerAvatar
            otherUser= User(otherUsername)
            otherUser.setAvatar(otherAvatar)
            self.player2= Player(otherUsername, 20, 410, otherUser)
        self.player2isVisible= False

        self.respawn() #sets the player to the starting position and resets all attributes
        #call the loadBaseLayout method
        self.loadBaseLayout()
        self.AdaptiveDifficulty() #add more obstacles based on the player's performance in level 2

    def addPlatform(self, x,y, width, height):
        rect= pygame.Rect(x,y,width,height)
        self.platforms.append(rect)

    def loadBaseLayout(self):
        #adding fixed platforms and fixed obstacles
        #adding the fixed obstacles first

        #lasers in the middle of the top left platform
        self.obstacles.append(Laser(150,-90))

        #rocks falling from the middle long platform
        self.obstacles.append(Rock(360, 280))

        #spikes
        #spike to the left of floor ladder- deleted as it made the path unplayable
        #self.obstacles.append(Spike(750, 290))
        #spike to the right of coin ladder
        self.obstacles.append(Spike(500, 410))

        #saws
        self.obstacles.append(Saw(200, 400))

        #adding the fixed platforms
        self.addPlatform(0, 90, 360, 30) #top left long- same as level 1
        self.addPlatform(0, 410, 800, 40) #bottom floor- same as level 1
        self.addPlatform(15, 230, 110, 30) #left side small
        self.addPlatform(180, 260, 450, 30) #long middle
        self.addPlatform(560, 130, 100, 30) #coin platform
        self.addPlatform(680, 290, 200, 30) #middle right below
        self.addPlatform(700, 150, 250, 30) #right side above


    def AdaptiveDifficulty(self):
        #player 2 has the same number of attempts and time taken as player1 as the performance is synchronised
        obstacleNum= 4 #default number of obstacles
        #adjust based on time taken and attempts to complete last level
        performanceID= self.database.getPerformanceID(self.player1.username, self.number-1) 
        #get performance ID of level 1 to determine how well the player did in level 1
        if performanceID is not None:
            performance= self.database.getLevelPerformance(self.player1.username, self.number-1, performanceID) 
            #get the performance data of level 1
            if performance is not None:
                timeTaken= performance[1] #time taken is the 2nd element in the tuple
                attempts= performance[0] #attempts is the 1st element in the tuple
        if timeTaken<= 60:
            obstacleNum += 3 #if the player completed level 1 in under a minute, add 3 more obstacles to level 2
        elif timeTaken<= 120:
            obstacleNum += 2 #if the player completed level 1 in under 2 minutes, add 2 more obstacles to level 2
        else:
            obstacleNum += 1 #if the player completed level 1 in over 2 minutes, add 1 more obstacle to level 2
        print(f"Time taken for level 1: {timeTaken} seconds. Adding {obstacleNum-4} obstacles to level 2.")
        newNum= obstacleNum #before attempts
        if attempts>=15:
            obstacleNum -=2
        elif attempts>=10:
            obstacleNum -=1
        print(f"Attempts for level 1: {attempts}. Removing {newNum-obstacleNum} obstacles from level 2.")
        #choose random obstacles from obstacle class
        for i in range(obstacleNum):
            obstacleType= random.choice(["Rock", "Laser", "Spike", "Saw"])
            #x,y coordinates for the obstacles to spawn must be on the platforms, so choosing a random platform and then random coordinates on that platform
            platform= random.choice(self.platforms)
            #if obstacle is a laser, it must spawn 180px above the platform so that it is not colliding with the platform when it spawns
            #if obstacle is a rock, it must spawn 20px below a floating platform or on the ceiling- y coord is 0 on ceiling
            #if obstacle is a spike or saw, it must spawn on the platform
            if obstacleType== "Laser":
                x= random.randint(platform.left +30 , platform.right- 30) #adding a 30px buffer on either side
                y= platform.top - 180 #180px above the platform
                if not self.isColliding(x,y, obstacleType):
                    self.obstacles.append(Laser(x,y))

            elif obstacleType== "Rock":
                x= random.randint(platform.left +30 , platform.right- 30) #adding a 30px buffer on either side
                y= platform.top + 20 #20px below the platform
                if not self.isColliding(x,y, obstacleType):
                    self.obstacles.append(Rock(x,y))

            elif obstacleType== "Spike":
                x= random.randint(platform.left +30 , platform.right- 30) #adding a 30px buffer on either side
                y= platform.top
                if not self.isColliding(x,y, obstacleType):
                    self.obstacles.append(Spike(x,y))

            elif obstacleType== "Saw":
                x= random.randint(platform.left +30 , platform.right- 30) #adding a 30px buffer on either side
                y= platform.top
                if not self.isColliding(x,y, obstacleType):
                    self.obstacles.append(Saw(x,y))

    def respawn(self):
        self.player1.hitbox.x= 20
        self.player1.hitbox.y= 410
        self.player1.hitbox.bottom= 410
        self.player1.rect.center= self.player1.hitbox.center
        self.player1.vel_y= 0
        self.player1.onGround= True
        self.player1.justSpawned= True
        self.player1.isAlive= True
        self.player1.setState("idle")

    def playerDies(self):
        if self.player1.isAlive:
            self.attempts+=1
            print("Player died. Attempts:", self.attempts)
            self.player1.die() #calling player method so that player updates as well.
            self.respawn()
            self.sentDeadMessage= False
            if self.player2 and self.network:
                try:
                    if self.sentDeadMessage==False:
                        self.network.send({"type": "player_dead", "sessionID": self.sessionID})
                        self.sentDeadMessage= True
                except Exception as e:
                    print("Send error", e)
            else:
                self.respawn()

    def completeLevel(self):
        self.timeTaken= round(time.time() - self.startTime, 2) #rounding time to 2dp

        username= self.screenManager.currentUser.username
        self.database.storeLevelPerformance(username, self.number, self.attempts, self.timeTaken)
        self.database.storeCoins(username, self.player1.coins)
        self.screenManager.currentUser.setlastLevel(self.number)
        self.database.updateLastLevel(username, self.number)
        self.performanceID= self.database.getPerformanceID(username, self.number)
        self.player1.setPerformanceID(self.performanceID)
        self.screenManager.currentUser.addTime(self.timeTaken) 
        #add time taken for level 2 to total time in player class
        print("Level 2 completed. Total time:", self.screenManager.currentUser.getTotalTime())
        if self.player2: #store the same values in database as player1
           otherUsername= self.screenManager.otherPlayerUsername
           self.database.storeLevelPerformance(otherUsername, self.number, self.attempts, self.timeTaken)
           self.database.storeCoins(otherUsername, self.player1.coins)
           self.database.updateLastLevel(otherUsername, self.number)
            #no need to store any performance metrics as player 1 should have the same metrics
        print(f"Level completed in {self.timeTaken} seconds with {self.attempts} attempts. Performance ID: {self.performanceID}")
        self.screenManager.changeScreen("level3")#change to level 3

        
    def update(self, events):
        self.lastSendTime= getattr(self, "lastSendTime", 0)
        currentTime= time.time()
        if self.player1 is None:
            return

        #start timer on first key press
        if not self.timeStarted:
            for event in events:
                if event.type== pygame.KEYDOWN and event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP,pygame.K_SPACE):
                    if self.player2 and self.network:
                        try:
                            self.network.send({"type": "timerstart", "sessionID": self.sessionID})
                        except Exception as e:
                            print("Send error:", e)
                    else:
                        self.timeStarted= True
                        self.startTime= time.time()
                        print("Timer started")

        #controls of the player
        keys= pygame.key.get_pressed()

        self.player1.vel_x= 0 #if not moving, reset back to idle
    
        if keys[pygame.K_LEFT]:
            self.player1.moveLeft()

        if keys[pygame.K_RIGHT]:
            self.player1.moveRight()

        if keys[pygame.K_UP]:
            #should only work if in contact with a ladder
            for ladder in self.ladders:
               if ladder.collidesWith(self.player1):
                   self.player1.moveUp(ladder)
                   break

        if keys[pygame.K_SPACE]: 
        #changed from pygame.KEYDOWN so that when pressing both horizontal arrow keys and space, the movement would be smoother
            self.player1.jump()

        self.player1.update(self.platforms)

        #updating the obstacles and checking for collisions
        for obstacle in self.obstacles:
            if obstacle.obstacleType== "Rock":
                obstacle.update(3)
            elif obstacle.obstacleType== "Laser":
                obstacle.update(2)
            else:
                obstacle.update(0)

            if obstacle.obstacleType == "Laser" and not obstacle.active:
                continue

            if obstacle.collidesWith(self.player1):
                if obstacle.obstacleType == "Laser" and not obstacle.active:
                    return
                else:
                    self.playerDies()
                    return

        #collecting coins
        if not self.coinCollected and self.coin.collidesWith(self.player1):
            if self.player2:
                if self.network:
                    try:
                        self.network.send({"type": "coin", "sessionID": self.sessionID})
                        self.coinCollected= True
                    except Exception as e:
                        print("Send error", e)
            else:
                 self.coinCollected= True
                 self.player1.coins +=1

        #completing the level
        if self.exit.collidesWith(self.player1):
            if self.player2:
                if self.network and not self.playerAtExit:
                    try:
                        self.network.send({"type": "exit", "sessionID": self.sessionID})
                        self.playerAtExit= True
                    except Exception as e:
                        print("Send error", e)
            else:
                self.completeLevel()
        if self.playerAtExit and self.otherPlayeratExit:
            self.completeLevel()

        #receiving network messages
        message= self.network.getLastMessage()
        if message:
            if message["type"] == "player_pos":
                self.player2.hitbox.x= message["x"]
                self.player2.hitbox.y= message["y"]
                self.player2.rect.center= self.player2.hitbox.center
                self.player2isVisible= True
            
            elif message["type"] == "respawn":
                self.respawn()
                self.sentDeadMessage= False
                if hasattr(self, "player2"):
                    self.player2.hitbox.x = 20
                    self.player2.hitbox.y= 410
                    self.player2.hitbox.bottom= 410
                    self.player2.rect.center= self.player2.hitbox.center
                    self.player2isVisible= True

            elif message["type"] == "coin":
                self.coinCollected= True
                self.player1.coins+=1

            elif message["type"] == "exit":
                self.otherPlayeratExit= True

            elif message["type"] == "timerstart":
                self.timeStarted= True
                self.startTime= time.time()
                print("Timer started")

        #send the position of the player currently
        #slowing down network send times to 10 times a second
        if currentTime- self.lastSendTime >0.1: #100 ms
            if self.player2:
                if self.network:
                    try:
                        self.network.send({"type": "update_pos", "sessionID": self.sessionID, "x":self.player1.hitbox.x, "y": self.player1.hitbox.y})
                    except Exception as e:
                        print("Network send error:", e)
                self.lastSendTime= currentTime

    def draw(self, surface):
        if self.player1 is None:
            return
        surface.fill(self.bg_colour)

        #drawing the platforms
        for platform in self.platforms:
            pygame.draw.rect(surface, (173, 216, 230), platform)

        for obstacle in self.obstacles:
            obstacle.draw(surface)

        for ladder in self.ladders:
            ladder.draw(surface)

        if not self.coinCollected:
            self.coin.draw(surface) #coin disappears once collected

        self.exit.draw(surface)

        self.player1.draw(surface)

         #draw other player
        if self.player2isVisible:
            self.player2.draw(surface)


    def isColliding(self, x, y, obstacleType):
        #creating a temporary hitbox for the new obstacle to check for collisions with existing obstacles and the player
        if obstacleType == "Laser":
            newObstacle = Laser(x, y)
        elif obstacleType == "Rock":
            newObstacle = Rock(x, y)
        elif obstacleType == "Spike":
            newObstacle = Spike(x, y)
        elif obstacleType == "Saw":
            newObstacle = Saw(x, y)
        else:
            return True #if obstacleType is not recognized, return True to prevent adding the obstacle

        #checking if the new obstacle collides with existing obstacles, ladders, exitdoor or the player when it spawns
        #for playability, obstacles should not spawn within a 30px radius of an existing obstacle, ladder, exit door or player
        for obstacle in self.obstacles:
            if obstacle.hitbox.colliderect(newObstacle.hitbox):
                return True
        for ladder in self.ladders:
            if ladder.hitbox.colliderect(newObstacle.hitbox):
                return True
        if self.exit and newObstacle.hitbox.colliderect(self.exit.rect):
            return True
        if self.player1 and newObstacle.hitbox.colliderect(self.player1.hitbox):
            return True
        if self.player2 and newObstacle.hitbox.colliderect(self.player2.hitbox):
            return True
        
        #checking if the new obstacle is within a 30px radius of existing obstacles, ladders, exit door or player
        for obstacle in self.obstacles:
            if abs(obstacle.hitbox.centerx - newObstacle.hitbox.centerx) < 30 and abs(obstacle.hitbox.centery - newObstacle.hitbox.centery) < 30:
                return True
        for ladder in self.ladders:
            if abs(ladder.hitbox.centerx - newObstacle.hitbox.centerx) < 40 and abs(ladder.hitbox.centery - newObstacle.hitbox.centery) < 40:
                return True
        if self.exit and abs(self.exit.rect.centerx - newObstacle.hitbox.centerx) < 30 and abs(self.exit.rect.centery - newObstacle.hitbox.centery) < 30:
            return True
        if self.player1 and abs(self.player1.hitbox.centerx - newObstacle.hitbox.centerx) < 30 and abs(self.player1.hitbox.centery - newObstacle.hitbox.centery) < 30:
            return True
        if self.player2 and abs(self.player2.hitbox.centerx - newObstacle.hitbox.centerx) < 30 and abs(self.player2.hitbox.centery - newObstacle.hitbox.centery) < 30:
            return True
        #abs is the absolute value - used to check the distance between the centres of the hitboxes
        return False

class Level3(Screen):
    def __init__(self, screenManager, database, network):
        super().__init__(screenManager)
        self.database= database
        self.network= network
        self.number= 3

        #players
        self.player1= None
        self.player2= None
        self.otherPlayeratExit= False
        self.playerAtExit= False
        self.sentDeadMessage= False
        #obstacles
        self.obstacles= []

        #coin
        self.coin= Coin(400,40)
        self.coinCollected= False #check if coin is collected

        #platforms
        self.platforms = [] 

        #ladders
        self.ladder1= Ladder(40, 200, 250, 250) #left side ladder
        self.ladder2= Ladder(650, 370, 250, 250) #floor ladder
        self.ladder3= Ladder(620, 160, 250, 250) #exit ladder
        self.ladder4= Ladder(780, 270, 250, 250) #right side ladder
        self.ladders=[self.ladder1, self.ladder2, self.ladder3, self.ladder4]

        #exit door
        self.exit= exitDoor(770, 50, 60, 100)

        #initialising timer and attempts
        self.timeStarted= False
        self.startTime= None
        self.timeTaken= 0
        self.attempts = 0

        self.bg_colour= (92, 83, 161) #dark purple

        self.levelCompleted= False
    
    def displayLevel(self):
        self.sessionID= self.screenManager.sessionID
        self.player1= Player(self.screenManager.currentUser.username, 20, 410, self.screenManager.currentUser)
        if self.sessionID:
            otherUsername= self.screenManager.otherPlayerUsername
            otherAvatar= self.screenManager.otherPlayerAvatar
            otherUser= User(otherUsername)
            otherUser.setAvatar(otherAvatar)
            self.player2= Player(otherUsername, 20, 410, otherUser)
        self.player2isVisible= False
        self.respawn() #sets the player to the starting position and resets all attributes
        self.loadBaseLayout()
        self.AdaptiveDifficulty() #add more obstacles based on the player's performance in level 2

    def respawn(self):
        self.player1.hitbox.x= 20
        self.player1.hitbox.y= 410
        self.player1.hitbox.bottom= 410
        self.player1.rect.center= self.player1.hitbox.center
        self.player1.vel_y= 0
        self.player1.onGround= True
        self.player1.justSpawned= True
        self.player1.isAlive= True
        self.player1.setState("idle")   

    def addPlatform(self, x,y, width, height):
        rect= pygame.Rect(x,y,width,height)
        self.platforms.append(rect)

    def loadBaseLayout(self):
        #adding fixed platforms and obstacles
        #obstacles
        #lasers
        self.obstacles.append(Laser(180, 230)) #floor laser

        #spikes
        self.obstacles.append(Spike(180, 250)) #long left middle spike

        #saws
        self.obstacles.append(Saw(350, 400)) #bottom middle saw

        #rocks
        self.obstacles.append(Rock(100, 0)) #rock falling from ceiling

        #platforms
        self.addPlatform(0, 410, 800, 40) #bottom floor
        self.addPlatform(600, 100, 200, 30) #right side- exit platform
        
        self.addPlatform(0, 130, 250, 30) #left side
        self.addPlatform(270, 110, 80, 30) #small centre floating- coin path
        self.addPlatform(370, 70, 60, 30) #centre right floating- coin path

        self.addPlatform(580, 210, 280, 30) #long right middle
        self.addPlatform(600, 320, 200, 30) #right side lower

        self.addPlatform(0, 250, 300, 30) #left middle
        self.addPlatform(460, 300, 100, 30) #right side middle floating
        self.addPlatform(320, 280, 100, 30) #middle floating 
        
    
    def AdaptiveDifficulty(self):
        obstacleNum= 4 #default number of obstacles
        #adjust based on time taken and attempts to complete last level
        performanceID= self.database.getPerformanceID(self.player1.username, self.number-1) 
        #get performance ID of level 2 to determine how well the player did in level 2
        if performanceID is not None:
            performance= self.database.getLevelPerformance(self.player1.username, self.number-1, performanceID) 
            #get the performance data of level 2
            if performance is not None:
                timeTaken= performance[1] #time taken is the 2nd element in the tuple
                attempts= performance[0] #attempts is the 1st element in the tuple
                if timeTaken<= 60:
                    obstacleNum += 3 #if the player completed level 2 in under a minute, add 3 more obstacles to level 3
                elif timeTaken<= 120:
                    obstacleNum += 2 #if the player completed level 2 in under 2 minutes, add 2 more obstacles to level 3
                else:
                    obstacleNum += 1 #if the player completed level 2 in over 2 minutes, add 1 more obstacle to level 3
                print(f"Time taken for level 2: {timeTaken} seconds. Adding {obstacleNum-4} obstacles to level 3.")
                newNum= obstacleNum
                if attempts>=15:
                    obstacleNum -=2
                elif attempts>=10:
                    obstacleNum -=1
                print(f"Attempts for level 2: {attempts}. Removing {newNum-obstacleNum} obstacles from level 3.")

        #choose random obstacles from obstacle class
        for i in range(obstacleNum):
            obstacleType= random.choice(["Rock", "Laser", "Spike", "Saw"])
            #x,y coordinates for the obstacles to spawn must be on the platforms, so choosing a random platform and then random coordinates on that platform
            platform= random.choice(self.platforms)
            #if obstacle is a laser, it must spawn 180px above the platform so that it is not colliding with the platform when it spawns
            #if obstacle is a rock, it must spawn 20px below a floating platform or on the ceiling- y coord is 0 on ceiling
            #if obstacle is a spike or saw, it must spawn on the platform
            if obstacleType== "Laser":
                x= random.randint(platform.left +30 , platform.right- 30) #adding a 30px buffer on either side
                y= platform.top - 180 #180px above the platform
                if not self.isColliding(x,y, obstacleType):
                    self.obstacles.append(Laser(x,y))

            elif obstacleType== "Rock":
                x= random.randint(platform.left +30 , platform.right- 30) #adding a 30px buffer on either side
                y= platform.top + 20 #20px below the platform
                if not self.isColliding(x,y, obstacleType):
                    self.obstacles.append(Rock(x,y))

            elif obstacleType== "Spike":
                x= random.randint(platform.left +30 , platform.right- 30) #adding a 30px buffer on either side
                y= platform.top
                if not self.isColliding(x,y, obstacleType):
                    self.obstacles.append(Spike(x,y))

            elif obstacleType== "Saw":
                x= random.randint(platform.left +30 , platform.right- 30) #adding a 30px buffer on either side
                y= platform.top
                if not self.isColliding(x,y, obstacleType):
                    self.obstacles.append(Saw(x,y))
    
    def playerDies(self):
        if self.player1.isAlive:
            self.attempts+=1
            print("Player died. Attempts:", self.attempts)
            self.player1.die() #calling player method so that player updates as well.
            self.respawn()
            self.sentDeadMessage= False
            if self.player2 and self.network:
                try:
                    if self.sentDeadMessage==False:
                        self.network.send({"type": "player_dead", "sessionID": self.sessionID})
                        self.sentDeadMessage= True
                except Exception as e:
                    print("Send error", e)
            else:
                self.respawn()

    def completeLevel(self):
        self.timeTaken= round(time.time() - self.startTime, 2) #rounding time to 2dp

        username= self.screenManager.currentUser.username
        self.database.storeLevelPerformance(username, self.number, self.attempts, self.timeTaken)
        self.database.updateCoins(username, self.player1.coins)
        self.screenManager.currentUser.setlastLevel(self.number)
        self.database.updateLastLevel(username, self.number)
        self.performanceID= self.database.getPerformanceID(username, self.number)
        self.player1.setPerformanceID(self.performanceID)
        self.screenManager.currentUser.addTime(self.timeTaken) 
        #add time taken for level 3 to total time in player class
        print("Level 3 completed. Total time:", self.screenManager.currentUser.getTotalTime())
        totalTime= round(self.screenManager.currentUser.getTotalTime(), 2)
        self.database.updateTotalTime(username, totalTime)
        if self.player2: #store the same values in database as player1
           otherUsername= self.screenManager.otherPlayerUsername
           self.database.storeLevelPerformance(otherUsername, self.number, self.attempts, self.timeTaken)
           self.database.updateCoins(otherUsername, self.player1.coins)
           self.database.updateLastLevel(otherUsername, self.number)
           self.database.updateTotalTime(otherUsername, totalTime) #both will have same total time
        print(f"Level completed in {self.timeTaken} seconds with {self.attempts} attempts. Performance ID: {self.performanceID}")
        self.screenManager.changeScreen("home")

    
    def isColliding(self, x, y, obstacleType):
        #creating a temporary hitbox for the new obstacle to check for collisions with existing obstacles and the player
        if obstacleType == "Laser":
            newObstacle = Laser(x, y)
        elif obstacleType == "Rock":
            newObstacle = Rock(x, y)
        elif obstacleType == "Spike":
            newObstacle = Spike(x, y)
        elif obstacleType == "Saw":
            newObstacle = Saw(x, y)
        else:
            return True #if obstacleType is not recognized, return True to prevent adding the obstacle

        #checking if the new obstacle collides with existing obstacles, ladders, exitdoor or the player when it spawns
        #for playability, obstacles should not spawn within a 30px radius of an existing obstacle, ladder, exit door or player
        for obstacle in self.obstacles:
            if obstacle.hitbox.colliderect(newObstacle.hitbox):
                return True
        for ladder in self.ladders:
            if ladder.hitbox.colliderect(newObstacle.hitbox):
                return True
        if self.exit and newObstacle.hitbox.colliderect(self.exit.rect):
            return True
        if self.player1 and newObstacle.hitbox.colliderect(self.player1.hitbox):
            return True
        if self.player2 and newObstacle.hitbox.colliderect(self.player2.hitbox):
            return True
        
        #checking if the new obstacle is within a 30px radius of existing obstacles, ladders, exit door or player
        for obstacle in self.obstacles:
            if abs(obstacle.hitbox.centerx - newObstacle.hitbox.centerx) < 30 and abs(obstacle.hitbox.centery - newObstacle.hitbox.centery) < 30:
                return True
        for ladder in self.ladders:
            if abs(ladder.hitbox.centerx - newObstacle.hitbox.centerx) < 40 and abs(ladder.hitbox.centery - newObstacle.hitbox.centery) < 40:
                return True
        if self.exit and abs(self.exit.rect.centerx - newObstacle.hitbox.centerx) < 30 and abs(self.exit.rect.centery - newObstacle.hitbox.centery) < 30:
            return True
        if self.player1 and abs(self.player1.hitbox.centerx - newObstacle.hitbox.centerx) < 30 and abs(self.player1.hitbox.centery - newObstacle.hitbox.centery) < 30:
            return True
        if self.player2 and abs(self.player2.hitbox.centerx - newObstacle.hitbox.centerx) < 30 and abs(self.player2.hitbox.centery - newObstacle.hitbox.centery) < 30:
            return True
        #abs is the absolute value - used to check the distance between the centres of the hitboxes
        return False

    def update(self, events):
        self.lastSendTime= getattr(self, "lastSendTime", 0)
        currentTime= time.time()
        if self.player1 is None:
            return

        #start timer on first key press
        if not self.timeStarted:
            for event in events:
                if event.type== pygame.KEYDOWN and event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP,pygame.K_SPACE):
                    if self.player2 and self.network:
                        try:
                            self.network.send({"type": "timerstart", "sessionID": self.sessionID})
                        except Exception as e:
                            print("Send error:", e)
                    else:
                        self.timeStarted= True
                        self.startTime= time.time()
                        print("Timer started")

        #controls of the player
        keys= pygame.key.get_pressed()

        self.player1.vel_x= 0 #if not moving, reset back to idle
    
        if keys[pygame.K_LEFT]:
            self.player1.moveLeft()

        if keys[pygame.K_RIGHT]:
            self.player1.moveRight()

        if keys[pygame.K_UP]:
            #should only work if in contact with a ladder
            for ladder in self.ladders:
               if ladder.collidesWith(self.player1):
                   self.player1.moveUp(ladder)
                   break

        if keys[pygame.K_SPACE]: 
        #changed from pygame.KEYDOWN so that when pressing both horizontal arrow keys and space, the movement would be smoother
            self.player1.jump()

        self.player1.update(self.platforms)

        #updating the obstacles and checking for collisions
        for obstacle in self.obstacles:
            if obstacle.obstacleType== "Rock":
                obstacle.update(3)
            elif obstacle.obstacleType== "Laser":
                obstacle.update(2)
            else:
                obstacle.update(0)

            if obstacle.obstacleType == "Laser" and not obstacle.active:
                continue

            if obstacle.collidesWith(self.player1):
                if obstacle.obstacleType == "Laser" and not obstacle.active:
                    return
                else:
                    self.playerDies()
                    return

        #collecting coins
        if not self.coinCollected and self.coin.collidesWith(self.player1):
            if self.player2:
                if self.network:
                    try:
                        self.network.send({"type": "coin", "sessionID": self.sessionID})
                        self.coinCollected= True
                    except Exception as e:
                        print("Send error", e)
            else:
                 self.coinCollected= True
                 self.player1.coins +=1

        #completing the level
        if self.exit.collidesWith(self.player1):
            if self.player2:
                if self.network and not self.playerAtExit:
                    try:
                        self.network.send({"type": "exit", "sessionID": self.sessionID})
                        self.playerAtExit= True
                    except Exception as e:
                        print("Send error", e)
            else:
                self.completeLevel()
        if self.playerAtExit and self.otherPlayeratExit:
            self.completeLevel()

        #receiving network messages
        message= self.network.getLastMessage()
        if message:
            if message["type"] == "player_pos":
                self.player2.hitbox.x= message["x"]
                self.player2.hitbox.y= message["y"]
                self.player2.rect.center= self.player2.hitbox.center
                self.player2isVisible= True
            
            elif message["type"] == "respawn":
                self.respawn()
                self.sentDeadMessage= False
                if hasattr(self, "player2"):
                    self.player2.hitbox.x = 20
                    self.player2.hitbox.y= 410
                    self.player2.hitbox.bottom= 410
                    self.player2.rect.center= self.player2.hitbox.center
                    self.player2isVisible= True

            elif message["type"] == "coin":
                self.coinCollected= True
                self.player1.coins+=1

            elif message["type"] == "exit":
                self.otherPlayeratExit= True

            elif message["type"] == "timerstart":
                self.timeStarted= True
                self.startTime= time.time()
                print("Timer started")

        #send the position of the player currently
        #slowing down network send times to 10 times a second
        if currentTime- self.lastSendTime >0.1: #100 ms
            if self.player2:
                if self.network:
                    try:
                        self.network.send({"type": "update_pos", "sessionID": self.sessionID, "x":self.player1.hitbox.x, "y": self.player1.hitbox.y})
                    except Exception as e:
                        print("Network send error:", e)
                self.lastSendTime= currentTime

    def draw(self, surface):
        if self.player1 is None:
            return
        surface.fill(self.bg_colour)

        #drawing the platforms
        for platform in self.platforms:
            pygame.draw.rect(surface, (173, 216, 230), platform)

        for obstacle in self.obstacles:
            obstacle.draw(surface)

        for ladder in self.ladders:
            ladder.draw(surface)

        if not self.coinCollected:
            self.coin.draw(surface) #coin disappears once collected

        self.exit.draw(surface)

        self.player1.draw(surface)

         #draw other player
        if self.player2isVisible:
            self.player2.draw(surface)