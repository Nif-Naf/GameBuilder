import logging

import pytest
from starlette.status import (
    HTTP_200_OK,
    HTTP_404_NOT_FOUND,
    HTTP_422_UNPROCESSABLE_ENTITY,
)

logger = logging.getLogger("build-system")

@pytest.mark.parametrize(
    ("request_body", "expected_tasks"),
    [
        ({"build_name": "simple_tests"}, ["setup_system"]),
        ({"build_name": "make_tests"}, ["setup_system", "compile_exe", "create_dir", "pack_build"]),
    ]
)
def test_get_success_tasks(request_body, expected_tasks, client):
    response = client.post("api/v1/tasks", json=request_body)
    assert response.status_code == HTTP_200_OK
    data = response.json()
    logger.debug(f"Test response: {data}")
    assert data["tasks"] == expected_tasks

def test_failed_get_tasks_validation_error(client):
    response = client.post("api/v1/tasks", json={"build_name": "a"})
    assert response.status_code == HTTP_422_UNPROCESSABLE_ENTITY

def test_failed_get_tasks_build_not_found(client):
    response = client.post("api/v1/tasks", json={"build_name": "some_tests"})
    assert response.status_code == HTTP_404_NOT_FOUND

def test_failed_get_tasks_task_not_found(client):
    response = client.post("api/v1/tasks", json={"build_name": "bad_build"})
    assert response.status_code == HTTP_404_NOT_FOUND

def test_failed_get_tasks_task_cycle_dep(client):
    response = client.post("api/v1/tasks", json={"build_name": "bad_build_second"})
    assert response.status_code == HTTP_404_NOT_FOUND