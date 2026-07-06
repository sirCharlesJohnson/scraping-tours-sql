import time
import requests
import selectorlib
import smtplib, ssl
import sqlite3
import certifi

"INSERT INTO events VALUES ('Tigers', 'Tiger City', '2088.10.14')"
"SELECT * FROM events WHERE date='2088.10.15'"

URL = "http://programmer100.pythonanywhere.com/tours/"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36'}

def scrape(url):
    """Scrape the page source from the URL"""
    response = requests.get(url, headers=HEADERS)
    source = response.text
    return source


def extract(source):
    extractor = selectorlib.Extractor.from_yaml_file("extract.yaml")
    data = extractor.extract(source) or {}
    # Return None when the selector misses so caller can show a friendly message.
    value = data.get("tours")
    return value.strip() if isinstance(value, str) else value


def send_email(message):
    host = "smtp.gmail.com"
    port = 465

    username = "johcha77@gmail.com"
    password = "vcqcwmubdzmqncdi"

    receiver = "johcha77@gmail.com"
    context = ssl.create_default_context(cafile=certifi.where())

    with smtplib.SMTP_SSL(host, port, context=context) as server:
        server.login(username, password)
        server.sendmail(username, receiver, message)
    print("Email sent successfully.")


def store(extracted):
    row = extracted.split(",")
    row = [item.strip() for item in row]
    with sqlite3.connect("data.db", timeout=10) as connection:
        connection.execute("INSERT INTO events VALUES(?,?,?)", row)
        connection.commit()


def read(extracted):
    row = extracted.split(",")
    row = [item.strip() for item in row]
    band, city, date = row
    with sqlite3.connect("data.db", timeout=10) as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM events WHERE band=? AND city=? AND date=?", (band, city, date))
        rows = cursor.fetchall()
    print(rows)
    return rows


if __name__ == "__main__":
    scraped = scrape(URL)
    extracted = extract(scraped)
    print(extracted if extracted else "No tour information available.")

    if extracted != "No upcoming tours":
        row = read(extracted)
        if not row:
            store(extracted)
            send_email(message="Hey, new event was found!")
    time.sleep(2)