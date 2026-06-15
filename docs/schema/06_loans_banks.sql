-- MyLegalAdvisor — Loan & Bank Partner Tables

-- ============================================
-- BANK PARTNERS
-- ============================================
CREATE TABLE bank_partners (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) NOT NULL,
  short_name VARCHAR(50) NOT NULL,
  logo_url VARCHAR(512),
  bank_type VARCHAR(50) NOT NULL,      -- 'PUBLIC_SECTOR','PRIVATE','NBFC','HFC'
  website_url VARCHAR(512),
  contact_email VARCHAR(255),
  contact_phone VARCHAR(15),
  is_active BOOLEAN NOT NULL DEFAULT true,
  integration_type VARCHAR(50) NOT NULL DEFAULT 'MANUAL', -- 'API','MANUAL','EMAIL'
  onboarded_at DATE,
  commission_percentage DECIMAL(5,2),  -- Platform commission on disbursed loans
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================
-- BANK LOAN PRODUCTS
-- ============================================
CREATE TABLE bank_loan_products (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  bank_id UUID NOT NULL REFERENCES bank_partners(id),
  loan_type loan_type_enum NOT NULL,
  product_name VARCHAR(255) NOT NULL,
  min_amount NUMERIC(15,2) NOT NULL,
  max_amount NUMERIC(15,2) NOT NULL,
  min_tenure_months INT NOT NULL,
  max_tenure_months INT NOT NULL,
  interest_rate_min DECIMAL(5,2) NOT NULL,
  interest_rate_max DECIMAL(5,2) NOT NULL,
  processing_fee_percentage DECIMAL(5,2),
  processing_fee_flat NUMERIC(10,2),
  prepayment_charges TEXT,
  min_age INT DEFAULT 21,
  max_age INT DEFAULT 65,
  min_income NUMERIC(15,2),
  min_credit_score INT DEFAULT 650,
  eligible_employment JSONB DEFAULT '["SALARIED","SELF_EMPLOYED","BUSINESS"]',
  features JSONB,                      -- [{feature, description}]
  is_active BOOLEAN NOT NULL DEFAULT true,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_blp_bank ON bank_loan_products(bank_id);
CREATE INDEX idx_blp_type ON bank_loan_products(loan_type) WHERE is_active = true;

-- ============================================
-- BANK API CONFIGS
-- ============================================
CREATE TABLE bank_api_configs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  bank_id UUID NOT NULL REFERENCES bank_partners(id),
  api_base_url VARCHAR(512),
  auth_type VARCHAR(50),               -- 'API_KEY','OAUTH2','BASIC'
  credentials_encrypted JSONB,         -- AES-256 encrypted API creds
  webhook_url VARCHAR(512),
  webhook_secret_encrypted VARCHAR(512),
  is_active BOOLEAN NOT NULL DEFAULT true,
  last_health_check_at TIMESTAMPTZ,
  health_status VARCHAR(20) DEFAULT 'UNKNOWN', -- 'HEALTHY','DEGRADED','DOWN'
  rate_limit_per_minute INT DEFAULT 60,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_bank_api UNIQUE (bank_id)
);

