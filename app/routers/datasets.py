"""Dataset API endpoints."""

from fastapi import APIRouter, HTTPException, Query
from services.catalog import find_by_id, search_datasets

router = APIRouter(prefix="/api/v1", tags=["datasets"])

# In-memory store — populated by main.py at startup
_dataset_store: list[dict] = []


def set_store(datasets: list[dict]) -> None:
    """Inject the loaded metadata into this router's store."""
    global _dataset_store
    _dataset_store = datasets


@router.get("/datasets")
async def list_datasets(
    q: str | None = Query(default=None, description="タイトル・説明文の部分一致検索"),
    tags: list[str] | None = Query(default=None, description="タグの AND フィルタ"),
    format: str | None = Query(
        default=None, description="ファイル形式フィルタ (csv, xlsx, json)"
    ),
) -> dict:
    """全データセットを返す。クエリパラメータでフィルタリング可能。"""
    results = search_datasets(_dataset_store, query=q, tags=tags, format=format)
    return {"status": "success", "count": len(results), "data": results}


@router.get("/datasets/{dataset_id}")
async def get_dataset(dataset_id: str) -> dict:
    """指定 ID のデータセット詳細を返す。"""
    dataset = find_by_id(_dataset_store, dataset_id)
    if dataset is None:
        raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' not found")
    return dataset
