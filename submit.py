import requests
import json

url = "https://bfhldevapigw.healthrx.co.in/hiring/testWebhook/PYTHON"
token = "eyJhbGciOiJIUzI1NiJ9.eyJyZWdObyI6IjA4MjdDRDIzMTA3MSIsIm5hbWUiOiJUYW5pc2hrYSBEdWJleSIsImVtYWlsIjoidGFuaXNoa2FkdWJleTIzMTE1M0BhY3JvcG9saXMuaW4iLCJzdWIiOiJ3ZWJob29rLXVzZXIiLCJpYXQiOjE3Nzk3ODkyOTEsImV4cCI6MTc3OTc5MDE5MX0.2mO8GxvapugkJQLZDnQGQgDCAWu0G35GIteEB0Rzg3M"

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

# Try standard Bearer token or just the token itself
headers2 = {
    "Authorization": f"{token}",
    "Content-Type": "application/json"
}

payload = {
    "q1": 331800,
    "q2": 4,
    "q3": "Laptop",
    "q4": 1.78,
    "q5": 7,
    "q6": "ME",
    "q7": "Charlie",
    "q8": "IT",
    "q9": 832,
    "q10": 2,
    "githubUrl": "https://github.com/tanishka/bajaj-qualifier-python"
}

r = requests.post(url, headers=headers2, json=payload)
print(r.status_code)
print(r.text)
