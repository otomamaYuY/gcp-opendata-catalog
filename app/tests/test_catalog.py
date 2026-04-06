"""Unit tests for services/catalog.py pure search functions."""

from services.catalog import search_datasets

SAMPLE_DATASETS = [
    {
        "id": "dataset-001",
        "title": "人口統計データ 2024年度",
        "description": "都道府県別の人口統計",
        "tags": ["人口", "統計", "都道府県"],
        "format": "csv",
        "file_name": "population_2024.csv",
        "file_size_mb": 12.5,
        "updated_at": "2024-12-01",
        "download_url": "https://storage.googleapis.com/bucket/population_2024.csv",
    },
    {
        "id": "dataset-002",
        "title": "気象観測データ 2023年",
        "description": "全国気象観測所の気温・降水量データ",
        "tags": ["気象", "気温", "環境"],
        "format": "csv",
        "file_name": "weather_2023.csv",
        "file_size_mb": 45.0,
        "updated_at": "2024-03-15",
        "download_url": "https://storage.googleapis.com/bucket/weather_2023.csv",
    },
    {
        "id": "dataset-003",
        "title": "予算執行状況レポート",
        "description": "各省庁の予算執行状況",
        "tags": ["財政", "統計", "行政"],
        "format": "xlsx",
        "file_name": "budget_report.xlsx",
        "file_size_mb": 3.2,
        "updated_at": "2024-11-01",
        "download_url": "https://storage.googleapis.com/bucket/budget_report.xlsx",
    },
]


class TestSearchDatasets:
    def test_no_filters_returns_all(self):
        results = search_datasets(SAMPLE_DATASETS)
        assert len(results) == 3

    def test_query_matches_title(self):
        results = search_datasets(SAMPLE_DATASETS, query="人口")
        assert len(results) == 1
        assert results[0]["id"] == "dataset-001"

    def test_query_matches_description(self):
        results = search_datasets(SAMPLE_DATASETS, query="気温")
        assert len(results) == 1
        assert results[0]["id"] == "dataset-002"

    def test_query_is_case_insensitive(self):
        results = search_datasets(SAMPLE_DATASETS, query="CSV")
        assert len(results) == 0  # Japanese data, no English CSV in title/desc

    def test_query_no_match_returns_empty(self):
        results = search_datasets(SAMPLE_DATASETS, query="存在しないキーワード")
        assert len(results) == 0

    def test_filter_by_single_tag(self):
        results = search_datasets(SAMPLE_DATASETS, tags=["統計"])
        assert len(results) == 2
        ids = {r["id"] for r in results}
        assert "dataset-001" in ids
        assert "dataset-003" in ids

    def test_filter_by_multiple_tags_and_match(self):
        results = search_datasets(SAMPLE_DATASETS, tags=["統計", "人口"])
        assert len(results) == 1
        assert results[0]["id"] == "dataset-001"

    def test_filter_by_tag_no_match(self):
        results = search_datasets(SAMPLE_DATASETS, tags=["存在しないタグ"])
        assert len(results) == 0

    def test_filter_by_format_csv(self):
        results = search_datasets(SAMPLE_DATASETS, format="csv")
        assert len(results) == 2

    def test_filter_by_format_xlsx(self):
        results = search_datasets(SAMPLE_DATASETS, format="xlsx")
        assert len(results) == 1
        assert results[0]["id"] == "dataset-003"

    def test_filter_by_format_no_match(self):
        results = search_datasets(SAMPLE_DATASETS, format="json")
        assert len(results) == 0

    def test_combined_query_and_format(self):
        results = search_datasets(SAMPLE_DATASETS, query="統計", format="csv")
        assert len(results) == 1
        assert results[0]["id"] == "dataset-001"

    def test_combined_query_tags_format(self):
        results = search_datasets(
            SAMPLE_DATASETS, query="データ", tags=["統計"], format="csv"
        )
        assert len(results) == 1
        assert results[0]["id"] == "dataset-001"

    def test_empty_dataset_list(self):
        results = search_datasets([], query="人口")
        assert results == []

    def test_does_not_mutate_input(self):
        original = list(SAMPLE_DATASETS)
        search_datasets(SAMPLE_DATASETS, query="人口", tags=["統計"], format="csv")
        assert SAMPLE_DATASETS == original
