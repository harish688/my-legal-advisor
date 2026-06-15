-- MyLegalAdvisor — Property Tables

-- ============================================
-- PROPERTIES
-- ============================================
CREATE TABLE properties (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  name VARCHAR(255) NOT NULL,
  property_type property_type_enum NOT NULL,
  address_line1 VARCHAR(500) NOT NULL,
  address_line2 VARCHAR(500),
  landmark VARCHAR(255),
  city VARCHAR(100) NOT NULL,
  district VARCHAR(100),
  state VARCHAR(100) NOT NULL,
  pincode VARCHAR(6) NOT NULL,
  survey_number VARCHAR(100),
  plot_number VARCHAR(100),
  ward_number VARCHAR(50),
  village VARCHAR(100),
  taluk VARCHAR(100),
  latitude DECIMAL(10,7),
  longitude DECIMAL(10,7),
  area_sqft NUMERIC(10,2),
  built_up_area_sqft NUMERIC(10,2),
  carpet_area_sqft NUMERIC(10,2),
  year_built INT,
  num_floors INT,
  floor_number INT,
  num_bedrooms INT,
  estimated_value NUMERIC(15,2),
  health_score INT CHECK (health_score >= 0 AND health_score <= 100),
  status property_status_enum NOT NULL DEFAULT 'ACTIVE',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  deleted_at TIMESTAMPTZ
);
CREATE INDEX idx_properties_user ON properties(user_id);
CREATE INDEX idx_properties_city ON properties(city, state);
CREATE INDEX idx_properties_active ON properties(user_id) WHERE deleted_at IS NULL;
CREATE INDEX idx_properties_location ON properties USING GIST (
  ll_to_earth(latitude, longitude)
) WHERE latitude IS NOT NULL AND longitude IS NOT NULL;

-- ============================================
-- PROPERTY DOCUMENTS
-- ============================================
CREATE TABLE property_documents (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
  document_type document_type_enum NOT NULL,
  file_key VARCHAR(512) NOT NULL,       -- S3 object key
  file_name VARCHAR(255) NOT NULL,
  file_size_bytes INT NOT NULL,
  mime_type VARCHAR(100) NOT NULL,
  ocr_status ocr_status_enum NOT NULL DEFAULT 'PENDING',
  ocr_extracted_data JSONB,             -- Structured OCR output
  ocr_raw_text TEXT,                    -- Raw OCR text
  ocr_confidence DECIMAL(5,4),          -- 0.0000 to 1.0000
  ai_classification document_type_enum, -- AI-predicted type
  ai_classification_confidence DECIMAL(5,4),
  language VARCHAR(20) DEFAULT 'en',    -- Document language detected
  page_count INT DEFAULT 1,
  is_verified BOOLEAN NOT NULL DEFAULT false,
  verified_by UUID REFERENCES users(id),
  uploaded_by UUID NOT NULL REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  deleted_at TIMESTAMPTZ
);
CREATE INDEX idx_prop_docs_property ON property_documents(property_id);
CREATE INDEX idx_prop_docs_ocr ON property_documents(ocr_status) WHERE ocr_status != 'COMPLETED';

