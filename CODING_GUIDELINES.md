# MyLegalAdvisor — Coding Guidelines

> **Version:** 1.0 | **Enforcement:** MANDATORY for all agents & developers
> **Stack:** Python (FastAPI) + SQLAlchemy | Next.js 15 + TypeScript | React Native (Expo) | PostgreSQL 16 | Redis 7

---

## 1. Project Structure — Turborepo Monorepo

```
my-legal-advisor/
├── apps/
│   ├── api/                    # Fastify + TypeScript backend
│   │   ├── src/
│   │   │   ├── modules/        # Feature modules (auth, property, loan, lawyer, etc.)
│   │   │   │   └── <module>/
│   │   │   │       ├── <module>.controller.ts
│   │   │   │       ├── <module>.service.ts
│   │   │   │       ├── <module>.repository.ts
│   │   │   │       ├── <module>.schema.ts    # Zod schemas (Create/Update/Response)
│   │   │   │       ├── <module>.routes.ts
│   │   │   │       └── __tests__/
│   │   │   ├── core/           # Base classes, middleware, plugins
│   │   │   │   ├── base.service.ts
│   │   │   │   ├── base.repository.ts
│   │   │   │   ├── base.entity.ts
│   │   │   │   ├── auth.middleware.ts
│   │   │   │   ├── rbac.middleware.ts
│   │   │   │   ├── error-handler.ts
│   │   │   │   └── logger.ts
│   │   │   ├── config/         # Environment + feature flags
│   │   │   ├── db/
│   │   │   │   ├── migrations/
│   │   │   │   ├── seeds/
│   │   │   │   └── client.ts   # Drizzle ORM client
│   │   │   └── server.ts       # Fastify app bootstrap
│   │   ├── drizzle.config.ts
│   │   └── tsconfig.json
│   │
│   ├── web/                    # Next.js 15 — Customer & Lawyer portals
│   │   ├── src/
│   │   │   ├── app/            # App Router (RSC by default)
│   │   │   │   ├── (auth)/     # Login, signup, OTP
│   │   │   │   ├── (customer)/ # Property buyer flows
│   │   │   │   ├── (lawyer)/   # Lawyer dashboard
│   │   │   │   └── layout.tsx
│   │   │   ├── components/     # App-specific composed components
│   │   │   ├── hooks/          # App-specific hooks
│   │   │   ├── lib/            # API client, utils
│   │   │   └── styles/         # Global CSS + tokens
│   │   └── next.config.ts
│   │
│   ├── admin/                  # Next.js 15 — Admin dashboard
│   │   └── (same structure as web)
│   │
│   └── mobile/                 # React Native (Expo) — Customer app
│       ├── src/
│       │   ├── screens/
│       │   ├── navigation/
│       │   ├── components/
│       │   ├── hooks/
│       │   ├── services/
│       │   └── store/
│       └── app.json
│
├── packages/
│   ├── ui-kit/                 # Shared UI primitives (Button, Input, Card, Modal, DataTable)
│   ├── shared/                 # Shared types, validators, constants, enums
│   │   ├── src/
│   │   │   ├── types/          # Shared TypeScript interfaces
│   │   │   ├── validators/     # Shared Zod schemas
│   │   │   ├── constants/      # Enums, status maps
│   │   │   └── utils/          # Date, currency, string helpers
│   │   └── package.json
│   ├── api-client/             # Generated typed API client (shared by web/mobile/admin)
│   └── config/                 # Shared ESLint, TSConfig, Prettier configs
│       ├── eslint-config/
│       ├── tsconfig/
│       └── prettier-config/
│
├── config/
│   ├── nav-config.json         # Role-based navigation (Rule 43)
│   └── feature-flags.json      # Feature toggles
│
├── seed/                       # Seed data (Rule 43 — no hardcoded data)
│   ├── roles.json
│   ├── permissions.json
│   ├── states.json
│   ├── document-types.json
│   ├── loan-types.json
│   ├── bank-partners.json
│   ├── verification-statuses.json
│   └── specializations.json
│
├── docker-compose.yml          # PostgreSQL, Redis, MinIO, RabbitMQ
├── turbo.json
├── package.json
├── .env.example
├── .gitignore
├── CODING_GUIDELINES.md
├── CHANGELOG.md
└── PRD.md
```

