import mysql.connector
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph= PasswordHasher()

class DatabaseManager:
    def __init__(self, host, user, password,database):
        try:
            self.connection = mysql.connector.connect(
                host=host,
                user=user,
                password=password,
                database=database
            )
            if self.connection.is_connected():
                print("Connected")
        except mysql.connector.Error as e:
            print(f"Error connecting to database: {e}")

    def close(self):
        if self.connection.is_connected():
            self.connection.close()
            print("Connection closed")

    def createUser(self, username, passwordHash):
        #used in the register screen to create a new user record
        cursor= self.connection.cursor()
        cursor.execute("INSERT INTO User(username, password) VALUES (%s, %s)", (username, passwordHash))
        self.connection.commit() #commit changes to database
        cursor.close() #close cursor

    def setAvatar(self, avatar, username):
        #this updates the avatar column in the user table when the user presses the Next button
        cursor= self.connection.cursor()
        cursor.execute("UPDATE User SET avatar=%s WHERE username=%s", (avatar, username))
        self.connection.commit()
        cursor.close()

    def getAvatar(self, username):
        #used to fetch the avatar to display on screen during the levels
        cursor= self.connection.cursor()
        cursor.execute("SELECT avatar FROM User WHERE username= %s", (username,))
        result= cursor.fetchone()
        cursor.close()
        return result[0]

    def checkExistingUser(self, username):
        #used in the register screen to check for pre-existing users
        cursor= self.connection.cursor()
        cursor.execute("SELECT * FROM User WHERE username=%s", (username,))
        if cursor.fetchone():
            cursor.close()
            return True
        cursor.close()
        return False #return false if user does not exist
    
    def validateLogin(self, username, password):
        #used in login screen to validate a username and password
        cursor= self.connection.cursor()
        cursor.execute("SELECT username, password FROM User WHERE username=%s", (username,))
        result= cursor.fetchone()
        cursor.close()
        if result is None:
            return False #user does not exist
        storedHash= result[1]
        try:
            ph.verify(storedHash, password)
            return True
        except VerifyMismatchError:
            return False #password does not match
              
    def getLevelPerformance(self, user, level, performanceID):
        #used in the adaptive difficulty methods to fetch previous player performance
        cursor= self.connection.cursor()
        cursor.execute("SELECT attempts, timeTaken FROM LevelPerformance WHERE username=%s AND LevelPerformance.levelNum=%s AND performanceID= %s", (user, level, performanceID))
        result= cursor.fetchone()
        cursor.close()
        return result
    
    def storeLevelPerformance(self, user, level, attempts, time):
        #stores level performance data after level has been completed
        cursor= self.connection.cursor()
        cursor.execute("INSERT INTO LevelPerformance(username, levelNum, attempts, timeTaken, completed) VALUES (%s, %s, %s, %s, TRUE)", (user, level, attempts, time))
        self.connection.commit()
        cursor.close()

    def storeCoins(self, user, coins):
        cursor= self.connection.cursor()
        #check if user already has a score, if so updates the coins instead of inserting a new one
        cursor.execute("SELECT * FROM Scores WHERE username=%s", (user,))
        if cursor.fetchone():
            self.updateCoins(user, coins)
        else:
            cursor.execute("INSERT INTO Scores(username, coins) VALUES (%s, %s)", (user, coins))
            self.connection.commit()
        cursor.close()

    def updateCoins(self, user, coins):
        cursor= self.connection.cursor()
        #increment the coins by the amount collected in the level
        cursor.execute("UPDATE Scores SET coins=coins+%s WHERE username=%s", (coins, user))
        self.connection.commit()
        cursor.close()

    def getPerformanceID(self, user, level):
        cursor= self.connection.cursor() 
        #fetching the last performanceID- should be the largest one, as they auto increment
        cursor.execute("SELECT MAX(performanceID) FROM LevelPerformance WHERE username=%s AND levelNum=%s", (user, level))
        result= cursor.fetchone() 
        #fetchone returns a tuple: we take the first element which is the max performanceID
        #maximum performanceID will be the most recent one
        cursor.close()
        return result[0]
    
    def getScores(self): #new method added to make fetching scores easier
        #get username, total score, coins and last level completed from the database.
        cursor= self.connection.cursor()
        cursor.execute("SELECT User.username, Scores.bestTotalTime, Scores.coins, User.lastLevelCompleted FROM User, Scores WHERE User.username= Scores.username")
        results= cursor.fetchall()
        cursor.close()
        return results
    
    def updateTotalTime(self, user, time):
        cursor= self.connection.cursor()
        #only update if new time is smaller than the current best time, or if the current best time is null
        cursor.execute("SELECT bestTotalTime FROM Scores WHERE username=%s", (user,))
        result= cursor.fetchone()
        if result[0] is None or time < result[0]:
            cursor.execute("UPDATE Scores SET bestTotalTime=%s WHERE username=%s", (time, user))
        self.connection.commit()
        cursor.close()

    def updateLastLevel(self, user, level):
        cursor= self.connection.cursor()
        cursor.execute("UPDATE User SET lastLevelCompleted=%s WHERE username=%s", (level, user))
        self.connection.commit()
        cursor.close()

    def createMultiplayerSession(self, player1user):
        #creates a new record into the multiplayer and adds client 1 into the record
        cursor= self.connection.cursor()
        cursor.execute("INSERT INTO Multiplayer(player1ID, status) VALUES(%s, %s)",(player1user, "pending"))
        self.connection.commit()
        cursor.execute("SELECT MAX(sessionID) FROM Multiplayer WHERE player1ID=%s AND status='pending'", (player1user,))
        result= cursor.fetchone()
        cursor.close()
        return result[0]
    
    def joinMultiplayerSession(self, sessionID, player2user):
        #joins client 2 into the record with the same session ID
        cursor= self.connection.cursor()
        #check if session exists and has an open slot
        cursor.execute("SELECT * FROM Multiplayer WHERE sessionID=%s AND status='pending'", (sessionID,))
        if cursor.fetchone():
            cursor.execute("UPDATE Multiplayer SET player2ID=%s, status='active' WHERE sessionID=%s", (player2user, sessionID))
            self.connection.commit()
            cursor.close()
            return True
        cursor.close()
        return False
    
    def deactivateMultiplayerSession(self, sessionID):
        cursor= self.connection.cursor()
        #update status of session to inactive
        cursor.execute("UPDATE Multiplayer SET status= 'inactive' WHERE sessionID=%s", (sessionID,))
        self.connection.commit()
        cursor.close()


