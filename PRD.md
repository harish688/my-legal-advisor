# MyLegalAdvisor — Product Requirements Document (PRD)

> **Version:** 1.0  
> **Last Updated:** 2026-06-14  
> **Status:** Draft  
> **Author:** Harish G  

---

## 1. Executive Summary

**MyLegalAdvisor** is India's first end-to-end digital platform that eliminates middlemen from the property legal verification and bank loan approval process. Think of it as **"NoBroker for Legal & Loans"** — users upload property documents, get automated title clearance reports, and apply directly to multiple banks for home/property loans without paying any agent, DSA (Direct Selling Agent), or legal consultant commissions.

### Vision
> *"Every Indian should be able to verify their property's legal status and get a bank loan without paying a single rupee to middlemen."*

### Mission
Democratize access to property legal services and bank loans by leveraging AI-powered document analysis, a verified lawyer network, and direct bank integrations.

---

## 2. Problem Statement

### Current Pain Points

| Pain Point | Impact |
|------------|--------|
| **Opaque Legal Fees** | Lawyers charge ₹5,000–₹50,000 for title searches with no standardized pricing |
| **DSA Commissions** | Loan agents charge 0.5%–2% of loan amount (₹25K–₹2L on a ₹1Cr loan) |
| **Document Runners** | Paying ₹2,000–₹10,000 for someone to visit sub-registrar offices |
| **No Transparency** | Buyers have zero visibility into title chain, encumbrance status, or litigation history |
| **Loan Shopping is Painful** | Visiting 5–10 banks manually to compare rates, each requiring the same documents |
| **Delayed Approvals** | Average home loan takes 15–30 days due to manual legal verification by banks |
| **Fraud Risk** | Fake title deeds, forged encumbrance certificates, and undisclosed litigation |

### Market Opportunity

- India's home loan market: **₹27+ lakh crore** (2025) growing at 14% CAGR
- 80+ lakh home loans disbursed annually
- Legal verification market: **₹8,000–₹12,000 crore** annually
- DSA commission pool: **₹15,000+ crore** annually
- 85% of property buyers don't understand legal documents

---

## 3. Target Users

### 3.1 Primary Users

#### 🏠 Property Buyers (B2C)
- First-time home buyers (25–40 years)
- Investors buying 2nd/3rd properties
- NRI buyers purchasing property remotely
- Rural/semi-urban buyers with limited legal access

#### 🏦 Banks & NBFCs (B2B)
- Loan processing departments
- Legal verification teams
- Risk assessment units

#### ⚖️ Lawyers & Legal Professionals
- Independent property lawyers seeking clients
- Law firms wanting digital case management
- Legal associates handling title searches

### 3.2 Secondary Users

- Real estate developers (bulk title verification)
- Government bodies (land record digitization partners)
- Insurance companies (title insurance underwriting)

---

## 4. Core Features

### 4.1 Property Legal Verification Engine

#### 4.1.1 Document Upload & OCR
- Upload sale deeds, title deeds, encumbrance certificates, tax receipts, mutation records
- AI-powered OCR to extract data from scanned/photographed documents
- Support for regional languages (Hindi, Kannada, Tamil, Telugu, Marathi, Bengali, Gujarati)
- Auto-classification of document types
- Duplicate detection and version management

#### 4.1.2 Automated Title Search
- **Chain of Title Analysis**: Trace ownership history back 30+ years
- **Encumbrance Check**: Verify no existing mortgages, liens, or charges
- **Litigation Scan**: Cross-reference with court databases (eCourts, High Courts, Supreme Court)
- **Revenue Records**: Integration with state land record portals (Bhoomi, Dharani, ILRMS, etc.)
- **RERA Verification**: For under-construction properties, verify RERA registration
- **Municipal Records**: Property tax status, building plan approvals, occupancy certificates

