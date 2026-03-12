import uvicorn
from fastapi import FastAPI

from api.routes import auth_router, core_router, file_router
from api.services import lifespan

# create our main object
app = FastAPI(lifespan=lifespan)

app.include_router(core_router)
app.include_router(auth_router)
app.include_router(file_router)


def main():
    # start our app serve 0000 and port 8000
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
