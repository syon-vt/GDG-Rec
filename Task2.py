import socket
import threading
import time
from colorama import Fore, Style, init


#init
init(autoreset=True)
SERVER = "irc.libera.chat"
PORT = 6667
NICK = "Faded1"
INITIAL_CHANNEL = "#test"

def get_timestamp():
    return f"{Fore.LIGHTBLACK_EX}[{time.strftime('%H:%M:%S')}]{Style.RESET_ALL}"

def parse_irc_line(line):
    if not line: return ""
    
    if line.startswith("PING"):
        return "PING"

    if line.startswith(":"):
        parts = line.split(" ", 3)
        if len(parts) < 2: return line

    #:NICK!~user@127.0.0.1 PRIVMSG #test :MESSAGE
        prefix = parts[0][1:]
        command = parts[1]
        sender_nick = prefix.split("!")[0]

        if command == "PRIVMSG":
            #extract message
            message = line.split(":", 2)[2]
            return f"{get_timestamp()} {Fore.GREEN}{Style.BRIGHT}<{sender_nick}>{Style.RESET_ALL} {message}"
        
        elif command == "NOTICE":
            message = line.split(":", 2)[2] if ":" in line else parts[-1]
            return f"{get_timestamp()} {Fore.CYAN}[NOTICE]{Style.RESET_ALL} {message}"
        
        elif command.isdigit(): #server Numerical Codes (MOTD)
            if command in ["372", "375", "376"]:
                content = line.split(":", 2)[-1]
                return f"{Fore.YELLOW}{content}"

    return f"{Fore.LIGHTBLACK_EX}{line}"

def receive_thread(s):
    while True:
        try:
            buffer = s.recv(2048).decode("utf-8", errors="replace")
            if not buffer:
                print(f"{Fore.RED}Disconnected from server.")
                break
            
            for line in buffer.splitlines():
                parsed = parse_irc_line(line)
                if parsed == "PING":

                    #respond to ping
                    s.send(f"PONG {line.split()[1]}\r\n".encode())
                else:
                    print(f"\r{parsed}\n> ", end="")
        except:
            break

def main():
    irc = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    print(f"{Fore.CYAN}Connecting to {SERVER}...")
    try:
        irc.connect((SERVER, PORT))
    except Exception as e:
        print(f"{Fore.RED}Failed to connect: {e}")
        return

    #handshake
    irc.send(f"NICK {NICK}\r\n".encode())
    irc.send(f"USER {NICK} 0 * :Faded\r\n".encode())

    #reciever
    thread = threading.Thread(target=receive_thread, args=(irc,), daemon=True)
    thread.start()

    #wait for handshake to complete
    time.sleep(1)
    current_channel = INITIAL_CHANNEL
    print(f"{Fore.CYAN}Handshake sent. Use /join #channel to move.{Style.RESET_ALL}")

    #main loop
    while True:
        try:
            user_input = input("> ")
            if not user_input: continue

            if user_input.startswith("/join "):
                current_channel = user_input.split(" ")[1]
                irc.send(f"JOIN {current_channel}\r\n".encode())
            
            elif user_input == "/quit":
                irc.send(b"QUIT :Leaving...\r\n")
                break
            
            else:
                #send message
                irc.send(f"PRIVMSG {current_channel} :{user_input}\r\n".encode())
                #move cursor up a line and overwrite with formatted message
                print(f"\033[A\r{get_timestamp()} {Fore.GREEN}{Style.BRIGHT}<{NICK}>{Style.RESET_ALL} {user_input}")

        except KeyboardInterrupt:
            break

    irc.close()
    print("Exiting...")

if __name__ == "__main__":
    main()