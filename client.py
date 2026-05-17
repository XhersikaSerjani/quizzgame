

import socket

SERVER_IP = input("Enter server IP: ")

PORT = 6060

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

client.connect((SERVER_IP, PORT))

while True:

    try:

        message = client.recv(4096).decode()

        if not message:
            break

        print(message)

        if (
            "Enter your name" in message
            or "Choose" in message
        ):

            response = input("> ")

            client.send(response.encode())

    except:
        break

client.close()