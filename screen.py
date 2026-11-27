import pygame
from abc import ABC, abstractmethod
from button import Button
from argon2 import PasswordHasher
from player import User
from stack import createStack, isEmpty, pop, push

ph= PasswordHasher()

class Screen(ABC):
    def __init__(self, screenManager):
        self.screenManager = screenManager

    @abstractmethod
    def update(self, events):
        pass

    @abstractmethod
    def draw(self,surface):
        #add elements to surface
        pass

class ScreenManager:
    def __init__(self):
        self.__screens = {}
        self.__currentScreen = None
        self.__screenStackTop, self.__screenStack, self.__screenStackMaxsize= createStack(20)

        self.currentUser= None #adding into screenManager for now- will be edited later for multiplayer
        self.sessionID= None
        self.otherPlayerUsername= None
        self.otherPlayerAvatar= None

    def addScreen(self, name, screen):
        self.__screens[name] = screen

    def getScreen(self, name):
        return self.__screens.get(name, None) #returns None if screen does not exist

    def changeScreen(self, name):
        if name in self.__screens: #added a presence check

            #push screen to stack
            if self.__currentScreen is not None:
                self.__screenStackTop, self.__screenStack= push(self.__currentScreen, self.__screenStack, self.__screenStackTop, self.__screenStackMaxsize)

            self.__currentScreen = self.__screens[name]
            if hasattr(self.__currentScreen, "displayLevel"):
                self.__currentScreen.displayLevel() #displays the level to the user
        else:
            print(f"Screen {name} does not exist.")

    def back(self): #used in the back buttons of the screens
        #going back to previous screen in stack
        if isEmpty(self.__screenStackTop):
            print("No previous screen. Cannot go back")
            return
        
        #pop last screen from stack and set it as current screen
        prevScreen, self.__screenStack, self.__screenStackTop= pop(self.__screenStack, self.__screenStackTop)
        if prevScreen:
            self.__currentScreen= prevScreen

    def draw(self, surface):
        if self.__currentScreen:
            self.__currentScreen.draw(surface)
            
    def update(self, events):
        if self.__currentScreen != None:
            self.__currentScreen.update(events)

class StartScreen(Screen):
    def __init__(self, screenManager):
        super().__init__(screenManager)

        self.bg_colour = (92, 83, 161) #This gives the dark purple colour seen in the GUI Design
        self.title_colour= (255, 221, 87) #gold colour for title text

        self.title_font= pygame.font.Font("game assets/8-BIT WONDER.ttf", 64)
        self.title_surf= self.title_font.render("BANK HEIST", True, self.title_colour)
        self.title_rect= self.title_surf.get_rect(center=(400, 120))
        
        self.registerButton= Button("Register", location=(200, 250), width=180, height=60)
        self.loginButton= Button("Login", location=(420, 250), width=180, height=60)

    def update(self, events):
        self.registerButton.checkifClicked(events)
        self.loginButton.checkifClicked(events)

        if self.registerButton.isClicked:
            print("Register Button Clicked") #testing button functionality
            self.screenManager.changeScreen("register")
            #changes to Register Screen

        if self.loginButton.isClicked:
            print("Login Button Clicked") #testing button functionality
            self.screenManager.changeScreen("login")
            #changes to Login Screen

    def draw(self, surface):
        surface.fill(self.bg_colour)#fill the background with the dark purple colour
        surface.blit(self.title_surf, self.title_rect) #draw the title text

        #draw the buttons
        self.registerButton.draw(surface)
        self.loginButton.draw(surface)

