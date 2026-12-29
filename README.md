# Technology - Responsibility
1. FastAPI - Defines APIs and handles application logic
2. Uvicorn - Runs the FastAPI application as a web server
3. SQLAlchemy - Handles ORM/database operations
4. Psycopg - Communicates with PostgreSQL
 
# Steps

1. CLI to Install Dependencies:

   python -m pip install -r requirements.txt

2. CLI to Activate Virtual Environment:

   .\backend\venv\Scripts\Activate.ps1

3. CLI to Generate Requirements:

   python -m pip freeze > requirements.txt

4. CLI to Run Backend:

   uvicorn backend.main:app --reload

5. CLI to List Installed Packages:

   python -m pip list

6. CLI to Deactivate Virtual Environment:

   deactivate



# Project modules
1. Database Engineering
   - PostgreSQL 18 + pgvector
   - SQLAlchemy 2.x
   - Code-First and Database-First approaches
   - Alembic migrations
   - Relationships, constraints and indexing
2. Backend API Architecture
   - FastAPI
   - Routers and endpoint organization
   - Dependency Injection
   - Service and repository layers
   - Pydantic schemas
   - Exception handling and middleware
3. Authentication and Authorization
   - Phone-number OTP authentication
   - JWT access tokens
   - Refresh-token strategy
   - Role-based authorization
   - Session management and account deletion
   - CSRF protection
4. LLM Integration
   - LLM fundamentals
   - Model integration
   - Prompt engineering
   - Structured outputs
   - Model response validation
5. RAG – Retrieval-Augmented Generation
   - Document ingestion
   - Text extraction and chunking
   - Embeddings
   - Vector storage using pgvector
   - Similarity search
   - Retrieval and grounded responses with citations
6. Resume Intelligence
   - PDF/DOCX parsing
   - Education and experience extraction
   - Skills and certifications extraction
   - Programme-fit suggestions
   - Applicant confirmation before saving
7. AI Orchestration, CQRS and Event-Driven Architecture
   - AI orchestration
   - CQRS
   - Command and Query separation
   - Event-driven workflows
   - Background processing
   - Synchronization between read and write models
8. Frontend Development
   - React + Vite (JavaScript)
   - Applicant registration chatbot
   - Resume-upload workflow
   - Authentication integration
   - Admissions assistant interface
   - Admin portal
9. Testing and Security
   - Unit and integration testing
   - API testing using Postman and cURL
   - Authentication and authorization testing
   - CSRF testing
   - File-upload security
   - AI/RAG response evaluation
10. Deployment and Production Readiness
    - Cloud deployment
    - Database deployment
    - Environment configuration and secrets
    - CI/CD
    - Logging and monitoring
    - Performance and cost checks


   
# DB SCHEMA
1. Code-First — Admissions and application management
   - SQLAlchemy + Alembic
      #	Model                           Purpose
      1	Programme	            Master's programmes offered
      2	EligibilityRule	      Eligibility conditions for programmes
      3	Registration	         Applicant's registration
      4	RegistrationDocument	   Documents submitted with registration
    # Authentication and security
      5	RefreshSession	         Refresh-token/session management
      6	UniversitySetting	      Configurable university settings
      Total: 6 models.

2. Database-First — University Knowledge Base
   - PostgreSQL + SQLAlchemy reflection / sqlacodegen
      #	Table                           Purpose
      1	UniversityDocuments	   University brochures, guidelines, regulations
      2	DocumentChunks	         Extracted and segmented document content
   #  3	DocumentEmbeddings	   Vector embeddings for semantic retrieval
      Total: 3 initial tables.
   - We create these directly in PostgreSQL and generate or reflect their Python models afterward.

3. Code-First — AI conversations and auditing
   - These are additional proposed models, not yet implemented.
      #	Model	                          Purpose
      7	ChatSession	            Conversation sessions
      8	ChatMessage	            Individual conversation messages
      9	AuditLog	               Record important system activities
      10	AdminUser	            Admin access management (later)


# Estimated timeline
   Based on our working schedule of approximately 2 hours on weekdays and 4–6 hours on Saturdays:

   # Module                              Estimated duration
1. Database Engineering	                   4–5 days
2. Backend API Architecture                5–6 days
3. Authentication	                         5–7 days
4. LLM Integration	                      4–5 days
5. RAG	                                  7–9 days
6. Resume Intelligence	                   4–5 days
7. AI Orchestration / CQRS	                6–8 days
8. Frontend	                               6–8 days
9. Testing and Security	                   7–10 days
10. Deployment	Included in final phase
Estimated remaining duration               9–12 weeks +


11. Additional, which already included:
            Total database engineering 	 8–11 days