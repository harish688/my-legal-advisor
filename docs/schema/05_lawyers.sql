-- MyLegalAdvisor — Lawyer Tables

-- ============================================
-- LAWYER PROFILES
-- ============================================
CREATE TABLE lawyer_profiles (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  bar_council_number VARCHAR(50) UNIQUE NOT NULL,
  bar_council_state VARCHAR(100),
  enrollment_date DATE,
  license_file_key VARCHAR(512),
  license_verified BOOLEAN NOT NULL DEFAULT false,
  license_verified_at TIMESTAMPTZ,
  license_verified_by UUID REFERENCES users(id),
  bio TEXT,
  experience_years INT,
  hourly_rate NUMERIC(8,2),
  per_verification_rate NUMERIC(8,2),
  avg_rating DECIMAL(3,2) DEFAULT 0.00,
  total_reviews INT NOT NULL DEFAULT 0,
  total_verifications INT NOT NULL DEFAULT 0,
  total_consultations INT NOT NULL DEFAULT 0,
  is_available BOOLEAN NOT NULL DEFAULT true,
  max_concurrent_reviews INT NOT NULL DEFAULT 5,
  current_active_reviews INT NOT NULL DEFAULT 0,
  cities_served JSONB NOT NULL DEFAULT '[]', -- ["Bangalore","Hyderabad"]
  languages JSONB NOT NULL DEFAULT '["English"]',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_lawyer_user UNIQUE (user_id)
);
CREATE INDEX idx_lawyer_available ON lawyer_profiles(is_available) WHERE license_verified = true;
CREATE INDEX idx_lawyer_rating ON lawyer_profiles(avg_rating DESC);

-- ============================================
-- LAWYER SPECIALIZATIONS
-- ============================================
CREATE TABLE lawyer_specializations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lawyer_id UUID NOT NULL REFERENCES lawyer_profiles(id) ON DELETE CASCADE,
  specialization_code VARCHAR(50) NOT NULL, -- From seed/specializations.json
  experience_years INT,
  certification_file_key VARCHAR(512),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_lawyer_spec UNIQUE (lawyer_id, specialization_code)
);
CREATE INDEX idx_lawyer_spec ON lawyer_specializations(specialization_code);

-- ============================================
-- LAWYER AVAILABILITY
-- ============================================
CREATE TABLE lawyer_availability (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lawyer_id UUID NOT NULL REFERENCES lawyer_profiles(id) ON DELETE CASCADE,
  day_of_week INT NOT NULL CHECK (day_of_week >= 0 AND day_of_week <= 6), -- 0=Sun
  start_time TIME NOT NULL,
  end_time TIME NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT true,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT chk_time_range CHECK (start_time < end_time)
);
CREATE INDEX idx_lawyer_avail ON lawyer_availability(lawyer_id, day_of_week);

-- ============================================
-- LAWYER CONSULTATIONS
-- ============================================
CREATE TABLE lawyer_consultations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lawyer_id UUID NOT NULL REFERENCES users(id),
  client_id UUID NOT NULL REFERENCES users(id),
  property_id UUID REFERENCES properties(id),
  consultation_type consultation_type_enum NOT NULL,
  status consultation_status_enum NOT NULL DEFAULT 'SCHEDULED',
  scheduled_at TIMESTAMPTZ NOT NULL,
  started_at TIMESTAMPTZ,
  ended_at TIMESTAMPTZ,
  duration_minutes INT,
  meeting_url VARCHAR(512),            -- Zoom/Agora link
  meeting_room_id VARCHAR(100),
  notes TEXT,                          -- Lawyer's private notes
  summary TEXT,                        -- Shared with client
  fee_amount NUMERIC(8,2) NOT NULL,
  payment_id UUID,
  rating INT CHECK (rating >= 1 AND rating <= 5),
  cancellation_reason TEXT,
  cancelled_by UUID REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_consult_lawyer ON lawyer_consultations(lawyer_id);
CREATE INDEX idx_consult_client ON lawyer_consultations(client_id);
CREATE INDEX idx_consult_upcoming ON lawyer_consultations(scheduled_at) WHERE status = 'SCHEDULED';

-- ============================================
-- LAWYER REVIEWS
-- ============================================
CREATE TABLE lawyer_reviews (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lawyer_id UUID NOT NULL REFERENCES users(id),
  reviewer_id UUID NOT NULL REFERENCES users(id),
  verification_id UUID REFERENCES verification_requests(id),
  consultation_id UUID REFERENCES lawyer_consultations(id),
  rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
  title VARCHAR(255),
  review_text TEXT,
  is_verified_purchase BOOLEAN NOT NULL DEFAULT false,
  is_visible BOOLEAN NOT NULL DEFAULT true,
  admin_hidden_reason TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT chk_review_source CHECK (verification_id IS NOT NULL OR consultation_id IS NOT NULL)
);
CREATE INDEX idx_reviews_lawyer ON lawyer_reviews(lawyer_id);
CREATE INDEX idx_reviews_visible ON lawyer_reviews(lawyer_id) WHERE is_visible = true;

-- ============================================
-- LAWYER DOCUMENTS REVIEWED (Work log)
-- ============================================
CREATE TABLE lawyer_documents_reviewed (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lawyer_id UUID NOT NULL REFERENCES users(id),
  verification_id UUID NOT NULL REFERENCES verification_requests(id),
  document_id UUID NOT NULL REFERENCES property_documents(id),
  status VARCHAR(20) NOT NULL DEFAULT 'PENDING', -- PENDING, REVIEWING, REVIEWED
  review_started_at TIMESTAMPTZ,
  review_completed_at TIMESTAMPTZ,
  findings_count INT NOT NULL DEFAULT 0,
  notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_ldr_lawyer ON lawyer_documents_reviewed(lawyer_id);
CREATE INDEX idx_ldr_verification ON lawyer_documents_reviewed(verification_id);

-- ============================================
-- LAWYER PAYOUTS
-- ============================================
CREATE TABLE lawyer_payouts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lawyer_id UUID NOT NULL REFERENCES users(id),
  amount NUMERIC(10,2) NOT NULL,
  verification_ids JSONB NOT NULL DEFAULT '[]',
  consultation_ids JSONB NOT NULL DEFAULT '[]',
  period_from DATE NOT NULL,
  period_to DATE NOT NULL,
  status payout_status_enum NOT NULL DEFAULT 'PENDING',
  razorpay_payout_id VARCHAR(100),
  razorpay_fund_account_id VARCHAR(100),
  bank_account_number_masked VARCHAR(20),
  ifsc_code VARCHAR(11),
  utr_number VARCHAR(50),
  paid_at TIMESTAMPTZ,
  failure_reason TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_payouts_lawyer ON lawyer_payouts(lawyer_id);
CREATE INDEX idx_payouts_status ON lawyer_payouts(status) WHERE status = 'PENDING';
