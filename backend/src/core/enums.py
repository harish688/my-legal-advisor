"""Shared Enums — all status/type fields.

Mirrors PostgreSQL enums from schema. Used in models and Pydantic schemas.
"""
from enum import Enum


class UserRole(str, Enum):
    """User roles in the system."""

    BUYER = "BUYER"
    LAWYER = "LAWYER"
    BANK_OFFICER = "BANK_OFFICER"
    ADMIN = "ADMIN"
    SUPER_ADMIN = "SUPER_ADMIN"


class OtpPurpose(str, Enum):
    """OTP verification purpose."""

    LOGIN = "LOGIN"
    SIGNUP = "SIGNUP"
    RESET_PASSWORD = "RESET_PASSWORD"
    KYC = "KYC"
    TRANSACTION = "TRANSACTION"


class KycStatus(str, Enum):
    """KYC verification status."""

    NOT_STARTED = "NOT_STARTED"
    PENDING = "PENDING"
    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"


class PropertyType(str, Enum):
    """Types of property."""

    RESIDENTIAL_APARTMENT = "RESIDENTIAL_APARTMENT"
    INDEPENDENT_HOUSE = "INDEPENDENT_HOUSE"
    VILLA = "VILLA"
    PLOT = "PLOT"
    COMMERCIAL_OFFICE = "COMMERCIAL_OFFICE"
    COMMERCIAL_SHOP = "COMMERCIAL_SHOP"
    AGRICULTURAL_LAND = "AGRICULTURAL_LAND"
    INDUSTRIAL = "INDUSTRIAL"


class DocumentType(str, Enum):
    """Types of property documents."""

    SALE_DEED = "SALE_DEED"
    TITLE_DEED = "TITLE_DEED"
    ENCUMBRANCE_CERTIFICATE = "ENCUMBRANCE_CERTIFICATE"
    TAX_RECEIPT = "TAX_RECEIPT"
    MUTATION_RECORD = "MUTATION_RECORD"
    KHATA_CERTIFICATE = "KHATA_CERTIFICATE"
    OCCUPANCY_CERTIFICATE = "OCCUPANCY_CERTIFICATE"
    BUILDING_PLAN = "BUILDING_PLAN"
    RERA_CERTIFICATE = "RERA_CERTIFICATE"
    POWER_OF_ATTORNEY = "POWER_OF_ATTORNEY"
    WILL = "WILL"
    PARTITION_DEED = "PARTITION_DEED"
    GIFT_DEED = "GIFT_DEED"
    RELEASE_DEED = "RELEASE_DEED"
    OTHER = "OTHER"


class OcrStatus(str, Enum):
    """OCR processing status."""

    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class VerificationType(str, Enum):
    """Types of verification."""

    BASIC_TITLE = "BASIC_TITLE"
    COMPREHENSIVE = "COMPREHENSIVE"
    PREMIUM = "PREMIUM"


class VerificationStatus(str, Enum):
    """Verification request status."""

    DRAFT = "DRAFT"
    PAYMENT_PENDING = "PAYMENT_PENDING"
    SUBMITTED = "SUBMITTED"
    AI_PROCESSING = "AI_PROCESSING"
    LAWYER_ASSIGNED = "LAWYER_ASSIGNED"
    LAWYER_REVIEW = "LAWYER_REVIEW"
    REVISIONS_REQUESTED = "REVISIONS_REQUESTED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class TrafficLight(str, Enum):
    """Verification report overall status."""

    GREEN = "GREEN"
    YELLOW = "YELLOW"
    RED = "RED"


class LoanType(str, Enum):
    """Types of loans."""

    HOME_PURCHASE = "HOME_PURCHASE"
    HOME_CONSTRUCTION = "HOME_CONSTRUCTION"
    PLOT_PURCHASE = "PLOT_PURCHASE"
    HOME_IMPROVEMENT = "HOME_IMPROVEMENT"
    BALANCE_TRANSFER = "BALANCE_TRANSFER"
    TOP_UP = "TOP_UP"
    LOAN_AGAINST_PROPERTY = "LOAN_AGAINST_PROPERTY"
    NRI_HOME_LOAN = "NRI_HOME_LOAN"


class LoanAppStatus(str, Enum):
    """Loan application status."""

    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    ELIGIBILITY_CHECK = "ELIGIBILITY_CHECK"
    BANKS_APPLIED = "BANKS_APPLIED"
    UNDER_REVIEW = "UNDER_REVIEW"
    SANCTIONED = "SANCTIONED"
    DISBURSED = "DISBURSED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"


class PaymentStatus(str, Enum):
    """Payment status."""

    CREATED = "CREATED"
    AUTHORIZED = "AUTHORIZED"
    CAPTURED = "CAPTURED"
    FAILED = "FAILED"
    REFUNDED = "REFUNDED"
    PARTIALLY_REFUNDED = "PARTIALLY_REFUNDED"


class PaymentPurpose(str, Enum):
    """Payment purpose."""

    VERIFICATION_FEE = "VERIFICATION_FEE"
    CONSULTATION_FEE = "CONSULTATION_FEE"
    SUBSCRIPTION = "SUBSCRIPTION"
    REPORT_DOWNLOAD = "REPORT_DOWNLOAD"
    PREMIUM_FEATURE = "PREMIUM_FEATURE"


class NotificationType(str, Enum):
    """Notification types."""

    VERIFICATION_UPDATE = "VERIFICATION_UPDATE"
    LOAN_UPDATE = "LOAN_UPDATE"
    DOCUMENT_PROCESSED = "DOCUMENT_PROCESSED"
    LAWYER_ASSIGNED = "LAWYER_ASSIGNED"
    PAYMENT_RECEIVED = "PAYMENT_RECEIVED"
    PROPERTY_ALERT = "PROPERTY_ALERT"
    SYSTEM = "SYSTEM"
    PROMOTIONAL = "PROMOTIONAL"


class NotificationChannel(str, Enum):
    """Notification delivery channel."""

    IN_APP = "IN_APP"
    SMS = "SMS"
    EMAIL = "EMAIL"
    PUSH = "PUSH"
    WHATSAPP = "WHATSAPP"
