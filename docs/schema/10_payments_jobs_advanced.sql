-- MyLegalAdvisor — Advanced Payments & Job Orchestration
-- Covers: Retry logic, webhook dedup, settlements, disputes, dead letter queue,
-- job execution logs, payment recovery, fraud detection, reconciliation

-- ============================================
-- PAYMENT RETRY ATTEMPTS
-- Track every retry for failed payments with exponential backoff
-- ============================================
CREATE TABLE payment_retry_attempts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  payment_order_id UUID NOT NULL REFERENCES payment_orders(id),
  attempt_number INT NOT NULL,
  retry_reason VARCHAR(100) NOT NULL,   -- 'GATEWAY_TIMEOUT','BANK_DECLINED','INSUFFICIENT_FUNDS','NETWORK_ERROR'
  razorpay_payment_id VARCHAR(100),
  status VARCHAR(20) NOT NULL,          -- 'INITIATED','SUCCESS','FAILED','ABANDONED'
  error_code VARCHAR(50),
  error_description VARCHAR(500),
  gateway_response JSONB,               -- Raw Razorpay response
  scheduled_at TIMESTAMPTZ NOT NULL,    -- When this retry was scheduled
  executed_at TIMESTAMPTZ,              -- When actually executed
  next_retry_at TIMESTAMPTZ,            -- Exponential backoff: 5m, 30m, 2h, 12h, 24h
  ip_address INET,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_pra_order ON payment_retry_attempts(payment_order_id);
CREATE INDEX idx_pra_pending ON payment_retry_attempts(next_retry_at) 
  WHERE status = 'FAILED' AND next_retry_at IS NOT NULL;

