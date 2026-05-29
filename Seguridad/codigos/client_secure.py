import socket
import struct
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes

def run_client():
    # 1. Generación del par de claves RSA del Cliente (2048 bits)
    client_private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    client_public_key = client_private_key.public_key()
    
    client_pub_bytes = client_public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    # 2. Conexión al proxy del atacante (puerto 4444) para la simulación MitM
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    # IMPORTANTE: Asegúrate de que mitm_attacker.py esté corriendo ANTES de lanzar esto
    client_socket.connect(('127.0.0.1', 4444))
    print("[*] Conectado exitosamente al canal interceptado (MitM: 4444).")

    # 3. Handshake Robusto: Leer la clave pública del servidor asegurando el bloque PEM entero
    server_pub_bytes = b""
    while b"-----END PUBLIC KEY-----" not in server_pub_bytes:
        chunk = client_socket.recv(1024)
        if not chunk:
            break
        server_pub_bytes += chunk

    if not server_pub_bytes:
        print("[-] Error fatal: No se recibieron datos de la clave pública del servidor.")
        client_socket.close()
        return

    try:
        server_public_key = serialization.load_pem_public_key(server_pub_bytes)
        print("[*] Clave pública del servidor cargada correctamente.")
    except Exception as e:
        print(f"[-] Error al deserializar la clave PEM recibida: {e}")
        print(f"[DEBUG] Bytes recibidos malformados: {server_pub_bytes}")
        client_socket.close()
        return

    # Enviar nuestra clave pública al servidor a través del MitM
    client_socket.sendall(client_pub_bytes)
    print("[*] Handshake criptográfico bidireccional establecido.")

    print("\n--- Puedes empezar a escribir de forma segura. Escribe 'exit' para salir ---")
    while True:
        msg = input("Mensaje a enviar > ")
        if msg.lower() == 'exit':
            break
        if not msg.strip():
            continue

        # A. Cifrar para garantizar CONFIDENCIALIDAD (Llave pública del servidor)
        ciphertext = server_public_key.encrypt(
            msg.encode('utf-8'),
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )

        # B. Firmar para garantizar INTEGRIDAD Y NO REPUDIO (Llave privada del cliente)
        signature = client_private_key.sign(
            msg.encode('utf-8'),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        # C. Empaquetar según el Protocolo Binario Customizado
        # Estructura del cuerpo = 256 bytes (cifrado) + 256 bytes (firma) = 512 bytes
        body = ciphertext + signature
        payload_len = len(body)
        msg_type = 0x02 # Flag asignado a mensajes de chat estándar
        
        # Cabecera estructurada Big-Endian (!): I (Unsigned Int, 4B) + B (Unsigned Char, 1B)
        header = struct.pack("!IB", payload_len, msg_type)

        # Enviar paquete unificado por la red
        client_socket.sendall(header + body)

    client_socket.close()
    print("[-] Conexión cerrada por el usuario.")

if __name__ == "__main__":
    run_client()