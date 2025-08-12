
class DependencyError(Exception): ...

class TaskNotFoundError(DependencyError):
    def __init__(self, task_name: str):
        super().__init__(f"Task '{task_name}' not found.")

class BuildNotFoundError(DependencyError):
    def __init__(self, build_name: str):
        super().__init__(f"Build '{build_name}' not found.")

class CyclicDependencyError(DependencyError):
    def __init__(self, cycle_path: list[str]):
        path = " → ".join(cycle_path)
        super().__init__(f"Cycle in dependencies detected: {path}")
