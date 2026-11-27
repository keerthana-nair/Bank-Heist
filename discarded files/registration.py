import DatabaseManager
def register():
    valid= False
    validUsername= False
    validPassword= False
    Submit= Button("Submit", [xpos, ypos], width, height)
    while not valid:
        while not validUsername or not validPassword:
            username= input("Enter a username: ")
            password= input("Enter a password: ")
            if Submit.isClicked():
                if len(username) > 8:
                    validUsername= True
                    if len(password) > 6:
                        validPassword= True
                    else:
                        print("Invalid password input: insufficient characters")
                else:
                    print("Invalid username input: insufficient characters") # when importing pygame, change this to a pop up message
        passwordHash= hashFunction(password)
        #check if user exists already in database
        userExists= DatabaseManager.checkExistingUser(username)
        if userExists:
            print("Username already exists, please choose another")
            validUsername= False
            validPassword= False
        else:
            if validUsername and validPassword:
                valid= True
                DatabaseManager.createUser(username, passwordHash)
                print("Registration successful!")
                #redirect to home screen
                screenManager.changeScreen("Home")