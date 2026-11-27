def register():
    valid= False
    validUsername= False
    validPassword= False
    #for testing purposes, userExists is set to False
    userExists= False
    while not valid:
        while not validUsername or not validPassword:
            username= input("Enter a username: ")
            password= input("Enter a password: ")
            if len(username) > 8:
                validUsername= True
                if len(password) > 6:
                    validPassword= True
                else:
                    print("Invalid user input: insufficient characters")
            else:
                print("Invalid user input: insufficient characters") # when importing pygame, change this to a pop up message 
            #check if user exists already in database
            pass
            if userExists==True:
                print("Username already exists, please choose another")
                validUsername= False
                validPassword= False
            else:
                if validUsername and validPassword:
                    valid= True
                    #store data in database
                #redirect to home screen
register()