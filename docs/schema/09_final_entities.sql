-- MyLegalAdvisor — Final Production Entities (Deep Audit)
-- Covers: Wallets, NRI, Builder B2B, Title Insurance, Service Areas,
-- Escalations, Media, Email/SMS logs, User Preferences, Report Sharing

-- ============================================
-- USER WALLETS (Credits, cashback, refund credits)
-- ============================================
CREATE TABLE user_wallets (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  balance NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (balance >= 0),
  lifetime_credited NUMERIC(12,2) NOT NULL DEFAULT 0,
  lifetime_debited NUMERIC(12,2) NOT NULL DEFAULT 0,
  is_active BOOLEAN NOT NULL DEFAULT true,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_wallet_user UNIQUE (user_id)
);

CREATE TABLE wallet_transactions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  wallet_id UUID NOT NULL REFERENCES user_wallets(id),
  user_id UUID NOT NULL REFERENCES users(id),
  type VARCHAR(20) NOT NULL,           -- 'CREDIT','DEBIT'
  amount NUMERIC(10,2) NOT NULL CHECK (amount > 0),
  balance_after NUMERIC(10,2) NOT NULL,
  source VARCHAR(50) NOT NULL,         -- 'REFUND','CASHBACK','REFERRAL_REWARD','COUPON','PAYMENT'
  reference_type VARCHAR(50),          -- 'PAYMENT_ORDER','REFUND','REFERRAL'
  reference_id UUID,
  description VARCHAR(500),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_wt_wallet ON wallet_transactions(wallet_id, created_at DESC);
CREATE INDEX idx_wt_user ON wallet_transactions(user_id);

-- ============================================
-- USER PREFERENCES (Theme, language, timezone)
-- ============================================
CREATE TABLE user_preferences (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  theme VARCHAR(10) NOT NULL DEFAULT 'LIGHT',  -- 'LIGHT','DARK','SYSTEM'
  language VARCHAR(10) NOT NULL DEFAULT 'en',   -- 'en','hi','kn','te','ta','mr','bn','gu'
  timezone VARCHAR(50) NOT NULL DEFAULT 'Asia/Kolkata',
  currency VARCHAR(3) NOT NULL DEFAULT 'INR',
  date_format VARCHAR(20) DEFAULT 'DD/MM/YYYY',
  email_digest_frequency VARCHAR(20) DEFAULT 'WEEKLY', -- 'DAILY','WEEKLY','MONTHLY','NEVER'
  is_marketing_opted_in BOOLEAN NOT NULL DEFAULT false,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_prefs_user UNIQUE (user_id)
);

-- ============================================
-- NRI PROFILES (PRD Phase 3 — NRI module)
-- ============================================
CREATE TABLE nri_profiles (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  passport_number_encrypted VARCHAR(512),
  passport_number_masked VARCHAR(20),
  passport_country VARCHAR(50) NOT NULL,
  visa_type VARCHAR(50),
  overseas_address TEXT,
  overseas_city VARCHAR(100),
  overseas_country VARCHAR(50) NOT NULL,
  overseas_phone VARCHAR(20),
  timezone VARCHAR(50) NOT NULL,
  nre_account_bank VARCHAR(255),       -- NRE/NRO bank account
  nre_account_masked VARCHAR(20),
  power_of_attorney_holder VARCHAR(255),
  poa_document_key VARCHAR(512),
  video_kyc_status VARCHAR(20) DEFAULT 'NOT_STARTED', -- 'NOT_STARTED','SCHEDULED','COMPLETED','FAILED'
  video_kyc_completed_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_nri_user UNIQUE (user_id)
);

CREATE TABLE video_kyc_sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  agent_id UUID REFERENCES users(id),  -- KYC verification agent
  scheduled_at TIMESTAMPTZ NOT NULL,
  started_at TIMESTAMPTZ,
  ended_at TIMESTAMPTZ,
  duration_seconds INT,
  meeting_url VARCHAR(512),
  recording_key VARCHAR(512),          -- S3 key (regulatory retention)
  status VARCHAR(20) NOT NULL DEFAULT 'SCHEDULED',
  verification_result VARCHAR(20),     -- 'PASSED','FAILED','INCONCLUSIVE'
  failure_reason TEXT,
  agent_notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================