#### 4.1.3 Legal Clearance Report
- **Traffic Light System**: 🟢 Clear | 🟡 Minor Issues | 🔴 Critical Issues
- Detailed findings with risk assessment scores (0–100)
- Actionable recommendations for each issue found
- Lawyer-verified digital stamp on reports
- Downloadable PDF report with QR code for authenticity
- Bank-accepted format for loan processing

#### 4.1.4 Ongoing Monitoring
- Real-time alerts if new litigation is filed against the property
- Encumbrance status change notifications
- Property tax due date reminders
- Government acquisition/notification alerts

### 4.2 Bank Loan Marketplace

#### 4.2.1 Loan Eligibility Calculator
- Multi-bank eligibility check with a single form
- Pre-approved loan offers based on profile
- EMI calculator with variable rate scenarios
- Loan comparison dashboard (rate, tenure, processing fees, prepayment charges)
- Credit score integration (CIBIL, Experian, Equifax, CRIF)

#### 4.2.2 Direct Bank Application
- Apply to 15+ banks simultaneously with one application
- Auto-fill bank forms from verified profile data
- Digital document submission (no physical copies needed)
- Real-time application status tracking per bank
- Direct communication channel with bank officers

#### 4.2.3 Supported Loan Types
- Home Purchase Loan
- Home Construction Loan
- Plot/Land Purchase Loan
- Home Improvement/Renovation Loan
- Balance Transfer / Top-Up Loan
- Loan Against Property (LAP)
- NRI Home Loans

#### 4.2.4 Bank Partner Integration
- SBI, HDFC, ICICI, Axis, Kotak, PNB, Bank of Baroda, Canara Bank
- Housing Finance: HDFC Ltd, LIC HFL, PNB HFL, Bajaj HFL, Tata Capital
- NBFCs: Piramal, Godrej Housing, Shriram Housing

### 4.3 Verified Lawyer Network

#### 4.3.1 Lawyer Marketplace
- Verified property lawyers listed by city, specialization, and rating
- Standardized pricing — no hidden charges
- Transparent reviews and ratings from past clients
- Video consultation booking
- Document review services with fixed turnaround SLA

#### 4.3.2 Lawyer Dashboard
- Case management system
- Document review queue with AI-assisted highlights
- Revenue tracking and payout management
- Client communication hub
- Digital signature and stamp integration

### 4.4 User Dashboard

#### 4.4.1 My Properties
- All properties tracked in one place
- Legal status overview with health score
- Document vault — secure cloud storage for all property documents
- Timeline view of all legal activities
- Share access with family members or authorized representatives

#### 4.4.2 My Loans
- Active loan applications with status tracking
- Approved loan comparison and selection
- EMI payment tracking (post-disbursal)
- Prepayment/foreclosure calculator
- Loan statement and certificate downloads

#### 4.4.3 Notifications Center
- Push notifications for status updates
- SMS alerts for critical issues
- Email digests (weekly property health summary)
- WhatsApp integration for document sharing and updates

### 4.5 Admin Panel

#### 4.5.1 Operations Dashboard
- Real-time metrics: active verifications, pending reports, loan applications
- Revenue analytics and commission tracking
- SLA compliance monitoring
- Escalation management

#### 4.5.2 Lawyer Management
- Onboarding and verification workflow
- Performance monitoring and quality scoring
- Payout management
- Complaint resolution

#### 4.5.3 Bank Partner Management
- API health monitoring
- Lead conversion tracking per bank
- Commission reconciliation
- Partner SLA tracking

#### 4.5.4 Content Management
- Legal knowledge base articles
- FAQ management
- Blog/educational content
- Regional language content management

---

## 5. Technical Architecture

### 5.1 System Architecture Overview

