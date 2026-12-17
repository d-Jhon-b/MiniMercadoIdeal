from fastapi.testclient import TestClient


def _register_and_login(client: TestClient, email: str, senha: str) -> tuple[dict, dict[str, str]]:
    reg = client.post("/auth/register", json={"email": email, "senha": senha})
    assert reg.status_code == 201
    login = client.post("/auth/login", json={"email": email, "senha": senha})
    assert login.status_code == 200
    data = login.json()
    return data, {"Authorization": f"Bearer {data['access_token']}"}


def test_first_user_becomes_admin_and_second_becomes_operador(client: TestClient) -> None:
    admin_data, admin_headers = _register_and_login(client, "admin@ideal.com", "AdminSegura123")
    op_data, op_headers = _register_and_login(client, "operador@ideal.com", "Operador123")

    assert admin_data["usuario"]["role"] == "admin"
    assert "senha_hash" not in admin_data["usuario"]
    assert op_data["usuario"]["role"] == "operador"

    me_admin = client.get("/auth/me", headers=admin_headers)
    assert me_admin.status_code == 200
    assert me_admin.json()["email"] == "admin@ideal.com"

    me_op = client.get("/auth/me", headers=op_headers)
    assert me_op.status_code == 200
    assert me_op.json()["role"] == "operador"


def test_users_routes_require_authentication(client: TestClient) -> None:
    assert client.get("/usuarios").status_code == 401
    assert client.put("/usuarios/1", json={"email": "x@x.com"}).status_code == 401
    assert client.delete("/usuarios/1").status_code == 401


def test_rbac_and_ownership_enforcement(client: TestClient) -> None:
    admin_data, admin_headers = _register_and_login(client, "admin@ideal.com", "AdminSegura123")
    op_data, op_headers = _register_and_login(client, "op@ideal.com", "Operador123")
    admin_id = admin_data["usuario"]["id"]
    op_id = op_data["usuario"]["id"]

    # Operador cannot list all users
    assert client.get("/usuarios", headers=op_headers).status_code == 403

    # Admin can list all users without password hashes
    users_resp = client.get("/usuarios", headers=admin_headers)
    assert users_resp.status_code == 200
    users = users_resp.json()
    assert len(users) == 2
    assert all("senha_hash" not in u and "senha" not in u for u in users)

    # Operador cannot update another user's account
    assert (
        client.put(
            f"/usuarios/{admin_id}",
            json={"email": "hacked@ideal.com"},
            headers=op_headers,
        ).status_code
        == 403
    )

    # Operador cannot escalate own role
    assert (
        client.put(
            f"/usuarios/{op_id}",
            json={"role": "admin"},
            headers=op_headers,
        ).status_code
        == 403
    )

    # Operador can update own email
    self_upd = client.put(
        f"/usuarios/{op_id}",
        json={"email": "op.novo@ideal.com"},
        headers=op_headers,
    )
    assert self_upd.status_code == 200
    assert self_upd.json()["email"] == "op.novo@ideal.com"

    # Admin can delete operador
    del_resp = client.delete(f"/usuarios/{op_id}", headers=admin_headers)
    assert del_resp.status_code == 200


def test_login_rejects_wrong_password_and_duplicate_email(client: TestClient) -> None:
    _register_and_login(client, "user@ideal.com", "SenhaValida123")

    dup = client.post("/auth/register", json={"email": "USER@ideal.com", "senha": "OutraSenha123"})
    assert dup.status_code == 409

    bad_login = client.post("/auth/login", json={"email": "user@ideal.com", "senha": "errada"})
    assert bad_login.status_code == 401
