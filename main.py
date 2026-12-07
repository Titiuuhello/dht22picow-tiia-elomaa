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
import focar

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
    keepalive=300
)
print(socket.getaddrinfo("iot.research.hamk.fi", 1883))
client.connect()
print("MQTT-yhteys muodostettu")

# Määritellään MQTT-aiheet
topic_lampo = b"HAMK/Fo/DHT22/amk1021358/lampotila"
topic_kosteus = b"HAMK/Fo/DHT22/amk1021358/kosteus"

# Määritellään DHT22-anturi
anturi = dht.DHT22(Pin(21))

# Määritellään Pico W:n LED
led = Pin("LED", Pin.OUT)

# Luodaan HTTP-palvelin
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
server = socket.socket()
server.bind(addr)
server.listen(1)

# Vastaanotetaan HTTP-pyyntöjä
while True:
    conn, addr = server.accept()
    request = conn.recv(1024).decode()

    # Tunnistetaan mittauspainikkeen painaminen
    if "GET /mittaus" in request:
        led.on()
        # Mitataan lämpötila ja kosteus
        anturi.measure()
        lampotila = round(anturi.temperature(), 1)
        kosteus = round(anturi.humidity(), 1)

        print("Lämpötila:", lampotila, "°C")
        print("Kosteus:", kosteus, "%")

        # Lähetetään mittausarvot MQTT-palvelimelle
        client.publish(topic_lampo, str(lampotila).encode())
        client.publish(topic_kosteus, str(kosteus).encode())

        print("Mittausarvot lähetetty")
        time.sleep(1)
        led.off()
    
    # Ajetaan eteenpäin
    elif "GET /eteen" in request:
        focar.eteenpain(45000, 1)    

    # Ajetaan taaksepäin
    elif "GET /taakse" in request:
        focar.taaksepain(45000, 1)

    # Käännytään vasemmalle
    elif "GET /vasen" in request:
        focar.vasen(45000, 1)

    # Käännytään oikealle
    elif "GET /oikea" in request:
        focar.oikea(45000, 1)

    # Luodaan HTML-sivu
    html = """
    <html>
    <body>
    <h1>Pico W</h1>
    <p>IP address: """ + ip + """</p>
    <p><a href="/eteen"><button>Eteen</button></a></p>
    <p><a href="/taakse"><button>Taakse</button></a></p>
    <p><a href="/vasen"><button>Vasen</button></a></p>
    <p><a href="/oikea"><button>Oikea</button></a></p>
    <p><a href="/mittaus"><button>Laheta mittausarvot</button></a></p>
    </body>
    </html>
    """

    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)
    conn.close()