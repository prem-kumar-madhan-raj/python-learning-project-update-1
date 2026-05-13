class MovieNotFoundException(Exception):
    def __init__(self, movie_id: int):
        self.movie_id = movie_id
        self.message = f"Movie with id {movie_id} not found."
        super().__init__(self.message)

class MovieAlreadyExistsException(Exception):
    def __init__(self, title: str):
        self.title = title
        self.message = f"Movie with title '{title}' already exists."
        super().__init__(self.message)

class RatingOutOfRangeException(Exception):
    def __init__(self, rating: float):
        self.rating = rating
        self.message = f"Rating {rating} is out of range. Must be between 0 and 10."
        super().__init__(self.message)

class UserAlreadyExistsException(Exception):
    def __init__(self, email:str):
        self.email = email
        self.message = f"User with email '{email}' already exists."
        super().__init__(self.message)

class InvalidCredentialsException(Exception):
    def __init__(self):
        self.message = f"Invalid credentials provided. Please try again"
        super().__init__(self.message)