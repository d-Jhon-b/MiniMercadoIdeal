from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect


def _auth_headers(client: TestClient) -> tuple[str, dict[str, str]]:
    client.post(
        "/auth/register",
        json={"email": "gestor@minimercado.com", "senha": "SenhaGestor123"},
    )
    resp = client.post(
        "/auth/login",
        json={"email": "gestor@minimercado.com", "senha": "SenhaGestor123"},
    )
    token = resp.json()["access_token"]
    return token, {"Authorization": f"Bearer {token}"}


def test_product_crud_checkout_dashboard_and_notifications(client: TestClient) -> None:
    _token, headers = _auth_headers(client)
    soon = (date.today() + timedelta(days=2)).isoformat()

    # 1. Create product
    create_resp = client.post(
        "/produtos",
        json={
            "nome": "Leite Integral 1L",
            "categoria": "Laticínios",
            "preco": 6.50,
            "quantidade": 12,
            "quantidade_minima": 10,
            "validade": soon,
            "descricao": "Leite integral UHT",
            "numero_nf": "NF-1001",
            "fornecedor": "Fazenda Ideal",
        },
        headers=headers,
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    produto_id = created["id"]
    assert created["estoque"]["quantidade"] == 12
    assert created["baixo_estoque"] is False
    assert created["expirando_em_breve"] is True

    # 2. Duplicate product name rejected
    dup_resp = client.post(
        "/produtos",
        json={
            "nome": "leite integral 1l",
            "categoria": "Laticínios",
            "preco": 6.50,
            "quantidade": 5,
            "quantidade_minima": 2,
            "validade": soon,
        },
        headers=headers,
    )
    assert dup_resp.status_code == 409

    # 3. Search and list
    list_resp = client.get("/produtos", headers=headers)
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    search_resp = client.get("/produtos/buscar", params={"nome": "leite"}, headers=headers)
    assert search_resp.status_code == 200
    assert len(search_resp.json()) == 1

    # 4. Atomic checkout reduces stock and rejects excessive quantity
    bad_checkout = client.post(
        "/produtos/checkout",
        json={"itens": [{"produto_id": produto_id, "quantidade": 50}]},
        headers=headers,
    )
    assert bad_checkout.status_code == 400

    ok_checkout = client.post(
        "/produtos/checkout",
        json={"itens": [{"produto_id": produto_id, "quantidade": 5}]},
        headers=headers,
    )
    assert ok_checkout.status_code == 200
    updated_item = ok_checkout.json()["produtos_atualizados"][0]
    assert updated_item["estoque"]["quantidade"] == 7
    assert updated_item["baixo_estoque"] is True

    # 5. Dashboard stats reflect real DB values
    stats_resp = client.get("/dashboard/stats", headers=headers)
    assert stats_resp.status_code == 200
    stats = stats_resp.json()
    assert stats["total_produtos"] == 1
    assert stats["produtos_baixo_estoque"] == 1
    assert stats["saida_produtos"] == 5
    assert len(stats["atividades_recentes"]) >= 2

    # 6. Notifications detect low stock & near expiry, and persist read state
    notif_resp = client.get("/notificacoes", headers=headers)
    assert notif_resp.status_code == 200
    notif_data = notif_resp.json()
    assert notif_data["total_nao_lidas"] == 2

    first_id = notif_data["notificacoes"][0]["id"]
    mark_resp = client.post(f"/notificacoes/{first_id}/lida", headers=headers)
    assert mark_resp.status_code == 200

    notif_after = client.get("/notificacoes", headers=headers).json()
    assert notif_after["total_nao_lidas"] == 1

    mark_all = client.post("/notificacoes/marcar-todas-lidas", headers=headers)
    assert mark_all.status_code == 200
    assert mark_all.json()["marcadas"] == 1
    assert client.get("/notificacoes", headers=headers).json()["total_nao_lidas"] == 0

    # 7. Update & Delete
    upd_resp = client.put(
        f"/produtos/{produto_id}",
        json={"preco": 7.25, "quantidade": 30},
        headers=headers,
    )
    assert upd_resp.status_code == 200
    assert upd_resp.json()["estoque"]["quantidade"] == 30

    del_resp = client.delete(f"/produtos/{produto_id}", headers=headers)
    assert del_resp.status_code == 200
    assert client.get("/produtos", headers=headers).json() == []


def test_pdf_upload_rejects_non_pdf_and_imap_disabled_returns_400(client: TestClient) -> None:
    _token, headers = _auth_headers(client)

    upload_resp = client.post(
        "/produtos/importar-pdf",
        files={"arquivo": ("malicioso.txt", b"not-a-pdf", "text/plain")},
        headers=headers,
    )
    assert upload_resp.status_code == 422

    imap_resp = client.post("/produtos/coletar-emails", headers=headers)
    assert imap_resp.status_code == 400


def test_websockets_require_valid_jwt_and_return_real_stats(client: TestClient) -> None:
    token, _headers = _auth_headers(client)

    # Unauthenticated WS must be rejected
    with pytest.raises(WebSocketDisconnect), client.websocket_connect("/ws/dashboard"):
        pass

    # Authenticated WS connects and streams real dashboard stats
    with client.websocket_connect(f"/ws/dashboard?token={token}") as ws:
        msg = ws.receive_json()
        assert msg["type"] == "DASHBOARD_STATS_UPDATE"
        assert msg["data"]["total_produtos"] == 0
        ws.send_text("ping")
        assert ws.receive_json() == {"type": "PONG"}

    with client.websocket_connect(f"/ws/notifications?token={token}") as ws:
        msg = ws.receive_json()
        assert msg["type"] == "NOTIFICATION_STATS_UPDATE"
        assert msg["unreadCount"] == 0