class RegisterScreen(Screen):
    def __init__(self, screenManager, network):
        super().__init__(screenManager)
        
        self.username= ""
        self.password= ""
        self.network= network
        self.errorMessage= ""
        self.showError= False
        self.justshowedError= False
        
        #colours
        self.bg_colour= (92, 83, 161) #dark purple background
        self.gold_colour= (255, 221, 87) #gold text/button colour
        self.white_colour= (255, 255, 255) #white text box colour
        self.black_colour= (0, 0, 0) #black text colour

        #fonts
        self.title_font= pygame.font.SysFont("arial", 48, bold= True)
        self.label_font= pygame.font.SysFont("arial", 24, bold= True)
        self.textbox_font= pygame.font.SysFont("arial", 20)

        #title
        self.title_surface= self.title_font.render("Register an Account:", True, self.gold_colour)
        self.title_rect= self.title_surface.get_rect(center=(400, 80))

        #text boxes
        self.username_rect= pygame.Rect(320, 140, 260, 35)
        self.password_rect= pygame.Rect(320, 220, 260, 35)

        self.active_box= None #to track which textbox is active

        #buttons
        self.submitButton= Button("Submit", location=(310, 300), width=180, height=60)
        self.backButton= Button("Back", location=(30, 30), width=120, height=45)

    def update(self, events):
        #check if buttons are clicked
        self.submitButton.checkifClicked(events)
        self.backButton.checkifClicked(events)

        if self.backButton.isClicked:
            self.screenManager.back() #changes screen back to start screen
        
        if self.submitButton.isClicked:
            print("Submit Button Clicked")
            self.register() #calls register method

        for event in events: #handles text box input and backspaces
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.username_rect.collidepoint(event.pos):
                    self.active_box= "username" #checks if username box is clicked
                elif self.password_rect.collidepoint(event.pos):
                    self.active_box= "password" #checks if password box is clicked
                else:
                    self.active_box= None #resets active box if neither are clicked
        
            if event.type == pygame.KEYDOWN:
                if self.active_box == "username":
                    if event.key == pygame.K_BACKSPACE:
                        self.username= self.username[:-1] #allows for backspace
                    else:
                        self.username += event.unicode
                elif self.active_box == "password":
                    if event.key == pygame.K_BACKSPACE:
                        self.password= self.password[:-1] #allows for backspace
                    else:
                        self.password += event.unicode 

            if self.showError:
                if self.justshowedError:
                    self.justshowedError= False #stops the error from being hidden immediately
                elif event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    self.showError= False #hides error message on next key or mouse press

        message= self.network.getLastMessage()
        if message:
            if message["type"]== "userExists":
                self.errorMessage= "Username already exists. Please choose another. Click to continue."
                self.showError= True
                self.justshowedError= True
                return
            if message["type"] == "successfulregister":
                self.screenManager.currentUser= User(self.username) #create User object for registered player
                print("User registered successfully")
                print("Switching to Home Screen")
                #redirect to home screen
                self.screenManager.changeScreen("home")
                return

    def register(self):
        #get username and password from text boxes
        username= self.username
        password= self.password
        if len(username) >= 8:
            print("Valid username")
        else:
            #put pop up textbox here for insufficient password length to notify user
            self.errorMessage= "Invalid user input: insufficient username characters. Click to continue."
            self.showError= True
            self.justshowedError= True
            return
        if len(password) >= 6:
            print("Valid password")
        else:
            #put pop up textbox here for insufficient password length to notify user
            self.errorMessage= "Invalid user input: insufficient password characters. Click to continue."
            self.showError= True
            self.justshowedError= True
            return
        passwordHash= ph.hash(password) #hash the password using argon2

        #check if username already exists in database
        self.network.send({"type": "checkExistingUser", "username": self.username, "passwordHash": passwordHash})
        
                                   
    def draw(self, surface):
        surface.fill(self.bg_colour) #fill background with dark purple colour
        surface.blit(self.title_surface, self.title_rect) #draw title

        #draw text box labels
        username_label= self.label_font.render("Username:", True, self.gold_colour)
        surface.blit(username_label, (180, 145))
        password_label= self.label_font.render("Password:", True, self.gold_colour)
        surface.blit(password_label, (180, 225))

        #draw input textboxes
        #username box
        pygame.draw.rect(surface, self.white_colour, self.username_rect)
        pygame.draw.rect(surface, self.gold_colour if self.active_box == "username" else self.white_colour, self.username_rect, 2) #highlight border if active
        surface.set_clip(self.username_rect) #confining input to username box
        username_text= self.textbox_font.render(self.username, True, self.black_colour)
        surface.blit(username_text, (self.username_rect.x + 8, self.username_rect.y + 7)) #username text
        surface.set_clip(None) #resetting the clip area

        #password box
        pygame.draw.rect(surface, self.white_colour, self.password_rect)
        pygame.draw.rect(surface, self.gold_colour if self.active_box == "password" else self.white_colour, self.password_rect, 2) #highlight border if active
        surface.set_clip(self.password_rect) #confining input to password box
        password_text= self.textbox_font.render(self.password, True, self.black_colour)
        surface.blit(password_text, (self.password_rect.x + 8, self.password_rect.y + 7)) #password text
        surface.set_clip(None) #resetting the clip area

        #Information texts
        surface.blit(self.textbox_font.render("Username must be at least 8 characters.", True, self.white_colour), (180, 180))
        surface.blit(self.textbox_font.render("Password must be at least 6 characters.", True, self.white_colour), (180, 260))

        #buttons
        self.submitButton.draw(surface)
        self.backButton.draw(surface)

        if self.showError:
            #draw error message
            text= self.textbox_font.render(self.errorMessage, True, self.black_colour)
            padding= 40 #this add padding around the text
            message_rect= text.get_rect()
            message_rect.center= (400, 225) #this puts the error message in the centre of the screen
            message_rect.width += padding 
            message_rect.height += padding
            pygame.draw.rect(surface, self.white_colour, message_rect, border_radius= 12)
            pygame.draw.rect(surface, self.gold_colour, message_rect, 3, border_radius= 12) #gold border
            text_rect= text.get_rect(center= message_rect.center)
            surface.blit(text, text_rect)

