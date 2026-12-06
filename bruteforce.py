import requests, time

url = "http://127.0.0.1:5000/"
passwords = ["123456", "password", "qwerty", "admin", "letmein",
             "111111", "SuperSecret123", "qwerty2026"]

start = time.time()
for i, p in enumerate(passwords, 1):
    r = requests.post(url, data={"username": "admin", "password": p})
    if r.status_code == 429:
        print(f"Bloklandı, cəhd {i} (HTTP 429)")
        break
    if "Xoş gəlmisiniz" in r.text:
        print(f"Şifrə tapıldı: {p} (cəhd {i})")
        break
    print(f"{i}: {p} - yanlış")
print(f"{time.time() - start:.2f} saniyə")