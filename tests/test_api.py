from datetime import date


from app.seed import USERS


def _password(login: str) -> str:
    return next(password for l, password, _ in USERS if l == login)


async def test_login(client):
    response = await client.post(
        "/auth/login", json={"login": "ivan", "password": _password("ivan")}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


async def test_login_wrong_password(client):
    response = await client.post("/auth/login", json={"login": "ivan", "password": "bad"})
    assert response.status_code == 401


async def test_rooms_require_auth(client):
    response = await client.get("/rooms")
    assert response.status_code == 401


async def test_list_rooms(client, auth_headers):
    response = await client.get("/rooms", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 3


async def test_availability(client, auth_headers):
    response = await client.get(
        "/availability",
        params={"date": "2026-06-15"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data[0]["slots"][0]["is_available"] is True


async def test_booking_flow(client, auth_headers, admin_headers):
    booking_date = "2026-07-01"

    create = await client.post(
        "/bookings",
        headers=auth_headers,
        json={"room_id": 1, "slot_id": 1, "booking_date": booking_date},
    )
    assert create.status_code == 201
    booking_id = create.json()["id"]

    duplicate = await client.post(
        "/bookings",
        headers=auth_headers,
        json={"room_id": 1, "slot_id": 1, "booking_date": booking_date},
    )
    assert duplicate.status_code == 409

    availability = await client.get(
        "/availability",
        params={"date": booking_date},
        headers=auth_headers,
    )
    slot = availability.json()[0]["slots"][0]
    assert slot["is_available"] is False

    maria_login = await client.post(
        "/auth/login", json={"login": "maria", "password": _password("maria")}
    )
    maria_headers = {"Authorization": f"Bearer {maria_login.json()['access_token']}"}

    forbidden = await client.delete(f"/bookings/{booking_id}", headers=maria_headers)
    assert forbidden.status_code == 403

    admin_cancel = await client.delete(f"/bookings/{booking_id}", headers=admin_headers)
    assert admin_cancel.status_code == 204

    my_bookings = await client.get("/bookings/me", headers=auth_headers)
    assert my_bookings.status_code == 200