---

## 2. TypeScript Standards

### 2.1 Strict Mode — Non-Negotiable

```jsonc
// tsconfig base — packages/config/tsconfig/base.json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "forceConsistentCasingInFileNames": true,
    "exactOptionalPropertyTypes": true,
    "noPropertyAccessFromIndexSignature": true
  }
}
```

### 2.2 Type Rules

| Rule | Example |
|------|---------|
| No `any` — ever | Use `unknown` + type guard |
| No type assertions (`as`) | Use discriminated unions or Zod `.parse()` |
| Enums for all status/type fields | `enum VerificationStatus { PENDING, IN_PROGRESS, COMPLETED }` |
| Separate Create/Update/Response types | `CreatePropertyDTO`, `UpdatePropertyDTO`, `PropertyResponse` |
| `Decimal` (via decimal.js) for money | Never `number` for ₹ amounts |
| Branded types for IDs | `type UserId = string & { __brand: 'UserId' }` |

### 2.3 Import Order (Enforced by ESLint)

```typescript
// 1. Node built-ins
import path from 'node:path';
// 2. Third-party
import { z } from 'zod';
import { eq } from 'drizzle-orm';
// 3. Monorepo packages
import { Button } from '@mla/ui-kit';
import type { PropertyResponse } from '@mla/shared';
// 4. App-level (absolute)
import { propertyService } from '@/modules/property/property.service';
// 5. Relative
import { formatAddress } from './utils';
// 6. Types (always last, always `import type`)
import type { FastifyRequest } from 'fastify';
```

---

## 3. Backend Architecture

### 3.1 Layered Architecture — Strict Boundaries

```
Route → Controller → Service → Repository → Database
         (≤10 lines)   (business logic)  (data access)   (Drizzle ORM)
```

| Layer | File | Max Lines | Allowed |
|-------|------|-----------|---------|
| **Route** | `*.routes.ts` | 5/route | Register routes, attach middleware |
| **Controller** | `*.controller.ts` | 10/method | Parse request, call service, return response |
| **Service** | `*.service.ts` | 40/method | Business logic, validation, orchestration |
| **Repository** | `*.repository.ts` | 30/method | Database queries only (Drizzle) |
| **Schema** | `*.schema.ts` | — | Zod schemas: Create, Update, Response, Query |

**FORBIDDEN:** Business logic in controllers. Raw DB queries in services. Same schema for create/update/response.

### 3.2 Base Classes

```typescript
// core/base.entity.ts — Every table extends this
export const baseColumns = {
  id: uuid('id').primaryKey().defaultRandom(),
  createdAt: timestamp('created_at').defaultNow().notNull(),
  updatedAt: timestamp('updated_at').defaultNow().notNull(),
  deletedAt: timestamp('deleted_at'), // soft delete
};

// core/base.service.ts
export abstract class BaseService<T> {
  constructor(protected readonly repository: BaseRepository<T>) {}
  
  async getOrThrow(id: string): Promise<T> {
    const entity = await this.repository.findById(id);
    if (!entity) throw new NotFoundException(`${this.entityName} not found`);
    return entity;
  }
}
```

### 3.3 API Response Envelope

```typescript
// Every response follows this structure
interface ApiResponse<T> {
  success: boolean;
  data: T;
  meta?: {
    page: number;
    pageSize: number;
    total: number;
    totalPages: number;
  };
  error?: {
    code: string;
    message: string;
    details?: Record<string, string[]>;
  };
}
```

### 3.4 Error Handling

```typescript
// Hierarchy — all extend AppException
AppException
├── NotFoundException        // 404
├── ConflictException        // 409
├── ForbiddenException       // 403
├── UnauthorizedException    // 401
├── ValidationException      // 422
├── RateLimitException       // 429
└── IntegrationException     // 502 (third-party failures)

// Global handler catches all, returns standard envelope
// NEVER expose stack traces in production
```

### 3.5 Database Conventions (Drizzle ORM + PostgreSQL)