```
┌──────────────────────────────────────────────────────────────┐
│                     CLIENT APPLICATIONS                       │
├──────────────┬──────────────┬──────────────┬─────────────────┤
│  Customer    │  Lawyer      │  Bank Partner│  Admin          │
│  Mobile App  │  Web Portal  │  API Gateway │  Dashboard      │
│  (React      │  (Next.js)   │  (REST/      │  (Next.js)      │
│  Native)     │              │  Webhook)    │                 │
└──────┬───────┴──────┬───────┴──────┬───────┴────────┬────────┘
       │              │              │                │
┌──────▼──────────────▼──────────────▼────────────────▼────────┐
│                    API GATEWAY (Kong/Nginx)                   │
│              Rate Limiting · Auth · Load Balancing            │
└──────────────────────────┬───────────────────────────────────┘
                           │
┌──────────────────────────▼───────────────────────────────────┐
│                    MICROSERVICES LAYER                        │
├─────────────┬─────────────┬─────────────┬───────────────────┤
│ Auth        │ Property    │ Legal       │ Loan              │
│ Service     │ Service     │ Verification│ Service            │
│             │             │ Service     │                    │
├─────────────┼─────────────┼─────────────┼───────────────────┤
│ Document    │ Lawyer      │ Payment     │ Notification       │
│ Service     │ Service     │ Service     │ Service            │
│ (OCR/AI)    │             │ (Razorpay)  │ (SMS/Email/Push)   │
├─────────────┼─────────────┼─────────────┼───────────────────┤
│ Search      │ Analytics   │ Audit       │ Integration        │
│ Service     │ Service     │ Service     │ Service (Banks)    │
└─────────────┴─────────────┴─────────────┴───────────────────┘
                           │
┌──────────────────────────▼───────────────────────────────────┐
│                    DATA & INFRASTRUCTURE                      │
├──────────────┬──────────────┬──────────────┬─────────────────┤
│ PostgreSQL   │ Redis        │ Elasticsearch│ S3/MinIO         │
│ (Primary DB) │ (Cache/Queue)│ (Search)     │ (Documents)      │
├──────────────┼──────────────┼──────────────┼─────────────────┤
│ MongoDB      │ RabbitMQ     │ Prometheus   │ Grafana          │
│ (Logs/Audit) │ (Events)     │ (Metrics)    │ (Dashboards)     │
└──────────────┴──────────────┴──────────────┴─────────────────┘
```

### 5.2 Tech Stack

| Layer | Technology |
|-------|-----------|
| **Mobile App** | React Native (iOS + Android) |
| **Web Frontend** | Next.js 15 + TypeScript |
| **API Gateway** | Kong / Nginx |
| **Backend** | Node.js (Express/Fastify) + TypeScript |
| **Primary Database** | PostgreSQL 16 |
| **Cache** | Redis 7 |
| **Search** | Elasticsearch 8 |
| **Document Storage** | AWS S3 / MinIO |
| **OCR Engine** | Google Cloud Vision / Tesseract + Custom ML models |
| **AI/ML** | Python (FastAPI) — document classification, fraud detection |
| **Message Queue** | RabbitMQ / BullMQ |
| **Payment Gateway** | Razorpay |
| **SMS** | MSG91 / Twilio |
| **Email** | SendGrid / AWS SES |
| **Push Notifications** | Firebase Cloud Messaging (FCM) |
| **CI/CD** | GitHub Actions |
| **Hosting** | AWS (ECS/EKS) or DigitalOcean |
| **Monitoring** | Prometheus + Grafana + Sentry |

### 5.3 Database Schema (Key Tables)

