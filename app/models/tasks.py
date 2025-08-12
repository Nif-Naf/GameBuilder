from pydantic import BaseModel, Field

class RequestTasks(BaseModel):
    build_name: str = Field(
        min_length=3,
        examples=["write_beautiful"],
        description="Имя билда, по которому нужно получить отсортированный список задач"
    )

class ResponseTasks(BaseModel):
    tasks: list[str] = Field(
        description="Отсортированный список задач с учетом их зависимостей"
    )