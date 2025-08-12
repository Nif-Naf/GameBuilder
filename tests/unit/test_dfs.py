import pytest

from app.services.errors import BuildNotFoundError, CyclicDependencyError, TaskNotFoundError
from app.services.sorted_service import DepthFirstSearcher

def test_dfs_order():
    builds = {"my_build": ["C"]}
    tasks = {"A": [], "B": ["A"], "C": ["B"]}
    dfs = DepthFirstSearcher("my_build", builds, tasks)
    assert dfs.run() == ["A", "B", "C"]


def test_failed_with_build_not_found():
    builds = {"my_build": ["C"]}
    tasks = {"A": [], "B": ["A"], "C": ["B"]}
    with pytest.raises(BuildNotFoundError):
        DepthFirstSearcher("some_build", builds, tasks)

def test_failed_with_cyclic_dep_error():
    builds = {"my_build": ["C"]}
    tasks = {"A": ["C"], "B": ["A"], "C": ["A"]}
    dfs = DepthFirstSearcher("my_build", builds, tasks)
    with pytest.raises(CyclicDependencyError):
        dfs.run()

def test_failed_with_task_not_found():
    builds = {"my_build": ["Q"]}
    tasks = {"A": [], "B": ["A"], "C": ["B"]}
    dfs = DepthFirstSearcher("my_build", builds, tasks)
    with pytest.raises(TaskNotFoundError):
        dfs.run()