class LoginScreen(Screen):
    def __init__(self, screenManager, network):
        super().__init__(screenManager)
        self.username= ""
        self.password= ""
        self.network= network
        self.errorMessage= ""
        self.showError= False
        self.justshowedError= False
        
        #colours
        self.bg_colour= (92, 83, 161) #dark purple background
        self.gold_colour= (255, 221, 87) #gold text/button colour
        self.white_colour= (255, 255, 255) #white text box colour
        self.black_colour= (0, 0, 0) #black text colour

        #fonts
        self.title_font= pygame.font.SysFont("arial", 48, bold= True)
        self.label_font= pygame.font.SysFont("arial", 24, bold= True)
        self.textbox_font= pygame.font.SysFont("arial", 20)

        #title
        self.title_surface= self.title_font.render("Login:", True, self.gold_colour)
        self.title_rect= self.title_surface.get_rect(center=(400, 80))

        #text boxes
        self.username_rect= pygame.Rect(320, 140, 260, 35)
        self.password_rect= pygame.Rect(320, 220, 260, 35)

        self.active_box= None #to track which textbox is active

        #buttons
        self.submitButton= Button("Submit", location=(310, 300), width=180, height=60)
        self.backButton= Button("Back", location=(30, 30), width=120, height=45)

    def update(self, events):
        #check if buttons are clicked
        self.submitButton.checkifClicked(events)
        self.backButton.checkifClicked(events)

        if self.backButton.isClicked:
            self.screenManager.back() #changes screen back to start screen
        
        if self.submitButton.isClicked:
            print("Submit Button Clicked")
            self.login() #calls login method

        for event in events: #handles text box input and backspaces
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.username_rect.collidepoint(event.pos):
                    self.active_box= "username" #checks if username box is clicked
                elif self.password_rect.collidepoint(event.pos):
                    self.active_box= "password" #checks if password box is clicked
                else:
                    self.active_box= None #resets active box if neither are clicked
        
            if event.type == pygame.KEYDOWN:
                if self.active_box == "username":
                    if event.key == pygame.K_BACKSPACE:
                        self.username= self.username[:-1] #allows for backspace
                    else:
                        self.username += event.unicode
                elif self.active_box == "password":
                    if event.key == pygame.K_BACKSPACE:
                        self.password= self.password[:-1] #allows for backspace
                    else:
                        self.password += event.unicode 

            if self.showError:
                if self.justshowedError:
                    self.justshowedError= False #stops the error from being hidden immediately
                elif event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    self.showError= False #hides error message on next key or mouse press

        message= self.network.getLastMessage()
        if message:
            if message["type"] == "successfullogin":
                print("Login successful")
                self.screenManager.currentUser= User(self.username) #create User object for logged in user
                print("Switching to Home Screen")
                #redirect to Home Screen
                self.screenManager.changeScreen("home")
            if message["type"] == "invalidlogin":
                self.errorMessage= "Invalid username or password. Please try again. Click to continue."
                self.showError= True
                self.justshowedError= True
                return
            
    def draw(self, surface):
        surface.fill(self.bg_colour) #fill background with dark purple colour
        surface.blit(self.title_surface, self.title_rect) #draw title

        #draw text box labels
        username_label= self.label_font.render("Username:", True, self.gold_colour)
        surface.blit(username_label, (180, 145))
        password_label= self.label_font.render("Password:", True, self.gold_colour)
        surface.blit(password_label, (180, 225))

        #draw input textboxes
        #username box
        pygame.draw.rect(surface, self.white_colour, self.username_rect)
        pygame.draw.rect(surface, self.gold_colour if self.active_box == "username" else self.white_colour, self.username_rect, 2) #highlight border if active
        surface.set_clip(self.username_rect) #confining input to username box
        username_text= self.textbox_font.render(self.username, True, self.black_colour)
        surface.blit(username_text, (self.username_rect.x + 8, self.username_rect.y + 7)) #username text
        surface.set_clip(None) #resetting the clip area

        #password box
        pygame.draw.rect(surface, self.white_colour, self.password_rect)
        pygame.draw.rect(surface, self.gold_colour if self.active_box == "password" else self.white_colour, self.password_rect, 2) #highlight border if active
        surface.set_clip(self.password_rect) #confining input to password box
        password_text= self.textbox_font.render(self.password, True, self.black_colour)
        surface.blit(password_text, (self.password_rect.x + 8, self.password_rect.y + 7)) #password text
        surface.set_clip(None) #resetting the clip area

        #buttons
        self.submitButton.draw(surface)
        self.backButton.draw(surface)

        if self.showError:
            #draw error message
            text= self.textbox_font.render(self.errorMessage, True, self.black_colour)
            padding= 40 #this add padding around the text
            message_rect= text.get_rect()
            message_rect.center= (400, 225) #this puts the error message in the centre of the screen
            message_rect.width += padding 
            message_rect.height += padding
            pygame.draw.rect(surface, self.white_colour, message_rect, border_radius= 12)
            pygame.draw.rect(surface, self.gold_colour, message_rect, 3, border_radius= 12) #gold border
            text_rect= text.get_rect(center= message_rect.center)
            surface.blit(text, text_rect)

    def login(self):
        #get username and password from text boxes
        username= self.username
        password= self.password
        #check if username exists in database
        self.network.send({"type": "validateLogin", "username": username, "password": password})

