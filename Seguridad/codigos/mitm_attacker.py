import socket
import threading

def handle_client_to_server(client_conn, server_conn):
    while True:
        try:
            data = client_conn.recv(4096)
            if not data: 
                break
            
            # Control e interceptación del Protocolo Binario (Mínimo 5 bytes de cabecera)
            if len(data) >= 5:
                print(f"\n[MITM] Interceptando paquete de datos en tránsito ({len(data)} bytes)...")
                
                # Transformamos los bytes a mutable para aplicar corrupción de datos en caliente
                mutable_data = bytearray(data)
                
                # ACTIVAR ATAQUE: Descomenta la línea de abajo para corromper el último byte (la firma)
                # y demostrar cómo el servidor salta con la alerta de firma inválida.
                mutable_data[-1] = mutable_data[-1] ^ 0xFF 
                
                data = bytes(mutable_data)
                
            server_conn.sendall(data)
        except Exception as e:
            print(f"[-] Error reenviando hacia el servidor: {e}")
            break
    client_conn.close()

def handle_server_to_client(client_conn, server_conn):
    while True:
        try:
            data = server_conn.recv(4096)
            if not data: 
                break
            # Reenvía las respuestas (incluyendo la clave pública PEM) de vuelta al cliente
            client_conn.sendall(data)
        except Exception as e:
            print(f"[-] Error reenviando hacia el cliente: {e}")
            break
    server_conn.close()

def start_proxy():
    proxy_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    proxy_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    proxy_socket.bind(('127.0.0.1', 4444))
    proxy_socket.listen(5)
    print("[*] Script atacante MitM interceptando activamente en el puerto 4444...")

    while True:
        try:
            client_conn, addr = proxy_socket.accept()
            print(f"\n[!] Víctima interceptada con éxito desde {addr}")

            # Abrimos el socket hacia el servidor real
            server_conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_conn.connect(('127.0.0.1', 5555))

            # Levantamos los hilos INMEDIATAMENTE para liberar los buffers de lectura y escritura
            t1 = threading.Thread(target=handle_client_to_server, args=(client_conn, server_conn), daemon=True)
            t2 = threading.Thread(target=handle_server_to_client, args=(client_conn, server_conn), daemon=True)
            
            t1.start()
            t2.start()
            
        except Exception as e:
            print(f"[-] Error en el bucle principal del proxy: {e}")
            break

if __name__ == "__main__":
    try:
        start_proxy()
    except KeyboardInterrupt:
        print("\n[-] Saliendo del proxy MitM de forma ordenada...")