| Item | Convention | Example |
|------|-----------|---------|
| Tables | snake_case, plural | `property_documents` |
| Columns | snake_case | `created_at`, `is_verified` |
| PKs | UUID | `id uuid PRIMARY KEY DEFAULT gen_random_uuid()` |
| FKs | `<entity>_id` | `user_id`, `property_id` |
| Booleans | `is_` / `has_` prefix | `is_active`, `has_mortgage` |
| Timestamps | `_at` suffix | `verified_at`, `deleted_at` |
| Money | `numeric(15,2)` | Never `float` or `real` |
| Status/Type | PostgreSQL enum | `verification_status_enum` |
| Indexes | Always on FKs, WHERE, ORDER, JOIN cols | Partial indexes for `deleted_at IS NULL` |
| Migrations | Never modify deployed migration | Backward-compatible only |

### 3.6 Authentication & Authorization

```
Auth: JWT (access 15min + refresh 7d) in httpOnly cookies
KYC: Aadhaar eKYC + PAN verification via NSDL
Authorization: RBAC with row-level security

Roles: BUYER, LAWYER, BANK_OFFICER, ADMIN, SUPER_ADMIN
Every route: auth middleware + RBAC middleware
Sensitive ops: re-authentication required (OTP)
```

### 3.7 Logging & Observability

```typescript
// Structured JSON logs — never console.log
logger.info({ userId, propertyId, action: 'VERIFICATION_STARTED' }, 'Verification initiated');

// Health endpoints
GET /health        → { status: 'ok' }  (liveness)
GET /health/ready  → { db: 'ok', redis: 'ok', queue: 'ok' }  (readiness)

// NEVER log: passwords, tokens, Aadhaar numbers, PAN, PII
```

---

## 4. Frontend Architecture (Next.js 15)

### 4.1 Component Tiers

| Tier | Location | Rules |
|------|----------|-------|
| **Primitives** | `packages/ui-kit/` | Button, Input, Card, Badge — zero logic, design tokens only |
| **Molecules** | `packages/ui-kit/` | Modal, DataTable, Toast, Tabs — internal UI state only |
| **Features** | `apps/web/components/` | Domain-specific, may call APIs, imports from ui-kit |

### 4.2 Server vs Client Components (Next.js)

```
DEFAULT: Server Components (RSC)
'use client' ONLY when: useState, useEffect, onClick, browser APIs, React Query

Rule: Data fetching in Server Components → pass as props to Client Components
```

### 4.3 Data Fetching

| Pattern | Tool | When |
|---------|------|------|
| Server-side | `fetch()` in RSC | Initial page load, SEO data |
| Client-side | `@tanstack/react-query` | Interactive data, mutations |
| Forms | React Hook Form + Zod | All forms with 3+ fields |
| Optimistic | `useMutation` + `onMutate` | Toggles, status updates |

### 4.4 State Management

```
Server data → React Query (NEVER Zustand)
URL state   → useSearchParams (filters, search, tabs, pages)
UI state    → useState / useReducer
Global UI   → Zustand (theme, sidebar, modals)
3+ exclusive states → enum/union type (NEVER multiple booleans)
```

### 4.5 Mandatory UI States

Every async operation MUST handle:
- ✅ **Loading** — Skeleton (page) / Spinner (section) / Button spinner (form)
- ✅ **Error** — Error message + retry button
- ✅ **Empty** — Icon + message + action CTA
- ✅ **Success** — Toast notification

### 4.6 Styling (CSS Custom Properties + SCSS)

```scss
// 3-Layer Design Token System
// Layer 1: Primitives (never used by components)
:root {
  --color-indigo-600: #4f46e5;
  --color-emerald-500: #10b981;
  --color-amber-500: #f59e0b;
  --color-rose-500: #f43f5e;
}

// Layer 2: Semantic (components use this)
:root {
  --color-primary: var(--color-indigo-600);
  --color-success: var(--color-emerald-500);
  --color-warning: var(--color-amber-500);
  --color-error: var(--color-rose-500);
  --bg-page: #f8fafc;
  --bg-card: #ffffff;
  --text-primary: #0f172a;
  --text-muted: #64748b;
}

// Layer 3: Component-scoped
.verification-card {
  --card-bg: var(--bg-card);
  --card-border: var(--border-default);
}

// Dark mode
[data-theme="dark"] {
  --bg-page: #0f172a;
  --bg-card: #1e293b;
  --text-primary: #f1f5f9;
}
```

