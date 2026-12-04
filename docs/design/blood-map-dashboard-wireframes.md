# Blood, map and dashboard screens: wireframes

**Story:** KC-14 · **Owner:** Urbashi Biswas · **Tokens:** [tokens.md](tokens.md) (Sumaiya's, shared) · **API:** [api-contract.yaml](../api-contract.yaml)

These are low-fidelity mobile wireframes (360 px wide), in the same format as [social-wireframes.md](social-wireframes.md). Purple italic text in an image is a design note. Urgency always appears as **icon + word + colour**, never colour alone (`tokens.md` section 1).

| Screen | Route | Built in |
|---|---|---|
| [Blood request form](#1-blood-request-form) | `/blood/new` | KC-40 |
| [Request detail and status timeline](#2-request-detail-and-status-timeline) | `/blood/:id` | KC-40 |
| [Donor list with filters](#3-donor-list-with-filters) | `/blood/donors` | KC-40 |
| [Response review](#4-response-review) | `/blood/:id/responses` | KC-40 |
| [Map](#5-map) | `/map` | KC-41 |
| [Health dashboard](#6-health-dashboard) | `/health` | KC-49 |
| [Admin dashboard](#7-admin-dashboard) | `/admin` | KC-53 |

The **Blood** tab (`/blood`) is the list of open requests: the same cards as the detail header, with filter chips for blood group, district and urgency (`GET /blood-requests`). It reuses the card from screen 2, so it has no separate wireframe.

---

## 1. Blood request form

<img src="img/blood-request-form.svg" width="300" alt="Blood request form wireframe">

**Purpose:** a requester asks for blood (FR-BLD-1). **API:** `GET /geo/search?q=` while typing the address, then `POST /api/v1/blood-requests`.

**Components:**
- Blood group: 8 chips, single choice and required
- Urgency: 3 chips (Normal, ⏱ Urgent, ⚠ Critical)
- Units (1 to 10) and "Needed by" (date and time picker), side by side
- Hospital, address (autocomplete from `/geo/search`, debounced by 500 ms), district (`Select` of 64 districts) and contact phone (`01XXXXXXXXX` format)
- A privacy note in info colour: "Only donors you accept will see your phone."
- A danger `Button` "Post request". It's danger-coloured because this is an emergency action, not because it's destructive.

| State | What the user sees |
|---|---|
| Not a requester | The page shows "Turn on 'Requester' in your profile to post requests" with a one-tap switch (`PUT /users/me/roles/requester`). |
| Validation | Errors under each field, for example "Choose a blood group" or "Enter a Bangladeshi mobile number". |
| Address not found | "We couldn't find that address. The district centre will be used on the map." The form still submits. |
| Success | Go to the request detail page, with the toast "Posted. Donors with O+ in Dhaka can now see it." |

## 2. Request detail and status timeline

<img src="img/blood-request-detail.svg" width="300" alt="Request detail wireframe">

**Purpose:** follow one request from open to completed (FR-BLD-3). **API:** `GET /blood-requests/{id}`, `GET /blood-requests/{id}/history`, `POST /blood-requests/{id}/status`, `POST /blood-requests/{id}/responses`. Live updates come from the `blood_request.status_changed` WebSocket event.

**Components:** a header `Card` with urgency and status `Badge`s, group, units, hospital, district, needed-by time and the requester; a mini map with an approximate-area circle; a vertical **status timeline** (Open → Matched → In progress → Completed, with the time and who made each change; Cancelled appears as a final grey step); and an action bar.

| Viewer | Actions |
|---|---|
| Requester | The next allowed status ("Mark matched / in progress / completed"), "Cancel request" (with a confirmation), and "View responses (n)". |
| Donor | "I can donate" with an optional message. After responding, a status chip shows Pending, Accepted or Declined. Once accepted, the requester's phone appears with a "Call" button. |
| Guest / user | Read-only, with "Become a donor to respond". |

| State | What the user sees |
|---|---|
| Invalid move (409) | Toast: "This request is already completed." The page reloads its data. |
| Cancelled or completed | The actions are hidden and a banner explains the final state. |
| Needed-by passed | "The needed-by time has passed" in warning colour. The requester can still update the status. |

## 3. Donor list with filters

<img src="img/blood-donor-list.svg" width="300" alt="Donor list wireframe">

**Purpose:** a requester finds eligible donors (FR-BLD-5). **API:** `GET /api/v1/donors?blood_group=&district=&compatible=`.

**Components:** filter chips (blood group, district, "Available" and "Compatible" toggles), a result count with the eligibility rule spelled out, and donor `Card`s (avatar, name, group, district, last donation month, impact score, and a "Message" action).

**Privacy:** there are no phone numbers and no exact locations in this list. Contact happens through chat or through accepting a response.

| State | What the user sees |
|---|---|
| Loading | 4 skeleton cards. |
| Empty | "No donors match. Try a nearby district or turn on Compatible." |
| Not a requester | The same prompt as screen 1. |

## 4. Response review

<img src="img/blood-responses.svg" width="300" alt="Response review wireframe">

**Purpose:** the requester decides which donors to accept (FR-BLD-6). **API:** `GET /blood-requests/{id}/responses`, `PATCH /blood-responses/{id}`. New responses arrive live through the `blood_response.new` event.

**Components:** a request summary line, then one `Card` per response with the donor's avatar, name, group, message, time and a status `Badge`. A pending card has "Decline" (secondary) and "Accept" (primary). Accepted cards show "Message". Declined cards are greyed out and sorted last.

| State | What the user sees |
|---|---|
| No responses | "No responses yet. We'll notify you when a donor offers to help." |
| First accept | Toast: "Karim can now see your phone. The request is now Matched." |
| Donor withdrew | The card shows **Withdrawn** in grey. |

## 5. Map

<img src="img/blood-map.svg" width="300" alt="Map wireframe">

**Purpose:** see what's happening nearby, at approximate locations only (FR-BLD-8, FR-CMP-4). **API:** `GET /api/v1/map/points?layers=&bbox=`, reloaded when the map stops moving.

**Components:** a Leaflet map (OpenStreetMap tiles, with attribution), layer chips (Requests, Donors, Reports; the Donors chip only appears for requesters and admins), and markers drawn as a **dashed circle with about a 1 km radius plus a centre dot**, never a pin. Marker colour and shape follow `tokens.md` "Map and chart colours". Tapping a marker opens a bottom sheet with a summary card and a "View" link. An ⓘ button shows the legend and the privacy explanation.

| State | What the user sees |
|---|---|
| Loading | The map shows straight away, and markers fade in. |
| Nothing in view | A small floating note: "Nothing in this area. Zoom out?" |
| Location permission | The "Near me" button asks for browser location. If the user refuses, the map centres on their profile district. |
| Expired donor location | The marker is simply gone (the server filters it out). |

**Desktop:** the map fills the content area, with a 320 px list of the visible items on the left.

## 6. Health dashboard

<img src="img/blood-health-dashboard.svg" width="300" alt="Health dashboard wireframe">

**Purpose:** trustworthy dengue information (FR-HLT-4, 5, 6). **API:** `GET /health-data/districts`, `GET /health-data/trends`, `GET /health-data/weather?district=`.

**Components:**
- A **disclaimer** banner in info colour, always visible and not dismissible: "Not medical advice", the source, and the last-updated date (from the API's `disclaimer`, `sources` and `last_updated`)
- Filter chips for the time range and district
- A **district heatmap** with a numbered legend (colour scale from `tokens.md`). Tapping a district shows its cases and deaths and selects it for the chart.
- A **weekly trend** line chart: cases as a solid line, deaths as a dashed line, with axis labels and a "Data table" toggle for screen readers
- A heat-index card from Open-Meteo, with a risk `Badge` and the time it was fetched

| State | What the user sees |
|---|---|
| Loading | Skeleton blocks for the map and chart. |
| No data for the range | "No validated data for these dates." |
| Weather unavailable (502) | The card shows "Weather data unavailable right now." The rest of the page still works. |

## 7. Admin dashboard

<img src="img/blood-admin-dashboard.svg" width="300" alt="Admin dashboard wireframe">

**Purpose:** see what needs attention (FR-ADM-1, 2). **API:** `GET /admin/stats`, `GET /admin/users?q=`, `PATCH /admin/users/{id}`, and the moderation, verification and health-import list endpoints.

**Components:** six stat tiles (users, posts, open reports, open blood requests, pending verifications, pending health imports). Each tile with an → links to its queue. Below them is a "Needs attention" list of the oldest items across queues, then user search.

Linked admin and moderator pages, which use the same card and table style (no separate wireframes):
- **Moderation queue** `/admin/reports` (KC-32): report cards with a content preview and reason, and "Remove content" (danger) or "Dismiss".
- **Verification queue** `/admin/verify` (KC-45): activity cards with evidence thumbnails, and Approve, Reject or Request changes, each with a note. The Approve button is disabled after one click, and the result shows the points awarded.
- **Health imports** `/admin/health-imports` (KC-47): a list of batches. The batch page shows a row-error table and "Validate" or "Reject".
- **Users** `/admin/users`: a table with name, email, roles (editable chips) and an active switch. You can't change your own admin role.

| State | What the user sees |
|---|---|
| Not an admin | A 403 page: "You don't have access to this page." |
| All clear | "Nothing needs attention. 🎉" |

**Desktop:** a sidebar with Dashboard, Reports, Verify, Health imports, Users and Campaigns. The tiles sit in a row of 6 and the lists become tables.
