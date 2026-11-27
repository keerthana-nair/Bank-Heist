import DatabaseManager
def login():
    Submit= Button("Submit", [xpos, ypos], width, height)
    valid= False
    while not valid:
        username= input("Enter your username: ")
        password= input("Enter your password: ")
        passwordHash= hashFunction(password)
        #check if username and password match database
        if Submit.isClicked():
            if DatabaseManager.validateLogin(username, passwordHash) == True:
                currentUser= User(username, passwordHash)
                valid= True
                print("Login successful!")
                #redirect to home screen
                screenManager.changeScreen("Home")
            else:
                print("Invalid username or password, please try again")

login()