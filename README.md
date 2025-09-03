Comunicación Bidireccional ESP32 - Web - Python
Este proyecto implementa un sistema de comunicación en tiempo real entre un ESP32, una página web y un servidor Python, creando un "cadáver exquisito" digital donde cada participante añade contenido al mensaje.

Funcionalidad
El sistema funciona como un ciclo de comunicación:

1 - ESP32 envía un mensaje inicial al servidor Python
2 - Servidor Python recibe y almacena el mensaje
3 - Página Web consulta el mensaje y le añade una respuesta aleatoria
4 - Página Web envía la respuesta combinada de vuelta al servidor
5 - Servidor Python reenvía el mensaje al ESP32
6 - ESP32 recibe el mensaje, le añade su propia respuesta y reinicia el ciclo


