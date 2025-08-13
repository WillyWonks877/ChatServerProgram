#Will Armstrong
# Import socket module
from math import e
from socket import * 
from ipaddress import ip_address
import sys
import threading
from token import STRING # In order to terminate the program

#program variables
clientSocket = socket(AF_INET, SOCK_STREAM)
format = 'utf-8'
bufferSize = 1024
commandInProgress = False

#recieve client info:
SERVER = str(sys.argv[1])
serverPort = int(sys.argv[2]) 

#creates connection
clientSocket.connect((SERVER, serverPort))

#Login Portion
serverPrompt = clientSocket.recv(bufferSize).decode(format)
if (serverPrompt == "C:Enter Username for login or registration"):
    authenticated = False
    while (authenticated == False):
        username = input("Enter Your Username: ")
        clientSocket.send(username.encode(format))
        password = input("Enter Your Password: ")
        clientSocket.send(password.encode(format))    
        returnMsg = clientSocket.recv(bufferSize).decode(format)
        if (returnMsg == "C:Login Confirmed"):
            authenticated = True

def listenForMessage():
    while True:#loops perminently waiting for thread to recieve messages
        try:
            msg = clientSocket.recv(bufferSize).decode(format) #Stops loop until message recieved
            #Determines what to do with server messages recieved
            if (msg.startswith("D:")):#whether the're data "D:"
                print("\n" + msg[2:])
                print(">>> ",end="", flush=True)
            elif (msg.startswith("C:")): #Or the're a command "C:"
                executeCommand(msg[2:])
        except:
            print("Connection Closed")
            break

def executeCommand(cmd):
    global commandInProgress
    if (cmd == "PMRequestAck"):
        newMessage = input("Enter your Public message: ")
        clientSocket.send(newMessage.encode(format))

    elif (cmd.startswith("Choose a User")):
        availableRecipients = cmd.split(":", 1)[1]
        print("Current users:", availableRecipients)
        reciever =  input("Enter Target Username: ")
        clientSocket.send(reciever.encode(format))

    elif(cmd.startswith("invalid user")):
        print("Selection for DM failed, attempt again")
        commandInProgress = False
        
    elif(cmd == "UserAck Send message"):
        newMessage = input("Enter your Direct message: ")   
        clientSocket.send(newMessage.encode(format))

    elif (cmd == "PMSent"):
        print("Public Message Sent")
        commandInProgress = False

    elif(cmd == "DMSent"):
        print("Direct Message Sent")
        commandInProgress = False
    
    elif(cmd == "ExitAck"):
        print("Disconnected from server")
        clientSocket.close()
        sys.exit(0)

def userLoop():
    global commandInProgress
    while True:
        if (not commandInProgress):
            print("\nChoose Command: PM (Public Message), DM (Direct Message), EX(Exit)")
            command = input(">>>").strip().upper() #formats whatever two letters are entered

            if command in ["PM", "DM", "EX"]:#validates it is a correct Command
                commandInProgress = True
                clientSocket.send(command.encode(format))
                if(command == "EX"):#ends client loop on exit command sent
                    break
            else:#Handles incorrect input
                print("Wrong Input, Try Again")

listenThread = threading.Thread(target = listenForMessage)
listenThread.daemon = True
listenThread.start()

userLoop()


    

