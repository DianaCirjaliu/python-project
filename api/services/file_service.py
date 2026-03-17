from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy import func
from sqlalchemy.orm import Session

from db.models import FileContentRecord, FileRecord


class FileService:
    # root directory for all the files that will be uploaded when u call this service
    def __init__(self, base_dir: Path | str = "files") -> None:
        self.base_dir = Path(base_dir)

    def get_upload_dir(self, user_id: int) -> Path:
        """Return the upload directory for a given user (without creating it)."""
        return self.base_dir / str(user_id)

    async def store(self, file: UploadFile, user_id: int) -> dict:
        """Store an uploaded file on disk under files/{user_id}/ and return metadata."""
        original_name = Path(file.filename or "").name
        ext = Path(original_name).suffix

        random_name = f"{uuid4().hex}{ext}"

        # create a folder for every user if the user uploads a file
        user_dir = self.get_upload_dir(user_id)
        user_dir.mkdir(parents=True, exist_ok=True)
        dest = user_dir / random_name

        content = await file.read()
        dest.write_bytes(content)

        return {
            "filename": original_name,
            "stored_filename": random_name,
            "content_type": file.content_type or "application/octet-stream",
            "size": len(content),
            "path": str(dest),
            "raw_bytes": content,
        }

    # get_user_upload_path(user_id:int, file_name:str)
    def get_user_upload_path(self, user_id: int, file_name: str):
        return self.get_upload_dir(user_id) / file_name

    async def store_and_record(
        self, *, file: UploadFile, user_id: int, db: Session
    ) -> FileRecord:
        """Store file on disk and create a FileRecord in the database."""
        stored = await self.store(file=file, user_id=user_id)

        record = FileRecord(
            original_name=stored["filename"],
            random_name=stored["stored_filename"],
            content_type=stored["content_type"],
            size=stored["size"],
            path=stored["path"],
            user_id=user_id,
        )

        db.add(record)
        db.commit()
        db.refresh(record)

        # store file content as tsvector in db

        # take the brute bites of the file
        raw_byes = stored.get("raw_bytes", b"")
        try:
            # try to decode them into the standard
            # error ignore means skipping the bytes that cant be decoded
            text_content = raw_byes.decode("utf-8", errors="ignore")

            # chunk the text content
            # chunks = chunk_by_char(text_content, chunk_size=150, chunk_overlap=20)
            # embeddings = embed(chunks)

        except Exception:
            text_content = ""

        # create a record in the search table
        if text_content:
            content_record = FileContentRecord(
                id=record.id,
                # transform text
                content_tsv=func.to_tsvector("english", text_content),
            )
            db.add(content_record)
        db.commit()
        db.refresh(record)

        return record

    def search_content(
        self, query: str, user_id: int, db: Session, limit: int = 20, offset: int = 0
    ) -> list[dict]:
        q = (query or "").strip()
        if not q:
            return []

        tsquery = func.websearch_to_tsquery("english", q)
        rank = func.ts_rank_cs(FileContentRecord.content_tsv, tsquery).label("rank")

        rows = (
            db.query(FileRecord, rank)
            .join(FileContentRecord, FileContentRecord.id == FileRecord.id)
            .filter(FileRecord.user_id == user_id)
            .order_by(rank.desc(), FileRecord.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )

        results: list[dict] = []
        for file_record, file_rank in rows:
            results.append(
                {
                    "rank": float(file_rank or 0.0),
                    "file": {
                        "original_name": file_record.original_name,
                        "random_name": file_record.random_name,
                        "content_type": file_record.content_type,
                        "size": file_record.size,
                        "user_id": file_record.user_id,
                        "created_at": file_record.created_at,
                        "path": file_record.path,
                    },
                }
            )


# dependency injection - returns instance of the class
def get_file_service() -> FileService:
    """FastAPI dependency to provide a FileService instance."""
    return FileService()
