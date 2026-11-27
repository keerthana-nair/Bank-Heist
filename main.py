import pygame
import sys
from client import Network
from databasemanager import DatabaseManager
from screen import ScreenManager, StartScreen, RegisterScreen, LoginScreen, HomeScreen, ScoresScreen, GameScreen, AvatarSelectionScreen, ServerConnectionScreen
from levels import Level1, Level2, Level3

#main game loop
def main():
    pygame.init()
    screen= pygame.display.set_mode((800, 450)) #sets the window size
    pygame.display.set_caption("Bank Heist") #window title appears in top left corner of window
    clock= pygame.time.Clock() #controls frame rate (fps)

    #initialising DatabaseManager
    databaseManager= DatabaseManager(host="localhost", user="REDACTED", password="REDACTED", database="bankheistdb") #redacted username and password for security reasons

    #initialising the network class and connecting to the server
    network= Network() 

    #initialising ScreenManager and adding the screens
    screenManager= ScreenManager()
    screenManager.network= network
    startScreen = StartScreen(screenManager)
    registerScreen = RegisterScreen(screenManager, network)
    loginScreen = LoginScreen(screenManager, network)
    homeScreen = HomeScreen(screenManager)
    scoresScreen = ScoresScreen(screenManager, network)
    gameScreen = GameScreen(screenManager)
    avatarScreen= AvatarSelectionScreen(screenManager, network)
    serverScreen= ServerConnectionScreen(screenManager, network)
    level1Screen= Level1(screenManager, databaseManager, network)
    level2Screen= Level2(screenManager, databaseManager, network)
    level3Screen= Level3(screenManager, databaseManager, network)
    screenManager.addScreen("start", startScreen)
    screenManager.addScreen("register", registerScreen)
    screenManager.addScreen("login", loginScreen)
    screenManager.addScreen("home", homeScreen)
    screenManager.addScreen("scores", scoresScreen)
    screenManager.addScreen("game", gameScreen)
    screenManager.addScreen("avatar", avatarScreen)
    screenManager.addScreen("server", serverScreen)
    screenManager.addScreen("level1", level1Screen)
    screenManager.addScreen("level2", level2Screen)
    screenManager.addScreen("level3", level3Screen)
    screenManager.changeScreen("start")

    #creating the loop for the game
    running= True
    while running:
        clock.tick(60) #sets the fps to 60

        events= pygame.event.get() #gets all events available, such as mouse clicks, key presses etc.
        for event in events:
            if event.type == pygame.QUIT: #stops the game if the user clicks the X button to close the window
                running= False

        screenManager.update(events) 
        screenManager.draw(screen) #draws the current screen

        pygame.display.flip() #updates the display 

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
