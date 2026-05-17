import socket
import threading
import random
import time

HOST = "0.0.0.0"
PORT = 6060

quiz_questions = [
    ("What is the largest country in the world by land area?", "Russia", "Canada", "China", "United States"),
    ("What is the capital of Australia?", "Canberra", "Sydney", "Melbourne", "Brisbane"),
    ("Which planet is known as the Red Planet?", "Mars", "Jupiter", "Venus", "Saturn"),
    ("What is the chemical symbol for water?", "H2O", "CO2", "O2", "NaCl"),
    ("Who invented the telephone?", "Alexander Graham Bell", "Thomas Edison", "Nikola Tesla", "Marconi"),
    ("How many bones are in the adult human body?", "206", "180", "250", "189"),
    ("Which is the largest ocean on Earth?", "Pacific Ocean", "Atlantic Ocean", "Indian Ocean", "Arctic Ocean"),
    ("Which country is known as the Land of the Rising Sun?", "Japan", "China", "Thailand", "Vietnam"),
    ("What is the national fruit of India?", "Mango", "Banana", "Apple", "Grape"),
    ("In which sport is the term 'love' used?", "Tennis", "Soccer", "Basketball", "Golf"),
]

selected_questions = random.sample(quiz_questions, 5)

players = []
scores = {}
finished_players = []

lock = threading.Lock()


def handle_player(conn, addr, player_number):
    print(f"Player {player_number} connected from {addr}")

    conn.send("Enter your name: ".encode())
    name = conn.recv(1024).decode().strip()

    with lock:
        players.append((name, conn))
        scores[name] = 0

    while len(players) < 2:
        time.sleep(1)

    conn.send(f"\nWelcome {name}! Quiz starting...\n".encode())

    for q in selected_questions:
        question = q[0]
        options = list(q[1:])
        correct_answer = q[1]

        random.shuffle(options)

        text = f"\nQ: {question}\n"

        for i, option in enumerate(options, 1):
            text += f"{i}. {option}\n"

        text += "Choose 1-4: "

        conn.send(text.encode())

        try:
            answer = conn.recv(1024).decode().strip()

            if answer.isdigit():
                answer = int(answer)

                if 1 <= answer <= 4:
                    selected = options[answer - 1]

                    if selected == correct_answer:
                        with lock:
                            scores[name] += 1

                        conn.send("Correct!\n".encode())
                    else:
                        conn.send(f"Wrong! Correct answer: {correct_answer}\n".encode())
                else:
                    conn.send("Invalid answer. Please choose 1-4.\n".encode())
            else:
                conn.send("Invalid answer. Please enter a number.\n".encode())

        except:
            break

    conn.send(f"\nYour final score: {scores[name]}/5\n".encode())

    with lock:
        finished_players.append(name)

    while len(finished_players) < 2:
        time.sleep(1)

    names = list(scores.keys())

    if len(names) == 2:
        p1 = names[0]
        p2 = names[1]

        if scores[p1] > scores[p2]:
            winner = p1
        elif scores[p2] > scores[p1]:
            winner = p2
        else:
            winner = None

        if winner:
            conn.send(f"Winner is {winner}!\n".encode())
        else:
            conn.send("The game is a tie!\n".encode())

    conn.close()


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server.bind((HOST, PORT))
    server.listen(2)

    print(f"Server started on port {PORT}")
    print("Waiting for player connections...")

    for i in range(2):
        conn, addr = server.accept()

        thread = threading.Thread(
            target=handle_player,
            args=(conn, addr, i + 1)
        )

        thread.start()


if __name__ == "__main__":
    main()