-- DEVELOPER / BUILDER PROFILES (PRD §3.2 + Phase 3 B2B)
-- ============================================
CREATE TABLE developer_profiles (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  company_name VARCHAR(255) NOT NULL,
  cin_number VARCHAR(25),              -- Company Identification Number
  gstin VARCHAR(15),
  rera_registrations JSONB DEFAULT '[]', -- [{state, rera_number}]
  website VARCHAR(512),
  company_type VARCHAR(50),            -- 'PRIVATE_LTD','LLP','PARTNERSHIP','PROPRIETORSHIP'
  established_year INT,
  total_projects INT DEFAULT 0,
  cities_active JSONB DEFAULT '[]',
  contact_person VARCHAR(255),
  contact_designation VARCHAR(100),
  is_verified BOOLEAN NOT NULL DEFAULT false,
  verified_at TIMESTAMPTZ,
  subscription_plan VARCHAR(50),       -- From subscription_plans
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_developer_user UNIQUE (user_id)
);

CREATE TABLE developer_projects (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  developer_id UUID NOT NULL REFERENCES developer_profiles(id),
  project_name VARCHAR(255) NOT NULL,
  rera_number VARCHAR(100),
  city VARCHAR(100) NOT NULL,
  state VARCHAR(100) NOT NULL,
  address TEXT,
  project_type VARCHAR(50),            -- 'RESIDENTIAL','COMMERCIAL','MIXED','PLOTTED'
  total_units INT,
  status VARCHAR(30) NOT NULL DEFAULT 'UNDER_CONSTRUCTION',
  launch_date DATE,
  possession_date DATE,
  bulk_verification_id UUID,           -- Link to bulk verification if ordered
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_dp_developer ON developer_projects(developer_id);

-- ============================================
-- TITLE INSURANCE (PRD Phase 4 — partnerships)
-- ============================================
CREATE TABLE insurance_partners (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) NOT NULL,
  logo_url VARCHAR(512),
  contact_email VARCHAR(255),
  contact_phone VARCHAR(15),
  commission_percentage DECIMAL(5,2),
  is_active BOOLEAN NOT NULL DEFAULT true,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE title_insurance_quotes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id UUID NOT NULL REFERENCES properties(id),
  user_id UUID NOT NULL REFERENCES users(id),
  verification_report_id UUID REFERENCES verification_reports(id),
  insurance_partner_id UUID NOT NULL REFERENCES insurance_partners(id),
  property_value NUMERIC(15,2) NOT NULL,
  coverage_amount NUMERIC(15,2) NOT NULL,
  premium_amount NUMERIC(10,2) NOT NULL,
  premium_frequency VARCHAR(20) NOT NULL, -- 'ONE_TIME','ANNUAL'
  coverage_years INT,
  quote_valid_until DATE NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'QUOTED', -- 'QUOTED','ACCEPTED','POLICY_ISSUED','EXPIRED','REJECTED'
  policy_number VARCHAR(100),
  policy_document_key VARCHAR(512),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_tiq_property ON title_insurance_quotes(property_id);

-- ============================================
-- PROPERTY MEDIA (Photos, floor plans, maps — not legal docs)
-- ============================================
CREATE TABLE property_media (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
  media_type VARCHAR(20) NOT NULL,     -- 'PHOTO','FLOOR_PLAN','MAP','VIDEO','360_VIEW'
  file_key VARCHAR(512) NOT NULL,
  file_name VARCHAR(255),
  file_size_bytes INT,
  mime_type VARCHAR(100),
  thumbnail_key VARCHAR(512),
  caption VARCHAR(500),
  display_order INT NOT NULL DEFAULT 0,
  uploaded_by UUID NOT NULL REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_pm_property ON property_media(property_id);

-- ============================================
-- SERVICE AREAS (Pincode-level serviceability)
-- ============================================
CREATE TABLE service_areas (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  state VARCHAR(100) NOT NULL,
  city VARCHAR(100) NOT NULL,
  pincode VARCHAR(6),                  -- NULL = entire city
  is_verification_available BOOLEAN NOT NULL DEFAULT false,
  is_loan_available BOOLEAN NOT NULL DEFAULT false,
  is_lawyer_available BOOLEAN NOT NULL DEFAULT false,
  launch_date DATE,
  notes VARCHAR(500),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_service_area UNIQUE (state, city, pincode)
);
CREATE INDEX idx_sa_pincode ON service_areas(pincode);
CREATE INDEX idx_sa_city ON service_areas(city, state);

-- ============================================
-- ESCALATIONS (SLA breach, complaint escalation)
-- ============================================
CREATE TABLE escalations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  escalation_type VARCHAR(50) NOT NULL, -- 'SLA_BREACH','QUALITY','COMPLAINT','FRAUD'
  reference_type VARCHAR(50) NOT NULL,  -- 'VERIFICATION','LOAN','SUPPORT_TICKET','LAWYER'
  reference_id UUID NOT NULL,
  severity VARCHAR(20) NOT NULL,       -- 'LOW','MEDIUM','HIGH','CRITICAL'
  title VARCHAR(255) NOT NULL,
  description TEXT NOT NULL,
  raised_by UUID REFERENCES users(id), -- NULL for system-auto
  assigned_to UUID REFERENCES users(id),
  status VARCHAR(20) NOT NULL DEFAULT 'OPEN', -- 'OPEN','IN_PROGRESS','RESOLVED','CLOSED'
  resolution TEXT,
  resolved_at TIMESTAMPTZ,
  resolved_by UUID REFERENCES users(id),
  sla_deadline TIMESTAMPTZ,
  is_auto_generated BOOLEAN NOT NULL DEFAULT false,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_esc_status ON escalations(status) WHERE status NOT IN ('RESOLVED','CLOSED');
CREATE INDEX idx_esc_assigned ON escalations(assigned_to) WHERE status = 'OPEN';

-- ============================================
-- INTERNAL NOTES (Admin/support private notes on entities)
-- ============================================
CREATE TABLE internal_notes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  entity_type VARCHAR(50) NOT NULL,    -- 'USER','PROPERTY','VERIFICATION','LOAN','LAWYER','TICKET'
  entity_id UUID NOT NULL,
  author_id UUID NOT NULL REFERENCES users(id),
  note TEXT NOT NULL,
  is_pinned BOOLEAN NOT NULL DEFAULT false,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_notes_entity ON internal_notes(entity_type, entity_id);

-- ============================================
-- EMAIL / SMS DELIVERY LOGS (Track all outbound comms)
-- ============================================
CREATE TABLE email_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id),
  to_email VARCHAR(255) NOT NULL,
  template_key VARCHAR(100),
  subject VARCHAR(500) NOT NULL,
  provider VARCHAR(50) NOT NULL,       -- 'SENDGRID','AWS_SES'
  provider_message_id VARCHAR(255),
  status VARCHAR(20) NOT NULL,         -- 'QUEUED','SENT','DELIVERED','BOUNCED','FAILED'
  opened_at TIMESTAMPTZ,
  clicked_at TIMESTAMPTZ,
  bounced_at TIMESTAMPTZ,
  error_message VARCHAR(500),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_email_user ON email_logs(user_id, created_at DESC);

CREATE TABLE sms_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id),
  to_phone VARCHAR(15) NOT NULL,
  template_key VARCHAR(100),
  message_type VARCHAR(20) NOT NULL,   -- 'OTP','TRANSACTIONAL','PROMOTIONAL'
  provider VARCHAR(50) NOT NULL,       -- 'MSG91','TWILIO'
  provider_message_id VARCHAR(255),
  status VARCHAR(20) NOT NULL,         -- 'QUEUED','SENT','DELIVERED','FAILED'
  error_message VARCHAR(500),
  cost_units DECIMAL(6,4),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_sms_user ON sms_logs(user_id, created_at DESC);

