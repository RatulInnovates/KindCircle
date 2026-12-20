# KindCircle: ER diagram

**Story:** KC-16 · **Owner:** Sadek Hossain Rifat · **Version:** 0.1 (Sprint 1 draft)
**Matches:** [docs/api-contract.yaml](../docs/api-contract.yaml) uses the same table and field names (snake_case). [docs/srs.md](../docs/srs.md) lists the requirements behind each table.

## Conventions

- MySQL 8, InnoDB, `utf8mb4` (Bangla text and emoji).
- Every table has `id BIGINT UNSIGNED AUTO_INCREMENT` as its primary key, except pure join tables, which use a composite key.
- Timestamps are `DATETIME` in UTC: `created_at` defaults to `CURRENT_TIMESTAMP`, and `updated_at` uses `ON UPDATE CURRENT_TIMESTAMP`.
- Fixed value lists are `ENUM`s. They are listed in section 3 and are the same values the API uses.
- Soft delete uses `status` (`active`, `hidden`, `removed`) instead of deleting rows, so moderation and audit history survive.
- Approximate coordinates are `DECIMAL(8,5)`, but the API rounds them to 2 decimal places (about 1 km) before they leave the server.

## 1. Diagram

The diagram is split into four parts so GitHub can render each one. FK means foreign key, PK means primary key and UK means unique key.

### 1a. Identity, media and social

```mermaid
erDiagram
    users ||--|{ user_roles : has
    roles ||--o{ user_roles : grants
    users ||--|| profiles : has
    users ||--o{ refresh_tokens : holds
    users ||--o{ media : uploads
    users ||--o{ posts : writes
    posts ||--o{ post_media : shows
    media ||--o{ post_media : "used in"
    posts ||--o{ comments : has
    comments ||--o{ comments : "replies to"
    users ||--o{ comments : writes
    users ||--o{ votes : casts
    posts ||--o{ votes : receives
    users ||--o{ reports : files

    users {
        bigint id PK
        varchar email UK
        varchar password_hash
        varchar full_name
        varchar phone
        boolean is_active
        datetime last_login_at
        datetime created_at
        datetime updated_at
    }
    roles {
        tinyint id PK
        varchar name UK "user requester donor moderator admin"
    }
    user_roles {
        bigint user_id PK,FK
        tinyint role_id PK,FK
        datetime granted_at
        bigint granted_by FK "null when self-added"
    }
    profiles {
        bigint user_id PK,FK
        varchar bio
        bigint avatar_media_id FK
        varchar district
        enum blood_group
        boolean is_donor_available
        date last_donation_date
        boolean show_phone
        boolean location_consent
        decimal approx_lat
        decimal approx_lng
        datetime location_expires_at
        int impact_score "cached sum of impact_ledger"
        datetime updated_at
    }
    refresh_tokens {
        bigint id PK
        bigint user_id FK
        char token_hash UK "sha256"
        datetime expires_at
        datetime revoked_at
        datetime created_at
    }
    media {
        bigint id PK
        bigint owner_id FK
        enum kind "image video document"
        varchar mime_type
        int size_bytes
        varchar storage_key UK
        datetime created_at
    }
    posts {
        bigint id PK
        bigint author_id FK
        text body
        enum status "active hidden removed"
        int score
        int comment_count
        datetime created_at
        datetime updated_at
    }
    post_media {
        bigint post_id PK,FK
        bigint media_id PK,FK
        tinyint position
    }
    comments {
        bigint id PK
        bigint post_id FK
        bigint author_id FK
        bigint parent_id FK "null for top level"
        text body
        enum status
        datetime created_at
        datetime updated_at
    }
    votes {
        bigint id PK
        bigint user_id FK
        bigint post_id FK
        tinyint value "+1 or -1"
        datetime created_at
    }
    reports {
        bigint id PK
        bigint reporter_id FK
        enum target_type "post comment user"
        bigint target_id
        enum reason
        varchar details
        enum status "open actioned dismissed"
        bigint reviewed_by FK
        datetime reviewed_at
        datetime created_at
    }
```