class HomeScreen(Screen):
    def __init__(self, screenManager):
        super().__init__(screenManager)

        #colours used in this screen
        self.bg_colour = (92, 83, 161) #dark purple background
        self.gold_colour= (255, 221, 87) #gold colour for title text
        self.black_colour= (0, 0, 0) #black text colour
        self.white_colour= (255, 255, 255) #white text colour

        #fonts used
        self.title_font= pygame.font.SysFont("arial", 48, bold= True)
        self.button_font= pygame.font.SysFont("arial", 24, bold= True)
        self.instruction_font= pygame.font.SysFont("arial", 20)

        #left instruction text
        self.left_textlines=["Use the left and right arrow", "keys to move.", "Press the spacebar to jump.", "Avoid the obstacles and", "reach the safe!"]
        self.right_textlines=["Press the up arrow" ,"next to a ladder to climb it.", "Complete all 3 levels as fast" ,"as you can to get on","the leaderboard!"]


        #text box rects
        self.left_textbox= pygame.Rect(40, 200, 230, 120)
        self.right_textbox= pygame.Rect(530, 200, 230, 120)
    
        #title
        self.title_surface= self.title_font.render("Home:", True, self.gold_colour)
        self.title_rect= self.title_surface.get_rect(center=(400, 100))
        
        #buttons
        self.playButton = Button("Play Game", location= (310, 200), width=180, height=60)
        self.scoresButton= Button("Scores", location= (310, 290), width= 180, height=60)
     
    def update(self, events):
        self.playButton.checkifClicked(events)
        self.scoresButton.checkifClicked(events)

        if self.playButton.isClicked:
            print("Play Game Button Clicked") #testing button functionality
            print("Switching to Game Screen")
            #change screen to Game Screen
            self.screenManager.changeScreen("game")
        if self.scoresButton.isClicked:
            print("Scores Button Clicked") #testing button functionality
            print("Switching to Scores Screen")
            #change screen to Scores Screen
            self.screenManager.changeScreen("scores")

    def draw(self, surface):
        surface.fill(self.bg_colour) #adding the background colour 
        surface.blit(self.title_surface, self.title_rect) #drawing the title

        #buttons
        self.playButton.draw(surface)
        self.scoresButton.draw(surface)

        #left text box
        pygame.draw.rect(surface, self.bg_colour, self.left_textbox)
        y_padding= self.left_textbox.y+ 10
        for line in self.left_textlines:
            text_surface= self.instruction_font.render(line, True, self.white_colour)
            surface.blit(text_surface, (self.left_textbox.x+10, y_padding))
            y_padding += 25 #spacing between lines

        #right text box
        pygame.draw.rect(surface, self.bg_colour, self.right_textbox)
        y_padding= self.right_textbox.y+ 10
        for line in self.right_textlines:
            text_surface= self.instruction_font.render(line, True, self.white_colour)
            surface.blit(text_surface, (self.right_textbox.x+10, y_padding))
            y_padding += 25 #spacing between lines