-- ============================================
-- PROPERTY OWNERS (Chain of Title)
-- ============================================
CREATE TABLE property_owners (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
  owner_name VARCHAR(255) NOT NULL,
  father_husband_name VARCHAR(255),
  ownership_type ownership_enum NOT NULL DEFAULT 'SOLE',
  share_percentage DECIMAL(5,2) DEFAULT 100.00,
  acquisition_date DATE,
  transfer_type transfer_type_enum,
  transfer_amount NUMERIC(15,2),
  document_reference VARCHAR(255),    -- Deed/registration number
  registration_date DATE,
  sub_registrar_office VARCHAR(255),
  sequence_order INT NOT NULL,        -- 1=oldest, highest=current
  is_current BOOLEAN NOT NULL DEFAULT false,
  source VARCHAR(100),                -- 'OCR', 'MANUAL', 'GOVERNMENT_API'
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_prop_owners_property ON property_owners(property_id);
CREATE INDEX idx_prop_owners_current ON property_owners(property_id) WHERE is_current = true;

-- ============================================
-- PROPERTY ENCUMBRANCES
-- ============================================
CREATE TABLE property_encumbrances (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
  encumbrance_type encumbrance_type_enum NOT NULL,
  holder_name VARCHAR(255),           -- Bank/institution name
  amount NUMERIC(15,2),
  start_date DATE,
  end_date DATE,
  registration_number VARCHAR(100),
  is_active BOOLEAN NOT NULL DEFAULT true,
  document_reference VARCHAR(255),
  source VARCHAR(100),
  notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_prop_enc_property ON property_encumbrances(property_id);
CREATE INDEX idx_prop_enc_active ON property_encumbrances(property_id) WHERE is_active = true;

-- ============================================
-- PROPERTY LITIGATIONS
-- ============================================
CREATE TABLE property_litigations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
  case_number VARCHAR(100),
  court_name VARCHAR(255) NOT NULL,
  court_type VARCHAR(50),             -- District, High Court, Supreme Court
  case_type VARCHAR(100),             -- Civil, Criminal, Land Dispute
  petitioner VARCHAR(500),
  respondent VARCHAR(500),
  parties JSONB,                      -- [{name, role, advocate}]
  status litigation_status_enum NOT NULL DEFAULT 'PENDING',
  filing_date DATE,
  last_hearing_date DATE,
  next_hearing_date DATE,
  judge_name VARCHAR(255),
  orders_summary TEXT,
  source VARCHAR(100),                -- 'eCourts', 'Manual', 'HighCourt'
  source_url VARCHAR(512),
  risk_level finding_severity_enum DEFAULT 'MEDIUM',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_prop_lit_property ON property_litigations(property_id);
CREATE INDEX idx_prop_lit_status ON property_litigations(status) WHERE status = 'PENDING';

-- ============================================
-- PROPERTY TAX RECORDS
-- ============================================
CREATE TABLE property_tax_records (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
  tax_id_number VARCHAR(100),         -- PID / Property Tax ID
  authority_name VARCHAR(255),        -- BBMP, GHMC, etc.
  financial_year VARCHAR(9) NOT NULL, -- '2025-2026'
  assessed_value NUMERIC(15,2),
  tax_amount NUMERIC(10,2) NOT NULL,
  paid_amount NUMERIC(10,2) NOT NULL DEFAULT 0,
  is_paid BOOLEAN NOT NULL DEFAULT false,
  paid_date DATE,
  due_date DATE,
  receipt_number VARCHAR(100),
  receipt_file_key VARCHAR(512),
  arrears_amount NUMERIC(10,2) DEFAULT 0,
  source VARCHAR(100),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_prop_tax_property ON property_tax_records(property_id);

-- ============================================
-- PROPERTY RERA DETAILS
-- ============================================
CREATE TABLE property_rera_details (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
  rera_number VARCHAR(100) NOT NULL,
  project_name VARCHAR(255),
  promoter_name VARCHAR(255),
  registration_date DATE,
  expiry_date DATE,
  state_rera_authority VARCHAR(100),  -- MahaRERA, KRERA, etc.
  project_status VARCHAR(100),
  completion_date DATE,
  verified_at TIMESTAMPTZ,
  is_valid BOOLEAN,
  source_url VARCHAR(512),
  raw_data JSONB,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_rera_property UNIQUE (property_id)
);

-- ============================================
-- PROPERTY VALUATIONS
-- ============================================
CREATE TABLE property_valuations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
  valuation_type VARCHAR(50) NOT NULL, -- 'MARKET', 'GOVERNMENT', 'BANK', 'AI_ESTIMATED'
  valued_amount NUMERIC(15,2) NOT NULL,
  guidance_value NUMERIC(15,2),        -- Government circle rate
  valued_by VARCHAR(255),              -- Bank name or valuator
  valuation_date DATE NOT NULL,
  valid_until DATE,
  report_file_key VARCHAR(512),
  methodology TEXT,
  notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_prop_val_property ON property_valuations(property_id);

-- ============================================
-- PROPERTY HEALTH SCORES (History)
-- ============================================
CREATE TABLE property_health_scores (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
  overall_score INT NOT NULL CHECK (overall_score >= 0 AND overall_score <= 100),
  title_score INT CHECK (title_score >= 0 AND title_score <= 100),
  encumbrance_score INT CHECK (encumbrance_score >= 0 AND encumbrance_score <= 100),
  litigation_score INT CHECK (litigation_score >= 0 AND litigation_score <= 100),
  tax_score INT CHECK (tax_score >= 0 AND tax_score <= 100),
  rera_score INT CHECK (rera_score >= 0 AND rera_score <= 100),
  factors JSONB,                       -- [{factor, impact, description}]
  calculated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_health_property ON property_health_scores(property_id);

-- ============================================
-- PROPERTY ALERTS
-- ============================================
CREATE TABLE property_alerts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
  user_id UUID NOT NULL REFERENCES users(id),
  alert_type alert_type_enum NOT NULL,
  severity finding_severity_enum NOT NULL DEFAULT 'MEDIUM',
  title VARCHAR(255) NOT NULL,
  description TEXT NOT NULL,
  source VARCHAR(100),
  source_reference VARCHAR(255),
  is_acknowledged BOOLEAN NOT NULL DEFAULT false,
  acknowledged_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_alerts_user ON property_alerts(user_id);
CREATE INDEX idx_alerts_unack ON property_alerts(user_id) WHERE is_acknowledged = false;