### 1b. Messaging and notifications

```mermaid
erDiagram
    conversations ||--|{ conversation_members : has
    users ||--o{ conversation_members : joins
    conversations ||--o{ messages : contains
    users ||--o{ messages : sends
    users ||--o{ notifications : receives

    conversations {
        bigint id PK
        datetime last_message_at
        datetime created_at
    }
    conversation_members {
        bigint conversation_id PK,FK
        bigint user_id PK,FK
        bigint last_read_message_id FK
        datetime joined_at
    }
    messages {
        bigint id PK
        bigint conversation_id FK
        bigint sender_id FK
        text body
        datetime created_at
    }
    notifications {
        bigint id PK
        bigint user_id FK
        enum type
        json payload "ids and short text for the UI"
        boolean is_read
        datetime created_at
    }
```

### 1c. Blood coordination, verification and impact

```mermaid
erDiagram
    users ||--o{ blood_requests : creates
    blood_requests ||--o{ blood_responses : receives
    users ||--o{ blood_responses : "responds as donor"
    blood_requests ||--|{ request_status_history : logs
    users ||--o{ activities : submits
    blood_requests |o--o{ activities : "proves donation for"
    activities ||--|{ evidence : has
    media ||--o{ evidence : "is file of"
    activities ||--o| impact_ledger : "awards once"
    users ||--o{ impact_ledger : earns

    blood_requests {
        bigint id PK
        bigint requester_id FK
        varchar patient_initials
        enum blood_group
        tinyint units_needed
        enum urgency "normal urgent critical"
        varchar hospital_name
        varchar address_text
        varchar district
        decimal approx_lat
        decimal approx_lng
        varchar contact_phone
        datetime needed_by
        enum status "open matched in_progress completed cancelled"
        datetime created_at
        datetime updated_at
    }
    blood_responses {
        bigint id PK
        bigint request_id FK
        bigint donor_id FK
        varchar message
        enum status "pending accepted declined withdrawn"
        datetime created_at
        datetime updated_at
    }
    request_status_history {
        bigint id PK
        bigint request_id FK
        enum from_status "null on create"
        enum to_status
        bigint changed_by FK
        varchar note
        datetime created_at
    }
    activities {
        bigint id PK
        bigint user_id FK
        enum type "blood_donation volunteering campaign_participation community_report"
        varchar title
        text description
        bigint related_request_id FK
        enum status "submitted approved rejected changes_requested"
        bigint reviewed_by FK
        varchar review_note
        datetime reviewed_at
        datetime created_at
        datetime updated_at
    }
    evidence {
        bigint id PK
        bigint activity_id FK
        bigint media_id FK
        varchar note
        datetime created_at
    }
    impact_ledger {
        bigint id PK
        bigint user_id FK
        bigint activity_id FK,UK "one award per activity"
        int points "negative for corrections"
        varchar reason
        bigint created_by FK
        datetime created_at
    }
```

### 1d. Health, geocoding, campaigns and community reports

