# Tiia Elomaa
# 30.11.2026
# 

# Tuodaan kaikki ohjelmassa tarvittavat kirjastot
import socket
from machine import Pin
import dht
import time
import network
from umqtt.simple import MQTTClient
from wifi_config import SSID, PASSWORD

# Yhdistetään Pico WiFi-verkkoon
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

print("Yhdistetään verkkoon...")

while not wlan.isconnected():
    print(wlan.status())
    time.sleep(1)

ip = wlan.ifconfig()[0]
print("IP-osoite:", ip)
print("WiFi-yhteys muodostettu")

# Yhdistetään MQTT-brokeriin
client = MQTTClient(
    b"dht22-tiia-elomaa",
    "iot.research.hamk.fi",
    keepalive=60
)
print(socket.getaddrinfo("iot.research.hamk.fi", 1883))
client.connect()
print("MQTT-yhteys muodostettu")

# Määritellään MQTT-aiheet
topic_lampo = b"HAMK/Fo/DHT22/amk1021358/lampotila"
topic_kosteus = b"HAMK/Fo/DHT22/amk1021358/kosteus"

# Määritellään DHT22-anturi
anturi = dht.DHT22(Pin(21))

# Luodaan HTTP-palvelin
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
server = socket.socket()
server.bind(addr)
server.listen(1)

# Vastaanotetaan HTTP-pyyntöjä
while True:
    conn, addr = server.accept()
    request = conn.recv(1024).decode()

    # Luodaan HTML-sivu
    html = """
    <html>
    <body>
    <h1>Pico W</h1>
    <p>IP address: """ + ip + """</p>
    <p><a href="/mittaus"><button>Laheta mittausarvot</button></a></p>
    </body>
    </html>
    """

    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)
    conn.close()