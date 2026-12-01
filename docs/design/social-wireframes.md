# Social screens: wireframes

**Story:** KC-13 · **Owner:** Sumaiya Sadika · **Tokens:** [tokens.md](tokens.md) · **API:** [api-contract.yaml](../api-contract.yaml)

These are low-fidelity mobile wireframes (360 px wide). Purple italic text in an image is a design note, not part of the UI. Desktop layout follows the breakpoints in `tokens.md` section 4: left sidebar, a content column of at most 720 px, and a right column for urgent blood requests.

| Screen | Route | Built in |
|---|---|---|
| [Login](#1-login) | `/login` | KC-25 |
| [Register](#2-register) | `/register` | KC-25 |
| [Feed](#3-feed) | `/` | KC-30 |
| [Post composer](#4-post-composer) | `/` (sheet) or `/posts/new` | KC-30 |
| [Post with comments](#5-post-with-comments) | `/posts/:id` | KC-30 |
| [Profile](#6-profile) | `/users/:id`, `/me` | KC-25, KC-44 |
| [Report dialog](#7-report-dialog) | dialog on any post, comment or profile | KC-31 |

---

## 1. Login

<img src="img/social-login.svg" width="300" alt="Login wireframe">

**Purpose:** a returning user logs in. **API:** `POST /api/v1/auth/login`.

**Components:** logo header, page title, `Input` email, `Input` password with a show/hide toggle, primary `Button` "Log in", ghost `Button` "Create an account".

| State | What the user sees |
|---|---|
| Loading | The button shows a spinner and the inputs are disabled. |
| Error 401 | A danger banner above the form: "Email or password is wrong." The password field is cleared. |
| Error 429 | "Too many attempts. Try again in a minute." |
| Success | Redirect to the page they came from, or `/`. |

**Mobile:** a single column, vertically centred, with no tab bar. **Desktop:** a 400 px card centred on the page, with a short line about the mission beside it.

## 2. Register

<img src="img/social-register.svg" width="300" alt="Register wireframe">

**Purpose:** a guest creates an account (SRS FR-AUTH-1). **API:** `POST /api/v1/auth/register`.

**Components:** `Input` full name, email, password and confirm password, a rules line, primary `Button` "Create account".

| State | What the user sees |
|---|---|
| Validation | Checked when the user leaves each field. The password rule shows under the field in danger colour with an icon. "Passwords don't match" shows under confirm. |
| Error 409 | "An account with this email already exists. Log in?" with a link to `/login`. |
| Loading / success | Same as login. After success, a one-time prompt: "Want to help with blood donation? Add your blood group" (links to the profile). |

## 3. Feed

<img src="img/social-feed.svg" width="300" alt="Feed wireframe">

**Purpose:** the home screen, with the community's posts newest first (FR-SOC-2). **API:** `GET /api/v1/posts?page=`, `PUT /posts/{id}/vote`, plus `GET /blood-requests?urgency=critical` for the banner.

**Components:**
- An urgent-requests banner `Card` with a **Critical** `Badge`. It only shows when there are open critical or urgent requests in the user's district, and it links to `/blood`.
- A composer prompt (avatar and a fake input) that opens the [composer](#4-post-composer).
- A post `Card` with the avatar, name, time and district, the body text, up to 4 images in a grid, and an action row: ▲ score ▼, comments, ⋯ menu (Report, plus Edit and Delete on your own posts).
- `TabBar` with Home active.

| State | What the user sees |
|---|---|
| Loading | 3 `Skeleton` post cards. |
| Empty | `EmptyState`: "No posts yet. Be the first to share." with a "Write a post" button. |
| Error | "Couldn't load the feed." with a "Try again" button. Posts already loaded stay visible. |
| Paging | Load 20 more when the user scrolls near the end, with a "Load more" button as a fallback for keyboard users. |
| Voting | The score changes immediately and rolls back with a toast if the request fails. The active arrow uses primary colour **and** a filled shape. |
| Guest | Read-only. Voting or commenting opens "Log in to join the conversation". |

**Desktop:** a left sidebar for navigation, the feed in the middle, and a right column listing "Urgent blood requests" (3 cards).

## 4. Post composer

<img src="img/social-composer.svg" width="300" alt="Composer wireframe">

**Purpose:** create a post (FR-SOC-1). **API:** `POST /api/v1/media` once per file, then `POST /api/v1/posts` with `media_ids`.

**Components:** an auto-growing `Textarea`, a row of thumbnails, each with a remove ✕ and an upload progress bar, an "+ Photo" tile, a limits hint, a character counter (`n / 5,000`), and a primary `Button` "Post".

| State | What the user sees |
|---|---|
| Uploading | Each thumbnail shows its own progress bar. "Post" is disabled until every upload finishes. |
| File error (413, 415) | The thumbnail turns red with "This file is too large (max 5 MB)." or "Only JPG, PNG, WebP or MP4." |
| Empty text | "Post" is disabled. |
| Leaving with a draft | "Discard this post?" confirmation. |
| Success | The sheet closes, the new post appears at the top of the feed, and a toast says "Posted". |

**Mobile:** a full-screen sheet. **Desktop:** a 560 px centred `Dialog`.

## 5. Post with comments

<img src="img/social-post-detail.svg" width="300" alt="Post detail wireframe">

**Purpose:** read one post and its discussion (FR-SOC-4). **API:** `GET /posts/{id}`, `GET /posts/{id}/comments`, `POST /posts/{id}/comments`.

**Components:** the post `Card` (same as in the feed), a "Comments (n)" heading, comment rows (avatar, name, text, time, Reply), replies indented by 32 px (**one level only**), and a sticky comment `Input` at the bottom.

| State | What the user sees |
|---|---|
| Loading | Post skeleton and 2 comment skeletons. |
| No comments | "No comments yet. Start the conversation." |
| Replying | The input shows "Replying to Karim ✕" above it. |
| Post removed (404) | "This post was removed." with a link back to the feed. |
| Comment error | The comment stays in the input with "Couldn't send. Try again." |

## 6. Profile

<img src="img/social-profile.svg" width="300" alt="Profile wireframe">

**Purpose:** show who someone is and what they've done. **API:** `GET /users/{id}`, `GET /users/{id}/impact`, `GET /posts?author_id=`, `PATCH /users/me/profile`, `PUT /users/me/roles/{role}`.

**Components:** a large `Avatar`, name, district and join date, role `Badge`s (**Donor O+**, **Requester**), two stat tiles (impact points, verified activities), action buttons, and tabs:
- **Posts:** the user's posts as compact cards
- **Impact:** the ledger history ("+50 Blood donation · verified 12 Nov") (KC-44)
- **About:** bio, and phone only if `show_phone` is on

| Viewer | Actions |
|---|---|
| Own profile | "Edit profile" (form with every `ProfileUpdate` field), a donor availability switch, and a "Become a donor" or "Become a requester" switch. The donor switch asks for a blood group first. |
| Another user | "Message" (opens chat) and ⋯ → Report user. |
| Guest | No actions. |

**Location consent** (in Edit profile): a switch labelled "Show my approximate area (about 1 km) on the donor map for 48 hours", with a short explanation. It's off by default.

| State | What the user sees |
|---|---|
| Loading | Skeleton header and tiles. |
| No posts / no impact | "No posts yet." / "No verified activities yet. Submit one to earn points." |
| User deactivated (404) | "This account isn't available." |

## 7. Report dialog

<img src="img/social-report-dialog.svg" width="300" alt="Report dialog wireframe">

**Purpose:** report a post, comment or user (FR-SOC-6). **API:** `POST /api/v1/reports`.

**Components:** a bottom sheet (`Dialog` on desktop) with a title, radio list of reasons (Spam, Harassment, Misinformation, Violence, Something else), an optional details `Textarea` (500 characters), and buttons: secondary "Cancel" and danger "Send report".

| State | What the user sees |
|---|---|
| No reason chosen | "Send report" is disabled. |
| Success | The sheet closes, with the toast "Thanks, a moderator will review this." |
| Already reported (409) | "You've already reported this. A moderator will review it." |
| Accessibility | Focus moves to the title when it opens and is trapped inside. Esc closes it. The radios are a real `<fieldset>` with a `<legend>`. |