```mermaid
erDiagram
    users ||--o{ health_import_batches : uploads
    health_import_batches ||--|{ disease_observations : contains
    users ||--o{ campaigns : creates
    media |o--o{ campaigns : "cover of"
    users ||--o{ community_reports : files
    media |o--o{ community_reports : "photo of"

    health_import_batches {
        bigint id PK
        bigint uploaded_by FK
        varchar file_name
        int row_count
        int error_count
        json errors "row number and message"
        enum status "pending validated rejected"
        bigint validated_by FK
        datetime validated_at
        datetime created_at
    }
    disease_observations {
        bigint id PK
        bigint batch_id FK
        enum disease "dengue"
        varchar district
        date observed_on
        int cases
        int deaths
        varchar source
        varchar source_url
        datetime created_at
    }
    geocode_cache {
        bigint id PK
        char query_hash UK "sha256 of normalised query"
        varchar query_text
        decimal lat
        decimal lng
        varchar display_name
        datetime fetched_at
    }
    weather_cache {
        bigint id PK
        varchar district UK
        json payload
        datetime fetched_at
    }
    campaigns {
        bigint id PK
        varchar title
        varchar slug UK
        enum topic "dengue heatstroke hygiene other"
        text body
        bigint cover_media_id FK
        date starts_on
        date ends_on
        enum status "draft published archived"
        bigint created_by FK
        datetime created_at
        datetime updated_at
    }
    community_reports {
        bigint id PK
        bigint reporter_id FK
        enum category "waterlogging garbage mosquito_breeding heat_hazard other"
        varchar description
        varchar district
        decimal approx_lat
        decimal approx_lng
        bigint media_id FK
        enum status "pending approved rejected resolved"
        bigint reviewed_by FK
        datetime reviewed_at
        datetime created_at
    }
```

## 2. Tables, keys and indexes

| Table | Primary key | Foreign keys | Unique | Important indexes | Built in |
|---|---|---|---|---|---|
| `users` | `id` | – | `email` | – | KC-22 |
| `roles` | `id` | – | `name` | – (seeded with 5 rows) | KC-22 |
| `user_roles` | `(user_id, role_id)` | `users`, `roles`, `granted_by → users` | – | `role_id` | KC-22 |
| `profiles` | `user_id` | `users` (cascade delete), `avatar_media_id → media` | – | `(blood_group, district, is_donor_available)` for donor search | KC-22 |
| `refresh_tokens` | `id` | `users` | `token_hash` | `user_id` | KC-22 |
| `media` | `id` | `owner_id → users` | `storage_key` | `owner_id` | KC-27 |
| `posts` | `id` | `author_id → users` | – | `(status, created_at)` for the feed, `author_id` | KC-27 |
| `post_media` | `(post_id, media_id)` | `posts`, `media` | – | – | KC-27 |
| `comments` | `id` | `post_id`, `author_id`, `parent_id → comments` | – | `(post_id, created_at)` | KC-27 |
| `votes` | `id` | `user_id`, `post_id` | `(user_id, post_id)`: one vote per user per post | `post_id` | KC-27 |
| `reports` | `id` | `reporter_id`, `reviewed_by → users` | `(reporter_id, target_type, target_id)`: report once | `(status, created_at)` for the queue, `(target_type, target_id)` | KC-27 |
| `conversations` | `id` | – | – | `last_message_at` | KC-33 |
| `conversation_members` | `(conversation_id, user_id)` | `conversations`, `users`, `last_read_message_id → messages` | – | `user_id` | KC-33 |
| `messages` | `id` | `conversation_id`, `sender_id` | – | `(conversation_id, id)` for paging | KC-33 |
| `notifications` | `id` | `user_id` | – | `(user_id, is_read, created_at)` | KC-33 |
| `blood_requests` | `id` | `requester_id → users` | – | `(status, blood_group, district)`, `(status, urgency, needed_by)` | KC-36 |
| `blood_responses` | `id` | `request_id`, `donor_id → users` | `(request_id, donor_id)`: one response per donor | `(donor_id, status)` | KC-36 |
| `request_status_history` | `id` | `request_id`, `changed_by → users` | – | `(request_id, created_at)` | KC-36 |
| `activities` | `id` | `user_id`, `related_request_id → blood_requests`, `reviewed_by → users` | – | `(status, created_at)` for the verifier queue, `user_id` | KC-42 |
| `evidence` | `id` | `activity_id`, `media_id` | – | `activity_id` | KC-42 |
| `impact_ledger` | `id` | `user_id`, `activity_id → activities`, `created_by → users` | `activity_id` (corrections use `NULL`, see 4.2) | `(user_id, created_at)` | KC-42 |
| `health_import_batches` | `id` | `uploaded_by`, `validated_by → users` | – | `status` | KC-46 |
| `disease_observations` | `id` | `batch_id → health_import_batches` | `(disease, district, observed_on, source)` | `(disease, observed_on)`, `(district, observed_on)` | KC-46 |
| `geocode_cache` | `id` | – | `query_hash` | – | KC-39 |
| `weather_cache` | `id` | – | `district` | – | KC-48 |
| `campaigns` | `id` | `created_by → users`, `cover_media_id → media` | `slug` | `(status, starts_on)` | KC-50 |
| `community_reports` | `id` | `reporter_id`, `reviewed_by → users`, `media_id → media` | – | `(status, district)` | KC-50 |