```
── Core ──────────────────────────────
users
user_profiles
user_addresses
user_kyc_documents
sessions
otp_verifications

── Properties ────────────────────────
properties
property_documents
property_owners (chain of title)
property_encumbrances
property_litigations
property_tax_records
property_rera_details
property_valuations
property_health_scores
property_alerts

── Legal Verification ────────────────
verification_requests
verification_reports
verification_findings
verification_recommendations
title_chain_entries
encumbrance_records
court_case_references
revenue_record_entries
verification_payments

── Lawyers ───────────────────────────
lawyers
lawyer_profiles
lawyer_specializations
lawyer_reviews
lawyer_availability
lawyer_consultations
lawyer_payouts
lawyer_documents_reviewed

── Loans ─────────────────────────────
loan_applications
loan_eligibility_checks
bank_offers
loan_documents
loan_status_history
loan_disbursements
emi_schedules
loan_comparisons

── Bank Partners ─────────────────────
bank_partners
bank_loan_products
bank_api_configs
bank_lead_tracking
bank_commissions

── Payments ──────────────────────────
payment_orders
payment_transactions
refunds
invoices
subscription_plans
user_subscriptions

── Communication ─────────────────────
notifications
notification_preferences
chat_messages
chat_rooms
support_tickets

── System ────────────────────────────
audit_logs
system_configs
feature_flags
api_rate_limits
scheduled_jobs
```

---

## 6. User Flows

### 6.1 Property Legal Verification Flow

```
User Signup/Login
       │
       ▼
Add Property Details
(Address, Type, Area, Survey No.)
       │
       ▼
Upload Documents
(Sale Deed, EC, Tax Receipt, etc.)
       │
       ▼
AI Document Processing
(OCR → Data Extraction → Classification)
       │
       ▼
Automated Checks Run
(Title Chain ← Encumbrance ← Litigation ← Revenue Records)
       │
       ▼
Lawyer Review Assignment
(Auto-assigned based on location + specialization)
       │
       ▼
Lawyer Verifies & Stamps Report
       │
       ▼
Legal Clearance Report Generated
(🟢 Clear / 🟡 Minor Issues / 🔴 Critical Issues)
       │
       ▼
User Downloads Report / Proceeds to Loan
```

### 6.2 Bank Loan Application Flow

```
Property Verified (Legal Clearance Report Ready)
       │
       ▼
Fill Loan Application
(Income, Employment, Existing Loans)
       │
       ▼
Credit Score Fetch (CIBIL/Experian)
       │
       ▼
Multi-Bank Eligibility Check
       │
       ▼
View Eligible Bank Offers
(Rate, Tenure, EMI, Fees Comparison)
       │
       ▼
Select Banks to Apply (1 or more)
       │
       ▼
Auto-Submit Application + Legal Report to Banks
       │
       ▼
Track Status Per Bank (Real-time)
(Document Verification → Legal Check → Valuation → Sanction)
       │
       ▼
Receive Sanction Letters
       │
       ▼
Compare Final Offers & Accept Best
       │
       ▼
Loan Disbursement
```

---

## 7. Revenue Model

### 7.1 Revenue Streams

| Stream | Pricing | Target |
|--------|---------|--------|
| **Basic Title Search** | ₹999 – ₹2,999 | Property buyers |
| **Comprehensive Legal Report** | ₹4,999 – ₹9,999 | Serious buyers |
| **Lawyer Consultation** | ₹499 – ₹1,999/session | All users |
| **Loan Lead Fee (from Banks)** | ₹2,000 – ₹10,000/converted lead | Bank partners |
| **Premium Subscription** | ₹299/month or ₹2,999/year | Repeat investors |
| **API Access (B2B)** | Custom pricing | Banks, PropTech |
| **Document Storage Vault** | Freemium (₹99/month for premium) | All users |
| **Title Insurance Referral** | Commission per policy | Insurance partners |
| **Builder/Developer Plans** | ₹49,999 – ₹2,99,999/year | Real estate developers |

### 7.2 Revenue Projections (Year 1–3)

| Metric | Year 1 | Year 2 | Year 3 |
|--------|--------|--------|--------|
| Registered Users | 50,000 | 3,00,000 | 15,00,000 |
| Paid Verifications | 5,000 | 40,000 | 2,00,000 |
| Loan Applications | 2,000 | 20,000 | 1,00,000 |
| Revenue | ₹2 Cr | ₹18 Cr | ₹80 Cr |
| Bank Partner Revenue | ₹40L | ₹4 Cr | ₹20 Cr |