**Forbidden:** Hardcoded hex in components. Inline `style={{}}`. `!important`. `z-index: 9999`.

---

## 5. Mobile Architecture (React Native + Expo)

### 5.1 Rules

| Rule | Standard |
|------|----------|
| Offline-first | Cache critical data, queue mutations, sync on reconnect |
| Navigation | Expo Router (file-based), stack-based, deep linking on every screen |
| Lists | `FlashList` for 50+ items (never `ScrollView` for lists) |
| Touch targets | ≥ 44×44px |
| Images | WebP, cached via `expo-image`, lazy below fold |
| Secure storage | `expo-secure-store` for tokens (never AsyncStorage) |
| Cold start | < 2 seconds |

### 5.2 Shared Code Strategy

```
packages/shared/     → Types, validators, constants (used by all apps)
packages/api-client/ → Typed API client (used by web + mobile)
```

---

## 6. Security Standards

### 6.1 Authentication Flow

```
1. User enters phone → OTP sent via MSG91
2. OTP verified → JWT (access 15min) + Refresh (httpOnly, 7d)
3. On 401 → silent refresh → retry original request
4. Sensitive ops (loan apply, doc download) → re-auth via OTP
5. Logout → invalidate refresh token server-side + clear cookies
```

### 6.2 Data Protection (India-Specific)

| Data | Protection |
|------|-----------|
| Aadhaar | Mask to last 4 digits. Virtual ID preferred. UIDAI compliant. |
| PAN | Encrypt at rest (AES-256). Mask in UI. |
| Documents | Encrypted S3 + pre-signed URLs (5min expiry). |
| Passwords | Argon2id hashing. |
| PII in logs | NEVER. Hash before logging. |
| API keys | `.env` only. Rotated quarterly. |

### 6.3 OWASP Compliance

- ORM only (Drizzle) — no raw SQL
- Zod validation on ALL inputs
- CORS whitelist (no wildcard)
- Rate limiting: auth=5/min, API=100/min, uploads=10/min
- CSRF protection via SameSite=Strict cookies
- CSP headers on all web responses
- `npm audit` + `gitleaks` in CI

---

## 7. API Design Standards

### 7.1 URL Convention

```
Base:     /api/v1/
Resource: /api/v1/properties
Single:   /api/v1/properties/:id
Nested:   /api/v1/properties/:id/documents
Action:   /api/v1/properties/:id/verify  (POST — for non-CRUD actions)
```

### 7.2 Pagination (Cursor-based preferred)

```typescript
// Request
GET /api/v1/properties?page=1&pageSize=20&sort=createdAt:desc&status=verified

// Response
{
  "success": true,
  "data": [...],
  "meta": { "page": 1, "pageSize": 20, "total": 156, "totalPages": 8 }
}
```

### 7.3 Versioning & Backward Compatibility

- URL versioning: `/api/v1/`, `/api/v2/`
- NEVER remove or rename fields — only add
- Deprecation: 6-month notice via `Sunset` header

---

## 8. Testing Standards

| Type | Tool | Coverage Target |
|------|------|----------------|
| Unit (backend) | Vitest | Every service method |
| Unit (frontend) | Vitest + Testing Library | Every custom hook, critical components |
| Integration (API) | Vitest + Supertest | Every endpoint |
| E2E (web) | Playwright | Critical flows (signup, verify, loan apply) |
| E2E (mobile) | Detox | Critical flows |
| Type check | `tsc --noEmit` | Zero errors |
| Lint | ESLint (strict) | Zero warnings |

### Test Naming

```typescript
describe('PropertyService', () => {
  it('should create property with valid data', async () => {});
  it('should throw NotFoundException when property does not exist', async () => {});
  it('should not allow non-owner to update property', async () => {});
});
```

---

## 9. Git Standards

### 9.1 Commit Messages

```
<type>(<scope>): <description>

feat(property): add document upload with OCR processing
fix(auth): handle expired refresh token race condition
refactor(loan): extract eligibility calculator to shared service
docs(api): update property verification endpoint docs
chore(deps): upgrade drizzle-orm to 0.35.0
perf(search): add GIN index for property full-text search
test(lawyer): add integration tests for review queue
```

### 9.2 Branch Strategy