## 3. Enum values

These are the exact strings the API sends and receives.

| Enum | Values |
|---|---|
| `blood_group` | `A+`, `A-`, `B+`, `B-`, `AB+`, `AB-`, `O+`, `O-` |
| role `name` | `user`, `requester`, `donor`, `moderator`, `admin` (Guest means not logged in, so it has no row) |
| `posts.status`, `comments.status` | `active`, `hidden`, `removed` |
| `reports.reason` | `spam`, `harassment`, `misinformation`, `violence`, `other` |
| `reports.status` | `open`, `actioned`, `dismissed` |
| `notifications.type` | `comment`, `reply`, `message`, `blood_response`, `blood_status`, `verification`, `report_outcome` |
| `blood_requests.urgency` | `normal`, `urgent`, `critical` |
| `blood_requests.status` | `open`, `matched`, `in_progress`, `completed`, `cancelled` |
| `blood_responses.status` | `pending`, `accepted`, `declined`, `withdrawn` |
| `activities.type` | `blood_donation` (50 points), `volunteering` (20), `campaign_participation` (10), `community_report` (5) |
| `activities.status` | `submitted`, `approved`, `rejected`, `changes_requested` |
| `health_import_batches.status` | `pending`, `validated`, `rejected` |
| `campaigns.topic` | `dengue`, `heatstroke`, `hygiene`, `other` |
| `campaigns.status` | `draft`, `published`, `archived` |
| `community_reports.category` | `waterlogging`, `garbage`, `mosquito_breeding`, `heat_hazard`, `other` |
| `community_reports.status` | `pending`, `approved`, `rejected`, `resolved` |

## 4. Rules the schema enforces

### 4.1 Blood request status
`request_status_history` gets one row for every change, including creation (`from_status = NULL`, `to_status = 'open'`). The backend checks which transitions are allowed (SRS FR-BLD-3), and the database keeps the audit trail.

### 4.2 Impact points are awarded once
- `impact_ledger.activity_id` is `UNIQUE`. If the approve endpoint runs twice (a double click or a retry), the second insert fails, and the backend treats that as "already awarded".
- Rows are never updated or deleted. A correction is a new row with negative `points`, `activity_id = NULL` and a `reason`. MySQL allows many `NULL`s in a unique column, so corrections don't collide.
- `profiles.impact_score` is a cached total. It is updated in the same transaction as the ledger insert.

### 4.3 Privacy
- `approx_lat` and `approx_lng` are only filled when `location_consent` is true. A scheduled job clears them after `location_expires_at`.
- `blood_requests.contact_phone` is never returned by list endpoints, only to the requester and to accepted donors.
- `disease_observations` has no personal data. It is counts per district per day.

### 4.4 Deletion
Users are deactivated (`is_active = false`), never deleted, so foreign keys from posts, ledger rows and history stay valid. `profiles` and `refresh_tokens` cascade on delete for completeness.

## 5. Seed data (Sprint 2, KC-19)
- 5 `roles` rows
- 1 admin and 1 moderator account, plus 10 sample users with mixed blood groups across 4 districts
- The 64 district names of Bangladesh, as a lookup list the backend validates against
- 8 weeks of sample dengue observations for 4 districts
