import requests

API_KEY = "a0197978e2e5449b9986d0d1fdfdf342"

url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={API_KEY}"

response = requests.get(url)

data = response.json()

for article in data["articles"]:
    print(article.get("title"))
    print("--------------------------------")