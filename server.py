import socket
from _thread import start_new_thread
import json
from databasemanager import DatabaseManager
from circularqueue import createQueue, enqueue, dequeue

server= "0.0.0.0"#ipv4 address
port= 5555

s= socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    s.bind((server, port))
except socket.error as e:
    print("Server error:", e)
    exit()

s.listen(2) #maximum number of conections the server can handle at once (2 players per session)
print("Waiting for connections: server started")

database= DatabaseManager(host="localhost", user="REDACTED", password="REDACTED", database="bankheistdb") #redacted username and password for security reasons
sessions= {} 
#dictionary to store the active game sessions, with session ID as key and player usernames as values
def threaded_client(conn):
    print("New client is being connected")
    message_string= ""
    while True:
        try:
            data= conn.recv(2048)
            if not data:
                break

            message_string+= data.decode()
            while "\n" in message_string:
                line, message_string= message_string.split("\n", 1)

                if not line.strip():
                    continue

                message= json.loads(line)

            #create new session
            if message["type"] == "create_session":
                username= message["username"]
                sessionID= database.createMultiplayerSession(username)

                queue, front, rear, size= createQueue(100) # creating a queue with length 100

                sessions[sessionID] = {
                    "player1": conn, 
                    "player1Queue": queue, 
                    "player1Front": front ,
                    "player1Rear": rear, 
                    "player1Size": size, 
                    "player1Username": username, 
                    "player2": None, 
                    "player2Queue": None, 
                    "player2Front": None ,
                    "player2Rear": None, 
                    "player2Size": None,
                    "ready1": False, 
                    "ready2": False
                    }

                response= {"type": "session_created", "sessionID": sessionID}
                message1=(json.dumps(response)+"\n").encode()

                #using queue operations to enqueue and immediately dequeue
                front=sessions[sessionID]["player1Front"]
                rear=sessions[sessionID]["player1Rear"]
                queue=sessions[sessionID]["player1Queue"]
                size=sessions[sessionID]["player1Size"]

                front, rear, queue= enqueue(front, rear, queue, message1, size)
                item, front, rear= dequeue(front, rear, queue, size)

                sessions[sessionID]["player1Front"]= front
                sessions[sessionID]["player1Rear"]= rear

                if item: #if item exists and queue is not empty then send message
                    conn.send(item)

                print(f"Pending session {sessionID} created for player {username}")

            #join existing session
            elif message["type"] == "join_session":
                username= message["username"]
                sessionID= int(message["sessionID"])

                success= database.joinMultiplayerSession(sessionID, username) 
                #returns true if the session exists and has an open slot, false otherwise

                if success and sessionID in sessions:
                    sessions[sessionID]["player2"] = conn
                    
                    queue, front, rear, size= createQueue(100) #creating a queue with length 100
                    
                    #creating player2 messaging queue
                    sessions[sessionID]["player2Queue"]= queue
                    sessions[sessionID]["player2Front"]= front
                    sessions[sessionID]["player2Rear"]= rear
                    sessions[sessionID]["player2Size"]= size

                    conn1= sessions[sessionID]["player1"]
                    conn2= conn

                    #fetch avatars from database
                    avatar1= database.getAvatar(sessions[sessionID]["player1Username"])
                    avatar2= database.getAvatar(username)

                    #notify both players that the session is ready
                    message1= (json.dumps({"type": "match_found", 
                                           "role": "player1", 
                                           "sessionID": sessionID, 
                                           "otherUsername": username, 
                                           "otherAvatar": avatar2})+"\n").encode()

                    #using queue operations to enqueue and immediately dequeue
                    front=sessions[sessionID]["player1Front"]
                    rear=sessions[sessionID]["player1Rear"]
                    queue=sessions[sessionID]["player1Queue"]
                    size=sessions[sessionID]["player1Size"]

                    front, rear, queue= enqueue(front, rear, queue, message1, size)
                    item, front, rear= dequeue(front, rear, queue, size)

                    sessions[sessionID]["player1Front"]= front
                    sessions[sessionID]["player1Rear"]= rear

                    if item: #if item exists and queue is not empty then send message
                        conn1.send(item)

                    message2= (json.dumps({"type": "match_found", 
                                           "role": "player2", 
                                           "sessionID": sessionID, 
                                           "otherUsername": sessions[sessionID]["player1Username"], 
                                           "otherAvatar": avatar1})+"\n").encode()
                    
                    front=sessions[sessionID]["player2Front"]
                    rear=sessions[sessionID]["player2Rear"]
                    queue=sessions[sessionID]["player2Queue"]
                    size=sessions[sessionID]["player2Size"]

                    front, rear, queue= enqueue(front, rear, queue, message2, size)
                    item, front, rear= dequeue(front, rear, queue, size)

                    sessions[sessionID]["player2Front"]= front
                    sessions[sessionID]["player2Rear"]= rear

                    if item: #if item exists and queue is not empty then send message
                        conn2.send(item)

                    print(f"Session {sessionID} is active")

                else:
                    conn.send((json.dumps({"type": "error", "message": "Invalid/full session. Cannot join."})+"\n").encode())

            #checking if ready
            elif message["type"] == "ready":
                sessionID= int(message["sessionID"])

                if sessionID in sessions:
                    conn1= sessions[sessionID]["player1"]
                    conn2= sessions[sessionID]["player2"]

                    #notify the other player that their teammate is ready to start
                    if conn == conn1:
                        sessions[sessionID]["ready1"] = True
                        print(f"Player 1 in session {sessionID} is ready")
                    elif conn == conn2:
                        sessions[sessionID]["ready2"] = True
                        print(f"Player 2 in session {sessionID} is ready")

                    message1= (json.dumps({"type": "start_game", "sessionID": sessionID})+"\n").encode()

                    if sessions[sessionID]["ready1"] and sessions[sessionID]["ready2"]:

                        #using queue operations to enqueue and immediately dequeue
                        front=sessions[sessionID]["player1Front"]
                        rear=sessions[sessionID]["player1Rear"]
                        queue=sessions[sessionID]["player1Queue"]
                        size=sessions[sessionID]["player1Size"]

                        front, rear, queue= enqueue(front, rear, queue, message1, size)
                        item, front, rear= dequeue(front, rear, queue, size)

                        sessions[sessionID]["player1Front"]= front
                        sessions[sessionID]["player1Rear"]= rear

                        if item: #if item exists and queue is not empty then send message
                            conn1.send(item)

                        front=sessions[sessionID]["player2Front"]
                        rear=sessions[sessionID]["player2Rear"]
                        queue=sessions[sessionID]["player2Queue"]
                        size=sessions[sessionID]["player2Size"]

                        front, rear, queue= enqueue(front, rear, queue, message1, size)
                        item, front, rear= dequeue(front, rear, queue, size)

                        sessions[sessionID]["player2Front"]= front
                        sessions[sessionID]["player2Rear"]= rear

                        if item: #if item exists and queue is not empty then send message
                            conn2.send(item)
                        
                        print(f"Session {sessionID} game is starting")

            #update player positions
            elif message["type"] == "update_pos":
                sessionID=int(message["sessionID"])
                xpos= message["x"]
                ypos= message["y"]

                if sessionID in sessions:
                    conn1= sessions[sessionID]["player1"]
                    conn2= sessions[sessionID]["player2"]

                    message1= (json.dumps({"type":"player_pos", "x": xpos, "y": ypos})+"\n").encode()

                    if conn== conn1:
                        otherconnection= conn2
                        otherplayer= "player2"
                    else:
                        otherconnection= conn1
                        otherplayer= "player1"

                    if otherconnection:
                        front=sessions[sessionID][otherplayer+"Front"]
                        rear=sessions[sessionID][otherplayer+"Rear"]
                        queue=sessions[sessionID][otherplayer+"Queue"]
                        size=sessions[sessionID][otherplayer+"Size"]

                        front, rear, queue= enqueue(front, rear, queue, message1, size)
                        item, front, rear= dequeue(front, rear, queue, size)

                        sessions[sessionID][otherplayer+"Front"]= front
                        sessions[sessionID][otherplayer+"Rear"]= rear

                        if item: #if item exists and queue is not empty then send message
                            try:
                                otherconnection.send(item)
                            except Exception as e:
                                print("Failed to send position update to other player", e)


            #when player dies
            elif message["type"] == "player_dead":
                sessionID=int(message["sessionID"])

                if sessionID in sessions:
                    conn1= sessions[sessionID]["player1"]
                    conn2= sessions[sessionID]["player2"]

                    #sending a message to reset both players to respawn positions
                    message1= (json.dumps({"type":"respawn"})+"\n").encode()
                    if conn1:
                        #using queue operations to enqueue and immediately dequeue
                        front=sessions[sessionID]["player1Front"]
                        rear=sessions[sessionID]["player1Rear"]
                        queue=sessions[sessionID]["player1Queue"]
                        size=sessions[sessionID]["player1Size"]

                        front, rear, queue= enqueue(front, rear, queue, message1, size)
                        item, front, rear= dequeue(front, rear, queue, size)

                        sessions[sessionID]["player1Front"]= front
                        sessions[sessionID]["player1Rear"]= rear

                        if item: #if item exists and queue is not empty then send message
                            try:
                                conn1.send(item)
                            except Exception as e:
                                print("Failed to send death message to player:", e)
                    if conn2:
                        #using queue operations to enqueue and immediately dequeue
                        front=sessions[sessionID]["player2Front"]
                        rear=sessions[sessionID]["player2Rear"]
                        queue=sessions[sessionID]["player2Queue"]
                        size=sessions[sessionID]["player2Size"]

                        front, rear, queue= enqueue(front, rear, queue, message1, size)
                        item, front, rear= dequeue(front, rear, queue, size)

                        sessions[sessionID]["player2Front"]= front
                        sessions[sessionID]["player2Rear"]= rear

                        if item: #if item exists and queue is not empty then send message
                            try:
                                conn2.send(item)
                            except Exception as e:
                                print("Failed to send death message to player:", e)


            #coin collected
            elif message["type"] == "coin":
                sessionID=int(message["sessionID"])
                if sessionID in sessions:

                    message1= (json.dumps({"type":"coin"})+"\n").encode()

                    #sending a coin collected message
                    for player in ["player1", "player2"]:
                        connection= sessions[sessionID][player]
                        if connection:
                            front=sessions[sessionID][player+"Front"]
                            rear=sessions[sessionID][player+"Rear"]
                            queue=sessions[sessionID][player+"Queue"]
                            size=sessions[sessionID][player+"Size"]

                            front, rear, queue= enqueue(front, rear, queue, message1, size)
                            item, front, rear= dequeue(front, rear, queue, size)

                            sessions[sessionID][player+"Front"]= front
                            sessions[sessionID][player+"Rear"]= rear
                            try:
                                connection.send(item)
                            except Exception as e:
                                print("Failed to send coin message:", e)                   
                    print(f"Coin collected in session {sessionID}")

            #player starts the timer
            elif message["type"] == "timerstart":
                sessionID=int(message["sessionID"])
                if sessionID in sessions:
                    conn1= sessions[sessionID]["player1"]
                    conn2= sessions[sessionID]["player2"]

                    message1= (json.dumps({"type":"timerstart"})+"\n").encode()

                    #sending a timer started message
                    for player in ["player1", "player2"]:
                        connection= sessions[sessionID][player]
                        if connection:
                            front=sessions[sessionID][player+"Front"]
                            rear=sessions[sessionID][player+"Rear"]
                            queue=sessions[sessionID][player+"Queue"]
                            size=sessions[sessionID][player+"Size"]

                            front, rear, queue= enqueue(front, rear, queue, message1, size)
                            item, front, rear= dequeue(front, rear, queue, size)

                            sessions[sessionID][player+"Front"]= front
                            sessions[sessionID][player+"Rear"]= rear
                            try:
                                connection.send(item)
                            except Exception as e:
                                print("Failed to send timer message:", e)           
                    print(f"Timer started in session {sessionID}")


            #player reached exit door
            elif message["type"] == "exit":
                sessionID=int(message["sessionID"])
                if sessionID in sessions:
                    conn1= sessions[sessionID]["player1"]
                    conn2= sessions[sessionID]["player2"]

                    message1= (json.dumps({"type":"exit", "playerexits": True})+"\n").encode()

                    #sending a message to let player know that the other has reached the exit
                    if conn== conn1 and conn2:
                        front=sessions[sessionID]["player2Front"]
                        rear=sessions[sessionID]["player2Rear"]
                        queue=sessions[sessionID]["player2Queue"]
                        size=sessions[sessionID]["player2Size"]

                        front, rear, queue= enqueue(front, rear, queue, message1, size)
                        item, front, rear= dequeue(front, rear, queue, size)

                        sessions[sessionID]["player2Front"]= front
                        sessions[sessionID]["player2Rear"]= rear

                        if item: #if item exists and queue is not empty then send message
                            conn2.send(item)
                    if conn==conn2 and conn1:
                        #using queue operations to enqueue and immediately dequeue
                        front=sessions[sessionID]["player1Front"]
                        rear=sessions[sessionID]["player1Rear"]
                        queue=sessions[sessionID]["player1Queue"]
                        size=sessions[sessionID]["player1Size"]

                        front, rear, queue= enqueue(front, rear, queue, message1, size)
                        item, front, rear= dequeue(front, rear, queue, size)

                        sessions[sessionID]["player1Front"]= front
                        sessions[sessionID]["player1Rear"]= rear

                        if item: #if item exists and queue is not empty then send message
                            conn1.send(item)

            elif message["type"] == "checkExistingUser":
                username= message["username"]
                passwordHash= message["passwordHash"]
                userExists= database.checkExistingUser(username)
                if userExists:
                    conn.send((json.dumps({"type": "userExists"})+"\n").encode())
                else:
                    #store username and hashed password in database
                    database.createUser(username, passwordHash)
                    conn.send((json.dumps({"type": "successfulregister"})+"\n").encode())

            elif message["type"] == "validateLogin":
                username= message["username"]
                password= message["password"]
                if database.validateLogin(username, password):
                    conn.send((json.dumps({"type": "successfullogin"})+"\n").encode())
                else:
                    conn.send((json.dumps({"type": "invalidlogin"})+"\n").encode())

            elif message["type"] == "loadScores":
                scores= database.getScores()
                conn.send((json.dumps({"type": "scoreList", "scores": scores})+"\n").encode())

            elif message["type"]== "setAvatar":
                username= message["username"]
                avatar= message["avatar"]
                database.setAvatar(avatar, username)
                conn.send((json.dumps({"type": "avatarselected"})+"\n").encode())

        except Exception as e:
            print("Server error", e)
            break
    print("Connection closed")
    #deactivate the session if both clients disconnect
    for sessionID, session in sessions.items():
        if session["player1"]== conn: #if player1 disconnects, set it to None
            session["player1"] = None
        if session["player2"]== conn: #if player2 disconnects, set it to None
            session["player2"]= None
        if session["player1"] == None and session["player2"]== None:
            database.deactivateMultiplayerSession(sessionID)
            print(f"Session {sessionID} has been deactivated.")
    conn.close()

#main server loop
while True:
    conn, addr= s.accept()
    print("Connected to:", addr)

    start_new_thread(threaded_client, (conn,))
