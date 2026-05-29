import socket
import struct
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.exceptions import InvalidSignature

def run_server():
    # 1. Generación del par de claves RSA del Servidor
    server_private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    server_public_key = server_private_key.public_key()
    
    # Serializar clave pública para el envío
    server_pub_bytes = server_public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    # 2. Configuración y escucha del Socket TCP
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(('127.0.0.1', 5555))
    server_socket.listen(1)
    print("[*] Servidor seguro escuchando en 127.0.0.1:5555...")

    conn, addr = server_socket.accept()
    print(f"[+] Conexión establecida desde {addr}")

    # 3. Handshake: Enviar clave pública del servidor y recibir la del cliente
    conn.sendall(server_pub_bytes)
    client_pub_bytes = conn.recv(2048)
    client_public_key = serialization.load_pem_public_key(client_pub_bytes)
    print("[*] Intercambio de claves públicas RSA completado con éxito.")

    # 4. Bucle de escucha basado en Protocolo Binario Estricto
    while True:
        try:
            # Leer cabecera fija de 5 bytes [Longitud (4B)][Tipo (1B)]
            header = conn.recv(5)
            if not header or len(header) < 5:
                print("[-] Cliente desconectado o cabecera incompleta.")
                break

            payload_len, msg_type = struct.unpack("!IB", header)

            # Control de mitigación frente a denegación de memoria (DoS)
            if payload_len > 65535:
                print("[ALERTA] Tamaño de payload fuera de límites seguros. Abortando conexión.")
                break

            # Leer el cuerpo completo basándose en la longitud exacta de la cabecera
            payload = b""
            while len(payload) < payload_len:
                packet = conn.recv(payload_len - len(payload))
                if not packet:
                    break
                payload += packet

            # Separar el texto cifrado y la firma digital
            # Estructura del payload: [256 bytes de Mensaje Cifrado][256 bytes de Firma Digital]
            if len(payload) != 512:
                print("[-] Estructura de payload corrupta o alterada en tránsito.")
                continue

            ciphertext = payload[:256]
            signature = payload[256:]

            # Descifrar el mensaje usando la clave privada del servidor
            try:
                decrypted_message = server_private_key.decrypt(
                    ciphertext,
                    padding.OAEP(
                        mgf=padding.MGF1(algorithm=hashes.SHA256()),
                        algorithm=hashes.SHA256(),
                        label=None
                    )
                ).decode('utf-8')

                # Verificar la firma digital usando la clave pública del cliente
                client_public_key.verify(
                    signature,
                    decrypted_message.encode('utf-8'),
                    padding.PSS(
                        mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.MAX_LENGTH
                    ),
                    hashes.SHA256()
                )
                
                print(f"[MENSAJE SEGURO] {decrypted_message} [Firma: VERIFICADA OK]")
                
                # Escribir registro en el Log de Auditoría Exigido
                with open("audit_security.log", "a") as log:
                    log.write(f"[AUDIT] Msg: '{decrypted_message}' | Tipo: {msg_type} | Firma: OK | Remitente: {addr}\n")

            except InvalidSignature:
                print("[ALERTA CRÍTICA] ¡Mensaje recibido pero la FIRMA ES INVÁLIDA! Datos manipulados.")
                with open("audit_security.log", "a") as log:
                    log.write(f"[ALERTA COMPROMISO] Intento de alteración de datos desde {addr} | Firma: RECHAZADA\n")
            except Exception as crypto_err:
                print(f"[-] Error en el procesamiento criptográfico: {crypto_err}")

        except ConnectionResetError:
            print("[-] La conexión fue abortada de forma abrupta por el cliente.")
            break

    conn.close()
    server_socket.close()

if __name__ == "__main__":
    run_server()