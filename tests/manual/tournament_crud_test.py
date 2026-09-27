from app import create_app
from app.config import Config
from app.extensions import db
from app.models.core import User, CompetitionType


class TestConfig(Config):
    TESTING = True

    SECRET_KEY = "tournament-crud-test-secret"

    # IMPORTANT:
    # Use a temporary database for this test.
    # This prevents duplicate users/data in database/cricpro.db.
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"

    SESSION_COOKIE_SECURE = False
    REMEMBER_COOKIE_SECURE = False


def print_response(label, response):
    print()
    print("=" * 70)
    print(label)
    print("=" * 70)
    print("Status:", response.status_code)
    print("JSON:", response.get_json())


def assert_success(response, expected_status, label):
    print_response(label, response)

    assert response.status_code == expected_status, (
        f"{label}: expected HTTP {expected_status}, "
        f"got {response.status_code}: {response.get_json()}"
    )

    body = response.get_json()

    assert body is not None, (
        f"{label}: response did not contain JSON."
    )

    assert body.get("success") is True, (
        f"{label}: expected success=True, got: {body}"
    )

    return body


def get_csrf_token(client):
    response = client.get("/api/v1/auth/csrf")

    print_response("GET CSRF TOKEN", response)

    assert response.status_code == 200, (
        f"CSRF endpoint failed: {response.get_json()}"
    )

    body = response.get_json()

    assert body.get("success") is True, (
        f"CSRF response was not successful: {body}"
    )

    data = body.get("data") or {}

    csrf_token = data.get("csrf_token")

    assert csrf_token, (
        f"CSRF token was not returned: {body}"
    )

    assert data.get("header_name") == "X-CSRF-Token", (
        f"Unexpected CSRF header name: {body}"
    )

    return csrf_token


def login(client, username, password):
    csrf_token = get_csrf_token(client)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "identifier": username,
            "password": password,
            "remember": False,
        },
        headers={
            "X-CSRF-Token": csrf_token,
        },
    )

    body = assert_success(
        response,
        200,
        "POST /api/v1/auth/login",
    )

    data = body.get("data") or {}

    assert data.get("user") is not None, (
        f"Login response does not contain user data: {body}"
    )

    # Login normally returns a fresh CSRF token.
    # Use it for subsequent unsafe requests.
    login_csrf_token = data.get("csrf_token")

    if not login_csrf_token:
        login_csrf_token = csrf_token

    return login_csrf_token


