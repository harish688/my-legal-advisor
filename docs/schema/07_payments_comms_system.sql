-- MyLegalAdvisor — Payments, Communication & System Tables

-- ============================================
-- PAYMENT ORDERS
-- ============================================
CREATE TABLE payment_orders (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  amount NUMERIC(10,2) NOT NULL,
  currency VARCHAR(3) NOT NULL DEFAULT 'INR',
  purpose payment_purpose_enum NOT NULL,
  description VARCHAR(500),
  razorpay_order_id VARCHAR(100) UNIQUE,
  status payment_status_enum NOT NULL DEFAULT 'CREATED',
  metadata JSONB,                      -- {verification_id, consultation_id, etc.}
  expires_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_po_user ON payment_orders(user_id);
CREATE INDEX idx_po_razorpay ON payment_orders(razorpay_order_id);

-- ============================================
-- PAYMENT TRANSACTIONS
-- ============================================
CREATE TABLE payment_transactions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  payment_order_id UUID NOT NULL REFERENCES payment_orders(id),
  razorpay_payment_id VARCHAR(100) UNIQUE,
  razorpay_signature VARCHAR(512),
  amount NUMERIC(10,2) NOT NULL,
  currency VARCHAR(3) NOT NULL DEFAULT 'INR',
  method VARCHAR(50),                  -- 'UPI','CARD','NETBANKING','WALLET'
  bank VARCHAR(100),
  wallet VARCHAR(50),
  vpa VARCHAR(100),                    -- UPI VPA
  card_last4 VARCHAR(4),
  status payment_status_enum NOT NULL,
  error_code VARCHAR(50),
  error_description VARCHAR(500),
  fee NUMERIC(8,2),                    -- Razorpay fee
  tax NUMERIC(8,2),                    -- GST on fee
  settled_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_pt_order ON payment_transactions(payment_order_id);
CREATE INDEX idx_pt_razorpay ON payment_transactions(razorpay_payment_id);

-- ============================================
-- REFUNDS
-- ============================================
CREATE TABLE refunds (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  payment_transaction_id UUID NOT NULL REFERENCES payment_transactions(id),
  razorpay_refund_id VARCHAR(100) UNIQUE,
  amount NUMERIC(10,2) NOT NULL,
  reason TEXT NOT NULL,
  status refund_status_enum NOT NULL DEFAULT 'INITIATED',
  initiated_by UUID NOT NULL REFERENCES users(id),
  processed_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_refunds_txn ON refunds(payment_transaction_id);

-- ============================================
-- INVOICES
-- ============================================
CREATE TABLE invoices (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  invoice_number VARCHAR(50) UNIQUE NOT NULL, -- 'MLA-INV-2026-00001'
  user_id UUID NOT NULL REFERENCES users(id),
  payment_order_id UUID REFERENCES payment_orders(id),
  subtotal NUMERIC(10,2) NOT NULL,
  gst_percentage DECIMAL(5,2) DEFAULT 18.00,
  gst_amount NUMERIC(10,2) NOT NULL,
  total NUMERIC(10,2) NOT NULL,
  billing_name VARCHAR(255) NOT NULL,
  billing_address TEXT,
  billing_gstin VARCHAR(15),
  pdf_file_key VARCHAR(512),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_invoices_user ON invoices(user_id);

-- ============================================
-- SUBSCRIPTION PLANS
-- ============================================
CREATE TABLE subscription_plans (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(100) NOT NULL,          -- 'Free','Basic','Premium','Enterprise'
  slug VARCHAR(50) UNIQUE NOT NULL,
  description TEXT,
  price_monthly NUMERIC(8,2) NOT NULL,
  price_yearly NUMERIC(8,2) NOT NULL,
  features JSONB NOT NULL,             -- [{feature, limit, description}]
  max_properties INT,
  max_verifications_per_month INT,
  max_document_storage_mb INT,
  includes_monitoring BOOLEAN DEFAULT false,
  includes_priority_support BOOLEAN DEFAULT false,
  is_active BOOLEAN NOT NULL DEFAULT true,
  display_order INT NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================
-- USER SUBSCRIPTIONS
-- ============================================
CREATE TABLE user_subscriptions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  plan_id UUID NOT NULL REFERENCES subscription_plans(id),
  status subscription_status_enum NOT NULL DEFAULT 'ACTIVE',
  billing_cycle VARCHAR(10) NOT NULL DEFAULT 'MONTHLY', -- 'MONTHLY','YEARLY'
  razorpay_subscription_id VARCHAR(100),
  current_period_start DATE NOT NULL,
  current_period_end DATE NOT NULL,
  cancelled_at TIMESTAMPTZ,
  cancellation_reason TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_usub_user ON user_subscriptions(user_id);
CREATE INDEX idx_usub_active ON user_subscriptions(user_id) WHERE status = 'ACTIVE';

-- ============================================
-- NOTIFICATIONS
-- ============================================
CREATE TABLE notifications (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  type notification_type_enum NOT NULL,
  channel notification_channel_enum NOT NULL DEFAULT 'IN_APP',
  title VARCHAR(255) NOT NULL,
  body TEXT NOT NULL,
  data JSONB,                          -- {entity_type, entity_id, action_url}
  is_read BOOLEAN NOT NULL DEFAULT false,
  read_at TIMESTAMPTZ,
  sent_at TIMESTAMPTZ,
  delivered_at TIMESTAMPTZ,
  external_id VARCHAR(100),           -- SMS/email provider message ID
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_notif_user ON notifications(user_id);
CREATE INDEX idx_notif_unread ON notifications(user_id) WHERE is_read = false;

-- ============================================
-- NOTIFICATION PREFERENCES
-- ============================================
CREATE TABLE notification_preferences (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  notification_type notification_type_enum NOT NULL,
  in_app BOOLEAN NOT NULL DEFAULT true,
  sms BOOLEAN NOT NULL DEFAULT true,
  email BOOLEAN NOT NULL DEFAULT true,
  push BOOLEAN NOT NULL DEFAULT true,
  whatsapp BOOLEAN NOT NULL DEFAULT false,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_notif_pref UNIQUE (user_id, notification_type)
);

-- ============================================
-- CHAT ROOMS
-- ============================================
CREATE TABLE chat_rooms (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  room_type chat_room_type_enum NOT NULL,
  reference_type VARCHAR(50),          -- 'VERIFICATION','CONSULTATION','SUPPORT'
  reference_id UUID,
  created_by UUID NOT NULL REFERENCES users(id),
  is_active BOOLEAN NOT NULL DEFAULT true,
  closed_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================
-- CHAT MESSAGES
-- ============================================
CREATE TABLE chat_messages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  room_id UUID NOT NULL REFERENCES chat_rooms(id),
  sender_id UUID NOT NULL REFERENCES users(id),
  message_type VARCHAR(20) NOT NULL DEFAULT 'TEXT', -- 'TEXT','FILE','IMAGE','SYSTEM'
  content TEXT NOT NULL,
  file_key VARCHAR(512),
  file_name VARCHAR(255),
  is_read BOOLEAN NOT NULL DEFAULT false,
  read_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_chat_room ON chat_messages(room_id, created_at DESC);

-- Chat room participants (many-to-many)
CREATE TABLE chat_room_participants (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  room_id UUID NOT NULL REFERENCES chat_rooms(id),
  user_id UUID NOT NULL REFERENCES users(id),
  joined_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  left_at TIMESTAMPTZ,
  CONSTRAINT uq_chat_participant UNIQUE (room_id, user_id)
);

-- ============================================
-- SUPPORT TICKETS
-- ============================================
CREATE TABLE support_tickets (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  ticket_number VARCHAR(20) UNIQUE NOT NULL, -- 'MLA-TKT-00001'
  user_id UUID NOT NULL REFERENCES users(id),
  assigned_to UUID REFERENCES users(id),
  category VARCHAR(100) NOT NULL,      -- 'PAYMENT','VERIFICATION','LOAN','TECHNICAL','OTHER'
  subject VARCHAR(500) NOT NULL,
  description TEXT NOT NULL,
  priority ticket_priority_enum NOT NULL DEFAULT 'MEDIUM',
  status ticket_status_enum NOT NULL DEFAULT 'OPEN',
  resolution TEXT,
  resolved_at TIMESTAMPTZ,
  chat_room_id UUID REFERENCES chat_rooms(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_tickets_user ON support_tickets(user_id);
CREATE INDEX idx_tickets_status ON support_tickets(status) WHERE status != 'CLOSED';
CREATE INDEX idx_tickets_assigned ON support_tickets(assigned_to) WHERE status NOT IN ('RESOLVED','CLOSED');

-- ============================================
-- AUDIT LOGS
-- ============================================
CREATE TABLE audit_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  actor_id UUID REFERENCES users(id),  -- NULL for system actions
  action VARCHAR(100) NOT NULL,        -- 'CREATE','UPDATE','DELETE','VIEW','DOWNLOAD','LOGIN'
  entity_type VARCHAR(50) NOT NULL,    -- 'PROPERTY','VERIFICATION','LOAN','USER'
  entity_id UUID,
  changes JSONB,                       -- {field: {old, new}}
  ip_address INET,
  user_agent VARCHAR(500),
  session_id UUID,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_audit_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_actor ON audit_logs(actor_id);
CREATE INDEX idx_audit_date ON audit_logs(created_at DESC);
-- Partition by month for performance (recommended for production)

-- ============================================
-- SYSTEM CONFIGS
-- ============================================
CREATE TABLE system_configs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  config_key VARCHAR(100) UNIQUE NOT NULL,
  config_value JSONB NOT NULL,
  description VARCHAR(500),
  is_sensitive BOOLEAN NOT NULL DEFAULT false,
  updated_by UUID REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================
-- FEATURE FLAGS
-- ============================================
CREATE TABLE feature_flags (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  flag_key VARCHAR(100) UNIQUE NOT NULL,
  is_enabled BOOLEAN NOT NULL DEFAULT false,
  description VARCHAR(500),
  owner VARCHAR(100),                  -- Team/person responsible
  enabled_for_roles JSONB DEFAULT '[]',-- Role-specific flags
  enabled_for_users JSONB DEFAULT '[]',-- User-specific flags (beta)
  expires_at TIMESTAMPTZ,             -- Auto-disable date
  cleanup_ticket VARCHAR(50),          -- Ticket to remove flag
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================
-- API RATE LIMITS
-- ============================================
CREATE TABLE api_rate_limits (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  route_pattern VARCHAR(255) NOT NULL, -- '/api/v1/auth/*'
  method VARCHAR(10) NOT NULL,         -- 'GET','POST','ALL'
  max_requests INT NOT NULL,
  window_seconds INT NOT NULL,         -- Time window
  applies_to VARCHAR(20) NOT NULL DEFAULT 'ALL', -- 'ALL','AUTHENTICATED','ANONYMOUS'
  is_active BOOLEAN NOT NULL DEFAULT true,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================
-- SCHEDULED JOBS
-- ============================================
CREATE TABLE scheduled_jobs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  job_name VARCHAR(100) NOT NULL,
  job_type VARCHAR(50) NOT NULL,       -- 'CRON','ONE_TIME','RECURRING'
  cron_expression VARCHAR(50),         -- '0 0 * * *' for daily
  handler VARCHAR(255) NOT NULL,       -- 'PropertyMonitorJob', 'PayoutJob'
  params JSONB DEFAULT '{}',
  status job_status_enum NOT NULL DEFAULT 'PENDING',
  last_run_at TIMESTAMPTZ,
  next_run_at TIMESTAMPTZ,
  last_run_duration_ms INT,
  last_error TEXT,
  retry_count INT NOT NULL DEFAULT 0,
  max_retries INT NOT NULL DEFAULT 3,
  is_active BOOLEAN NOT NULL DEFAULT true,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_jobs_next ON scheduled_jobs(next_run_at) WHERE is_active = true;
