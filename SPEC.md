# Job Application Tracker — Project Spec (v1)

## Purpose
A personal, cloud-hosted job/postdoc/faculty application tracker replacing an Excel workflow.
Accessible from PC and phone via browser. Built to be extended later (multi-user sharing,
job-matching/scraping, resume/file storage) without rework.

## Stack
- **Frontend/App:** Streamlit (Python), deployed on Streamlit Community Cloud
- **Backend/DB:** Supabase (Postgres + Auth + Storage), free tier
- **Repo:** public GitHub repo (required for Streamlit Community Cloud free tier).
  No secrets in the repo — Supabase URL/keys go in Streamlit's secrets manager, never committed.
- **Language:** Python 3.10+

## Data model

All tables include a `user_id` column (references `auth.users`) from day one, even though
current usage is single-user, to avoid a schema rewrite when sharing with friends later.
Row Level Security (RLS) should be enabled so each user only sees their own rows.

### Table: `applications`

| Column | Type | Notes |
|---|---|---|
| id | uuid, PK, default gen_random_uuid() | |
| user_id | uuid, FK -> auth.users | RLS key |
| university_name | text | |
| job_posting_link | text | original listing URL |
| application_portal_link | text | nullable, separate submission portal |
| city_country | text | |
| username | text | portal account username |
| password | text | portal account password (plaintext per user's explicit choice — see Security Notes) |
| application_status | text | enum-like: Not Applied / Applied / Interview / Rejected / Offer |
| deadline | date | nullable |
| submission_date | date | nullable |
| result_date | date | nullable |
| references_submitted | text or boolean | |
| comments | text | |
| decision | text | |
| date_added | timestamptz, default now() | auto-set on insert |
| source | text | e.g. "Mobile capture" / "Manual" |
| created_at | timestamptz, default now() | |
| updated_at | timestamptz | update via trigger on row change |

## MVP Features (build this first)

1. **Auth**: Supabase Auth email/password login. Single user for now, but implemented as
   real auth (not hardcoded), since sharing is a known near-term goal.
2. **Table view**: sortable/filterable list of all applications (filter by status, deadline
   range, country). This is the main "see pending jobs" screen.
3. **Add/Edit form**: full form covering every field above, used both for manual PC entry
   and for reviewing/enriching mobile-captured rows.
4. **Delete**: with confirmation.
5. **Mobile capture**: a Google Form (simplest, zero build cost) that inserts a minimal row
   (job_posting_link, date_added=now, source="Mobile capture", application_status="Not Applied")
   directly into the same Supabase table via a small connecting script or Zapier/Make-style
   webhook — needs a short design decision at build time on exact mechanism (Google Apps
   Script -> Supabase REST API is the likely simplest path).
6. **Enrichment step**: a script/button, run from the PC, that:
   - finds rows with source="Mobile capture" and empty university_name
   - fetches each job_posting_link's page content
   - calls the Claude API to extract university/company name, city/country, role title,
     deadline if stated
   - fills those fields in, leaves application_status as "Not Applied" for user review
7. **Manual backup/export**: a button to export the current table to CSV, since Supabase
   free tier has no automatic backups.

## Out of scope for v1 (future phases, don't design around blocking these, but don't build now)
- Job scraping / relevance matching pipeline against selected sources
- Multi-user sharing with friends (schema supports it; UI/invite flow does not exist yet)
- Resume/file storage via Supabase Storage
- User profile fields beyond auth (skills, preferences, etc. for job matching)

## Security notes
- Portal passwords are stored in plaintext in the `password` column, per explicit user
  decision (user understands and accepts the risk). No additional obfuscation requested.
- Supabase `service_role` key must never be used in the deployed app or committed to the
  repo — only the `anon` public key, combined with RLS policies scoping access to
  `auth.uid()`, should be used client-side.
- `.env` / Streamlit secrets hold: `SUPABASE_URL`, `SUPABASE_ANON_KEY`, and separately
  `ANTHROPIC_API_KEY` for the enrichment step.

## Known free-tier constraints to design around
- Supabase free project pauses after 7 days with zero API requests — acceptable given
  active usage, but the app should fail gracefully with a clear message if the project is
  paused, rather than a raw connection error.
- Streamlit Community Cloud requires a **public** GitHub repo — fine, since no secrets or
  personal data live in the code itself.

## User preferences to apply to all code (from profile)
- Python with type hints, comments only where necessary
- No overclaiming, no hedging in generated docs/comments
- Plain, direct naming; avoid unnecessary abstraction for a single-user MVP
