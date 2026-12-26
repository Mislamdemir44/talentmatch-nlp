import uvicorn

if __name__ == "__main__":
    print("Yönetim ekranı: http://localhost:8000")
    uvicorn.run("src.api.main:app", host="127.0.0.1", port=8000)
