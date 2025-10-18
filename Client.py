import socket 
import threading

RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
PURPLE = "\033[95m {}\033[00m]"
RESET = "\033[0m"  # Resets all formatting

is_file: bool = False
was_list: bool = False
file_name: str

'''
This function is responsible for sending messages 
'''
def send_message(s: socket.socket, name: str) -> None:
    global is_file, was_list, file_name
    while True: #always look for a message 
        inp = input("") #ask for a message 
        s.send(inp.encode())#send a message 
        if was_list:
            #since the last message requested the list assume that the new value is a name
            #and we mark that the next message should be a file
            was_list = False
            is_file = True
            file_name = inp 
            #print("was list ran")
        elif inp == "exit": #the user closed the connection 
            print(f"{RED}closing connection...{RESET}") 
            s.close()#close the connection 
            break
        elif (inp == "list"):
            #So that next message we send we record the name of the file
            was_list = True  
            #print("list ran list ranlist ranlist ranlist ranlist ranlist ranlist ranlist ranlist ranlist ranlist ran")
        
    return None

'''
This function is responsible for recieving messages
'''
def recieve(s: socket.socket) -> None:
    global is_file, was_list, file_name
    while True: #always look for a message that has been sent 
        try:
            message_raw = s.recv(1024)
            if is_file and message_raw.decode() == "the directory files are not available":
                print("values were reset")
                #if the previous message was a file but the file wasn't found
                print(message_raw.decode())
                is_file = False
                file_name = ""
            elif is_file:
                print("file transfer was ran")
                with open(file_name, 'wb') as f:
                    while True:
                        if message_raw == b'EOF':
                            break
                        elif b'EOF' in message_raw:
                            eof_index = message_raw.find(b'EOF')
                            f.write(message_raw[:eof_index]) 
                            break
                        else:
                            f.write(message_raw)
                        message_raw = s.recv(1024)
                is_file = False
                was_list = False
                file_name = ""
            else:
                message = message_raw.decode()#hold the recieved message  
                if not message:#then the server closed he connection 
                    print(f"{RED}server closed the connection{RESET}") 
                    break
                #print the message 
                print(message)
        except: 
            break 
    s.close()#if is breaks then close the connection
    return None

def talk_server(s: socket.socket, name: str) -> None: 
    s.send(name.encode())#send the message which is the name
    thread = threading.Thread(target = recieve, args=(s, ))#make a thread for the client to recieve messages  
    thread.start()#start the thread 
    send_message(s , name) #start for sending messages 

    return None

def start_client() ->None:
    sock = socket.socket() #make the socket 
    sock.connect(('localhost', 12345))#connect to the server 

    name = input("Enter your name: ")#the first thing is the name 

    talk_server(sock, name)


    return None

if __name__ == '__main__':
    start_client()