# Architecture Decisions – University Assistant

This document records the architectural decisions made for the University Master's Admission Assistant (`univAssisstant`).

## 1. Registration Architecture

The application supports two applicant categories:

- **Recent Graduates:** Guided chatbot-based registration.
- **Working Professionals:** Resume upload, information extraction, review, and confirmation.

Both registration flows create records in the same `registrations` table.

### Decisions

- One registration per phone number.
- No separate Applicant/Profile table for the initial implementation.
- Registration is considered successful only after the required details are submitted and verified.
- The `registrations.phone_number` column must have a UNIQUE constraint.

## 2. OTP Architecture

Twilio Verify will be used for both registration verification and returning-user login.

### Decisions

- Use one reusable OTP service.
- Registration OTP verifies ownership of the phone number.
- Login OTP verifies an existing registered applicant.
- OTP verification alone must not create an authenticated applicant session.
- Registration and login must have separate business rules.

### Security requirements

- OTP expiration.
- Maximum verification attempts.
- Resend cooldown.
- Server-side rate limiting.
- Phone ownership verification.

## 3. Applicant Session Creation

An authenticated applicant session is created only after successful registration.

This applies to both recent graduates and working professionals.

### Registration flow

1. Applicant selects a registration category.
2. Applicant submits details or uploads a resume.
3. Extracted information is reviewed and confirmed where applicable.
4. Phone number is verified using OTP.
5. Registration is successfully completed.
6. An authenticated session is created.
7. Access and refresh tokens are issued.

**Important:** If registration is unsuccessful, no applicant session is created.

## 4. JWT and Refresh Token Architecture

| Component | Decision |
|---|---|
| Access token | JWT |
| Access-token expiry | 15 minutes |
| Refresh-token expiry | 7 days |
| Refresh-token rotation | Enabled |
| Refresh-token storage | Store token hash in PostgreSQL |
| Logout | Revoke refresh session |

### Token responsibilities

- **Access JWT:** Authorizes protected API requests.
- **Refresh Token:** Obtains a new access token without requiring OTP login again.

The `refresh_sessions` table stores refresh-session information.

JWTs are signed, not encrypted. Their payload must not contain sensitive information.

## 5. Registration Deletion and Re-registration

The initial implementation will use permanent deletion rather than maintaining an elaborate soft-delete/inactive-registration system.

### Deletion workflow

1. Applicant requests registration deletion.
2. Revoke all refresh sessions associated with the registration.
3. Delete the registration and its dependent database records.
4. Handle associated uploaded files.
5. Clear authentication state on the frontend.
6. Reject existing access JWTs by checking whether their associated registration still exists.

### Re-registration

- Once the registration record is deleted, its phone number becomes available again.
- The applicant can register again using the same phone number.
- The UNIQUE constraint on `registrations.phone_number` remains in place.

### Implementation considerations

- Perform related database deletions transactionally.
- Ensure refresh sessions cannot remain active after deletion.
- Handle file deletion and database failures safely.
- Existing access JWTs are stateless, so protected API requests must verify that the associated registration still exists.

## 6. Database Architecture

The project uses two database implementation approaches.

### Code-First – SQLAlchemy + Alembic

These tables are managed through SQLAlchemy models and Alembic migrations:

| Table | Responsibility |
|---|---|
| `programmes` | Master's programmes |
| `eligibility_rules` | Programme eligibility requirements |
| `registrations` | Applicant registration details |
| `registration_documents` | Applicant-uploaded document metadata |
| `refresh_sessions` | Refresh-token sessions |
| `university_settings` | University configuration settings |

### Database-First – PostgreSQL + SQLAlchemy Reflection

The university knowledge-base tables are created directly in PostgreSQL and reflected into SQLAlchemy models later.

| Table | Responsibility |
|---|---|
| `university_documents` | Uploaded university document metadata |
| `document_chunks` | Extracted and segmented document text |
| `document_embeddings` | Vector representations of document chunks |

### Database technologies

- PostgreSQL 18
- pgvector
- SQLAlchemy 2.x
- Alembic
- Psycopg 3

## 7. AI and Knowledge-Base Architecture

The university knowledge base will use a Retrieval-Augmented Generation (RAG) architecture.

### Processing workflow

1. Upload university documents.
2. Extract document text.
3. Split extracted text into chunks.
4. Generate embeddings using `all-MiniLM-L6-v2`.
5. Store embeddings using pgvector.
6. Convert incoming user questions into embeddings.
7. Retrieve semantically relevant document chunks.
8. Pass the original question and retrieved text to the generative LLM.
9. Generate a response grounded in retrieved university information.

The embedding model produces 384-dimensional vectors.

The initial implementation will prioritize local embedding generation to avoid recurring hosted embedding API costs.

## 8. Security Decisions and Requirements

- CSRF protection must be included in authentication design, frontend/backend implementation, testing, and deployment.
- JWT signature and expiration must be validated on protected requests.
- Registration existence must be checked to reject tokens associated with deleted registrations.
- Refresh tokens must be stored as hashes, not plaintext.
- Refresh-token rotation must be implemented.
- Logout and registration deletion must revoke associated refresh sessions.
- OTP verification and rate limiting must be enforced server-side.

**Note:** The exact CSRF mechanism and refresh-token replay detection strategy will be finalized during authentication implementation.

## 9. Current Implementation Status

| Component | Status |
|---|---|
| FastAPI backend setup | Completed |
| PostgreSQL connection | Completed |
| SQLAlchemy Code-First models | Completed |
| Alembic initial migration | Completed |
| `university_documents` | Created and verified |
| `document_chunks` | Created and verified |
| `document_embeddings` | Designed, pending creation |
| Authentication implementation | Pending |
| Registration APIs | Pending |
| RAG ingestion pipeline | Pending |
| Vector similarity search | Pending |
| AI chatbot | Pending |
| Frontend implementation | Pending |

## 10. Architectural Principles

1. A successful registration is required before creating an applicant session.
2. One phone number can have only one active registration at a time.
3. Registration and authentication are separate responsibilities.
4. OTP verification does not automatically imply registration completion.
5. Applicant data and university knowledge-base data have separate storage responsibilities.
6. Structured admission information should be retrieved using SQL.
7. Unstructured university information should be retrieved using RAG.
8. The LLM must not independently approve admissions or silently modify applicant records.
9. Prefer local and free-tier services where practical, while avoiding unexpected cloud costs.
10. Keep the initial implementation simple without compromising essential security.

---

**Document purpose:** This file serves as the architectural reference for future backend, authentication, database, AI, frontend, testing, and deployment implementation.