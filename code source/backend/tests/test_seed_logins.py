"""Every login the seeder prints must work on the data it just created."""

import re

from scripts.seed import seed_admin_data as seeder


def test_printed_logins_work(app, monkeypatch, capsys):
    monkeypatch.setattr(seeder, "create_app", lambda _config_name: app)
    seeder.seed_data()
    printed = re.findall(r"^\s+(\w+): (\S+) / (\S+)$", capsys.readouterr().out, re.M)
    assert [role for role, _, _ in printed] == ["Admin", "Professor", "Student"]

    client = app.test_client()
    for role, email, password in printed:
        response = client.post("/api/v1/auth/login",
                               json={"email": email, "password": password})
        assert response.status_code == 200, f"{role}: {email}"
        assert response.get_json()["role"] == role.lower()
