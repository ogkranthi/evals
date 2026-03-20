"""Dataset CRUD API routes."""

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import Dataset
from ..schemas import DatasetOut, DatasetPreview
from ..services.dataset_service import save_uploaded_file, parse_dataset, delete_dataset_file

router = APIRouter(prefix="/api/datasets", tags=["datasets"])


@router.post("", response_model=DatasetOut)
async def upload_dataset(
    file: UploadFile = File(...),
    name: str = Form(...),
    description: str = Form(""),
    industry: str = Form("general"),
    db: AsyncSession = Depends(get_db),
):
    """Upload a dataset file (JSONL, CSV, or JSON)."""
    if not file.filename:
        raise HTTPException(400, "No file provided")

    file_path, original_name = await save_uploaded_file(file)

    try:
        row_count, fields, _ = parse_dataset(file_path)
    except Exception as e:
        delete_dataset_file(file_path)
        raise HTTPException(400, f"Failed to parse file: {e}")

    dataset = Dataset(
        name=name,
        description=description,
        industry=industry,
        file_path=file_path,
        file_name=original_name,
        row_count=row_count,
        fields=fields,
    )
    db.add(dataset)
    await db.commit()
    await db.refresh(dataset)
    return dataset


@router.get("", response_model=list[DatasetOut])
async def list_datasets(db: AsyncSession = Depends(get_db)):
    """List all uploaded datasets."""
    result = await db.execute(select(Dataset).order_by(Dataset.created_at.desc()))
    return result.scalars().all()


@router.get("/{dataset_id}", response_model=DatasetPreview)
async def get_dataset(dataset_id: int, db: AsyncSession = Depends(get_db)):
    """Get dataset details with sample rows."""
    result = await db.execute(select(Dataset).where(Dataset.id == dataset_id))
    dataset = result.scalar_one_or_none()
    if not dataset:
        raise HTTPException(404, "Dataset not found")

    _, _, sample_rows = parse_dataset(dataset.file_path)

    return DatasetPreview(
        id=dataset.id,
        name=dataset.name,
        description=dataset.description,
        industry=dataset.industry,
        file_name=dataset.file_name,
        row_count=dataset.row_count,
        fields=dataset.fields,
        created_at=dataset.created_at,
        sample_rows=sample_rows,
    )


@router.delete("/{dataset_id}")
async def delete_dataset(dataset_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a dataset."""
    result = await db.execute(select(Dataset).where(Dataset.id == dataset_id))
    dataset = result.scalar_one_or_none()
    if not dataset:
        raise HTTPException(404, "Dataset not found")

    delete_dataset_file(dataset.file_path)
    await db.delete(dataset)
    await db.commit()
    return {"message": "Dataset deleted"}
