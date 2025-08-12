import logging
import os
from contextlib import asynccontextmanager

import yaml
from fastapi import FastAPI

from app.settings import TestConfig, DevConfig


def get_config():
    if os.getenv("ENV") == "test":
        return TestConfig()
    return DevConfig()


COLOR_RESET = "\033[0m"
COLOR_LEVELS = {
    "INFO":     ("\033[97m", "\033[97m"),  # белый
    "WARNING":  ("\033[93m", "\033[93m"),  # жёлтый
    "ERROR":    ("\033[91m", "\033[91m"),  # красный
    "CRITICAL": ("\033[91m", "\033[91m"),  # красный
    "DEBUG":    ("\033[90m", "\033[90m"),  # серый
}

class ColoredFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        level_color, message_color = COLOR_LEVELS.get(record.levelname, ("", ""))
        record.levelname = f"{level_color}{record.levelname}{COLOR_RESET}"
        record.msg = f"{message_color}{record.getMessage()}{COLOR_RESET}"
        formatted = super().format(record)
        return formatted

def setup_logger(level) -> logging.Logger:
    logger = logging.getLogger("build-system")
    logger.setLevel(level)
    handler = logging.StreamHandler()
    formatter = ColoredFormatter(fmt="%(levelname)s %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.propagate = False
    return logger

def load_tasks(app: FastAPI, path) -> None:
    try:
        with open(path, "r") as f:
            tasks_data = yaml.safe_load(f)
    except FileNotFoundError:
        raise Warning(f"File: {path} is not found.")
    raw_tasks = tasks_data.get("tasks", None)
    if not raw_tasks:
        raise Warning(f"File: {path} is empty.")
    tasks = {raw_task["name"]: raw_task["dependencies"] for raw_task in raw_tasks}
    app.state.tasks_raw = tasks   # type: ignore[attr-defined]

def load_builds(app: FastAPI, path: str) -> None:
    try:
        with open(path, "r") as f:
            builds_data = yaml.safe_load(f)
    except FileNotFoundError:
        raise Warning(f"File: {path} is not found.")
    raw_builds = builds_data.get("builds", [])
    if not raw_builds:
        raise Warning(f"File: {path} is empty.")
    builds = {raw_build["name"]: raw_build["tasks"] for raw_build in raw_builds}
    app.state.builds_raw = builds    # type: ignore[attr-defined]

@asynccontextmanager
async def lifespan(app: FastAPI):
    config = get_config()
    setup_logger(config.LOG_LEVEL)
    load_tasks(app, config.TASKS_FILE)
    load_builds(app, config.BUILDS_FILE)
    yield