class ScoresScreen(Screen):
    def __init__(self, screenManager, network):
        super().__init__(screenManager)
        self.network= network

        #colours
        self.bg_colour = (92, 83, 161) #dark purple background
        self.gold_colour= (255, 221, 87) #gold text/button colour
        self.white_colour= (255, 255, 255) #white text box colour

        #fonts
        self.title_font= pygame.font.SysFont("arial", 48, bold= True)
        self.text_font= pygame.font.SysFont("arial", 24, bold= True)
        self.subtitle_font= pygame.font.SysFont("arial", 18)

        #title
        self.title_surface= self.title_font.render("Scores:", True, self.gold_colour)
        self.title_rect= self.title_surface.get_rect(center=(400, 80))

        #subtitle
        self.subtitle_surface= self.subtitle_font.render("*Scores based on the best total time to complete all 3 levels", True, self.white_colour)
        self.subtitle_rect= self.subtitle_surface.get_rect(center=(400, 115))

        #back button
        self.backButton= Button("Back", location=(30, 30), width=120, height=45)    

        #load scores from database and sort them
        self.score_list= []
        self.sorted_scorelist= []

        self.loadScoresRequested= False


    def update(self, events):
        #check if back button is clicked
        self.backButton.checkifClicked(events)
        if self.backButton.isClicked:
            self.loadScoresRequested= False #refreshes every time user clicks onto scores pages
            #changes screen back to home screen
            self.screenManager.back()

        if not self.loadScoresRequested:
            self.network.send({"type": "loadScores"})
            self.loadScoresRequested= True
        
        message= self.network.getLastMessage()
        if message:
            if message["type"] == "scoreList":
                self.score_list= self.loadScores(message["scores"])
                self.sorted_scorelist= self.mergeSort(self.score_list)

    def draw(self, surface):
        surface.fill(self.bg_colour) #fill background with dark purple colour
        surface.blit(self.title_surface, self.title_rect) #draw title
        surface.blit(self.subtitle_surface, self.subtitle_rect) #draw subtitle

        self.backButton.draw(surface) #draw back button

        #table headers
        headers= ["Username", "Score", "Coins", "Last Level Completed"]
        x_positions= [120, 300, 430, 560]
        for i in range(len(headers)):
            header = self.text_font.render(headers[i], True, self.gold_colour)
            surface.blit(header, (x_positions[i], 140))
        #draw the scores list
        y=180
        for user, score, coins, lastLevelCompleted in self.sorted_scorelist:
            surface.blit(self.text_font.render(user, True, self.white_colour), (120, y))
            surface.blit(self.text_font.render(str(score), True, self.white_colour), (300,y))
            surface.blit(self.text_font.render(str(coins), True, self.white_colour), (430,y))
            surface.blit(self.text_font.render(str(lastLevelCompleted), True, self.white_colour), (560,y))
            y += 40 #adds space between each row

    def loadScores(self, scores):
        #fetch scores from database
        #scores= self.database.getScores()
        scorelist=[]
        for row in scores: #iterates through each row in the scores that are fetched
            username= row[0]
            score= row[1]
            coins= row[2]
            lastLevelCompleted= row[3]
            scorelist.append((username, score, coins, lastLevelCompleted))
        return scorelist
    
    def mergeSort(self, scorelist):
        #cleaning null values from scorelist
        scorelist= [item for item in scorelist if item[1] is not None] #removing items with null scores

        if len(scorelist) <= 1:
            return scorelist #base case, list is sorted if only one element

        mid= len(scorelist)//2
        left= self.mergeSort(scorelist[:mid])
        right= self.mergeSort(scorelist[mid:])

        return self.merge(left, right)

    
    def merge(self, list1, list2): #reflects the pseudocode
        newlist= []
        index1 = 0
        index2= 0

        while index1 < len(list1) and index2 < len(list2):
            if list1[index1][1] < list2[index2][1]: 
                #checks if item in second list is bigger than the one in first list
                newlist.append(list1[index1]) #adds the higher item to newlist
                index1 +=1
            elif list1[index1][1] > list2[index2][1]: 
                #checks if item in first list is bigger than the one in second list
                newlist.append(list2[index2]) 
                index2 +=1
            else: #both items are equal, add both to newlist
                newlist.append(list1[index1])
                newlist.append(list2[index2])
                index1 +=1
                index2 +=1
        if index1<len(list1): #checks if there are remaining items in either list
            for i in range(index1, len(list1)):
                newlist.append(list1[i]) #adds remaining items from list1
        elif index2 < len(list2):
            for i in range(index2, len(list2)):
                newlist.append(list2[i]) #adds remaining items from list2
        return newlist