---

## 8. Security & Compliance

### 8.1 Data Security
- **Encryption**: AES-256 at rest, TLS 1.3 in transit
- **Document Security**: Encrypted S3 storage with signed URLs (time-limited access)
- **PII Handling**: Aadhaar masking, PAN encryption as per UIDAI/IT Act guidelines
- **Access Control**: RBAC with row-level security in PostgreSQL
- **Audit Trail**: Every document access, modification, and download logged

### 8.2 Regulatory Compliance
- **IT Act 2000**: Digital signature and electronic record compliance
- **UIDAI Guidelines**: Aadhaar data handling compliance
- **RBI Guidelines**: Loan marketplace regulations
- **RERA Act**: Property verification standards
- **DPDP Act 2023**: Data Protection and Privacy compliance
- **Registration Act 1908**: Legal document handling standards

### 8.3 Authentication
- OTP-based login (mobile + email)
- Aadhaar eKYC verification
- DigiLocker integration for document fetch
- Multi-factor authentication for sensitive operations
- Biometric authentication (fingerprint/face) on mobile

---

## 9. Integration Points

### 9.1 Government APIs
| Integration | Purpose |
|-------------|---------|
| **eCourts API** | Litigation search across district/high courts |
| **State Land Records** | Bhoomi (KA), Dharani (TS), ILRMS (AP), Bhulekh (UP/MH) |
| **RERA Portal APIs** | Project registration verification |
| **DigiLocker** | Fetch verified documents |
| **CERSAI** | Central registry of securitization for encumbrance |
| **MCA21** | Company/developer verification |
| **Municipal Portals** | Property tax and building plan verification |

### 9.2 Financial APIs
| Integration | Purpose |
|-------------|---------|
| **CIBIL/TransUnion** | Credit score fetch |
| **Experian/Equifax** | Alternate credit bureau |
| **Razorpay** | Payment processing |
| **Bank Partner APIs** | Loan application submission |
| **NSDL/CDSL** | PAN verification |

### 9.3 Third-Party Services
| Integration | Purpose |
|-------------|---------|
| **Google Maps API** | Property location and survey mapping |
| **Google Cloud Vision** | OCR for document processing |
| **SendGrid** | Transactional emails |
| **MSG91** | SMS/OTP delivery |
| **Firebase** | Push notifications + analytics |
| **WhatsApp Business API** | Document sharing and alerts |
| **Zoom/Agora** | Video consultations with lawyers |

---

## 10. Non-Functional Requirements

### 10.1 Performance
| Metric | Target |
|--------|--------|
| API Response Time (p95) | < 200ms |
| Page Load Time | < 2 seconds |
| Document Upload (10MB) | < 5 seconds |
| OCR Processing Time | < 30 seconds per document |
| Search Results | < 500ms |
| Concurrent Users | 10,000+ |

### 10.2 Availability & Reliability
- **Uptime SLA**: 99.9% (< 8.76 hours downtime/year)
- **RPO** (Recovery Point Objective): < 1 hour
- **RTO** (Recovery Time Objective): < 4 hours
- **Database Backup**: Automated daily with 30-day retention
- **Document Backup**: Cross-region S3 replication

### 10.3 Scalability
- Horizontal auto-scaling for API services
- Read replicas for database scaling
- CDN for static assets and document delivery
- Queue-based processing for heavy workloads (OCR, report generation)

### 10.4 Accessibility
- WCAG 2.1 AA compliance
- Multi-language support (English + 7 regional languages)
- Screen reader compatible
- High contrast mode
- Voice-guided navigation on mobile

---

## 11. Mobile App Screens

