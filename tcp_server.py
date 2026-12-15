import socket
import sys
import threading


def handle_client(client_socket, address):
    with client_socket as sock:
        try:
            request = sock.recv(1024)
            if not request:
                return
            message = request.decode("utf-8", errors="replace")
            print(f"[*] Received from {address[0]}:{address[1]}: {message}")
            sock.sendall(b"ACK")
        except ConnectionResetError:
            print(f"[!] Connection reset by {address[0]}:{address[1]}")
        except Exception as e:
            print(f"[!] Error handling {address[0]}:{address[1]}: {e}")


def main():
    if len(sys.argv) != 3:
        print(f"Usage: python {sys.argv[0]} <listen_ip> <listen_port>")
        sys.exit(1)

    ip = sys.argv[1]
    try:
        port = int(sys.argv[2])
    except ValueError:
        print("[!] Error: Port must be a valid integer.")
        sys.exit(1)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        # Allow immediate reuse of the port after stopping the server
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        try:
            server.bind((ip, port))
            server.listen(5)
            print(f"[*] Listening on {ip}:{port} (Press Ctrl+C to stop)")

            while True:
                client, address = server.accept()
                print(f"[*] Accepted connection from {address[0]}:{address[1]}")
                client_handler = threading.Thread(
                    target=handle_client,
                    args=(client, address),
                    daemon=True,
                )
                client_handler.start()
        except KeyboardInterrupt:
            print("\n[*] Shutting down server...")
        except OSError as e:
            print(f"[!] Socket error: {e}")


if __name__ == "__main__":
    main()
