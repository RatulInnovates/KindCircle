# KindCircle: Software Requirements Specification

**Story:** KC-12 · **Version:** 0.1 (Sprint 1 draft) · **Owner:** Bahar Shahriyar
**Related:** [plan.md](../plan.md) · [API contract](api-contract.yaml) · [ER diagram](../db/er-diagram.md) · [Design](design/)

---

## 1. Purpose and scope

KindCircle is a humanitarian social network with a public-health layer. It helps people in Bangladesh:

- share posts and talk to each other (social feed and chat)
- find blood donors quickly and safely (blood coordination)
- get credit for verified good deeds (impact ledger)
- see trustworthy, aggregated disease data, such as dengue (health intelligence)
- join awareness campaigns and report local hazards (campaigns and community reports)

This document describes **what** the system must do. The API contract and the ER diagram describe **how** the backend and database expose it. The MVP covers dengue only and uses in-app notifications only (see section 8).

### 1.1 Definitions

| Term | Meaning |
|---|---|
| Approximate location | A position rounded to about 1 km (2 decimal places of latitude and longitude), or a district centroid. The exact address is never public. |
| Consent | An explicit, revocable opt-in that the user gives per feature (for example sharing a donor location). |
| Impact points | Points awarded once per verified activity and recorded in an append-only ledger. |
| Verification | A moderator reviewing an activity's evidence and approving, rejecting or asking for changes. |

---

## 2. Roles and permissions

There are six roles. A signed-in user always has **User**. **Requester** and **Donor** are opt-in roles that a user adds to their own account, and one account can hold both. **Moderator** and **Admin** are granted only by an Admin. Moderators also act as **verifiers** of activities.

| Capability | Guest | User | Requester | Donor | Moderator | Admin |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| View public feed, campaigns, health maps | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| Register / log in | ✔ | – | – | – | – | – |
| Post, comment, vote, report content | | ✔ | ✔ | ✔ | ✔ | ✔ |
| Chat 1:1, receive notifications | | ✔ | ✔ | ✔ | ✔ | ✔ |
| Submit activity for verification | | ✔ | ✔ | ✔ | ✔ | ✔ |
| Submit community report | | ✔ | ✔ | ✔ | ✔ | ✔ |
| Create and manage own blood requests | | | ✔ | | | ✔ |
| Appear in donor search, respond to blood requests | | | | ✔ | | |
| Review reported content, community reports | | | | | ✔ | ✔ |
| Verify activities (award points) | | | | | ✔ | ✔ |
| Import and validate health data | | | | | | ✔ |
| Create campaigns, manage users and roles | | | | | | ✔ |

All permissions are enforced on the **server**. The UI only hides what a role can't use.

---

## 3. Functional requirements

Each requirement has an ID (`FR-<module>-<n>`) that test cases in `docs/test-report.md` refer to later.

### 3.1 Auth and profiles (AUTH)
- **FR-AUTH-1** A guest registers with full name, email and password (minimum 8 characters, at least one letter and one digit). The email must be unique.
- **FR-AUTH-2** Passwords are stored as bcrypt hashes only.
- **FR-AUTH-3** Login returns a short-lived access token (JWT, 15 min) and a refresh token (7 days). Refresh tokens are stored hashed and can be revoked by logging out.
- **FR-AUTH-4** A user edits their profile: bio, avatar, district, phone, blood group and privacy flags (show phone, share location).
- **FR-AUTH-5** A user adds or removes the Requester and Donor roles on their own account. Becoming a Donor requires a blood group.
- **FR-AUTH-6** An Admin can grant or revoke Moderator and Admin, and can deactivate accounts. A deactivated user can't log in.

### 3.2 Social (SOC)
- **FR-SOC-1** A user creates a post with text and up to 4 images, or 1 video.
- **FR-SOC-2** The feed lists active posts newest first, 20 per page.
- **FR-SOC-3** A user upvotes or downvotes a post. Each user has at most one vote per post and can change or remove it.
- **FR-SOC-4** A user comments on a post and replies to a comment (one level of nesting).
- **FR-SOC-5** The author can edit or delete their own post or comment. Deleting is a soft delete.
- **FR-SOC-6** A user reports a post, comment or user with a reason. A user can report the same item only once.
- **FR-SOC-7** A moderator sees open reports and either removes the content or dismisses the report. The reporter is notified of the outcome.
- **FR-SOC-8** Uploads accept JPEG, PNG and WebP images up to 5 MB, and MP4 video up to 25 MB. The server checks the real file type, not just the extension.

### 3.3 Messaging and notifications (MSG)
- **FR-MSG-1** A user starts a 1:1 conversation with another user and sends text messages.
- **FR-MSG-2** New messages and notifications arrive in real time over an authenticated WebSocket. REST endpoints return the same data when the socket is down.
- **FR-MSG-3** Conversations show an unread count, and opening a conversation marks it as read.
- **FR-MSG-4** In-app notifications are created for comments on your post, replies, blood-request responses and status changes, verification decisions and report outcomes.