### 11.1 Customer App Screens
1. **Splash Screen** — Branding + auto-login
2. **Onboarding** — 3-slide feature tour
3. **Login/Signup** — Phone OTP + Google/Apple sign-in
4. **Home Dashboard** — Quick actions, property health summary, recent activity
5. **Add Property** — Multi-step form (address → details → documents)
6. **Document Scanner** — Camera capture with edge detection
7. **Document Upload** — Gallery/file picker with classification
8. **Verification Status** — Timeline tracker with status cards
9. **Legal Report** — Interactive report with expandable sections
10. **Loan Calculator** — EMI calculator with sliders
11. **Bank Offers** — Comparison cards with apply CTA
12. **Loan Application** — Pre-filled multi-step form
13. **Loan Tracker** — Per-bank status timeline
14. **Find Lawyers** — Search/filter with map view
15. **Lawyer Profile** — Ratings, reviews, booking
16. **Video Consultation** — In-app video call
17. **Document Vault** — Organized document storage
18. **My Properties** — Property portfolio view
19. **Notifications** — Activity feed
20. **Profile & Settings** — KYC, preferences, subscription
21. **Help & Support** — FAQ, chat, ticket

### 11.2 Lawyer App Screens
1. **Dashboard** — Pending reviews, earnings, ratings
2. **Review Queue** — Document review with AI highlights
3. **Case Detail** — Full property verification workspace
4. **Report Builder** — Guided report creation
5. **Earnings** — Payout history and pending
6. **Schedule** — Consultation calendar
7. **Profile** — Credentials and settings

---

## 12. Phased Rollout Plan

### Phase 1 — MVP (Month 1–3)
- [x] User registration with OTP
- [ ] Property addition with document upload
- [ ] Basic OCR document processing
- [ ] Manual title search workflow (lawyer-assisted)
- [ ] Legal clearance report generation (PDF)
- [ ] Basic loan eligibility calculator
- [ ] Razorpay payment integration
- [ ] Customer web app (Next.js)
- [ ] Admin dashboard (basic)
- **Cities**: Bangalore, Hyderabad

### Phase 2 — Automation (Month 4–6)
- [ ] AI-powered document classification
- [ ] Automated encumbrance check (state portal integration)
- [ ] eCourts litigation scan
- [ ] Lawyer marketplace with reviews
- [ ] Video consultation feature
- [ ] 5 bank partner integrations
- [ ] Mobile app (React Native — Android first)
- [ ] WhatsApp notification integration
- **Cities**: + Chennai, Mumbai, Pune

### Phase 3 — Scale (Month 7–12)
- [ ] 15+ bank partner integrations
- [ ] Real-time property monitoring alerts
- [ ] Credit score integration
- [ ] NRI module with video KYC
- [ ] iOS app launch
- [ ] Multi-language support (Hindi, Kannada, Telugu, Tamil)
- [ ] Document vault with DigiLocker integration
- [ ] Builder/Developer B2B plans
- **Cities**: Pan-India Tier 1 cities

### Phase 4 — Platform (Month 12–18)
- [ ] Title insurance partnerships
- [ ] B2B API for banks and PropTech companies
- [ ] AI-powered fraud detection
- [ ] Automated valuation model (AVM)
- [ ] Government partnership for land record digitization
- [ ] Subscription model for property investors
- **Cities**: Pan-India including Tier 2/3

---

## 13. Success Metrics (KPIs)

### Product Metrics
| Metric | Target (Year 1) |
|--------|-----------------|
| Monthly Active Users (MAU) | 25,000 |
| Properties Verified | 5,000 |
| Verification Completion Rate | > 85% |
| Avg. Verification Turnaround | < 48 hours |
| Loan Applications Submitted | 2,000 |
| Loan Conversion Rate | > 15% |
| User NPS Score | > 50 |

