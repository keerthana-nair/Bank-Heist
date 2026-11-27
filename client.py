import socket
import json
from _thread import start_new_thread

class Network:
    def __init__ (self):
        self.serverIP= "127.0.0.1" #localhost ipv4 address
        self.port= 5555
        self.client= socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.addr= (self.serverIP, self.port)

        self.__lastMessage= None #latest message received from the server
        self.connect() #connect to the server when the network class is instantiated

    def connect(self):
        try:
            self.client.connect(self.addr)
            print("Connected to server")
            start_new_thread(self.receive, ()) #start a new thread to listen for messages from the server
        except:
            print("Connection error")

    def send(self, data):
        try:
            self.client.send((json.dumps(data)+"\n").encode())
        except Exception as e:
            print("Send error", e)

    def receive(self):
        message_string_unsplit= ""
        while True:
            try:
                data= self.client.recv(2048)
                if not data:
                    break
                message_string_unsplit+= data.decode()
                while "\n" in message_string_unsplit: #split joined messages
                    message_string, message_string_unsplit= message_string_unsplit.split("\n", 1)
                    message= json.loads(message_string)
                    self.__lastMessage= message #store the latest message received from the server
                    print("Message received:", message) #for testing purposes

            except Exception as e:
                #error messages used in debugging
                print("Receive error:", e)
                break
        print("Disconnected from server")
        self.client.close()
        
    def getLastMessage(self):
        message= self.__lastMessage
        self.__lastMessage= None #reset last message after it has been sent
        return message
    
    def close(self):
        self.client.close()        