-- ============================================
-- LOAN APPLICATIONS
-- ============================================
CREATE TABLE loan_applications (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  property_id UUID NOT NULL REFERENCES properties(id),
  verification_report_id UUID REFERENCES verification_reports(id),
  loan_type loan_type_enum NOT NULL,
  requested_amount NUMERIC(15,2) NOT NULL,
  tenure_months INT NOT NULL,
  employment_type employment_enum NOT NULL,
  monthly_income NUMERIC(15,2) NOT NULL,
  annual_income NUMERIC(15,2),
  employer_name VARCHAR(255),
  work_experience_years INT,
  existing_emi NUMERIC(10,2) DEFAULT 0,
  existing_loans_count INT DEFAULT 0,
  credit_score INT,
  credit_score_source VARCHAR(50),     -- 'CIBIL','EXPERIAN','EQUIFAX'
  credit_score_fetched_at TIMESTAMPTZ,
  co_applicant_name VARCHAR(255),
  co_applicant_income NUMERIC(15,2),
  status loan_app_status_enum NOT NULL DEFAULT 'DRAFT',
  notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_loan_app_user ON loan_applications(user_id);
CREATE INDEX idx_loan_app_property ON loan_applications(property_id);
CREATE INDEX idx_loan_app_status ON loan_applications(status);

-- ============================================
-- LOAN ELIGIBILITY CHECKS
-- ============================================
CREATE TABLE loan_eligibility_checks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  loan_application_id UUID NOT NULL REFERENCES loan_applications(id),
  bank_product_id UUID NOT NULL REFERENCES bank_loan_products(id),
  is_eligible BOOLEAN NOT NULL,
  max_eligible_amount NUMERIC(15,2),
  suggested_tenure_months INT,
  indicative_rate DECIMAL(5,2),
  indicative_emi NUMERIC(10,2),
  rejection_reasons JSONB,             -- ["Low credit score", "Income insufficient"]
  checked_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_elig_loan ON loan_eligibility_checks(loan_application_id);

-- ============================================
-- BANK OFFERS
-- ============================================
CREATE TABLE bank_offers (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  loan_application_id UUID NOT NULL REFERENCES loan_applications(id),
  bank_partner_id UUID NOT NULL REFERENCES bank_partners(id),
  bank_product_id UUID REFERENCES bank_loan_products(id),
  interest_rate DECIMAL(5,2) NOT NULL,
  interest_type VARCHAR(20) DEFAULT 'FLOATING', -- 'FIXED','FLOATING','HYBRID'
  processing_fee NUMERIC(10,2),
  approved_amount NUMERIC(15,2),
  approved_tenure_months INT,
  emi_amount NUMERIC(10,2),
  total_interest NUMERIC(15,2),
  total_payable NUMERIC(15,2),
  prepayment_charges TEXT,
  insurance_required BOOLEAN DEFAULT false,
  special_conditions TEXT,
  status bank_offer_status_enum NOT NULL DEFAULT 'PENDING',
  sanction_letter_key VARCHAR(512),
  sanction_date DATE,
  offer_valid_until DATE,
  bank_reference_number VARCHAR(100),
  bank_officer_name VARCHAR(255),
  bank_officer_phone VARCHAR(15),
  bank_officer_email VARCHAR(255),
  user_accepted_at TIMESTAMPTZ,
  user_declined_at TIMESTAMPTZ,
  decline_reason TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_offers_loan ON bank_offers(loan_application_id);
CREATE INDEX idx_offers_bank ON bank_offers(bank_partner_id);
CREATE INDEX idx_offers_status ON bank_offers(status);

-- ============================================
-- LOAN DOCUMENTS
-- ============================================
CREATE TABLE loan_documents (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  loan_application_id UUID NOT NULL REFERENCES loan_applications(id),
  document_type VARCHAR(100) NOT NULL,  -- 'SALARY_SLIP','BANK_STATEMENT','ITR','FORM_16','ID_PROOF'
  file_key VARCHAR(512) NOT NULL,
  file_name VARCHAR(255) NOT NULL,
  file_size_bytes INT,
  submitted_to_banks JSONB DEFAULT '[]', -- [bank_partner_ids]
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_loan_docs ON loan_documents(loan_application_id);

-- ============================================
-- LOAN STATUS HISTORY
-- ============================================
CREATE TABLE loan_status_history (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  loan_application_id UUID NOT NULL REFERENCES loan_applications(id),
  bank_partner_id UUID REFERENCES bank_partners(id),
  from_status VARCHAR(50),
  to_status VARCHAR(50) NOT NULL,
  notes TEXT,
  updated_by UUID REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_lsh_loan ON loan_status_history(loan_application_id);

-- ============================================
-- LOAN DISBURSEMENTS
-- ============================================
CREATE TABLE loan_disbursements (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  loan_application_id UUID NOT NULL REFERENCES loan_applications(id),
  bank_offer_id UUID NOT NULL REFERENCES bank_offers(id),
  disbursement_number INT NOT NULL DEFAULT 1,
  amount NUMERIC(15,2) NOT NULL,
  disbursement_date DATE NOT NULL,
  status disbursement_status_enum NOT NULL DEFAULT 'PENDING',
  bank_reference VARCHAR(100),
  disbursed_to VARCHAR(255),           -- Builder/seller name
  disbursed_to_account VARCHAR(50),
  remarks TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_disbursement_loan ON loan_disbursements(loan_application_id);

-- ============================================
-- EMI SCHEDULES
-- ============================================
CREATE TABLE emi_schedules (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  loan_application_id UUID NOT NULL REFERENCES loan_applications(id),
  bank_offer_id UUID NOT NULL REFERENCES bank_offers(id),
  installment_number INT NOT NULL,
  due_date DATE NOT NULL,
  emi_amount NUMERIC(10,2) NOT NULL,
  principal_component NUMERIC(10,2) NOT NULL,
  interest_component NUMERIC(10,2) NOT NULL,
  outstanding_principal NUMERIC(15,2) NOT NULL,
  is_paid BOOLEAN NOT NULL DEFAULT false,
  paid_date DATE,
  paid_amount NUMERIC(10,2),
  penalty_amount NUMERIC(8,2) DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_emi_loan ON emi_schedules(loan_application_id);
CREATE INDEX idx_emi_due ON emi_schedules(due_date) WHERE is_paid = false;

-- ============================================
-- LOAN COMPARISONS (User's saved comparisons)
-- ============================================
CREATE TABLE loan_comparisons (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  name VARCHAR(255),
  offer_ids JSONB NOT NULL DEFAULT '[]', -- [bank_offer_ids]
  notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_comp_user ON loan_comparisons(user_id);

-- ============================================
-- BANK LEAD TRACKING
-- ============================================
CREATE TABLE bank_lead_tracking (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  bank_partner_id UUID NOT NULL REFERENCES bank_partners(id),
  loan_application_id UUID NOT NULL REFERENCES loan_applications(id),
  lead_status VARCHAR(50) NOT NULL DEFAULT 'SUBMITTED',
  submitted_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  bank_acknowledged_at TIMESTAMPTZ,
  converted_at TIMESTAMPTZ,
  lead_fee NUMERIC(10,2),
  is_fee_collected BOOLEAN NOT NULL DEFAULT false,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_blt_bank ON bank_lead_tracking(bank_partner_id);

-- ============================================
-- BANK COMMISSIONS
-- ============================================
CREATE TABLE bank_commissions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  bank_partner_id UUID NOT NULL REFERENCES bank_partners(id),
  loan_application_id UUID NOT NULL REFERENCES loan_applications(id),
  disbursed_amount NUMERIC(15,2) NOT NULL,
  commission_percentage DECIMAL(5,2) NOT NULL,
  commission_amount NUMERIC(10,2) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'PENDING', -- PENDING, INVOICED, PAID
  invoice_id UUID,
  paid_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_bc_bank ON bank_commissions(bank_partner_id);