class GameScreen(Screen):
    def __init__(self, screenManager):
        super().__init__(screenManager)

        self.bg_colour = (92, 83, 161) #This gives the dark purple colour seen in the GUI Design
        self.title_colour= (255, 221, 87) #gold colour for title text

        #fonts
        self.title_font= pygame.font.SysFont("arial", 48, bold= True)

        self.title_surf= self.title_font.render("Play Game:", True, self.title_colour)
        self.title_rect= self.title_surf.get_rect(center=(400, 120))
        
        self.singleplayerButton= Button("Single Player", location=(200, 250), width=180, height=60)
        self.multiplayerButton= Button("Multiplayer", location=(420, 250), width=180, height=60)
        self.backButton= Button("Back", location=(30, 30), width=120, height=45)  

        self.__mode= None #to track whether singleplayer or multiplayer is selected

    def getMode(self):
        return self.__mode
    
    def update(self, events):
        self.singleplayerButton.checkifClicked(events)
        self.multiplayerButton.checkifClicked(events)
        self.backButton.checkifClicked(events)
        if self.backButton.isClicked:
            #changes screen back to home screen
            self.screenManager.back()

        if self.singleplayerButton.isClicked:
            print("Single Player Button Clicked") #testing button functionality
            self.__mode= "singleplayer"
            self.screenManager.changeScreen("avatar")
            #changes to Avatar Screen

        if self.multiplayerButton.isClicked:
            print("Multiplayer Button Clicked") #testing button functionality
            self.__mode= "multiplayer"
            self.screenManager.changeScreen("avatar")
            #changes to Server Connection Screen

    def draw(self, surface):
        surface.fill(self.bg_colour)#fill the background with the dark purple colour
        surface.blit(self.title_surf, self.title_rect) #draw the title text

        #draw the buttons
        self.singleplayerButton.draw(surface)
        self.multiplayerButton.draw(surface)
        self.backButton.draw(surface)