-- ============================================
-- PAYMENT WEBHOOK EVENTS
-- Idempotent processing of Razorpay webhooks (dedup by event_id)
-- ============================================
CREATE TABLE payment_webhook_events (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  event_id VARCHAR(100) UNIQUE NOT NULL,    -- Razorpay webhook event ID (dedup key)
  event_type VARCHAR(100) NOT NULL,          -- 'payment.captured','payment.failed','refund.processed','payout.processed'
  payload JSONB NOT NULL,                    -- Full webhook body
  signature VARCHAR(512) NOT NULL,           -- X-Razorpay-Signature for verification
  is_signature_valid BOOLEAN NOT NULL,
  processing_status VARCHAR(20) NOT NULL DEFAULT 'RECEIVED', -- 'RECEIVED','PROCESSING','PROCESSED','FAILED','SKIPPED'
  processing_error TEXT,
  processing_started_at TIMESTAMPTZ,
  processing_completed_at TIMESTAMPTZ,
  processing_duration_ms INT,
  retry_count INT NOT NULL DEFAULT 0,
  entity_type VARCHAR(50),                   -- 'PAYMENT','REFUND','PAYOUT','SUBSCRIPTION'
  entity_id VARCHAR(100),                    -- Razorpay entity ID
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_pwe_type ON payment_webhook_events(event_type, created_at DESC);
CREATE INDEX idx_pwe_unprocessed ON payment_webhook_events(processing_status) 
  WHERE processing_status IN ('RECEIVED','FAILED');

-- ============================================
-- RAZORPAY SETTLEMENTS (T+2 settlement tracking)
-- ============================================
CREATE TABLE payment_settlements (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  razorpay_settlement_id VARCHAR(100) UNIQUE NOT NULL,
  amount NUMERIC(12,2) NOT NULL,
  fees NUMERIC(10,2) NOT NULL,          -- Razorpay fees
  tax NUMERIC(10,2) NOT NULL,           -- GST on fees
  net_amount NUMERIC(12,2) NOT NULL,    -- amount - fees - tax
  settlement_date DATE NOT NULL,
  utr_number VARCHAR(50),               -- Bank UTR
  status VARCHAR(20) NOT NULL,          -- 'CREATED','PROCESSED','FAILED'
  transaction_count INT NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Link individual transactions to settlements
CREATE TABLE settlement_transactions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  settlement_id UUID NOT NULL REFERENCES payment_settlements(id),
  payment_transaction_id UUID NOT NULL REFERENCES payment_transactions(id),
  amount NUMERIC(10,2) NOT NULL,
  fee NUMERIC(8,2) NOT NULL,
  tax NUMERIC(8,2) NOT NULL,
  net_amount NUMERIC(10,2) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_settlement_txn UNIQUE (settlement_id, payment_transaction_id)
);
CREATE INDEX idx_st_settlement ON settlement_transactions(settlement_id);

-- ============================================
-- PAYMENT DISPUTES / CHARGEBACKS
-- ============================================
CREATE TABLE payment_disputes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  payment_transaction_id UUID NOT NULL REFERENCES payment_transactions(id),
  razorpay_dispute_id VARCHAR(100) UNIQUE,
  user_id UUID NOT NULL REFERENCES users(id),
  dispute_type VARCHAR(30) NOT NULL,    -- 'CHARGEBACK','RETRIEVAL','PRE_ARBITRATION','ARBITRATION'
  reason_code VARCHAR(50) NOT NULL,     -- Bank reason code
  reason_description VARCHAR(500),
  amount NUMERIC(10,2) NOT NULL,
  status VARCHAR(30) NOT NULL DEFAULT 'OPEN', 
  -- 'OPEN','UNDER_REVIEW','EVIDENCE_SUBMITTED','WON','LOST','CLOSED'
  evidence_due_date TIMESTAMPTZ,
  evidence_submitted_at TIMESTAMPTZ,
  evidence_documents JSONB DEFAULT '[]', -- [{file_key, description}]
  platform_notes TEXT,                   -- Internal notes
  resolved_at TIMESTAMPTZ,
  resolved_in_favor VARCHAR(20),        -- 'MERCHANT','CUSTOMER'
  debit_amount NUMERIC(10,2),           -- Amount debited if lost
  assigned_to UUID REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_pd_status ON payment_disputes(status) WHERE status NOT IN ('WON','LOST','CLOSED');
CREATE INDEX idx_pd_due ON payment_disputes(evidence_due_date) WHERE status = 'OPEN';

-- ============================================
-- ABANDONED PAYMENT RECOVERY (Cart abandonment for payments)
-- ============================================
CREATE TABLE abandoned_payments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  payment_order_id UUID NOT NULL REFERENCES payment_orders(id),
  user_id UUID NOT NULL REFERENCES users(id),
  purpose payment_purpose_enum NOT NULL,
  amount NUMERIC(10,2) NOT NULL,
  abandoned_at TIMESTAMPTZ NOT NULL,    -- When user dropped off
  abandonment_stage VARCHAR(50) NOT NULL, -- 'ORDER_CREATED','CHECKOUT_OPENED','METHOD_SELECTED','OTP_PENDING'
  
  -- Recovery attempts
  reminder_1_sent_at TIMESTAMPTZ,       -- After 30 minutes
  reminder_1_channel VARCHAR(20),       -- 'SMS','EMAIL','PUSH','WHATSAPP'
  reminder_2_sent_at TIMESTAMPTZ,       -- After 4 hours
  reminder_2_channel VARCHAR(20),
  reminder_3_sent_at TIMESTAMPTZ,       -- After 24 hours
  reminder_3_channel VARCHAR(20),
  
  recovery_status VARCHAR(20) NOT NULL DEFAULT 'ABANDONED', 
  -- 'ABANDONED','REMINDER_SENT','RECOVERED','EXPIRED','OPTED_OUT'
  recovered_at TIMESTAMPTZ,
  recovered_payment_id UUID REFERENCES payment_transactions(id),
  expires_at TIMESTAMPTZ NOT NULL,       -- Stop reminding after 72 hours
  
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_ap_recovery ON abandoned_payments(recovery_status, expires_at) 
  WHERE recovery_status IN ('ABANDONED','REMINDER_SENT');
CREATE INDEX idx_ap_user ON abandoned_payments(user_id);

-- ============================================
-- PAYMENT FRAUD DETECTION
-- ============================================
CREATE TABLE payment_fraud_flags (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  payment_order_id UUID REFERENCES payment_orders(id),
  flag_type VARCHAR(50) NOT NULL,       -- 'VELOCITY','CARD_TESTING','AMOUNT_ANOMALY','GEO_MISMATCH','DEVICE_FINGERPRINT','MULTIPLE_CARDS'
  severity VARCHAR(20) NOT NULL,        -- 'LOW','MEDIUM','HIGH','CRITICAL'
  description TEXT NOT NULL,
  evidence JSONB NOT NULL,              -- {ip, device, amount_pattern, cards_used, etc.}
  
  -- Actions taken
  action_taken VARCHAR(30) NOT NULL DEFAULT 'FLAGGED', 
  -- 'FLAGGED','PAYMENT_BLOCKED','ACCOUNT_SUSPENDED','CLEARED','FALSE_POSITIVE'
  auto_blocked BOOLEAN NOT NULL DEFAULT false,
  reviewed_by UUID REFERENCES users(id),
  reviewed_at TIMESTAMPTZ,
  review_notes TEXT,
  
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_pff_user ON payment_fraud_flags(user_id);
CREATE INDEX idx_pff_pending ON payment_fraud_flags(action_taken) WHERE action_taken = 'FLAGGED';

-- Fraud rules engine configuration
CREATE TABLE fraud_rules (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  rule_name VARCHAR(100) NOT NULL,
  rule_type VARCHAR(50) NOT NULL,       -- 'VELOCITY','AMOUNT','GEO','DEVICE','PATTERN'
  conditions JSONB NOT NULL,            
  -- Examples:
  -- {max_transactions_per_hour: 5}
  -- {max_amount_per_day: 100000}
  -- {block_countries: ["XX","YY"]}
  -- {max_unique_cards_per_day: 3}
  action VARCHAR(30) NOT NULL,          -- 'FLAG','BLOCK','REQUIRE_OTP','MANUAL_REVIEW'
  severity VARCHAR(20) NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT true,
  created_by UUID REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================
-- DAILY RECONCILIATION
-- ============================================
CREATE TABLE daily_reconciliation (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  reconciliation_date DATE UNIQUE NOT NULL,
  
  -- Platform side
  platform_total_orders INT NOT NULL DEFAULT 0,
  platform_total_amount NUMERIC(15,2) NOT NULL DEFAULT 0,
  platform_successful INT NOT NULL DEFAULT 0,
  platform_failed INT NOT NULL DEFAULT 0,
  platform_refunded_amount NUMERIC(12,2) NOT NULL DEFAULT 0,
  
  -- Gateway side (Razorpay)
  gateway_total_transactions INT NOT NULL DEFAULT 0,
  gateway_total_amount NUMERIC(15,2) NOT NULL DEFAULT 0,
  gateway_fees NUMERIC(10,2) NOT NULL DEFAULT 0,
  gateway_tax NUMERIC(10,2) NOT NULL DEFAULT 0,
  gateway_net_amount NUMERIC(15,2) NOT NULL DEFAULT 0,
  
  -- Discrepancies
  amount_mismatch NUMERIC(12,2) DEFAULT 0,
  count_mismatch INT DEFAULT 0,
  unmatched_platform_ids JSONB DEFAULT '[]',  -- Orders we have but gateway doesn't
  unmatched_gateway_ids JSONB DEFAULT '[]',   -- Gateway has but we don't
  
  status VARCHAR(20) NOT NULL DEFAULT 'PENDING', -- 'PENDING','MATCHED','DISCREPANCY','RESOLVED'
  resolved_by UUID REFERENCES users(id),
  resolution_notes TEXT,
  
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================
-- REVENUE LEDGER (Double-entry style for accounting)
-- ============================================
CREATE TABLE revenue_ledger (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  ledger_date DATE NOT NULL,
  entry_type VARCHAR(30) NOT NULL,      -- 'VERIFICATION_FEE','CONSULTATION_FEE','SUBSCRIPTION','BANK_COMMISSION','INSURANCE_COMMISSION','REFUND','PAYOUT','PLATFORM_FEE'
  debit_amount NUMERIC(12,2) NOT NULL DEFAULT 0,
  credit_amount NUMERIC(12,2) NOT NULL DEFAULT 0,
  balance_after NUMERIC(15,2) NOT NULL,
  reference_type VARCHAR(50) NOT NULL,  -- 'PAYMENT_ORDER','REFUND','PAYOUT','COMMISSION'
  reference_id UUID NOT NULL,
  description VARCHAR(500),
  financial_year VARCHAR(9) NOT NULL,   -- '2026-2027'
  quarter VARCHAR(2) NOT NULL,          -- 'Q1','Q2','Q3','Q4'
  month INT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_rl_date ON revenue_ledger(ledger_date DESC);
CREATE INDEX idx_rl_type ON revenue_ledger(entry_type, ledger_date DESC);
CREATE INDEX idx_rl_fy ON revenue_ledger(financial_year, quarter);

-- ============================================
-- GST RECORDS (India tax compliance)
-- ============================================
CREATE TABLE gst_records (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  invoice_id UUID NOT NULL REFERENCES invoices(id),
  hsn_sac_code VARCHAR(10) NOT NULL,    -- '998311' for legal services
  taxable_amount NUMERIC(12,2) NOT NULL,
  cgst_rate DECIMAL(5,2) NOT NULL,      -- 9%
  cgst_amount NUMERIC(10,2) NOT NULL,
  sgst_rate DECIMAL(5,2) NOT NULL,      -- 9%
  sgst_amount NUMERIC(10,2) NOT NULL,
  igst_rate DECIMAL(5,2) NOT NULL DEFAULT 0, -- 18% for inter-state
  igst_amount NUMERIC(10,2) NOT NULL DEFAULT 0,
  total_tax NUMERIC(10,2) NOT NULL,
  place_of_supply VARCHAR(50) NOT NULL, -- State code
  is_reverse_charge BOOLEAN NOT NULL DEFAULT false,
  gstr1_filed BOOLEAN NOT NULL DEFAULT false,
  gstr1_period VARCHAR(7),              -- '2026-06'
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_gst_period ON gst_records(gstr1_period) WHERE gstr1_filed = false;

-- ============================================
-- PAYMENT LINKS (Shareable Razorpay payment links)
-- ============================================
CREATE TABLE payment_links (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id),    -- NULL for anonymous/guest links
  razorpay_link_id VARCHAR(100) UNIQUE,
  short_url VARCHAR(255) NOT NULL,
  amount NUMERIC(10,2) NOT NULL,
  currency VARCHAR(3) NOT NULL DEFAULT 'INR',
  purpose payment_purpose_enum NOT NULL,
  description VARCHAR(500),
  reference_type VARCHAR(50),           -- 'VERIFICATION','CONSULTATION'
  reference_id UUID,
  customer_name VARCHAR(255),
  customer_phone VARCHAR(15),
  customer_email VARCHAR(255),
  status VARCHAR(20) NOT NULL DEFAULT 'CREATED', -- 'CREATED','SENT','PARTIALLY_PAID','PAID','EXPIRED','CANCELLED'
  remind_after_minutes INT DEFAULT 1440, -- Auto-remind after 24h
  reminder_count INT NOT NULL DEFAULT 0,
  max_reminders INT NOT NULL DEFAULT 3,
  expires_at TIMESTAMPTZ NOT NULL,
  paid_at TIMESTAMPTZ,
  payment_order_id UUID REFERENCES payment_orders(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_pl_status ON payment_links(status) WHERE status IN ('CREATED','SENT');

-- ========================================================================
-- ADVANCED JOB ORCHESTRATION
-- ========================================================================

-- ============================================
-- JOB EXECUTION LOGS (Every run of every job)
-- ============================================
CREATE TABLE job_execution_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  job_id UUID NOT NULL REFERENCES scheduled_jobs(id),
  job_name VARCHAR(100) NOT NULL,
  execution_number BIGINT NOT NULL,     -- Monotonically increasing per job
  status VARCHAR(20) NOT NULL,          -- 'STARTED','COMPLETED','FAILED','TIMED_OUT','CANCELLED'
  started_at TIMESTAMPTZ NOT NULL,
  completed_at TIMESTAMPTZ,
  duration_ms INT,
  
  -- Processing stats
  items_processed INT DEFAULT 0,
  items_succeeded INT DEFAULT 0,
  items_failed INT DEFAULT 0,
  items_skipped INT DEFAULT 0,
  
  -- Error details
  error_type VARCHAR(100),              -- Exception class name
  error_message TEXT,
  error_stack TEXT,                      -- Only in dev/staging
  
  -- Context
  trigger_type VARCHAR(20) NOT NULL,    -- 'CRON','MANUAL','RETRY','WEBHOOK','EVENT'
  triggered_by UUID REFERENCES users(id), -- NULL for cron/auto
  params JSONB DEFAULT '{}',
  result_summary JSONB,                 -- {processed: 150, emails_sent: 145, failures: 5}
  
  -- Resource usage
  memory_peak_mb INT,
  cpu_time_ms INT,
  
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_jel_job ON job_execution_logs(job_id, started_at DESC);
CREATE INDEX idx_jel_status ON job_execution_logs(status, started_at DESC);
-- Partition by month

-- ============================================
-- DEAD LETTER QUEUE (Failed jobs that exhausted all retries)
-- ============================================
CREATE TABLE dead_letter_queue (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  original_job_id UUID REFERENCES scheduled_jobs(id),
  queue_name VARCHAR(100) NOT NULL,     -- 'ocr-processor','notification-sender','payment-retry'
  job_type VARCHAR(100) NOT NULL,       -- Handler class/function
  payload JSONB NOT NULL,               -- Original job data
  
  -- Failure history
  total_attempts INT NOT NULL,
  first_attempted_at TIMESTAMPTZ NOT NULL,
  last_attempted_at TIMESTAMPTZ NOT NULL,
  failure_reasons JSONB NOT NULL,       -- [{attempt, error, timestamp}]
  last_error_type VARCHAR(100),
  last_error_message TEXT,
  
  -- Resolution
  status VARCHAR(20) NOT NULL DEFAULT 'DEAD', -- 'DEAD','RETRYING','RESOLVED','DISCARDED'
  resolved_by UUID REFERENCES users(id),
  resolved_at TIMESTAMPTZ,
  resolution_notes TEXT,
  resolution_action VARCHAR(30),        -- 'MANUAL_RETRY','MANUAL_FIX','DISCARDED','AUTO_RESOLVED'
  requeued_job_id UUID,                 -- New job ID if requeued
  
  -- Priority for manual review
  severity VARCHAR(20) NOT NULL DEFAULT 'MEDIUM',
  affects_user_id UUID REFERENCES users(id),
  affects_payment_id UUID REFERENCES payment_orders(id),
  
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_dlq_status ON dead_letter_queue(status) WHERE status = 'DEAD';
CREATE INDEX idx_dlq_queue ON dead_letter_queue(queue_name, status);
CREATE INDEX idx_dlq_severity ON dead_letter_queue(severity) WHERE status = 'DEAD';

-- ============================================
-- JOB LOCKS (Prevent duplicate job execution in multi-node)
-- ============================================
CREATE TABLE job_locks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lock_key VARCHAR(255) UNIQUE NOT NULL, -- 'job:payment-retry:daily'
  locked_by VARCHAR(100) NOT NULL,       -- Node/instance ID
  locked_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  expires_at TIMESTAMPTZ NOT NULL,       -- Auto-release after timeout
  heartbeat_at TIMESTAMPTZ NOT NULL DEFAULT NOW() -- Updated every 30s
);
CREATE INDEX idx_jl_expire ON job_locks(expires_at);

-- ============================================
-- JOB DEPENDENCIES (Job A must complete before Job B)
-- ============================================
CREATE TABLE job_dependencies (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  job_id UUID NOT NULL REFERENCES scheduled_jobs(id),
  depends_on_job_id UUID NOT NULL REFERENCES scheduled_jobs(id),
  dependency_type VARCHAR(20) NOT NULL DEFAULT 'COMPLETION', -- 'COMPLETION','SUCCESS_ONLY'
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_job_dep UNIQUE (job_id, depends_on_job_id),
  CONSTRAINT chk_no_self_dep CHECK (job_id != depends_on_job_id)
);

-- ============================================
-- RECURRING PAYMENT SCHEDULES (Subscription auto-debit)
-- ============================================
CREATE TABLE recurring_payment_schedules (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_subscription_id UUID NOT NULL REFERENCES user_subscriptions(id),
  user_id UUID NOT NULL REFERENCES users(id),
  razorpay_subscription_id VARCHAR(100),
  amount NUMERIC(10,2) NOT NULL,
  frequency VARCHAR(20) NOT NULL,       -- 'MONTHLY','QUARTERLY','YEARLY'
  
  next_charge_date DATE NOT NULL,
  last_charge_date DATE,
  last_charge_status VARCHAR(20),       -- 'SUCCESS','FAILED','PENDING'
  last_payment_order_id UUID REFERENCES payment_orders(id),
  
  consecutive_failures INT NOT NULL DEFAULT 0,
  max_consecutive_failures INT NOT NULL DEFAULT 3, -- Pause after 3 failures
  
  -- Dunning management (failed payment recovery)
  dunning_status VARCHAR(20) DEFAULT 'NONE', -- 'NONE','ACTIVE','PAUSED','EXHAUSTED'
  dunning_started_at TIMESTAMPTZ,
  dunning_emails_sent INT DEFAULT 0,
  dunning_sms_sent INT DEFAULT 0,
  next_dunning_action_at TIMESTAMPTZ,
  
  -- Card/mandate details
  payment_method_type VARCHAR(20),      -- 'CARD','UPI_AUTOPAY','EMANDATE','NACH'
  payment_method_last4 VARCHAR(4),
  payment_method_expiry DATE,           -- Card expiry for proactive alerts
  
  is_active BOOLEAN NOT NULL DEFAULT true,
  paused_at TIMESTAMPTZ,
  pause_reason VARCHAR(100),
  
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_rps_next ON recurring_payment_schedules(next_charge_date) WHERE is_active = true;
CREATE INDEX idx_rps_dunning ON recurring_payment_schedules(dunning_status) WHERE dunning_status = 'ACTIVE';
CREATE INDEX idx_rps_expiry ON recurring_payment_schedules(payment_method_expiry) 
  WHERE payment_method_expiry IS NOT NULL AND is_active = true;

-- ============================================
-- DUNNING ACTIONS LOG (Failed subscription payment recovery steps)
-- ============================================
CREATE TABLE dunning_actions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  schedule_id UUID NOT NULL REFERENCES recurring_payment_schedules(id),
  user_id UUID NOT NULL REFERENCES users(id),
  action_type VARCHAR(30) NOT NULL,     
  -- 'RETRY_CHARGE','EMAIL_REMINDER','SMS_REMINDER','PUSH_NOTIFICATION',
  -- 'CARD_EXPIRY_WARNING','DOWNGRADE_PLAN','PAUSE_SUBSCRIPTION','CANCEL_SUBSCRIPTION'
  action_number INT NOT NULL,           -- Sequence in dunning flow
  
  -- Retry charge details
  payment_order_id UUID REFERENCES payment_orders(id),
  charge_amount NUMERIC(10,2),
  charge_status VARCHAR(20),            -- 'SUCCESS','FAILED'
  
  -- Notification details
  channel VARCHAR(20),                  -- 'EMAIL','SMS','PUSH','WHATSAPP'
  template_key VARCHAR(100),
  
  -- Scheduling
  scheduled_at TIMESTAMPTZ NOT NULL,
  executed_at TIMESTAMPTZ,
  result VARCHAR(20),                   -- 'SUCCESS','FAILED','SKIPPED'
  error_message TEXT,
  
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_da_schedule ON dunning_actions(schedule_id);
CREATE INDEX idx_da_pending ON dunning_actions(scheduled_at) WHERE executed_at IS NULL;

-- ============================================
-- PAYOUT BATCHES (Batch lawyer payouts)
-- ============================================
CREATE TABLE payout_batches (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  batch_number VARCHAR(30) UNIQUE NOT NULL, -- 'MLA-PAY-2026-06-001'
  total_payouts INT NOT NULL,
  total_amount NUMERIC(12,2) NOT NULL,
  successful_count INT NOT NULL DEFAULT 0,
  failed_count INT NOT NULL DEFAULT 0,
  pending_count INT NOT NULL DEFAULT 0,
  status VARCHAR(20) NOT NULL DEFAULT 'CREATED', -- 'CREATED','PROCESSING','COMPLETED','PARTIAL','FAILED'
  initiated_by UUID NOT NULL REFERENCES users(id),
  approved_by UUID REFERENCES users(id),  -- Requires approval for large batches
  approval_required_above NUMERIC(10,2) DEFAULT 100000, -- Above 1L needs approval
  razorpay_batch_id VARCHAR(100),
  processing_started_at TIMESTAMPTZ,
  processing_completed_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Link individual payouts to batches
ALTER TABLE lawyer_payouts ADD COLUMN IF NOT EXISTS batch_id UUID REFERENCES payout_batches(id);