### 3.4 Blood coordination (BLD)
- **FR-BLD-1** A requester creates a blood request with blood group, units, urgency (normal, urgent, critical), hospital, district, needed-by time and a contact phone.
- **FR-BLD-2** The hospital address is geocoded through Nominatim. Results are cached in the database, and the system makes at most 1 request per second to Nominatim.
- **FR-BLD-3** A request moves through these states:

  ```
  open → matched → in_progress → completed
    └──────┴──────────┴────→ cancelled
  ```
  Only the requester (or an Admin) changes the state. Every change is stored in the status history with who changed it and when.
- **FR-BLD-4** Donors search open requests by blood group, district and urgency. Requesters search donors by blood group, district and availability.
- **FR-BLD-5** Donor search returns only donors who are marked available, who have consented to be listed, and whose last donation was at least 90 days ago.
- **FR-BLD-6** A donor responds to a request. The requester accepts or declines each response. Accepting the first response moves the request to `matched`.
- **FR-BLD-7** The requester's contact phone is shown only to donors whose response was accepted.
- **FR-BLD-8** The map shows requests and donors at approximate locations only. A shared location expires automatically (48 hours for a donor, and when the request closes for a request).

### 3.5 Verification and impact (IMP)
- **FR-IMP-1** A user submits an activity (blood donation, volunteering, campaign participation or community report) with a description and at least one evidence file.
- **FR-IMP-2** A moderator approves, rejects or requests changes, with a note. The user can't verify their own activity.
- **FR-IMP-3** On approval, points are written to the impact ledger **exactly once** per activity, enforced by a unique constraint. Approving twice awards nothing more.
- **FR-IMP-4** The ledger is append-only. Corrections are new negative entries, never edits.
- **FR-IMP-5** The profile shows the total impact score and its history.

Points per activity type: blood donation 50, volunteering 20, campaign participation 10, approved community report 5.

### 3.6 Health intelligence (HLT)
- **FR-HLT-1** An Admin uploads a CSV of disease observations (disease, district, date, cases, deaths, source).
- **FR-HLT-2** The import is checked row by row (known district, valid date, non-negative counts, no duplicate rows), and the Admin sees the errors before validating the batch.
- **FR-HLT-3** Only validated batches appear on public maps and charts.
- **FR-HLT-4** The public map shows case counts aggregated per district. The trend chart shows cases per week for a district or for the whole country.
- **FR-HLT-5** Every health view shows the data source, the last-updated date and a disclaimer that it isn't medical advice.
- **FR-HLT-6** The heat-index panel shows today's temperature and apparent temperature for a district from Open-Meteo, cached for 1 hour.

### 3.7 Campaigns and community reports (CMP)
- **FR-CMP-1** An Admin creates, publishes and archives campaigns (dengue, heatstroke, hygiene, other).
- **FR-CMP-2** Anyone can read published campaigns.
- **FR-CMP-3** A user submits a community report (waterlogging, garbage, mosquito breeding, heat hazard, other) with a description, an optional photo and an approximate location.
- **FR-CMP-4** Reports stay hidden until a moderator approves them. Approved reports appear on the map at approximate locations.

### 3.8 Admin (ADM)
- **FR-ADM-1** The admin dashboard shows totals: users, posts, open reports, open blood requests, pending verifications and pending health imports.
- **FR-ADM-2** An Admin searches users and changes their roles or active status.

---

## 4. User stories and acceptance criteria

Each story follows the format "As a … I want … so that …". The Jira key is the story that builds it.

### Auth and profiles
1. **As a guest, I want to register with my email so that I can join the community.** (KC-23, KC-25)
   - Given a new email and a valid password, the account is created and I'm logged in.
   - Given an email that already exists, I see "An account with this email already exists" and no account is created.
   - Given a weak password, the form shows the rule that failed before I submit.
2. **As a user, I want to become a donor so that people who need blood can find me.** (KC-24, KC-25)
   - I can't turn on the Donor role without choosing a blood group.
   - After I turn it on, I appear in donor search only while "available" is on.
3. **As an admin, I want to deactivate an account so that abusive users lose access.** (KC-24, KC-53)
   - The deactivated user's next request returns 401 and they can't log in.

### Social
4. **As a user, I want to post text and photos so that I can share news with the community.** (KC-28, KC-29, KC-30)
   - A post with text and up to 4 images appears at the top of the feed.
   - A 6 MB image or a `.exe` renamed to `.jpg` is rejected with a clear message.
5. **As a user, I want to vote on posts so that useful posts rise.** (KC-27, KC-28, KC-30)
   - Voting twice in the same direction removes my vote. Voting the other way switches it.
   - The score updates without reloading the page.
6. **As a user, I want to report harmful content so that moderators can remove it.** (KC-28, KC-31)
   - After reporting, I see "Thanks, a moderator will review this".
   - Reporting the same post again shows that I already reported it.
7. **As a moderator, I want a queue of reported content so that I can act on it quickly.** (KC-32)
   - The queue shows open reports, oldest first, with the content and the reason.
   - Removing content hides it from the feed and closes every report on it.

