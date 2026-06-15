-- MyLegalAdvisor — Additional Production Tables (Gap Analysis)
-- These tables were missing from the initial schema and are REQUIRED for production.

-- ============================================
-- USER DEVICES (Push notifications, device management)
-- ============================================
CREATE TABLE user_devices (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  device_token VARCHAR(512) NOT NULL,  -- FCM/APNs token
  platform VARCHAR(20) NOT NULL,       -- 'ANDROID','IOS','WEB'
  device_model VARCHAR(100),
  os_version VARCHAR(20),
  app_version VARCHAR(20),
  is_active BOOLEAN NOT NULL DEFAULT true,
  last_active_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_device_token UNIQUE (device_token)
);
CREATE INDEX idx_devices_user ON user_devices(user_id) WHERE is_active = true;

-- ============================================
-- USER LOGIN HISTORY (Security audit, suspicious login detection)
-- ============================================
CREATE TABLE user_login_history (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  login_method VARCHAR(30) NOT NULL,   -- 'OTP','GOOGLE','APPLE','BIOMETRIC'
  ip_address INET,
  user_agent VARCHAR(500),
  device_info JSONB,
  location_city VARCHAR(100),
  location_country VARCHAR(50),
  is_suspicious BOOLEAN NOT NULL DEFAULT false,
  suspicious_reason VARCHAR(255),
  status VARCHAR(20) NOT NULL,         -- 'SUCCESS','FAILED','BLOCKED'
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_login_user ON user_login_history(user_id, created_at DESC);
CREATE INDEX idx_login_suspicious ON user_login_history(user_id) WHERE is_suspicious = true;

-- ============================================
-- USER CONSENTS (DPDP Act 2023 compliance — mandatory for India)
-- ============================================
CREATE TABLE user_consents (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  consent_type VARCHAR(50) NOT NULL,   -- 'TERMS','PRIVACY','DATA_PROCESSING','MARKETING','KYC_SHARING','BANK_DATA_SHARING'
  consent_version VARCHAR(20) NOT NULL,-- '1.0', '2.0' — track policy versions
  is_granted BOOLEAN NOT NULL,
  granted_at TIMESTAMPTZ,
  revoked_at TIMESTAMPTZ,
  ip_address INET,
  user_agent VARCHAR(500),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_consent_user ON user_consents(user_id);

-- ============================================
-- DATA DELETION REQUESTS (DPDP Act / Right to be Forgotten)
-- ============================================
CREATE TABLE data_deletion_requests (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  request_type VARCHAR(30) NOT NULL,   -- 'FULL_DELETION','DATA_EXPORT','PARTIAL_DELETION'
  scope JSONB NOT NULL,                -- ["profile","documents","payment_history"]
  reason TEXT,
  status VARCHAR(20) NOT NULL DEFAULT 'PENDING', -- 'PENDING','PROCESSING','COMPLETED','REJECTED'
  processed_by UUID REFERENCES users(id),
  processed_at TIMESTAMPTZ,
  rejection_reason TEXT,
  data_export_file_key VARCHAR(512),   -- S3 key for data export ZIP
  data_export_expires_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================
-- PROPERTY SHARES (Share access with family — PRD §4.4.1)
-- ============================================
CREATE TABLE property_shares (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
  owner_user_id UUID NOT NULL REFERENCES users(id),   -- Who shared
  shared_with_user_id UUID REFERENCES users(id),       -- Registered user
  shared_with_phone VARCHAR(15),                        -- Unregistered invite
  shared_with_email VARCHAR(255),
  permission VARCHAR(20) NOT NULL DEFAULT 'VIEW',      -- 'VIEW','EDIT','MANAGE'
  invite_token VARCHAR(256),                            -- For unregistered users
  invite_expires_at TIMESTAMPTZ,
  accepted_at TIMESTAMPTZ,
  revoked_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT chk_share_target CHECK (
    shared_with_user_id IS NOT NULL OR shared_with_phone IS NOT NULL OR shared_with_email IS NOT NULL
  )
);
CREATE INDEX idx_shares_property ON property_shares(property_id);
CREATE INDEX idx_shares_shared ON property_shares(shared_with_user_id);

-- ============================================
-- REFERRAL SYSTEM (Growth engine)
-- ============================================
CREATE TABLE referral_codes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  code VARCHAR(20) UNIQUE NOT NULL,    -- 'HARISH2026'
  total_referrals INT NOT NULL DEFAULT 0,
  total_earnings NUMERIC(10,2) NOT NULL DEFAULT 0,
  is_active BOOLEAN NOT NULL DEFAULT true,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_referral_code ON referral_codes(code);

CREATE TABLE referrals (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  referrer_id UUID NOT NULL REFERENCES users(id),
  referred_user_id UUID NOT NULL REFERENCES users(id),
  referral_code VARCHAR(20) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'SIGNED_UP', -- 'SIGNED_UP','FIRST_PURCHASE','REWARD_CREDITED'
  reward_amount NUMERIC(8,2),
  reward_credited_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_referral UNIQUE (referred_user_id)
);

-- ============================================
-- COUPONS & PROMOTIONS
-- ============================================
CREATE TABLE coupons (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  code VARCHAR(30) UNIQUE NOT NULL,
  description VARCHAR(500),
  discount_type VARCHAR(20) NOT NULL,  -- 'PERCENTAGE','FLAT'
  discount_value NUMERIC(10,2) NOT NULL,
  max_discount NUMERIC(10,2),          -- Cap for percentage discounts
  min_order_amount NUMERIC(10,2) DEFAULT 0,
  applicable_purposes JSONB DEFAULT '[]', -- ['VERIFICATION_FEE','SUBSCRIPTION']
  max_uses INT,                        -- Total usage limit
  max_uses_per_user INT DEFAULT 1,
  current_uses INT NOT NULL DEFAULT 0,
  valid_from TIMESTAMPTZ NOT NULL,
  valid_until TIMESTAMPTZ NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT true,
  created_by UUID REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE coupon_usages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  coupon_id UUID NOT NULL REFERENCES coupons(id),
  user_id UUID NOT NULL REFERENCES users(id),
  payment_order_id UUID REFERENCES payment_orders(id),
  discount_applied NUMERIC(10,2) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_coupon_usage UNIQUE (coupon_id, user_id, payment_order_id)
);

-- ============================================
-- CMS / CONTENT MANAGEMENT (PRD §4.5.4)
-- ============================================
CREATE TABLE cms_categories (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(100) NOT NULL,
  slug VARCHAR(100) UNIQUE NOT NULL,
  parent_id UUID REFERENCES cms_categories(id),
  display_order INT NOT NULL DEFAULT 0,
  is_active BOOLEAN NOT NULL DEFAULT true,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE cms_articles (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  category_id UUID REFERENCES cms_categories(id),
  title VARCHAR(500) NOT NULL,
  slug VARCHAR(500) UNIQUE NOT NULL,
  content TEXT NOT NULL,
  excerpt VARCHAR(1000),
  cover_image_key VARCHAR(512),
  author_id UUID NOT NULL REFERENCES users(id),
  status VARCHAR(20) NOT NULL DEFAULT 'DRAFT', -- 'DRAFT','PUBLISHED','ARCHIVED'
  published_at TIMESTAMPTZ,
  tags JSONB DEFAULT '[]',
  language VARCHAR(10) NOT NULL DEFAULT 'en',
  view_count INT NOT NULL DEFAULT 0,
  is_featured BOOLEAN NOT NULL DEFAULT false,
  seo_title VARCHAR(255),
  seo_description VARCHAR(500),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_articles_slug ON cms_articles(slug);
CREATE INDEX idx_articles_published ON cms_articles(published_at DESC) WHERE status = 'PUBLISHED';

CREATE TABLE faqs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  category VARCHAR(100) NOT NULL,      -- 'GENERAL','VERIFICATION','LOAN','PAYMENT','LEGAL'
  question TEXT NOT NULL,
  answer TEXT NOT NULL,
  language VARCHAR(10) NOT NULL DEFAULT 'en',
  display_order INT NOT NULL DEFAULT 0,
  is_active BOOLEAN NOT NULL DEFAULT true,
  helpful_count INT NOT NULL DEFAULT 0,
  not_helpful_count INT NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================
-- ANNOUNCEMENTS (System-wide banners)
-- ============================================
CREATE TABLE announcements (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title VARCHAR(255) NOT NULL,
  body TEXT NOT NULL,
  announcement_type VARCHAR(30) NOT NULL, -- 'INFO','WARNING','MAINTENANCE','PROMOTION'
  target_roles JSONB DEFAULT '[]',     -- Empty = all roles
  target_cities JSONB DEFAULT '[]',    -- Empty = all cities
  action_url VARCHAR(512),
  is_dismissible BOOLEAN NOT NULL DEFAULT true,
  starts_at TIMESTAMPTZ NOT NULL,
  ends_at TIMESTAMPTZ,
  is_active BOOLEAN NOT NULL DEFAULT true,
  created_by UUID NOT NULL REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE announcement_dismissals (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  announcement_id UUID NOT NULL REFERENCES announcements(id),
  user_id UUID NOT NULL REFERENCES users(id),
  dismissed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_dismissal UNIQUE (announcement_id, user_id)
);

-- ============================================
-- B2B API ACCESS (PRD §7.1 — API Access revenue)
-- ============================================
CREATE TABLE api_keys (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_name VARCHAR(255) NOT NULL,
  contact_email VARCHAR(255) NOT NULL,
  key_hash VARCHAR(256) NOT NULL,      -- SHA-256 of the API key
  key_prefix VARCHAR(10) NOT NULL,     -- First 8 chars for identification
  scopes JSONB NOT NULL,               -- ['verification:read','property:write']
  rate_limit_per_minute INT NOT NULL DEFAULT 60,
  rate_limit_per_day INT NOT NULL DEFAULT 10000,
  is_active BOOLEAN NOT NULL DEFAULT true,
  expires_at TIMESTAMPTZ,
  last_used_at TIMESTAMPTZ,
  total_requests BIGINT NOT NULL DEFAULT 0,
  created_by UUID NOT NULL REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_api_keys_prefix ON api_keys(key_prefix) WHERE is_active = true;

CREATE TABLE api_usage_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  api_key_id UUID NOT NULL REFERENCES api_keys(id),
  endpoint VARCHAR(255) NOT NULL,
  method VARCHAR(10) NOT NULL,
  status_code INT NOT NULL,
  response_time_ms INT,
  request_body_size INT,
  response_body_size INT,
  ip_address INET,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_api_usage_key ON api_usage_logs(api_key_id, created_at DESC);
-- Partition by month for high-volume

-- ============================================
-- WEBHOOK SUBSCRIPTIONS (B2B partners receive events)
-- ============================================
CREATE TABLE webhook_subscriptions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  api_key_id UUID NOT NULL REFERENCES api_keys(id),
  url VARCHAR(512) NOT NULL,
  secret_hash VARCHAR(256) NOT NULL,   -- For HMAC-SHA256 signature
  events JSONB NOT NULL,               -- ['verification.completed','loan.sanctioned']
  is_active BOOLEAN NOT NULL DEFAULT true,
  failure_count INT NOT NULL DEFAULT 0,
  last_triggered_at TIMESTAMPTZ,
  last_failure_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE webhook_delivery_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  subscription_id UUID NOT NULL REFERENCES webhook_subscriptions(id),
  event_type VARCHAR(100) NOT NULL,
  payload JSONB NOT NULL,
  response_status INT,
  response_body TEXT,
  response_time_ms INT,
  attempt_number INT NOT NULL DEFAULT 1,
  status VARCHAR(20) NOT NULL,         -- 'SUCCESS','FAILED','PENDING_RETRY'
  next_retry_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_wdl_sub ON webhook_delivery_logs(subscription_id, created_at DESC);

-- ============================================
-- EMAIL / SMS TEMPLATES (Template-based comms)
-- ============================================
CREATE TABLE message_templates (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  template_key VARCHAR(100) UNIQUE NOT NULL, -- 'OTP_LOGIN','VERIFICATION_COMPLETE','LOAN_APPROVED'
  channel notification_channel_enum NOT NULL,
  subject VARCHAR(500),                -- For email
  body_template TEXT NOT NULL,         -- With {{variable}} placeholders
  variables JSONB NOT NULL DEFAULT '[]', -- ['userName','propertyName','reportUrl']
  language VARCHAR(10) NOT NULL DEFAULT 'en',
  is_active BOOLEAN NOT NULL DEFAULT true,
  provider_template_id VARCHAR(100),   -- MSG91/SendGrid template ID
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================
-- STATE LAND RECORD PORTAL CONFIGS
-- ============================================
CREATE TABLE state_portal_configs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  state_code VARCHAR(5) NOT NULL,      -- 'KA','TS','AP','MH'
  state_name VARCHAR(100) NOT NULL,
  portal_name VARCHAR(100) NOT NULL,   -- 'Bhoomi','Dharani','Bhulekh'
  portal_url VARCHAR(512),
  api_base_url VARCHAR(512),
  integration_type VARCHAR(30) NOT NULL, -- 'API','SCRAPER','MANUAL'
  auth_config_encrypted JSONB,
  is_active BOOLEAN NOT NULL DEFAULT true,
  supported_features JSONB DEFAULT '[]', -- ['RTC','MUTATION','EC','KHATA']
  last_health_check_at TIMESTAMPTZ,
  health_status VARCHAR(20) DEFAULT 'UNKNOWN',
  notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_state_portal UNIQUE (state_code)
);

-- ============================================
-- OCR PROCESSING LOGS (Detailed AI audit trail)
-- ============================================
CREATE TABLE ocr_processing_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  document_id UUID NOT NULL REFERENCES property_documents(id),
  model_name VARCHAR(100) NOT NULL,    -- 'google-cloud-vision-v2','tesseract-5.0'
  model_version VARCHAR(50),
  processing_started_at TIMESTAMPTZ NOT NULL,
  processing_completed_at TIMESTAMPTZ,
  processing_duration_ms INT,
  pages_processed INT,
  confidence_avg DECIMAL(5,4),
  confidence_min DECIMAL(5,4),
  language_detected VARCHAR(20),
  entities_extracted INT DEFAULT 0,
  errors JSONB,
  cost_units DECIMAL(8,4),            -- API cost tracking
  raw_response_key VARCHAR(512),       -- S3 key for full API response
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_ocr_log_doc ON ocr_processing_logs(document_id);

-- ============================================
-- LAWYER BANK ACCOUNTS (For payouts)
-- ============================================
CREATE TABLE lawyer_bank_accounts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lawyer_id UUID NOT NULL REFERENCES users(id),
  account_holder_name VARCHAR(255) NOT NULL,
  account_number_encrypted VARCHAR(512) NOT NULL,
  account_number_masked VARCHAR(20) NOT NULL, -- '****1234'
  ifsc_code VARCHAR(11) NOT NULL,
  bank_name VARCHAR(255) NOT NULL,
  branch_name VARCHAR(255),
  account_type VARCHAR(20) DEFAULT 'SAVINGS', -- 'SAVINGS','CURRENT'
  is_primary BOOLEAN NOT NULL DEFAULT true,
  is_verified BOOLEAN NOT NULL DEFAULT false,
  razorpay_fund_account_id VARCHAR(100),
  razorpay_contact_id VARCHAR(100),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_lba_lawyer ON lawyer_bank_accounts(lawyer_id);

-- ============================================
-- REPORT ACCESS LOGS (Who viewed/downloaded reports)
-- ============================================
CREATE TABLE report_access_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  report_id UUID NOT NULL REFERENCES verification_reports(id),
  accessed_by UUID NOT NULL REFERENCES users(id),
  access_type VARCHAR(20) NOT NULL,    -- 'VIEW','DOWNLOAD','SHARE','PRINT'
  shared_with_email VARCHAR(255),
  ip_address INET,
  user_agent VARCHAR(500),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_ral_report ON report_access_logs(report_id);

-- ============================================
-- USER SAVED SEARCHES
-- ============================================
CREATE TABLE user_saved_searches (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  search_type VARCHAR(30) NOT NULL,    -- 'LAWYER','PROPERTY','LOAN_PRODUCT'
  name VARCHAR(255),
  filters JSONB NOT NULL,              -- {city, specialization, rating_min, etc.}
  is_alert_enabled BOOLEAN NOT NULL DEFAULT false, -- Email when new matches
  last_alerted_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_saved_search_user ON user_saved_searches(user_id);

-- ============================================
-- USER ACTIVITY / ANALYTICS EVENTS
-- ============================================
CREATE TABLE user_activity_events (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id),   -- NULL for anonymous
  session_id VARCHAR(100),
  event_name VARCHAR(100) NOT NULL,    -- 'PAGE_VIEW','BUTTON_CLICK','SEARCH','DOCUMENT_UPLOAD'
  event_category VARCHAR(50),          -- 'NAVIGATION','PROPERTY','LOAN','LAWYER'
  event_data JSONB,                    -- {page, element_id, search_query, etc.}
  platform VARCHAR(20),                -- 'WEB','ANDROID','IOS'
  ip_address INET,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_activity_user ON user_activity_events(user_id, created_at DESC);
CREATE INDEX idx_activity_event ON user_activity_events(event_name, created_at DESC);
-- MUST be partitioned by month in production

-- ============================================
-- PLATFORM FEEDBACK / NPS
-- ============================================
CREATE TABLE platform_feedback (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  feedback_type VARCHAR(30) NOT NULL,  -- 'NPS','CSAT','BUG_REPORT','FEATURE_REQUEST','GENERAL'
  score INT CHECK (score >= 0 AND score <= 10), -- NPS score
  message TEXT,
  page_url VARCHAR(512),
  screenshot_key VARCHAR(512),
  status VARCHAR(20) NOT NULL DEFAULT 'NEW', -- 'NEW','REVIEWED','ACTIONED','CLOSED'
  admin_notes TEXT,
  reviewed_by UUID REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_feedback_status ON platform_feedback(status) WHERE status != 'CLOSED';

-- ============================================
-- VERIFICATION CHECKLISTS (Lawyer workflow)
-- ============================================
CREATE TABLE verification_checklist_templates (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  verification_type verification_type_enum NOT NULL,
  property_type property_type_enum,    -- NULL = applies to all
  state VARCHAR(100),                  -- NULL = applies to all states
  items JSONB NOT NULL,                -- [{order, title, description, is_mandatory}]
  version INT NOT NULL DEFAULT 1,
  is_active BOOLEAN NOT NULL DEFAULT true,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE verification_checklist_responses (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  verification_id UUID NOT NULL REFERENCES verification_requests(id),
  template_id UUID NOT NULL REFERENCES verification_checklist_templates(id),
  lawyer_id UUID NOT NULL REFERENCES users(id),
  responses JSONB NOT NULL,            -- [{item_order, is_checked, notes, evidence_doc_id}]
  completed_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_vcr_verification ON verification_checklist_responses(verification_id);

-- ============================================
-- DOCUMENT VERSIONS (Version history)
-- ============================================
CREATE TABLE document_versions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  document_id UUID NOT NULL REFERENCES property_documents(id),
  version_number INT NOT NULL,
  file_key VARCHAR(512) NOT NULL,
  file_size_bytes INT NOT NULL,
  change_description VARCHAR(500),
  uploaded_by UUID NOT NULL REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_doc_version UNIQUE (document_id, version_number)
);

-- ============================================
-- IDEMPOTENCY KEYS (Prevent duplicate operations)
-- ============================================
CREATE TABLE idempotency_keys (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  key VARCHAR(256) UNIQUE NOT NULL,
  user_id UUID NOT NULL REFERENCES users(id),
  endpoint VARCHAR(255) NOT NULL,
  response_status INT,
  response_body JSONB,
  expires_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_idemp_key ON idempotency_keys(key);
CREATE INDEX idx_idemp_expire ON idempotency_keys(expires_at);
