# Event Ticket Booking System

A full-stack web app where users search events and book tickets, and admins manage events and seats. Built as a TDD kata: the backend is a FastAPI REST API with a SQLite database, and the frontend is a React single-page app.

**Live app:** https://event-ticket-booking-system-pi-lilac.vercel.app
**API docs:** https://event-ticket-booking-system-dd2c.onrender.com/docs
## Tech Stack

| Area | Tools |
|---|---|
| Frontend | React 19, JavaScript, Tailwind CSS 4, Vite |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic |
| Database | PostgreSQL (Neon) |
| Auth & security | JWT (PyJWT), bcrypt |
| Testing | Pytest, HTTPX (backend) · Vitest, React Testing Library (frontend) |
| Tooling | Git and GitHub |

Developed with Python 3.14 and Node 24.

## Features

**User**
- Register and log in (JWT)
- View upcoming events, soonest first
- Search by name, venue, category, date range and price range
- Book a chosen number of tickets (the button is disabled for sold-out or started events)
- View "My Bookings" and cancel a booking before the event starts

**Admin**
- Create, update and delete events
- Add seats to an event
- The "Admin" tab appears only for admin accounts

## Project Structure

```text
kata-step1/
├── backend/
│   ├── app/          # routes, schemas, models, security, admin script
│   ├── tests/        # pytest tests
│   └── requirements.txt
├── frontend/
│   ├── src/          # React components and API helper
│   └── tests/        # Vitest tests
├── screenshots/
├── test-report/
├── prompts/          # full AI chat history
└── README.md
```

## Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1      # macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

The backend runs at `http://127.0.0.1:8000`, and the API docs are at `http://127.0.0.1:8000/docs`.

Optional environment variables:
- `SECRET_KEY`: key used to sign tokens. If it is not set, a random key is made at start-up, so everyone is logged out on restart.
- `FRONTEND_ORIGIN`: the allowed frontend address for CORS (default `http://localhost:5173`).

## Admin Setup

Admins cannot be created through the register API (a role sent by the client is ignored). Create one from the backend directory:

```powershell
python -m app.create_admin admin@example.com
```

Type a password of 8 or more characters when asked. If the email already exists, the user is promoted to admin and the password is reset.

## Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

The frontend runs at `http://localhost:5173`. Open it with `localhost`, not `127.0.0.1`, or the browser will block API calls (CORS).

To change the backend address, create `frontend/.env`:

```env
VITE_API_URL=http://127.0.0.1:8000
```

## API Endpoints

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Register a user |
| POST | `/api/auth/login` | Public | Log in and get a token |
| POST | `/api/events` | Admin | Create an event |
| GET | `/api/events` | Logged in | List upcoming events |
| GET | `/api/events/search` | Logged in | Search upcoming events |
| PUT | `/api/events/{id}` | Admin | Update an event |
| DELETE | `/api/events/{id}` | Admin | Delete an event |
| POST | `/api/events/{id}/book` | Logged in | Book tickets, e.g. `{"tickets": 2}` |
| POST | `/api/events/{id}/add-seats` | Admin | Add seats, e.g. `{"seats": 50}` |
| GET | `/api/bookings/me` | Logged in | View my bookings |
| POST | `/api/bookings/{id}/cancel` | Owner | Cancel a booking |

Error codes: `401` no or invalid token, `403` not allowed, `404` not found, `409` conflict (duplicate code, not enough seats, already cancelled), `400` event already started, `422` invalid input.

## Business Rules

- Event codes are unique. Creating or updating an event with a taken code is rejected.
- Tickets must be a whole number of at least 1 and not more than the seats available. Invalid requests change nothing.
- Past or started events cannot be booked.
- A booking stores the user, event, tickets, total price (price at booking time × tickets), booking time and status.
- Only the owner can cancel, and only before the event starts.
- Cancelling returns the tickets to the event, and a booking cannot be cancelled twice.
- An event that has bookings cannot be deleted.

## Design Decisions

- **No overbooking:** seats are checked and reduced in one conditional `UPDATE`, so two requests at the same moment cannot both take the last seat. A parallel-request test covers this.
- **Cancel once only:** the status changes from confirmed to cancelled in one conditional `UPDATE`, so seats return only once.
- **Price snapshot:** the total price is saved with the booking, so later price changes do not affect it.
- **Admin check:** the role is read from the database on every request, so removing admin rights takes effect at once.
- **Passwords:** hashed with bcrypt. Unknown emails and wrong passwords give the same `401` message, and passwords must be 8 characters to 72 bytes (bcrypt's limit).
- **Simple choices:** prices are whole rupees, times are stored in UTC, and search dates are UTC days. List and search show upcoming events only.
- **Tokens:** one access token that lasts 60 minutes. There is no refresh token because the kata does not ask for one.

## Known Limitations

- The token is stored in `localStorage`, so it could be read if the site had an XSS flaw.
- After 60 minutes the user must log out and log in again.
- Editing an event overwrites its seat count, which can clash with a booking made at the same moment.
- The admin page lists upcoming events only, so past events cannot be edited from the UI.
- SQLite is used for simplicity. A hosting service that resets its disk on restart would lose the data.

## Running Tests

Backend:

```powershell
cd backend
python -m pytest
```

Frontend:

```powershell
cd frontend
npm test
```

Latest results:

- Backend: 53 tests passed
- Frontend: 16 tests passed
- Total: 69 tests passed

Full reports: [backend](test-report/backend.txt) · [frontend](test-report/frontend.txt)

## Test-Driven Development

Each feature was built in small steps: a commit with failing tests (red), then a commit with the minimum code to pass (green). The commit history shows this pattern, with `test:` commits before `feat:` commits.

Honest notes on the history:
- The booking tests were written before the booking code, but I committed the code first by mistake. The tests were committed right after, with a message saying so.
- I did not make separate refactor commits. Code was kept small while writing it, rather than cleaned up in a later step.

## My AI Usage

### Tools
- **Claude** (claude.ai)

### How I used it
Claude wrote the project setup, the tests, the backend and frontend code, the commit message drafts and the first draft of this README. I ran every step on my machine, checked that tests failed first and then passed, made each commit and tried the app in the browser. Claude also asked me design questions before writing code, for example how to stop two users from booking the last seat, how to handle a double cancel, and what should happen when an event with bookings is deleted. I decided that such an event must not be deleted.

Every commit where AI helped has a `Co-authored-by` line. The complete, unedited chat history is in the [`prompts/`](prompts/) folder.

### Reflection
Using AI made it much faster to set up two projects and write many tests, and the red-then-green steps showed me what each feature needed to do. The hard parts for me were understanding why the booking and cancel logic must happen in a single database statement, and how JWT roles and CORS work. I learned these by answering Claude's questions and reading the code before each commit. Next time I would write the first test myself before asking for help, and add a refactor step after each green step.

## Screenshots

### Login Page
![Login Page](screenshots/login-page.png)

### Registration Page
![Registration Page](screenshots/register-page.png)

### Events Dashboard
![Events Dashboard](screenshots/events-page.png)

### My Bookings
![My Bookings](screenshots/my-bookings.png)

### Admin Dashboard

![Admin Dashboard](screenshots/admin-page.png)

## Author

Anjali Pawarcd "$HOME\Downloads\kata-step1"
git ls-files .idea

GitHub: https://github.com/AnjaliPawarr