### Messaging
8. **As a user, I want to chat 1:1 so that I can coordinate with a donor.** (KC-34, KC-35)
   - A message I send appears for the other person within 2 seconds while both of us are online.
   - If the socket is disconnected, the messages load when the conversation is opened.
9. **As a user, I want notifications so that I don't miss responses to my blood request.** (KC-34, KC-35)
   - The bell shows the unread count, and clicking a notification opens the related page.

### Blood coordination
10. **As a requester, I want to post an urgent blood request so that nearby donors see it.** (KC-37, KC-39, KC-40)
    - The request appears in the list with a red "Critical" or orange "Urgent" badge.
    - The hospital appears on the map at an approximate location.
11. **As a donor, I want to filter requests by blood group and district so that I only see the ones I can help with.** (KC-38, KC-40)
    - Filtering by O+ and Dhaka shows only open O+ requests in Dhaka.
12. **As a requester, I want to accept a donor's response so that we can arrange the donation.** (KC-37, KC-40)
    - Accepting moves the request to "Matched", notifies the donor and shows them my phone.
    - The status timeline shows each change with its time.
13. **As a donor, I want my location to be approximate and to expire so that my privacy is protected.** (KC-41)
    - The map never shows a position more precise than about 1 km.
    - 48 hours after I share my location, it disappears from the map.

### Verification and impact
14. **As a donor, I want to submit proof of my donation so that I earn impact points.** (KC-43, KC-44)
    - I can attach a photo of the donation card. The activity shows "Submitted".
15. **As a moderator, I want to approve an activity so that the user gets credit once.** (KC-42, KC-43, KC-45)
    - Approving adds 50 points for a blood donation. Approving again (a double click or a retry) adds nothing.
    - I can't see a Verify button on my own activities.

### Health intelligence
16. **As an admin, I want to import dengue data from a CSV so that the public map stays current.** (KC-46, KC-47)
    - Rows with an unknown district are listed as errors, and the valid rows wait for my validation.
    - After I validate, the map and chart include the new data.
17. **As a visitor, I want to see dengue cases per district so that I know where the risk is high.** (KC-49)
    - The heatmap shows counts per district with the source, the last-updated date and a disclaimer.
    - The trend chart shows weekly cases for the selected district.

### Campaigns and community reports
18. **As a user, I want to report a waterlogged street so that the community knows about mosquito risk.** (KC-51, KC-52)
    - My report is "Pending" until a moderator approves it. Then it appears on the map.
19. **As an admin, I want an overview dashboard so that I can see what needs attention.** (KC-53)
    - The dashboard shows the counts in FR-ADM-1, and each count links to its list.

---

## 5. Non-functional requirements

| ID | Area | Requirement |
|---|---|---|
| NFR-1 | Privacy | Exact addresses are never public. Map points are rounded to about 1 km. Location sharing is opt-in and expires. Phone numbers are visible only as described in FR-BLD-7 and the "show phone" flag. |
| NFR-2 | Privacy | Health data is shown aggregated per district, never per person. |
| NFR-3 | Security | Passwords are hashed with bcrypt. JWTs are signed. Role checks run on every protected endpoint. Uploads are validated by content type and size. |
| NFR-4 | Security | Login, register and upload are rate-limited (for example 10 requests per minute per IP). CORS allows only the frontend origin. |
| NFR-5 | Security | All input is validated by Pydantic schemas. SQL goes through the ORM with no string-built queries. |
| NFR-6 | Performance | Feed and donor search respond in under 500 ms (95th percentile) with seed data on the free hosting tier. |
| NFR-7 | Reliability | The WebSocket reconnects automatically. Everything it delivers can also be fetched over REST. |
| NFR-8 | Usability | The app works on a 360 px wide phone. It meets WCAG 2.1 AA colour contrast and can be fully used with a keyboard. Urgency is never shown by colour alone. |
| NFR-9 | Maintainability | The API follows `docs/api-contract.yaml`. DB changes only go through Alembic migrations. CI runs lint and tests on every PR. |
| NFR-10 | Auditability | Blood status changes, moderation actions and point awards record who did them and when. |

---

## 6. External interfaces

| Service | Use | Limits and rules |
|---|---|---|
| **Nominatim** (OpenStreetMap) | Turn hospital and report addresses into coordinates | At most 1 request per second, a custom User-Agent, results cached in `geocode_cache` |
| **Open-Meteo** | Temperature and apparent temperature for the heat-index panel | Free, no API key. Responses cached for 1 hour per district. |
| **OpenStreetMap tiles** via Leaflet | Map background | Attribution shown on every map |

---

## 7. Constraints

- Free hosting: Vercel for the frontend, Render for the backend, and a free MySQL host (still open: TiDB Cloud Serverless or Aiven).
- Ten 5-day sprints, ending January 17, 2027.
- Five developers, each owning one layer (see `plan.md`).

## 8. Out of scope (MVP)

- Email, SMS and push notifications (in-app only for now; this is still an open decision)
- Diseases other than dengue in the health module
- Group chat, voice or video calls
- Following users or a personalised feed ranking
- Native mobile apps (the web app is responsive instead)
- Payments and donations of money
- Integration with hospital or government systems
