import logging

from app.services.errors import (
    BuildNotFoundError,
    TaskNotFoundError,
    CyclicDependencyError,
)

logger = logging.getLogger("build-system")

class DepthFirstSearcher:
    def __init__(
            self,
            build_name: str,
            builds: dict[str, list[str]],
            tasks: dict[str, list[str]],
    ):
        self._build_tasks = builds.get(build_name)
        if not self._build_tasks:
            raise BuildNotFoundError(build_name)

        self._tasks = tasks
        self._resolved: list[str] = []
        self._visited: set[str] = set()
        self._visiting: set[str] = set()

    def run(self) -> list[str]:
        for task_name in self._build_tasks:
            logger.debug(f"Task name in work: {task_name}")
            self._dfs(task_name=task_name, path=[])
        return self._resolved

    def _dfs(self, task_name: str, path: list[str]):
        if task_name in self._resolved:
            return None

        if task_name in self._visiting:
            raise CyclicDependencyError(path + [task_name])

        if task_name not in self._tasks.keys():
            raise TaskNotFoundError(task_name)

        self._visiting.add(task_name)

        for dependency in self._tasks[task_name]:
            self._dfs(dependency, path + [task_name])

        self._visiting.remove(task_name)
        self._resolved.append(task_name)
