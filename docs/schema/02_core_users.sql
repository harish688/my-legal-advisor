-- MyLegalAdvisor — Core & User Tables

-- ============================================
-- USERS
-- ============================================
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  phone VARCHAR(15) UNIQUE NOT NULL,
  email VARCHAR(255) UNIQUE,
  full_name VARCHAR(255),
  role user_role_enum NOT NULL DEFAULT 'BUYER',
  avatar_url VARCHAR(512),
  is_phone_verified BOOLEAN NOT NULL DEFAULT false,
  is_email_verified BOOLEAN NOT NULL DEFAULT false,
  is_kyc_verified BOOLEAN NOT NULL DEFAULT false,
  kyc_status kyc_status_enum NOT NULL DEFAULT 'NOT_STARTED',
  is_active BOOLEAN NOT NULL DEFAULT true,
  last_login_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  deleted_at TIMESTAMPTZ
);
CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_active ON users(id) WHERE deleted_at IS NULL;

-- ============================================
-- USER PROFILES
-- ============================================
CREATE TABLE user_profiles (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  date_of_birth DATE,
  gender gender_enum,
  occupation VARCHAR(255),
  annual_income NUMERIC(15,2),
  employer_name VARCHAR(255),
  employment_type employment_enum,
  experience_years INT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_user_profiles_user UNIQUE (user_id)
);

-- ============================================
-- USER ADDRESSES
-- ============================================
CREATE TABLE user_addresses (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  label VARCHAR(50) NOT NULL DEFAULT 'HOME', -- HOME, OFFICE, OTHER
  address_line1 VARCHAR(500) NOT NULL,
  address_line2 VARCHAR(500),
  landmark VARCHAR(255),
  city VARCHAR(100) NOT NULL,
  district VARCHAR(100),
  state VARCHAR(100) NOT NULL,
  pincode VARCHAR(6) NOT NULL,
  is_primary BOOLEAN NOT NULL DEFAULT false,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_user_addresses_user ON user_addresses(user_id);

-- ============================================
-- USER KYC DOCUMENTS
-- ============================================
CREATE TABLE user_kyc_documents (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  document_type kyc_doc_type_enum NOT NULL,
  document_number_encrypted VARCHAR(512) NOT NULL, -- AES-256 encrypted
  document_number_hash VARCHAR(128) NOT NULL,       -- For lookup without decryption
  document_number_masked VARCHAR(20) NOT NULL,      -- Last 4 digits visible
  file_key VARCHAR(512),                             -- S3 key for uploaded doc
  verification_status kyc_status_enum NOT NULL DEFAULT 'PENDING',
  verified_at TIMESTAMPTZ,
  verified_by UUID REFERENCES users(id),
  rejection_reason VARCHAR(500),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_kyc_user_doc UNIQUE (user_id, document_type)
);
CREATE INDEX idx_kyc_user ON user_kyc_documents(user_id);
CREATE INDEX idx_kyc_hash ON user_kyc_documents(document_number_hash);

-- ============================================
-- SESSIONS
-- ============================================
CREATE TABLE sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  refresh_token_hash VARCHAR(256) NOT NULL,
  device_info JSONB,            -- {platform, os, browser, app_version}
  ip_address INET,
  is_active BOOLEAN NOT NULL DEFAULT true,
  expires_at TIMESTAMPTZ NOT NULL,
  last_used_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_sessions_user ON sessions(user_id);
CREATE INDEX idx_sessions_active ON sessions(user_id) WHERE is_active = true;

-- ============================================
-- OTP VERIFICATIONS
-- ============================================
CREATE TABLE otp_verifications (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  phone VARCHAR(15),
  email VARCHAR(255),
  otp_hash VARCHAR(256) NOT NULL,
  purpose otp_purpose_enum NOT NULL,
  attempts INT NOT NULL DEFAULT 0,
  max_attempts INT NOT NULL DEFAULT 5,
  is_verified BOOLEAN NOT NULL DEFAULT false,
  verified_at TIMESTAMPTZ,
  expires_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT chk_otp_contact CHECK (phone IS NOT NULL OR email IS NOT NULL)
);
CREATE INDEX idx_otp_phone ON otp_verifications(phone, purpose) WHERE is_verified = false;
CREATE INDEX idx_otp_email ON otp_verifications(email, purpose) WHERE is_verified = false;
