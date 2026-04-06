"""Integration tests for API endpoints."""

from fastapi.testclient import TestClient


class TestHealthEndpoint:
    def test_health_returns_200(self, client: TestClient):
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_returns_ok_status(self, client: TestClient):
        response = client.get("/health")
        data = response.json()
        assert data["status"] == "ok"


class TestDatasetsListEndpoint:
    def test_get_all_datasets(self, client: TestClient):
        response = client.get("/api/v1/datasets")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert isinstance(data["data"], list)
        assert data["count"] == len(data["data"])
        assert data["count"] > 0

    def test_search_by_keyword(self, client: TestClient):
        response = client.get("/api/v1/datasets?q=人口")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["count"] > 0
        for dataset in data["data"]:
            text = dataset["title"] + dataset["description"]
            assert "人口" in text

    def test_filter_by_format_csv(self, client: TestClient):
        response = client.get("/api/v1/datasets?format=csv")
        assert response.status_code == 200
        data = response.json()
        assert data["count"] > 0
        for dataset in data["data"]:
            assert dataset["format"] == "csv"

    def test_filter_by_tag(self, client: TestClient):
        response = client.get("/api/v1/datasets?tags=統計")
        assert response.status_code == 200
        data = response.json()
        assert data["count"] > 0
        for dataset in data["data"]:
            assert "統計" in dataset["tags"]

    def test_no_match_returns_empty_list(self, client: TestClient):
        response = client.get("/api/v1/datasets?q=存在しないキーワード12345")
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 0
        assert data["data"] == []


class TestDatasetDetailEndpoint:
    def test_get_existing_dataset(self, client: TestClient):
        response = client.get("/api/v1/datasets/dataset-001")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == "dataset-001"

    def test_get_nonexistent_dataset_returns_404(self, client: TestClient):
        response = client.get("/api/v1/datasets/nonexistent-id-9999")
        assert response.status_code == 404


class TestIndexEndpoint:
    def test_index_returns_200(self, client: TestClient):
        response = client.get("/")
        assert response.status_code == 200

    def test_index_returns_html(self, client: TestClient):
        response = client.get("/")
        assert "text/html" in response.headers["content-type"]

    def test_index_contains_catalog_title(self, client: TestClient):
        response = client.get("/")
        assert "Open Data" in response.text or "オープンデータ" in response.text

    def test_index_search_by_keyword(self, client: TestClient):
        response = client.get("/?q=人口")
        assert response.status_code == 200
        assert "人口" in response.text