-- ============================================
-- REPORT SHARE LINKS (Public/time-limited shareable report URLs)
-- ============================================
CREATE TABLE report_share_links (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  report_id UUID NOT NULL REFERENCES verification_reports(id),
  created_by UUID NOT NULL REFERENCES users(id),
  share_token VARCHAR(256) UNIQUE NOT NULL,
  recipient_name VARCHAR(255),
  recipient_email VARCHAR(255),
  recipient_type VARCHAR(30),          -- 'BANK','BUYER','LAWYER','OTHER'
  access_count INT NOT NULL DEFAULT 0,
  max_access_count INT DEFAULT 10,
  is_active BOOLEAN NOT NULL DEFAULT true,
  expires_at TIMESTAMPTZ NOT NULL,
  password_hash VARCHAR(256),          -- Optional password protection
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_rsl_token ON report_share_links(share_token) WHERE is_active = true;

-- ============================================
-- BULK VERIFICATIONS (Developer B2B — multiple properties)
-- ============================================
CREATE TABLE bulk_verification_orders (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  developer_id UUID NOT NULL REFERENCES developer_profiles(id),
  project_id UUID REFERENCES developer_projects(id),
  total_properties INT NOT NULL,
  completed_count INT NOT NULL DEFAULT 0,
  failed_count INT NOT NULL DEFAULT 0,
  status VARCHAR(20) NOT NULL DEFAULT 'PENDING', -- 'PENDING','IN_PROGRESS','COMPLETED','PARTIAL'
  total_amount NUMERIC(12,2) NOT NULL,
  discount_percentage DECIMAL(5,2) DEFAULT 0,
  payment_id UUID REFERENCES payment_orders(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE bulk_verification_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  bulk_order_id UUID NOT NULL REFERENCES bulk_verification_orders(id),
  property_id UUID NOT NULL REFERENCES properties(id),
  verification_request_id UUID REFERENCES verification_requests(id),
  status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
  error_message TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_bvi_order ON bulk_verification_items(bulk_order_id);

-- ============================================
-- BANK BRANCH DETAILS (For loan processing)
-- ============================================
CREATE TABLE bank_branches (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  bank_partner_id UUID NOT NULL REFERENCES bank_partners(id),
  branch_name VARCHAR(255) NOT NULL,
  ifsc_code VARCHAR(11) UNIQUE NOT NULL,
  micr_code VARCHAR(9),
  address TEXT,
  city VARCHAR(100) NOT NULL,
  state VARCHAR(100) NOT NULL,
  pincode VARCHAR(6),
  phone VARCHAR(15),
  email VARCHAR(255),
  branch_manager_name VARCHAR(255),
  is_active BOOLEAN NOT NULL DEFAULT true,
  latitude DECIMAL(10,7),
  longitude DECIMAL(10,7),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_bb_bank ON bank_branches(bank_partner_id);
CREATE INDEX idx_bb_ifsc ON bank_branches(ifsc_code);
CREATE INDEX idx_bb_city ON bank_branches(city, state);

-- ============================================
-- VERIFICATION PAYMENT SPLITS (Multi-party settlement)
-- ============================================
CREATE TABLE payment_splits (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  payment_order_id UUID NOT NULL REFERENCES payment_orders(id),
  recipient_type VARCHAR(20) NOT NULL, -- 'PLATFORM','LAWYER','GST'
  recipient_id UUID,                   -- user_id for lawyer
  amount NUMERIC(10,2) NOT NULL,
  percentage DECIMAL(5,2),
  settlement_status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
  settled_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_ps_order ON payment_splits(payment_order_id);
