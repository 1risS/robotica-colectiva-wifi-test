#include <WiFi.h>
#include <HTTPClient.h>
#include <WebServer.h>
#include <ArduinoJson.h>

const char* ssid = "Telecentro-1b07";      // Reemplaza con el nombre de tu red WiFi
const char* password = "MHYXTZ47XGCX";  // Reemplaza con la contraseña
const char* serverUrl = "http://192.168.0.173:8000/message"; // Reemplaza con la IP de tu computadora

WebServer server(80);  // Crear servidor web en puerto 80
String lastReceivedMessage = "";

void setup() {
  Serial.begin(115200);
  delay(2000);
  Serial.println("Iniciando HW-466AB ESP32-C3...");

  // Conectar a WiFi
  WiFi.begin(ssid, password);
  Serial.print("Conectando a ");
  Serial.println(ssid);

  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(1000);
    Serial.print(".");
    attempts++;
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("");
    Serial.println("Conexión WiFi establecida!");
    Serial.print("Dirección IP del ESP: ");
    Serial.println(WiFi.localIP());
    
    // Configurar el servidor web para recibir mensajes
    setupWebServer();
    
  } else {
    Serial.println("");
    Serial.println("Error: No se pudo conectar a WiFi");
    return;
  }

  // Enviar el mensaje inicial
  sendMessage("¡Hola, empieza el cadáver exquisito!");
}

void loop() {
  server.handleClient();  // Manejar peticiones del servidor web
  
  // Solo enviar mensaje cada 10 segundos si no hemos recibido ninguno
  static unsigned long lastSent = 0;
  if (millis() - lastSent > 10000 && lastReceivedMessage == "") {
    sendMessage("¡Hola, empieza el cadáver exquisito!");
    lastSent = millis();
  }
}

void setupWebServer() {
  // Endpoint para recibir mensajes del servidor Python
  server.on("/receive_message", HTTP_POST, []() {
    if (server.hasArg("plain")) {
      String body = server.arg("plain");
      Serial.println("Mensaje recibido del servidor: " + body);
      
      // Parsear el JSON
      DynamicJsonDocument doc(1024);
      deserializeJson(doc, body);
      String receivedMessage = doc["message"];
      
      lastReceivedMessage = receivedMessage;
      Serial.println("Mensaje procesado: " + receivedMessage);
      
      // Agregar nuestro string al mensaje recibido
      String newMessage = receivedMessage + " + Respuesta del ESP32";
      
      // Enviar el mensaje modificado de vuelta al servidor
      sendMessage(newMessage);
      
      // Responder al servidor Python que recibimos el mensaje
      server.send(200, "application/json", "{\"status\":\"received\"}");
    } else {
      server.send(400, "application/json", "{\"error\":\"no data\"}");
    }
  });

  // Endpoint para verificar que el servidor está funcionando
  server.on("/", HTTP_GET, []() {
    server.send(200, "text/plain", "ESP32 listo para recibir mensajes");
  });

  server.begin();
  Serial.println("Servidor web ESP32 iniciado en puerto 80");
}

void sendMessage(String message) {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(serverUrl);
    http.addHeader("Content-Type", "application/json");

    String json = "{\"message\":\"" + message + "\"}";
    Serial.println("Enviando mensaje: " + json);

    int httpResponseCode = http.POST(json);
    if (httpResponseCode > 0) {
      String response = http.getString();
      Serial.println("Código de respuesta: " + String(httpResponseCode));
      Serial.println("Respuesta: " + response);
    } else {
      Serial.println("Error en la solicitud HTTP: " + String(httpResponseCode));
    }
    http.end();
  } else {
    Serial.println("WiFi no conectado, intentando reconectar...");
    WiFi.reconnect();
  }
}