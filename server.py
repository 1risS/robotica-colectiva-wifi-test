import http.server
import socketserver
import json

# Almacenar el último mensaje recibido
last_message = "Esperando mensaje..."
esp32_ip = None  # Almacenar la IP del ESP32

# Servidor HTTP
class MyHttpRequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/get_message':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({"message": last_message}).encode('utf-8'))
        else:
            super().do_GET()

    def do_OPTIONS(self):
        # Manejar peticiones preflight CORS
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_POST(self):
        # receive message from esp32
        if self.path == '/message':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length).decode('utf-8')
                data = json.loads(post_data)
                global last_message, esp32_ip
                last_message = data.get('message', '')
                
                # Obtener la IP del ESP32 que envió el mensaje
                esp32_ip = self.client_address[0]
                
                print(f"Mensaje recibido de ESP32 ({esp32_ip}): {last_message}")
                
                # Responder al ESP
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "success"}).encode('utf-8'))
            except Exception as e:
                print(f"Error en POST: {e}")
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        # recibe del sitio el mensaje para enviar al ESP32
        elif self.path == '/send_message':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length).decode('utf-8')
                data = json.loads(post_data)
                message_to_send = data.get('mensaje', '')
                
                print(f"Mensaje para enviar al ESP32: {message_to_send}")
                
                # Enviar el mensaje al ESP32
                if esp32_ip:
                    try:
                        import urllib.request
                        import urllib.parse
                        
                        # Preparar los datos para enviar
                        data_to_send = json.dumps({"message": message_to_send}).encode('utf-8')
                        
                        # Crear la petición HTTP POST al ESP32
                        req = urllib.request.Request(
                            f"http://{esp32_ip}/receive_message",  # Endpoint en el ESP32
                            data=data_to_send,
                            headers={'Content-Type': 'application/json'}
                        )
                        
                        # Enviar la petición
                        with urllib.request.urlopen(req, timeout=5) as response:
                            print(f"Mensaje enviado exitosamente al ESP32 ({esp32_ip})")
                            
                    except Exception as send_error:
                        print(f"Error al enviar mensaje al ESP32: {send_error}")
                else:
                    print("No se conoce la IP del ESP32. Espere a que el ESP32 envíe un mensaje primero.")
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "message sent"}).encode('utf-8'))
            except Exception as e:
                print(f"Error en POST: {e}")
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

# Configurar el servidor HTTP
PORT = 8000
Handler = MyHttpRequestHandler

# Permitir reutilizar el puerto inmediatamente
class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

with ReusableTCPServer(("", PORT), Handler) as httpd:
    print(f"Servidor HTTP corriendo en http://localhost:{PORT}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrando servidor...")
        httpd.shutdown()