### Business Metrics
| Metric | Target (Year 1) |
|--------|-----------------|
| Annual Revenue | ₹2 Crore |
| Customer Acquisition Cost (CAC) | < ₹500 |
| Lifetime Value (LTV) | > ₹5,000 |
| LTV/CAC Ratio | > 10x |
| Monthly Burn Rate | < ₹25 Lakh |
| Active Bank Partners | 8+ |
| Active Lawyers on Platform | 200+ |

---

## 14. Competitive Landscape

| Feature | MyLegalAdvisor | NoBroker | Housing.com | Traditional Lawyers |
|---------|---------------|----------|-------------|-------------------|
| Legal Title Verification | ✅ Core Feature | ❌ | ❌ | ✅ Manual only |
| Automated Encumbrance Check | ✅ AI-Powered | ❌ | ❌ | ❌ |
| Multi-Bank Loan Application | ✅ 15+ Banks | ❌ | ✅ Basic | ❌ |
| Lawyer Marketplace | ✅ Verified | ❌ | ❌ | N/A |
| Document OCR & Analysis | ✅ | ❌ | ❌ | ❌ |
| Property Monitoring Alerts | ✅ | ❌ | ❌ | ❌ |
| Transparent Pricing | ✅ | ✅ | ✅ | ❌ |
| Zero Middleman Fees | ✅ | ✅ | ❌ | ❌ |

### Our Moat
1. **AI + Legal Expertise**: Automated verification with human lawyer oversight
2. **State Integration Network**: Deep integrations with land record portals across states
3. **Bank Direct Network**: Direct API integrations bypassing DSA layer
4. **Trust Layer**: Lawyer-verified reports accepted by banks

---

## 15. Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|-----------|
| Government API downtime/changes | High | Build scrapers as fallback, cache responses |
| Lawyer quality inconsistency | Medium | Rating system, AI-assisted review, quality audits |
| Bank partner integration delays | Medium | Start with manual submission, automate iteratively |
| Regulatory changes (RBI/RERA) | Medium | Legal team monitoring, modular compliance engine |
| Data breach / document leaks | Critical | SOC2 compliance, encryption, access controls, pen testing |
| Low initial trust from users | High | Free basic checks, money-back guarantee, testimonials |
| Regional language OCR accuracy | Medium | Custom ML training per language, human fallback |

---

## 16. Team Requirements

| Role | Count | Phase |
|------|-------|-------|
| Product Manager | 1 | Phase 1 |
| Full-Stack Developers (Node.js + React) | 3 | Phase 1 |
| React Native Developer | 1 | Phase 2 |
| AI/ML Engineer (OCR + NLP) | 1 | Phase 1 |
| UI/UX Designer | 1 | Phase 1 |
| Legal Domain Expert | 1 | Phase 1 |
| DevOps Engineer | 1 | Phase 2 |
| QA Engineer | 1 | Phase 2 |
| Business Development (Bank Partnerships) | 1 | Phase 1 |
| Customer Support | 2 | Phase 2 |
| Marketing | 1 | Phase 2 |

---

## 17. Appendix

### A. Glossary
| Term | Definition |
|------|-----------|
| **EC** | Encumbrance Certificate — proves property is free from monetary/legal liabilities |
| **Title Deed** | Legal document proving ownership of property |
| **Chain of Title** | Complete history of property ownership transfers |
| **RERA** | Real Estate Regulatory Authority |
| **DSA** | Direct Selling Agent — loan intermediary for banks |
| **CERSAI** | Central Registry of Securitisation Asset Reconstruction |
| **LAP** | Loan Against Property |
| **AVM** | Automated Valuation Model |
| **NPA** | Non-Performing Asset |

### B. Reference Platforms
- NoBroker.com (property brokerage disruption model)
- BankBazaar.com (financial product marketplace)
- ClearTax.in (legal compliance automation)
- LegalDesk.com (legal document generation)
- PaisaBazaar.com (loan aggregation)

---

> **Next Steps**: Finalize tech architecture → Set up monorepo → Build MVP (Phase 1)
