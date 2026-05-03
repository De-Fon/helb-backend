import pytest


class TestCreateApplication:
    """Tests for POST /applications"""

    def test_create_success(self, client, student_headers):
        """Valid application should be created"""
        response = client.post("/applications", json={
            "student_name":     "De Fon Kamau",
            "national_id":      "12345678",
            "course":           "Computer Science",
            "institution":      "University of Nairobi",
            "amount_requested": 50000
        }, headers=student_headers)

        assert response.status_code == 201
        data = response.json()["application"]
        assert data["student_name"] == "De Fon Kamau"
        assert data["status"] == "pending"
        assert "id" in data
        assert "submitted_at" in data

    def test_create_without_auth(self, client):
        """Unauthenticated request should return 401"""
        response = client.post("/applications", json={
            "student_name":     "De Fon",
            "national_id":      "12345678",
            "course":           "CS",
            "institution":      "UoN",
            "amount_requested": 50000
        })
        assert response.status_code == 401

    def test_create_below_minimum_amount(self, client, student_headers):
        """Amount below 5000 should return 400"""
        response = client.post("/applications", json={
            "student_name":     "De Fon",
            "national_id":      "12345678",
            "course":           "CS",
            "institution":      "UoN",
            "amount_requested": 1000    # below minimum
        }, headers=student_headers)
        assert response.status_code == 400
        assert "5,000" in response.json()["message"]

    def test_create_negative_amount(self, client, student_headers):
        """Negative amount should be rejected by Pydantic"""
        response = client.post("/applications", json={
            "student_name":     "De Fon",
            "national_id":      "12345678",
            "course":           "CS",
            "institution":      "UoN",
            "amount_requested": -500
        }, headers=student_headers)
        assert response.status_code == 422

    def test_create_duplicate_national_id(self, client, student_headers, sample_application):
        """Duplicate national ID should return 409"""
        response = client.post("/applications", json={
            "student_name":     "Someone Else",
            "national_id":      "11223344",    # same as sample_application
            "course":           "Law",
            "institution":      "KU",
            "amount_requested": 40000
        }, headers=student_headers)
        assert response.status_code == 409

    def test_create_missing_field(self, client, student_headers):
        """Missing required field should return 422"""
        response = client.post("/applications", json={
            "student_name": "De Fon",
            "national_id":  "12345678"
            # course, institution, amount_requested missing
        }, headers=student_headers)
        assert response.status_code == 422


class TestGetApplications:
    """Tests for GET /applications and GET /applications/{id}"""

    def test_get_all(self, client, student_headers, sample_application):
        """Should return list of applications"""
        response = client.get("/applications", headers=student_headers)
        assert response.status_code == 200
        assert "applications" in response.json()
        assert response.json()["total"] >= 1

    def test_get_all_filter_by_status(self, client, student_headers, sample_application):
        """Filter by status should work"""
        response = client.get(
            "/applications?status=pending",
            headers=student_headers
        )
        assert response.status_code == 200
        for app in response.json()["applications"]:
            assert app["status"] == "pending"

    def test_get_one_success(self, client, student_headers, sample_application):
        """Valid ID should return the application"""
        app_id = sample_application["id"]
        response = client.get(f"/applications/{app_id}", headers=student_headers)
        assert response.status_code == 200
        assert response.json()["application"]["id"] == app_id

    def test_get_one_not_found(self, client, student_headers):
        """Non-existent ID should return 404"""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/applications/{fake_id}", headers=student_headers)
        assert response.status_code == 404

    def test_get_one_invalid_uuid(self, client, student_headers):
        """Malformed ID should return 400"""
        response = client.get("/applications/not-a-uuid", headers=student_headers)
        assert response.status_code == 400

    def test_get_without_auth(self, client):
        """No token should return 401"""
        response = client.get("/applications")
        assert response.status_code == 401


class TestUpdateApplication:
    """Tests for PUT /applications/{id}"""

    def test_update_success(self, client, admin_headers, sample_application):
        """Valid update should succeed"""
        app_id = sample_application["id"]
        response = client.put(f"/applications/{app_id}", json={
            "amount_requested": 45000
        }, headers=admin_headers)
        assert response.status_code == 200
        assert response.json()["application"]["amount_requested"] == 45000

    def test_update_no_fields(self, client, admin_headers, sample_application):
        """Empty update body should return 400"""
        app_id = sample_application["id"]
        response = client.put(
            f"/applications/{app_id}",
            json={},
            headers=admin_headers
        )
        assert response.status_code == 400

    def test_student_cannot_update(self, client, student_headers, sample_application):
        """Students should not be able to update — 403"""
        app_id = sample_application["id"]
        response = client.put(f"/applications/{app_id}", json={
            "amount_requested": 45000
        }, headers=student_headers)
        assert response.status_code == 403


class TestStatusUpdate:
    """Tests for PATCH /applications/{id}/status"""

    def test_status_update_success(self, client, admin_headers, sample_application):
        """Valid status change should succeed"""
        app_id = sample_application["id"]
        response = client.patch(f"/applications/{app_id}/status", json={
            "status": "under_review"
        }, headers=admin_headers)
        assert response.status_code == 200
        assert response.json()["application"]["status"] == "under_review"

    def test_status_same_value(self, client, admin_headers, sample_application):
        """Setting same status should return 400"""
        app_id = sample_application["id"]
        response = client.patch(f"/applications/{app_id}/status", json={
            "status": "pending"    # already pending
        }, headers=admin_headers)
        assert response.status_code == 400

    def test_status_invalid_value(self, client, admin_headers, sample_application):
        """Invalid status value should return 422"""
        app_id = sample_application["id"]
        response = client.patch(f"/applications/{app_id}/status", json={
            "status": "flying"    # not a valid status
        }, headers=admin_headers)
        assert response.status_code == 422

    def test_student_cannot_update_status(self, client, student_headers, sample_application):
        """Students cannot change status — 403"""
        app_id = sample_application["id"]
        response = client.patch(f"/applications/{app_id}/status", json={
            "status": "approved"
        }, headers=student_headers)
        assert response.status_code == 403


class TestDeleteApplication:
    """Tests for DELETE /applications/{id}"""

    def test_delete_success(self, client, admin_headers, sample_application):
        """Admin should be able to delete a pending application"""
        app_id = sample_application["id"]
        response = client.delete(f"/applications/{app_id}", headers=admin_headers)
        assert response.status_code == 200
        assert "deleted_application" in response.json()

        # Verify it's actually gone
        verify = client.get(f"/applications/{app_id}", headers=admin_headers)
        assert verify.status_code == 404

    def test_student_cannot_delete(self, client, student_headers, sample_application):
        """Students cannot delete — 403"""
        app_id = sample_application["id"]
        response = client.delete(f"/applications/{app_id}", headers=student_headers)
        assert response.status_code == 403

    def test_delete_not_found(self, client, admin_headers):
        """Deleting non-existent application should return 404"""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.delete(f"/applications/{fake_id}", headers=admin_headers)
        assert response.status_code == 404