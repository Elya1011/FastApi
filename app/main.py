from fastapi import FastAPI
from lifespan import lifespan
from routers import router


app = FastAPI(
    title='REST API',
    description='API для управления энциклопедией о животных',
    lifespan=lifespan
)

app.include_router(router)