class AvatarSelectionScreen(Screen):
    def __init__(self, screenManager, network):
        super().__init__(screenManager)
        self.network= network

        #colours
        self.bg_colour= (92, 83, 161)
        self.gold_colour= (255, 221, 87)
        self.white_colour= (255, 255, 255)

        #fonts 
        self.title_font= pygame.font.SysFont("arial", 48, bold= True)
        self.label_font= pygame.font.SysFont("arial", 22, bold= True)

        #title
        self.title_surface= self.title_font.render("Choose Avatar:", True, self.gold_colour)
        self.title_rect= self.title_surface.get_rect(center= (400, 80))

        #load the avatar images 
        self.avatar1= pygame.image.load("game assets/Female Sprite/idle_0.png").convert_alpha()
        self.avatar2= pygame.image.load("game assets/Male Sprite/idle_0.png").convert_alpha()

        self.avatar1= pygame.transform.scale(self.avatar1, (120, 180)) #scales the images to fit the screen
        self.avatar2= pygame.transform.scale(self.avatar2, (120, 180))

        self.avatar1_rect= self.avatar1.get_rect(center=(250, 240))
        self.avatar2_rect= self.avatar2.get_rect(center= (550, 240))

        self.selected_avatar= None #set initial selected avatar to none

        #buttons
        self.equip1Button= Button("Equip", location=(190, 360), width= 120, height=45)
        self.equip2Button= Button("Equip", location=(490, 360), width= 120, height=45)

        self.backButton= Button("Back", location=(30, 30), width=120, height=45)  
        self.nextButton= Button("Next", location=(650, 30), width=120, height=45)  
    

    def update(self, events):
        self.equip1Button.checkifClicked(events)
        self.equip2Button.checkifClicked(events)
        self.backButton.checkifClicked(events)
        self.nextButton.checkifClicked(events)

        if self.equip1Button.isClicked:
            self.selected_avatar= "avatar1"
            print("Avatar 1 selected")
        
        if self.equip2Button.isClicked:
            self.selected_avatar= "avatar2"
            print("Avatar 2 selected")
        
        if self.backButton.isClicked:
            self.screenManager.back()
        
        if self.nextButton.isClicked:
            if self.selected_avatar: #checks if an avatar is selected before moving on
                self.network.send({"type": "setAvatar", 
                                   "avatar": self.selected_avatar, 
                                   "username": self.screenManager.currentUser.username})
               #self.database.setAvatar(self.selected_avatar, self.screenManager.currentUser.username)

        message= self.network.getLastMessage()
        if message:
            if message["type"] == "avatarselected":
                self.screenManager.currentUser.setAvatar(self.selected_avatar)
                print(f"Avatar {self.selected_avatar} stored for {self.screenManager.currentUser.username}")
                if self.screenManager.getScreen("game").getMode() == "singleplayer":
                    self.screenManager.changeScreen("level1")
                else:
                    self.screenManager.changeScreen("server")

    def draw(self, surface):
        surface.fill(self.bg_colour)
        surface.blit(self.title_surface, self.title_rect)

        #drawing the avatars
        surface.blit(self.avatar1, self.avatar1_rect)
        surface.blit(self.avatar2, self.avatar2_rect)

        #highlight selected avatar in gold so user can see which one is selected- like the active box in login/register
        if self.selected_avatar == "avatar1":
            pygame.draw.rect(surface, self.gold_colour, self.avatar1_rect.inflate(10, 10), 4)
        elif self.selected_avatar == "avatar2":
            pygame.draw.rect(surface, self.gold_colour, self.avatar2_rect.inflate(10, 10), 4)
            #inflate makes the rectangle slightly bigger than the avatar image
        
        #draw buttons
        self.equip1Button.draw(surface)
        self.equip2Button.draw(surface)
        self.backButton.draw(surface)
        self.nextButton.draw(surface)