def main():
    print()
    print("=" * 70)
    print("CRICPRO TOURNAMENT CRUD API TEST")
    print("=" * 70)

    app = create_app(TestConfig)

    with app.app_context():

        # ------------------------------------------------------------
        # Create isolated test database
        # ------------------------------------------------------------

        db.create_all()

        print()
        print("Temporary in-memory database created.")

        # ------------------------------------------------------------
        # Find or create competition type
        # ------------------------------------------------------------

        competition_type = (
            db.session.query(CompetitionType)
            .filter_by(code="TOURNAMENT")
            .first()
        )

        if competition_type is None:
            competition_type = CompetitionType(
                code="TOURNAMENT",
                name="Tournament",
                short_name="TOUR",
                description="Tournament competition type for CRUD testing.",
                display_order=100,
                is_active=True,
            )

            db.session.add(competition_type)
            db.session.commit()

        print()
        print("Competition type ready.")
        print("    ID:", competition_type.id)
        print("    Code:", competition_type.code)
        print("    Name:", competition_type.name)

        # ------------------------------------------------------------
        # Create test user
        # ------------------------------------------------------------

        user = User(
            username="tournament_crud_test_user",
            email="tournament.crud.test@example.com",
            first_name="Tournament",
            last_name="Tester",
            role="USER",
            is_active=True,
            is_verified=True,
        )

        user.set_password("TestPassword123!")

        db.session.add(user)
        db.session.commit()

        print()
        print("Test user created:")
        print("Username:", user.username)
        print("User ID:", user.id)

        # ------------------------------------------------------------
        # Test client
        # ------------------------------------------------------------

        client = app.test_client()

        # ------------------------------------------------------------
        # 1. Unauthenticated access
        # ------------------------------------------------------------

        response = client.get("/api/v1/tournaments")

        print_response(
            "1. GET /api/v1/tournaments WITHOUT AUTHENTICATION",
            response,
        )

        assert response.status_code == 401, (
            "Unauthenticated tournament list should return HTTP 401."
        )

        body = response.get_json()

        assert body is not None
        assert body.get("success") is False
        assert body.get("code") == "UNAUTHORIZED"

        print("Unauthenticated access correctly rejected.")

        # ------------------------------------------------------------
        # 2. Login
        # ------------------------------------------------------------

        csrf_token = login(
            client,
            "tournament_crud_test_user",
            "TestPassword123!",
        )

        print()
        print("Authentication successful.")

        # ------------------------------------------------------------
        # 3. GET tournament list before creation
        # ------------------------------------------------------------

        response = client.get(
            "/api/v1/tournaments"
        )

        body = assert_success(
            response,
            200,
            "3. GET /api/v1/tournaments",
        )

        data = body.get("data") or {}

        assert isinstance(
            data.get("tournaments"),
            list,
        ), (
            "Tournament list response must contain "
            "data.tournaments as a list."
        )

        print()
        print("Initial tournament list check passed.")

        # ------------------------------------------------------------
        # 4. CREATE tournament
        # ------------------------------------------------------------

        create_payload = {
            "competition_type_id": competition_type.id,
            "name": "CricPro Test Tournament",
            "short_name": "CPTT",
            "description": "Tournament created by the CRUD API test.",
            "organizer_name": "CricPro Testing",
            "country": "India",
        }

        response = client.post(
            "/api/v1/tournaments",
            json=create_payload,
            headers={
                "X-CSRF-Token": csrf_token,
            },
        )

        body = assert_success(
            response,
            201,
            "4. POST /api/v1/tournaments",
        )

        data = body.get("data") or {}

        tournament = data.get("tournament")

        assert tournament is not None, (
            f"Create response does not contain data.tournament: {body}"
        )

        tournament_id = tournament.get("id")

        assert tournament_id is not None, (
            f"Created tournament does not contain an ID: {body}"
        )

        assert tournament.get("name") == "CricPro Test Tournament"
        assert tournament.get("short_name") == "CPTT"

        print()
        print("Tournament created successfully.")
        print("Tournament ID:", tournament_id)

        # ------------------------------------------------------------
        # 5. GET single tournament
        # ------------------------------------------------------------

        response = client.get(
            f"/api/v1/tournaments/{tournament_id}"
        )

        body = assert_success(
            response,
            200,
            "5. GET /api/v1/tournaments/<tournament_id>",
        )

        data = body.get("data") or {}

        tournament = data.get("tournament")

        assert tournament is not None

        assert tournament.get("id") == tournament_id
        assert tournament.get("name") == "CricPro Test Tournament"
        assert tournament.get("short_name") == "CPTT"

        print()
        print("Tournament detail retrieval passed.")

        # ------------------------------------------------------------
        # 6. PATCH tournament
        # ------------------------------------------------------------

        patch_payload = {
            "name": "CricPro Updated Tournament",
            "short_name": "CPUT",
            "description": "Updated tournament description.",
            "organizer_name": "CricPro Updated Organizer",
            "country": "India",
        }

        # Refresh CSRF token before another state-changing request.
        csrf_token = get_csrf_token(client)

        response = client.patch(
            f"/api/v1/tournaments/{tournament_id}",
            json=patch_payload,
            headers={
                "X-CSRF-Token": csrf_token,
            },
        )

        body = assert_success(
            response,
            200,
            "6. PATCH /api/v1/tournaments/<tournament_id>",
        )

        data = body.get("data") or {}

        tournament = data.get("tournament")

        assert tournament is not None

        assert tournament.get("id") == tournament_id
        assert tournament.get("name") == "CricPro Updated Tournament"
        assert tournament.get("short_name") == "CPUT"
        assert (
            tournament.get("description")
            == "Updated tournament description."
        )

        print()
        print("Tournament update passed.")

        # ------------------------------------------------------------
        # 7. GET list after update
        # ------------------------------------------------------------

        response = client.get(
            "/api/v1/tournaments"
        )

        body = assert_success(
            response,
            200,
            "7. GET /api/v1/tournaments AFTER UPDATE",
        )

        data = body.get("data") or {}

        tournaments = data.get("tournaments")

        assert isinstance(tournaments, list)

        matching = [
            item
            for item in tournaments
            if item.get("id") == tournament_id
        ]

        assert len(matching) == 1, (
            "Updated tournament was not found in tournament list."
        )

        assert (
            matching[0].get("name")
            == "CricPro Updated Tournament"
        )

        print()
        print("Updated tournament appears in list.")

        # ------------------------------------------------------------
        # 8. DELETE tournament
        # ------------------------------------------------------------

        csrf_token = get_csrf_token(client)

        response = client.delete(
            f"/api/v1/tournaments/{tournament_id}",
            headers={
                "X-CSRF-Token": csrf_token,
            },
        )

        body = assert_success(
            response,
            200,
            "8. DELETE /api/v1/tournaments/<tournament_id>",
        )

        data = body.get("data") or {}

        tournament = data.get("tournament")

        assert tournament is not None

        assert tournament.get("id") == tournament_id

        # DELETE is a soft-delete/deactivation.
        assert tournament.get("is_active") is False, (
            f"Expected deleted tournament to be inactive: {body}"
        )

        print()
        print("Tournament soft-delete/deactivation passed.")

        # ------------------------------------------------------------
        # 9. Verify database state
        # ------------------------------------------------------------

        from app.models.core import Tournament

        deleted_tournament = (
            db.session.query(Tournament)
            .filter(Tournament.id == tournament_id)
            .first()
        )

        assert deleted_tournament is not None

        assert deleted_tournament.is_active is False

        print()
        print("Database soft-delete verification passed.")

        # ------------------------------------------------------------
        # Final result
        # ------------------------------------------------------------

        print()
        print("=" * 70)
        print("TOURNAMENT CRUD TEST PASSED")
        print("=" * 70)
        print()
        print("Verified:")
        print("  [PASS] Unauthenticated access returns 401")
        print("  [PASS] CSRF endpoint")
        print("  [PASS] User authentication")
        print("  [PASS] Tournament list")
        print("  [PASS] Tournament creation")
        print("  [PASS] Tournament detail")
        print("  [PASS] Tournament update")
        print("  [PASS] Tournament list after update")
        print("  [PASS] Tournament deletion")
        print("  [PASS] Soft-delete database state")
        print()
        print("Tournament CRUD API is working correctly.")


if __name__ == "__main__":
    main()