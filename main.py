import uuid, time
from fastapi import FastAPI, Request
from routes import movies, genres, directors, users
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.exceptions import RequestValidationError
from exceptions import InvalidCredentialsException, MovieNotFoundException, MovieAlreadyExistsException, RatingOutOfRangeException, UserAlreadyExistsException
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from database import create_tables

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    yield


app= FastAPI(lifespan=lifespan, title="Movie API", description="A simple API for managing movies, directors, and genres", version="1.0.0")

app.add_middleware(GZipMiddleware, minimum_size=1000)
@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid.uuid4())[:8]
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    print(f"[{request_id}] {request.method} {request.url.path} → {response.status_code} ({duration:.4f}s)")
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Response-Time"] = f"{duration:.4f}s"
    return response

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(MovieNotFoundException)
async def movie_not_found_exception_handler(request: Request, exception: MovieNotFoundException):
    return JSONResponse(status_code=404, content={"message": exception.message})

@app.exception_handler(MovieAlreadyExistsException)
async def movie_already_exists_exception_handler(request: Request, exception: MovieAlreadyExistsException):
    return JSONResponse(status_code=400, content={"message": exception.message})

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exception: RequestValidationError):
    return JSONResponse(status_code=422, content={"message": exception.errors()})

@app.exception_handler(RatingOutOfRangeException)
async def rating_out_of_range_exception_handler(request: Request, exception: RatingOutOfRangeException):
    return JSONResponse(status_code=400, content={"message": exception.message})

@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exception: Exception):
    return JSONResponse(status_code=500, content={"message": "An unexpected error occurred."})

@app.exception_handler(UserAlreadyExistsException)
async def user_exists_handler(request: Request, exc: UserAlreadyExistsException):
    return JSONResponse(status_code=409, content={"message": exc.message})

@app.exception_handler(InvalidCredentialsException)
async def invalid_credentials_handler(request: Request, exc: InvalidCredentialsException):
    return JSONResponse(status_code=401, content={"message": exc.message})


app.include_router(movies.router)
app.include_router(genres.router)
app.include_router(directors.router)
app.include_router(users.router)

@app.get("/")
async def root():
    return {"message": "Welcome to the Movie API!"}