class ServerConnectionScreen(Screen):
    def __init__(self, screenManager, network):
        super().__init__(screenManager)

        self.network= network #store the network object
        self.gameID= ""
        self.newGameID= ""
        self.currentSessionID= None
        self.role= None
        self.teammateReady= False
        self.active_box= None

        #colours
        self.bg_colour = (92, 83, 161) #dark purple background
        self.gold_colour= (255, 221, 87) #gold colour for title text
        self.white_colour= (255, 255, 255)
        self.black_colour= (0,0,0)

        #fonts
        self.title_font = pygame.font.SysFont("arial", 60, bold= True)
        self.label_font= pygame.font.SysFont("arial", 32, bold= True)
        self.textbox_font= pygame.font.SysFont("arial", 22)
        
        #title
        self.title_surface= self.title_font.render("Connect:", True, self.gold_colour)
        self.title_rect= self.title_surface.get_rect(center= (400, 100))

        #textboxes
        self.gameID_rect = pygame.Rect(330, 180, 220, 40)
        self.newGameID_rect= pygame.Rect(330, 270, 320, 40)

        #popup messages
        self.popupMessage= ""
        self.showPopup= False
        self.popupTimer= 0
        self.popupDuration= 3000 #popup duration in milliseconds

        #ready status
        self.readyClicked= False

        #buttons
        self.backButton= Button("Back", location=(30, 30), width=120, height=45)
        self.submitButton= Button("Submit", location= (600, 180), width= 130, height= 45)
        self.newGameButton= Button("New Game ID", location=(150, 265), width= 170, height= 50)
        self.readyButton= Button("Ready", location=(300, 360), width= 200, height= 70)

    def displayPopup(self, message):
        self.popupMessage= message
        self.showPopup= True
        self.popupTimer= pygame.time.get_ticks() #start the timer

    def update(self, events):
        self.backButton.checkifClicked(events)
        self.submitButton.checkifClicked(events)
        self.newGameButton.checkifClicked(events)
        self.readyButton.checkifClicked(events)

        if self.backButton.isClicked:
            self.screenManager.back()
        
        if self.submitButton.isClicked and self.gameID != "":
            self.network.send({"type": "join_session", "username": self.screenManager.currentUser.username, "sessionID": int(self.gameID)})
            self.displayPopup("Waiting for other player...")
        
        if self.newGameButton.isClicked:
            self.network.send({"type": "create_session", "username": self.screenManager.currentUser.username})

        if self.readyButton.isClicked and self.currentSessionID:
           self.network.send({"type": "ready", "sessionID": self.currentSessionID})
           self.readyClicked= True
        

        #handling inputs in the textboxes
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.gameID_rect.collidepoint(event.pos):
                    self.active_box= "gameID"
                elif self.newGameID_rect.collidepoint(event.pos):
                    self.active_box= "newGameID"
                else:
                    self.active_box= None
            
            if event.type == pygame.KEYDOWN:
                if self.active_box == "gameID":
                    if event.key == pygame.K_BACKSPACE:
                        self.gameID= self.gameID[:-1]
                    else:
                        self.gameID += event.unicode

                elif self.active_box == "newGameID":
                    if event.key == pygame.K_BACKSPACE:
                        self.newGameID= self.newGameID[:-1]
                    else:
                        self.newGameID += event.unicode

        #receiving network messages
        message= self.network.getLastMessage()
        if message:
            if message["type"] == "session_created":
                self.newGameID= str(message["sessionID"])
                self.currentSessionID= message["sessionID"]
                self.displayPopup(f"GameID is {self.currentSessionID}") #displaying the new game ID
                self.displayPopup("Waiting for other player...")

            elif message["type"] == "match_found":
                self.currentSessionID= message["sessionID"]
                self.role= message["role"]
                self.screenManager.otherPlayerUsername= message["otherUsername"]
                self.screenManager.otherPlayerAvatar= message["otherAvatar"]

                print("Joined session:", self.currentSessionID, "as", self.role)

                self.screenManager.sessionID= self.currentSessionID

            elif message["type"] == "start_game":
                print("Both players are ready. Starting game...")
                self.readyClicked= False #reset ready status
                self.screenManager.changeScreen("level1") #change to level 1 screen when both players are ready

            elif message["type"] == "error":
                print("Error:", message["message"])
                self.displayPopup(f"Error: {message['message']}")
               
    def draw(self, surface):
        surface.fill(self.bg_colour)

        #title
        surface.blit(self.title_surface, self.title_rect)

        #labels for the textboxes
        gameID_label= self.label_font.render("Game ID:", True, self.gold_colour)
        surface.blit(gameID_label, (180, 185))

        #game ID textbox
        pygame.draw.rect(surface, self.white_colour, self.gameID_rect)
        pygame.draw.rect(surface, self.gold_colour if self.active_box == "gameID" else self.white_colour, self.gameID_rect, 2)
        gameID_text= self.textbox_font.render(self.gameID, True, self.black_colour)
        surface.blit(gameID_text, (self.gameID_rect.x + 8, self.gameID_rect.y + 8))

        #new Game ID textbox
        pygame.draw.rect(surface, self.white_colour, self.newGameID_rect)
        pygame.draw.rect(surface, self.gold_colour if self.active_box == "newGameID" else self.white_colour, self.newGameID_rect, 2)
        newGameID_text= self.textbox_font.render(self.newGameID, True, self.black_colour)
        surface.blit(newGameID_text, (self.newGameID_rect.x + 8, self.newGameID_rect.y + 8))

        #drawing the buttons
        self.backButton.draw(surface)
        self.submitButton.draw(surface)
        self.newGameButton.draw(surface)
        self.readyButton.draw(surface)

        #drawing the popup message if showPopup is True
        if self.showPopup:
            currentTime= pygame.time.get_ticks()
            if currentTime - self.popupTimer > self.popupDuration:
                self.showPopup= False #hide popup after duration has passed
            else:
                popup_surface= self.label_font.render(self.popupMessage, True, self.black_colour)
                popup_rect= popup_surface.get_rect(center=(400, 200))
                pygame.draw.rect(surface, self.white_colour, popup_rect.inflate(20, 20), border_radius= 12)
                pygame.draw.rect(surface, self.gold_colour, popup_rect.inflate(20, 20),3, border_radius= 12) #gold border
                surface.blit(popup_surface, popup_rect)
        
        if self.readyClicked: #highlight ready button in red if player has clicked ready
            pygame.draw.rect(surface, (255, 0, 0), self.readyButton.rect, 4) #red border to indicate ready status