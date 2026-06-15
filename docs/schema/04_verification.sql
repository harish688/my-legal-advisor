-- MyLegalAdvisor — Verification & Legal Tables

-- ============================================
-- VERIFICATION REQUESTS
-- ============================================
CREATE TABLE verification_requests (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id UUID NOT NULL REFERENCES properties(id),
  user_id UUID NOT NULL REFERENCES users(id),
  verification_type verification_type_enum NOT NULL DEFAULT 'BASIC_TITLE',
  status verification_status_enum NOT NULL DEFAULT 'DRAFT',
  assigned_lawyer_id UUID REFERENCES users(id),
  priority priority_enum NOT NULL DEFAULT 'NORMAL',
  total_amount NUMERIC(10,2),
  payment_id UUID,                    -- FK added after payment_orders created
  ai_processing_started_at TIMESTAMPTZ,
  ai_processing_completed_at TIMESTAMPTZ,
  lawyer_assigned_at TIMESTAMPTZ,
  lawyer_started_at TIMESTAMPTZ,
  lawyer_completed_at TIMESTAMPTZ,
  due_date TIMESTAMPTZ,               -- SLA deadline
  cancellation_reason TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_vr_user ON verification_requests(user_id);
CREATE INDEX idx_vr_property ON verification_requests(property_id);
CREATE INDEX idx_vr_lawyer ON verification_requests(assigned_lawyer_id);
CREATE INDEX idx_vr_status ON verification_requests(status);

-- ============================================
-- VERIFICATION REPORTS
-- ============================================
CREATE TABLE verification_reports (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  request_id UUID NOT NULL REFERENCES verification_requests(id),
  overall_status traffic_light_enum NOT NULL,  -- GREEN/YELLOW/RED
  risk_score INT NOT NULL CHECK (risk_score >= 0 AND risk_score <= 100),
  summary TEXT NOT NULL,
  title_chain_valid BOOLEAN,
  encumbrance_clear BOOLEAN,
  litigation_clear BOOLEAN,
  revenue_records_valid BOOLEAN,
  rera_verified BOOLEAN,
  municipal_records_valid BOOLEAN,
  lawyer_remarks TEXT,
  lawyer_signed_at TIMESTAMPTZ,
  lawyer_digital_signature VARCHAR(512),
  report_pdf_key VARCHAR(512),         -- S3 key
  report_qr_hash VARCHAR(256),         -- QR code for authenticity
  is_bank_accepted BOOLEAN NOT NULL DEFAULT false,
  valid_until DATE,                    -- Report validity period
  version INT NOT NULL DEFAULT 1,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_report_request UNIQUE (request_id, version)
);

-- ============================================
-- VERIFICATION FINDINGS
-- ============================================
CREATE TABLE verification_findings (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  report_id UUID NOT NULL REFERENCES verification_reports(id) ON DELETE CASCADE,
  category finding_category_enum NOT NULL,
  severity finding_severity_enum NOT NULL,
  title VARCHAR(255) NOT NULL,
  description TEXT NOT NULL,
  evidence TEXT,                        -- Supporting data
  source VARCHAR(100),                  -- Where finding came from
  document_id UUID REFERENCES property_documents(id),
  is_resolved BOOLEAN NOT NULL DEFAULT false,
  resolved_notes TEXT,
  sequence_order INT NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_findings_report ON verification_findings(report_id);

-- ============================================
-- VERIFICATION RECOMMENDATIONS
-- ============================================
CREATE TABLE verification_recommendations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  report_id UUID NOT NULL REFERENCES verification_reports(id) ON DELETE CASCADE,
  finding_id UUID REFERENCES verification_findings(id),
  title VARCHAR(255) NOT NULL,
  description TEXT NOT NULL,
  action_required TEXT,                 -- What user should do
  urgency priority_enum NOT NULL DEFAULT 'NORMAL',
  estimated_cost NUMERIC(10,2),
  estimated_time VARCHAR(100),         -- "2-3 weeks"
  sequence_order INT NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_reco_report ON verification_recommendations(report_id);

-- ============================================
-- TITLE CHAIN ENTRIES (Detailed ownership trace)
-- ============================================
CREATE TABLE title_chain_entries (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  request_id UUID NOT NULL REFERENCES verification_requests(id),
  property_id UUID NOT NULL REFERENCES properties(id),
  from_owner VARCHAR(255),
  to_owner VARCHAR(255) NOT NULL,
  transfer_type transfer_type_enum NOT NULL,
  transfer_date DATE,
  document_number VARCHAR(100),
  document_type VARCHAR(100),
  sub_registrar_office VARCHAR(255),
  consideration_amount NUMERIC(15,2),
  stamp_duty_paid NUMERIC(10,2),
  is_valid BOOLEAN,
  issues_found TEXT,
  sequence_order INT NOT NULL,
  source VARCHAR(100),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_title_chain_request ON title_chain_entries(request_id);

-- ============================================
-- ENCUMBRANCE RECORDS (From EC verification)
-- ============================================
CREATE TABLE encumbrance_records (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  request_id UUID NOT NULL REFERENCES verification_requests(id),
  property_id UUID NOT NULL REFERENCES properties(id),
  ec_number VARCHAR(100),
  issuing_authority VARCHAR(255),
  period_from DATE,
  period_to DATE,
  encumbrance_type encumbrance_type_enum,
  parties JSONB,                       -- [{name, role}]
  document_number VARCHAR(100),
  registration_date DATE,
  amount NUMERIC(15,2),
  remarks TEXT,
  is_clear BOOLEAN,
  source VARCHAR(100),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_enc_records_request ON encumbrance_records(request_id);

-- ============================================
-- COURT CASE REFERENCES
-- ============================================
CREATE TABLE court_case_references (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  request_id UUID NOT NULL REFERENCES verification_requests(id),
  property_id UUID NOT NULL REFERENCES properties(id),
  case_number VARCHAR(100),
  cnr_number VARCHAR(50),              -- Case Number Record (eCourts)
  court_name VARCHAR(255) NOT NULL,
  court_type VARCHAR(50),
  case_type VARCHAR(100),
  petitioner VARCHAR(500),
  respondent VARCHAR(500),
  filing_date DATE,
  status litigation_status_enum,
  last_hearing DATE,
  next_hearing DATE,
  disposal_date DATE,
  disposal_nature VARCHAR(255),
  is_property_related BOOLEAN NOT NULL DEFAULT true,
  relevance_score DECIMAL(5,4),        -- AI-computed relevance
  source VARCHAR(100) NOT NULL,
  source_url VARCHAR(512),
  raw_data JSONB,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_court_ref_request ON court_case_references(request_id);

-- ============================================
-- REVENUE RECORD ENTRIES
-- ============================================
CREATE TABLE revenue_record_entries (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  request_id UUID NOT NULL REFERENCES verification_requests(id),
  property_id UUID NOT NULL REFERENCES properties(id),
  record_type VARCHAR(100) NOT NULL,   -- 'RTC', 'Khata', 'Patta', '7/12 Extract'
  record_number VARCHAR(100),
  survey_number VARCHAR(100),
  hissa_number VARCHAR(50),
  owner_name VARCHAR(255),
  extent VARCHAR(100),                 -- Area as per revenue records
  land_type VARCHAR(100),              -- Agricultural, Non-agricultural
  issuing_authority VARCHAR(255),
  issued_date DATE,
  is_consistent BOOLEAN,              -- Matches with title chain
  discrepancies TEXT,
  source VARCHAR(100),
  source_url VARCHAR(512),
  raw_data JSONB,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_rev_records_request ON revenue_record_entries(request_id);
