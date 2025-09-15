from fastapi import FastAPI

app = FastAPI()

@app.get("/echo/{text}")
def echo(text: str):
    total = 0
    for i in range (10_000_000):
        total += i % 5
    return {"input": text, "processed": total}
