
import os

import requests

import app_settings

s = app_settings.load_settings()
api_key = app_settings.effective_api_key(s)
if not api_key:
    api_key = os.environ.get("OPENWEATHER_API_KEY", "").strip()
if not api_key:
    print(
        "Configure a chave: crie clima_app_settings.json (veja o app gráfico) "
        "ou defina OPENWEATHER_API_KEY."
    )
    raise SystemExit(1)

city = input("Digite o nome da cidade:? ")
print("carregando dados do clima...")
url = (
    "https://api.openweathermap.org/data/2.5/weather?"
    f"q={city}&appid={api_key}&units=metric&lang=pt_br"
)

response = requests.get(url, timeout=12)
data = response.json()
if response.status_code == 200:
    temp = round(data["main"]["temp"])
    print(f" A temperatura em {city} é de {temp}°C")
    descricao = data["weather"][0]["description"]
    print(f" A condição do clima é: {descricao}")
    humidity = data["main"]["humidity"]
    print(f" Humidade: {humidity}%")
    feels_like = round(data["main"]["feels_like"])
    print(f" Sensação térmica: {feels_like}°C")
else:
    print("Cidade não encontrada!")
