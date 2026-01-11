import os
import pytest
import importlib.util
from pathlib import Path


def load_app_module():
    root = Path(__file__).resolve().parent.parent
    spec = importlib.util.spec_from_file_location("app", str(root / "app.py"))
    app_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(app_module)
    return app_module


@pytest.fixture
def client(tmp_path):
    app_module = load_app_module()
    db_file = tmp_path / "test_posts.db"
    app_module.DB_PATH = str(db_file)
    app_module.init_db()
    app_module.app.testing = True
    with app_module.app.test_client() as client:
        yield client


def test_create_and_list(client):
    # create a post
    resp = client.post("/create", data={"title": "t", "body": "b"}, follow_redirects=True)
    assert resp.status_code == 200
    assert b"t" in resp.data


def test_edit_and_delete(client):
    # create
    client.post("/create", data={"title": "old", "body": "body"}, follow_redirects=True)
    # get list to find id
    resp = client.get("/")
    assert b"old" in resp.data
    # edit: find /edit page should work
    # For simplicity assume id 1
    resp = client.post("/update/1", data={"title": "new", "body": "newbody"}, follow_redirects=True)
    assert resp.status_code == 200
    assert b"<h2>new</h2>" in resp.data
    # delete
    resp = client.post("/delete/1", follow_redirects=True)
    assert resp.status_code == 200
    assert b"<h2>new</h2>" not in resp.data
