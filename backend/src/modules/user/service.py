"""User service — business logic for profiles, addresses, KYC."""
import hashlib
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import ConflictException, NotFoundException, ValidationException
from src.core.logger import logger
from src.modules.user.model import UserAddress, UserKycDocument, UserProfile
from src.modules.user.repository import AddressRepository, KycRepository, ProfileRepository
from src.modules.user.schema import (
    AddressResponse, CreateAddressRequest, KycDocumentResponse,
    ProfileResponse, SubmitKycRequest, UpdateAddressRequest, UpdateProfileRequest,
)


class UserService:
    """User business logic — profiles, addresses, KYC."""

    def __init__(self, db: AsyncSession) -> None:
        self.profile_repo = ProfileRepository(db)
        self.address_repo = AddressRepository(db)
        self.kyc_repo = KycRepository(db)
        self.db = db

    # ─── Profile ───────────────────────────────────────────

    async def get_profile(self, user_id: uuid.UUID) -> ProfileResponse:
        """Get user profile. Creates empty profile if none exists."""
        profile = await self.profile_repo.find_by_user_id(user_id)
        if profile is None:
            profile = UserProfile(user_id=user_id)
            profile = await self.profile_repo.create(profile)
        return ProfileResponse.model_validate(profile)

    async def update_profile(self, user_id: uuid.UUID, data: UpdateProfileRequest) -> ProfileResponse:
        """Update user profile. Creates if not exists."""
        profile = await self.profile_repo.find_by_user_id(user_id)
        update_data = data.model_dump(exclude_unset=True)

        if profile is None:
            profile = UserProfile(user_id=user_id, **update_data)
            profile = await self.profile_repo.create(profile)
        else:
            if update_data:
                profile = await self.profile_repo.update_by_user_id(user_id, update_data)

        return ProfileResponse.model_validate(profile)

    # ─── Addresses ─────────────────────────────────────────

    async def list_addresses(self, user_id: uuid.UUID) -> list[AddressResponse]:
        """List all addresses for a user."""
        addresses = await self.address_repo.find_by_user_id(user_id)
        return [AddressResponse.model_validate(a) for a in addresses]

    async def create_address(self, user_id: uuid.UUID, data: CreateAddressRequest) -> AddressResponse:
        """Create a new address. If primary, clears others."""
        if data.is_primary:
            await self.address_repo.clear_primary(user_id)

        address = UserAddress(user_id=user_id, **data.model_dump())
        address = await self.address_repo.create(address)
        return AddressResponse.model_validate(address)

    async def update_address(self, user_id: uuid.UUID, address_id: uuid.UUID, data: UpdateAddressRequest) -> AddressResponse:
        """Update an existing address."""
        existing = await self.address_repo.find_by_id(address_id, user_id)
        if existing is None:
            raise NotFoundException(f"Address '{address_id}' not found")

        update_data = data.model_dump(exclude_unset=True)
        if update_data.get("is_primary"):
            await self.address_repo.clear_primary(user_id)

        if update_data:
            updated = await self.address_repo.update_by_id(address_id, user_id, update_data)
        else:
            updated = existing
        return AddressResponse.model_validate(updated)

    async def delete_address(self, user_id: uuid.UUID, address_id: uuid.UUID) -> None:
        """Delete an address."""
        deleted = await self.address_repo.delete(address_id, user_id)
        if not deleted:
            raise NotFoundException(f"Address '{address_id}' not found")

    # ─── KYC ───────────────────────────────────────────────

    async def list_kyc_documents(self, user_id: uuid.UUID) -> list[KycDocumentResponse]:
        """List all KYC documents for a user."""
        docs = await self.kyc_repo.find_by_user_id(user_id)
        return [KycDocumentResponse.model_validate(d) for d in docs]

    async def submit_kyc(self, user_id: uuid.UUID, data: SubmitKycRequest) -> KycDocumentResponse:
        """Submit a KYC document. Encrypts and masks the document number."""
        # Check if already submitted for this type
        existing = await self.kyc_repo.find_by_user_and_type(user_id, data.document_type)
        if existing and existing.verification_status in ("PENDING", "VERIFIED"):
            raise ConflictException(
                f"{data.document_type} already submitted with status: {existing.verification_status}"
            )

        # Hash for dedup/lookup, encrypt for storage, mask for display
        doc_hash = self._hash_document(data.document_number)
        doc_encrypted = self._encrypt_document(data.document_number)
        doc_masked = self._mask_document(data.document_number, data.document_type)

        doc = UserKycDocument(
            user_id=user_id,
            document_type=data.document_type,
            document_number_encrypted=doc_encrypted,
            document_number_hash=doc_hash,
            document_number_masked=doc_masked,
            file_key=data.file_key,
            verification_status="PENDING",
        )
        doc = await self.kyc_repo.create(doc)

        logger.info("KYC document submitted", user_id=str(user_id), doc_type=data.document_type)
        return KycDocumentResponse.model_validate(doc)

    # ─── Private Helpers ───────────────────────────────────

    @staticmethod
    def _hash_document(doc_number: str) -> str:
        """SHA-256 hash for lookup without decryption."""
        normalized = doc_number.replace(" ", "").upper()
        return hashlib.sha256(normalized.encode()).hexdigest()

    @staticmethod
    def _encrypt_document(doc_number: str) -> str:
        """Encrypt document number. TODO: use AES-256 from crypto service."""
        # Placeholder — in production, use proper AES-256-GCM encryption
        import base64
        return base64.b64encode(doc_number.encode()).decode()

    @staticmethod
    def _mask_document(doc_number: str, doc_type: str) -> str:
        """Mask document number for display. Shows only last 4 chars."""
        clean = doc_number.replace(" ", "")
        if len(clean) <= 4:
            return "X" * len(clean)
        visible = clean[-4:]
        masked = "X" * (len(clean) - 4)
        if doc_type == "AADHAAR":
            return f"XXXX XXXX {visible}"
        return f"{masked}{visible}"
