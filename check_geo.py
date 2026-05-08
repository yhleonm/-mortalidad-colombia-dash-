import requests
import json

url = "https://gist.githubusercontent.com/john-guerra/43c7656821069d00dcbc/raw/be6a6e239cd5b5b803c6e7c2ec405b793a9064dd/Colombia.geo.json"
r = requests.get(url)
data = r.json()
print("Keys in properties:", list(data['features'][0]['properties'].keys()))
print("First feature properties:", data['features'][0]['properties'])