```
main            → production (protected, requires PR + review)
develop         → integration branch
feature/<scope>-<desc>  → feature/property-document-upload
bugfix/<scope>-<desc>   → bugfix/auth-refresh-race
release/v<x.y.z>        → release/v1.2.0
hotfix/<desc>            → hotfix/payment-timeout
```

---

## 10. Environment & Config

### 10.1 Required .env Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/mla_dev
REDIS_URL=redis://localhost:6379

# Auth
JWT_SECRET=<random-64-char>
JWT_ACCESS_EXPIRY=15m
JWT_REFRESH_EXPIRY=7d

# Storage
S3_BUCKET=mla-documents
S3_REGION=ap-south-1
S3_ACCESS_KEY=
S3_SECRET_KEY=

# OCR
GOOGLE_CLOUD_VISION_KEY=

# Payments
RAZORPAY_KEY_ID=
RAZORPAY_KEY_SECRET=
RAZORPAY_WEBHOOK_SECRET=

# SMS
MSG91_AUTH_KEY=
MSG91_TEMPLATE_ID=

# Email
SENDGRID_API_KEY=

# Feature Flags
ENABLE_AI_VERIFICATION=false
ENABLE_BANK_API=false
```

### 10.2 Environment Tiers

| Tier | DEBUG | Swagger | Error Detail | Data |
|------|-------|---------|-------------|------|
| dev | true | enabled | full traces | seed data |
| staging | false | enabled | sanitized | anonymized prod |
| prod | false | disabled | generic only | real data |

---

## 11. No Hardcoded Data (Rule 43)

**ZERO hardcoded data in any app.** All dynamic data from seed/API/DB.

| What | ❌ Forbidden | ✅ Required |
|------|-------------|------------|
| Roles/permissions | `const roles = ['BUYER']` | `seed/roles.json` → DB → API |
| Document types | `['Sale Deed', 'EC']` | `seed/document-types.json` → DB → API |
| Bank list | `['SBI', 'HDFC']` | `seed/bank-partners.json` → DB → API |
| Navigation | `const menu = [...]` | `config/nav-config.json` by role |
| States/cities | `['Karnataka']` | `seed/states.json` → DB → API |
| Verification statuses | `['PENDING']` | Enum in DB, fetched via API |
| Loan types | `['Home Loan']` | `seed/loan-types.json` → DB → API |

**Only exception:** Technical constants like `MAX_UPLOAD_SIZE = 10_485_760`, `PAGE_SIZE = 20`.

---

## 12. Performance Budgets

| Metric | Target |
|--------|--------|
| API response (p95) | < 200ms |
| Web page load (LCP) | < 2s |
| Mobile cold start | < 2s |
| Bundle (web, gzip) | < 200KB initial JS |
| OCR processing | < 30s per document |
| Search results | < 500ms |
| Lists 50+ items | Virtualized |
| Images | WebP/AVIF, lazy below fold |
| DB queries | Paginated, indexed, no N+1 |

---

## 13. CI/CD Pipeline (GitHub Actions)

```yaml
# On every PR:
- lint (ESLint)
- type-check (tsc --noEmit)
- unit tests (Vitest)
- integration tests
- security scan (npm audit + gitleaks)
- build check

# On merge to main:
- All above + E2E tests (Playwright)
- Docker build
- Deploy to staging
- Smoke tests
- Manual approval → Deploy to production
```

---

## Appendix: File Naming Conventions

| Type | Convention | Example |
|------|-----------|---------|
| Components | PascalCase | `PropertyCard.tsx` |
| Hooks | camelCase with `use` prefix | `usePropertyList.ts` |
| Services | camelCase | `property.service.ts` |
| Schemas | camelCase | `property.schema.ts` |
| Constants | SCREAMING_SNAKE | `MAX_UPLOAD_SIZE` |
| CSS Modules | camelCase | `propertyCard.module.scss` |
| Seeds | kebab-case | `document-types.json` |
| Migrations | timestamp prefix | `20260614_create_properties.ts` |
| Tests | co-located `__tests__/` | `property.service.test.ts` |

---

> **Enforcement:** All PRs must pass lint, type-check, and test gates. No exceptions.
> **Updates:** This document is the source of truth. Project-specific patterns take priority over global skills.
