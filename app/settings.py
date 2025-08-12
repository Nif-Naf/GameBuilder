import logging
from pathlib import Path
from typing import Final
from pydantic_settings import BaseSettings

BASE_DIR: Final = Path(__file__).resolve().parent.parent


class BaseConfig(BaseSettings):
    LOG_LEVEL: int = logging.INFO
    TASKS_FILE: str = f"{BASE_DIR}/configs/tasks.yaml"
    BUILDS_FILE: str = f"{BASE_DIR}/configs/builds.yaml"

class DevConfig(BaseConfig):
    LOG_LEVEL: int = logging.DEBUG
    ENV: str = "dev"

class TestConfig(BaseConfig):
    LOG_LEVEL: int = logging.DEBUG
    TASKS_FILE: str = f"{BASE_DIR}/tests/configs/tasks.yaml"
    BUILDS_FILE: str = f"{BASE_DIR}/tests/configs/builds.yaml"
