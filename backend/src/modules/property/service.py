"""Property service — business logic for properties and documents."""
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import ForbiddenException, NotFoundException
from src.core.logger import logger
from src.modules.property.model import Property, PropertyDocument
from src.modules.property.repository import PropertyDocumentRepository, PropertyRepository
from src.modules.property.schema import (
    CreatePropertyRequest, PropertyDocumentResponse, PropertyResponse,
    UpdatePropertyRequest, UploadDocumentRequest,
)


class PropertyService:
    """Property business logic."""

    def __init__(self, db: AsyncSession) -> None:
        self.prop_repo = PropertyRepository(db)
        self.doc_repo = PropertyDocumentRepository(db)
        self.db = db

    # ─── Properties ────────────────────────────────────────

    async def list_properties(
        self, user_id: uuid.UUID, *, page: int = 1, page_size: int = 20,
        city: str | None = None, property_type: str | None = None,
    ) -> dict:
        """List user's properties with pagination and filters."""
        items, total = await self.prop_repo.find_by_user(
            user_id, page=page, page_size=page_size,
            city=city, property_type=property_type,
        )
        total_pages = (total + page_size - 1) // page_size
        return {
            "items": [PropertyResponse.model_validate(p).model_dump() for p in items],
            "meta": {"page": page, "page_size": page_size, "total": total, "total_pages": total_pages},
        }

    async def get_property(self, property_id: uuid.UUID, user_id: uuid.UUID) -> PropertyResponse:
        """Get a single property owned by user."""
        prop = await self.prop_repo.find_by_id_and_user(property_id, user_id)
        if prop is None:
            raise NotFoundException(f"Property '{property_id}' not found")
        return PropertyResponse.model_validate(prop)

    async def create_property(self, user_id: uuid.UUID, data: CreatePropertyRequest) -> PropertyResponse:
        """Create a new property."""
        prop = Property(user_id=user_id, **data.model_dump())
        prop = await self.prop_repo.create(prop)
        logger.info("Property created", property_id=str(prop.id), user_id=str(user_id))
        return PropertyResponse.model_validate(prop)

    async def update_property(
        self, property_id: uuid.UUID, user_id: uuid.UUID, data: UpdatePropertyRequest,
    ) -> PropertyResponse:
        """Update a property owned by user."""
        prop = await self.prop_repo.find_by_id_and_user(property_id, user_id)
        if prop is None:
            raise NotFoundException(f"Property '{property_id}' not found")

        update_data = data.model_dump(exclude_unset=True)
        if update_data:
            updated = await self.prop_repo.update_by_id(property_id, update_data)
        else:
            updated = prop
        return PropertyResponse.model_validate(updated)

    async def delete_property(self, property_id: uuid.UUID, user_id: uuid.UUID) -> None:
        """Soft delete a property."""
        prop = await self.prop_repo.find_by_id_and_user(property_id, user_id)
        if prop is None:
            raise NotFoundException(f"Property '{property_id}' not found")
        await self.prop_repo.soft_delete(property_id)
        logger.info("Property deleted", property_id=str(property_id))

    # ─── Documents ─────────────────────────────────────────

    async def list_documents(self, property_id: uuid.UUID, user_id: uuid.UUID) -> list[PropertyDocumentResponse]:
        """List all documents for a property."""
        # Verify ownership
        prop = await self.prop_repo.find_by_id_and_user(property_id, user_id)
        if prop is None:
            raise NotFoundException(f"Property '{property_id}' not found")

        docs = await self.doc_repo.find_by_property(property_id)
        return [PropertyDocumentResponse.model_validate(d) for d in docs]

    async def upload_document(
        self, property_id: uuid.UUID, user_id: uuid.UUID, data: UploadDocumentRequest,
    ) -> PropertyDocumentResponse:
        """Record a document upload (file already in S3 via presigned URL)."""
        prop = await self.prop_repo.find_by_id_and_user(property_id, user_id)
        if prop is None:
            raise NotFoundException(f"Property '{property_id}' not found")

        doc = PropertyDocument(
            property_id=property_id,
            document_type=data.document_type,
            file_key=data.file_key,
            file_name=data.file_name,
            file_size_bytes=data.file_size_bytes,
            mime_type=data.mime_type,
            page_count=data.page_count,
            uploaded_by=user_id,
            ocr_status="PENDING",
        )
        doc = await self.doc_repo.create(doc)

        # TODO: Dispatch OCR job to worker queue
        # from src.workers.ocr_worker import process_document
        # process_document.delay(str(doc.id))

        logger.info("Document uploaded", doc_id=str(doc.id), property_id=str(property_id), doc_type=data.document_type)
        return PropertyDocumentResponse.model_validate(doc)

    async def delete_document(self, doc_id: uuid.UUID, property_id: uuid.UUID, user_id: uuid.UUID) -> None:
        """Soft delete a document."""
        prop = await self.prop_repo.find_by_id_and_user(property_id, user_id)
        if prop is None:
            raise NotFoundException(f"Property '{property_id}' not found")

        doc = await self.doc_repo.find_by_id(doc_id)
        if doc is None or doc.property_id != property_id:
            raise NotFoundException(f"Document '{doc_id}' not found")

        await self.doc_repo.soft_delete(doc_id)
        logger.info("Document deleted", doc_id=str(doc_id))

    async def get_presigned_upload_url(self, property_id: uuid.UUID, user_id: uuid.UUID, file_name: str, content_type: str) -> dict:
        """Generate S3 presigned URL for client-side upload."""
        prop = await self.prop_repo.find_by_id_and_user(property_id, user_id)
        if prop is None:
            raise NotFoundException(f"Property '{property_id}' not found")

        # Generate unique S3 key
        import uuid as uuid_lib
        file_ext = file_name.rsplit(".", 1)[-1] if "." in file_name else "pdf"
        s3_key = f"properties/{property_id}/documents/{uuid_lib.uuid4()}.{file_ext}"

        # TODO: Generate presigned URL via S3 integration
        # from src.integrations.s3.client import generate_presigned_upload
        # presigned = await generate_presigned_upload(s3_key, content_type)

        return {
            "upload_url": f"https://s3.placeholder.com/{s3_key}",  # Placeholder
            "file_key": s3_key,
            "expires_in_seconds": 3600,
        }
