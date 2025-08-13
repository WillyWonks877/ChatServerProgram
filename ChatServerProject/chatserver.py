#Will Armstrong StarId
# Import socket module
from asyncio.windows_events import NULL
from socket import * 
import threading
import sys # In order to terminate the program

serverSocket = socket(AF_INET, SOCK_STREAM)

# Prepare a sever socket
serverPort = 56005  #Hardcoded for testing
serverPort = int(sys.argv[1])
SERVER = "10.0.0.18"
serverSocket.bind(('',serverPort))

# Additional variables
commandHeader = 2
format = 'utf-8'
currentClients = {} #list of connected clients referenced by there username associating them to a connection

def newClient(conn,addr):
	print(f"New Client connection from {addr}")

	#prompting login
	username = None
	while username == None:
		username = checkCredentials(conn)

	currentClients[username] = conn

	try:
		while True:
			msg = conn.recv(commandHeader).decode(format)
			if not msg:
				break
			handleCommand(msg, conn, username)
	except:
		print(f"User {username} disconnected")
	finally:
		conn.close()
		del currentClients[username]


def handleCommand(cmdType, conn, user):
	if (cmdType == "EX"):#Logs the user sending the exit cmd, closing the connection and removing from active client list
		print(f"Exit command recieved from {user}")
		conn.send("C:ExitAck".encode(format))
		conn.close()
		return

	if (cmdType == "PM"):#acks PM request, recieves msg from user, calls broadcastPublicMethod with msg, confirms transmission
		print(f"Public message command recieved from {user}")
		conn.send("C:PMRequestAck".encode(format))
		msg = conn.recv(1024).decode(format)
		broadCastPublicMessage(f"{user} : {msg}", user)
		conn.send("C:PMSent".encode(format))
		return

	if (cmdType == "DM"):#acks DM request, prompts user to recieve, recieves user, 
		#sends ack on user and requests msg, recieves msg from user, calls sendMessage with msg, confirms transmission
		print(f"Direct Message command recieved from {user}")
		availableUsers = []
		for curUser in currentClients:
			if(curUser != user):
				availableUsers.append(curUser)
		conn.send(f"C:Choose a User from the following: {','.join(availableUsers)}".encode(format))

		#looks at chosen user
		reciever = conn.recv(1024).decode(format)
		if (reciever in availableUsers):
			conn.send("C:UserAck Send message".encode(format))
		else: 
			conn.send("C:invalid user".encode(format))
			return

		msg = conn.recv(1024).decode(format)
		currentClients[reciever].send(f"D:Direct from {user}: {msg}".encode(format))
		conn.send("C:DMSent".encode(format))
		return

def broadCastPublicMessage(msg, user):
	for curUser, conn in currentClients.items():
		if (curUser != user):
			try:
				conn.send(f"D:Public message from {user}:{msg}".encode(format))
			except:
				continue


def checkCredentials(conn):#Function to check file of existing users, and then validating the entered password or registering a new user if it doesnt exist
	#prompting username and password
	conn.send("C:Enter Username for login or registration".encode(format))
	username = conn.recv(1024).decode(format)
	password = conn.recv(1024).decode(format)

	#populating the existing user list
	savedUsers = {}
	try: #opens and reads throug the file line by line
		with open("userCredentials.txt", "r") as file:
			for line in file:
				userName, savedPassword = line.strip().split("|")
				savedUsers[userName] = savedPassword
	except FileNotFoundError:#creates a file in the offchance it doesnt exist not relevant to submission, just good practice
		open("userCredentials.txt", "w").close()

	#Checks if user exists
	if (username in savedUsers):
		if (savedUsers[username] == password): #if so validates password
			conn.send("C:Login Confirmed".encode(format))
			return username #successful login
		else:
			conn.send("C:Login Failed".encode(format))
			return None #failed login
	else: #if not creates new user
		with open("userCredentials.txt", "a") as file: #adds the new user to the existing file
			file.write(f"{username}|{password}\n")
		conn.send("C:Login Confirmed".encode(format))
		return username #returns a "successful" login

def start():
	serverSocket.listen()
	while True:
		conn, addr = serverSocket.accept()
		thread = threading.Thread(target = newClient, args = (conn,addr))
		thread.start()
		print(f"Current connections : {threading.active_count() - 1}")

start()