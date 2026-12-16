<div align="center">

# 🚗 AutoMacha

### The Campus Ride-Share Platform That Just Works.

</div>

---

## 💡 The Problem

Getting an auto from IIITDM Kurnool campus to the city? You're either overpaying alone, or frantically texting batch groups hoping someone's going your way at the same time. It's chaotic, unreliable, and expensive.

## ✅ The Solution

**AutoMacha** eliminates the guesswork. Post where you're going, get instantly matched with others heading the same direction, coordinate through end-to-end encrypted chat, and split the fare — all from a slick PWA that works on any device, even offline.

---

## 🔥 What Makes It Powerful

<table>
<tr>
<td width="50%">

### 🎯 Smart Matching
Post a travel request and AutoMacha finds others heading your way — filtered by destination, time window, and proximity. No more spamming group chats.

### 💬 Real-Time E2EE Chat
Matched with someone? Jump into a WebSocket-powered chat room with **AES-256-GCM end-to-end encryption**. Your conversations stay private, period.

### 📲 Installable PWA
Add it to your home screen. It loads instantly, works offline, and feels native — no app store required.

</td>
<td width="50%">

### 🔔 Instant Notifications
Ride connect requests, match alerts, and updates — delivered in real-time so you never miss a ride.

### 🛡️ Campus-Only Security
Institute email verification (`@iiitk.ac.in`), JWT auth with token rotation, OTP-based login, and account lockout protection. Only verified students get in.

</td>
</tr>
</table>

---

## 📦 Feature Breakdown

| Module | What It Does |
|---|---|
| **Accounts** | Register, login (username / roll number / email), OTP verification, JWT access + refresh tokens, profile with avatar |
| **Travel Requests** | Create, edit, browse & auto-expire ride requests with daily + active limits |
| **Matching** | Destination-aware smart matching with time-window & distance filters |
| **Chat** | WebSocket rooms per ride match with AES-256-GCM E2EE, JWT-authenticated |
| **Ride Connect** | One-tap ride request to matched travelers via WhatsApp, email, or in-app notification |
| **Notifications** | Real-time in-app alerts with auto-cleanup & retention policies |
| **Dashboard** | Aggregated campus ride stats with periodic cache refresh |
| **Ride History** | Complete ride logs with filtering & search |
| **Auto-Drivers** | Campus auto-driver directory with contact info |
| **Admin Portal** | Full admin suite for user & platform management |
| **Destinations** | Pre-seeded campus destinations + custom destination support |


---

## 🛡️ Security & Privacy

- **JWT Authentication** — short-lived access tokens (15 min), 7-day refresh with rotation & blacklisting
- **End-to-End Encryption** — AES-256-GCM for all chat messages, keys derived per-room via HKDF
- **OTP Verification** — 6-digit codes with configurable expiry & rate limits
- **Account Lockout** — auto-locks after 5 failed login attempts for 15 minutes
- **Rate Limiting** — per-endpoint throttling (anon: 30/min, authenticated: 120/min)
- **Production Hardening** — HTTPS-only, HSTS, CSP headers, `X-Frame-Options: DENY`
- **Campus-Only Registration** — restricted to verified institute email domains

---

## 🚢 Deployment

| Service | Platform | Config |
|---|---|---|
| Backend API + WebSocket | **Render** (Daphne ASGI) | [`render.yaml`](render.yaml) |
| PostgreSQL Database | **Render** (Free tier) | [`render.yaml`](render.yaml) |
| Frontend PWA | **Vercel** | [`frontend/vercel.json`](frontend/vercel.json) |

The Render Blueprint creates one `automacha-secrets` environment group with a generated
`SECRET_KEY` and links it to the backend, worker, and beat services. For an existing
deployment, remove any service-level `SECRET_KEY` from all three services in the
Render dashboard after syncing the updated Blueprint. Service-level values override a
linked group, and Render preserves existing variables when a Blueprint changes. Then
redeploy. Do not put the secret value in `render.yaml` or `.env` in
version control.

The backend uses its Render hostname automatically, and the Blueprint passes that
hostname to the worker and beat. Set `ALLOWED_HOSTS` to a comma separated list of
any additional custom backend domains. When Render supplies a hostname, production
settings discard a leftover `*` and keep the explicitly allowed hosts.

---

## 📁 Project Structure

```
AutoMacha/
├── backend/
│   ├── apps/
│   │   ├── accounts/          # Auth, OTP, profiles, multi-field login
│   │   ├── admin_portal/      # Admin-only management APIs
│   │   ├── auto_drivers/      # Campus auto-driver directory
│   │   ├── chat/              # WebSocket chat + E2EE + JWT middleware
│   │   ├── common/            # Shared middleware, logging, utilities
│   │   ├── dashboard/         # Aggregated stats & background cache
│   │   ├── destinations/      # Destination CRUD & seed data
│   │   ├── notifications/     # Real-time notification system
│   │   ├── ride_history/      # Ride history & records
│   │   └── travel_requests/   # Core request lifecycle & matching
│   ├── config/                # Settings, URLs, ASGI, app_config
│   ├── requirements.txt
│   └── build.sh               # Render build script
├── frontend/
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   ├── pages/             # Route-level pages
│   │   ├── services/          # API service layer (Axios)
│   │   ├── hooks/             # Custom React hooks
│   │   ├── context/           # Auth & app context providers
│   │   ├── routes/            # Route definitions & guards
│   │   ├── types/             # TypeScript interfaces
│   │   ├── utils/             # Helpers (crypto, formatting, etc.)
│   │   └── config/            # Centralized app configuration
│   ├── vite.config.ts         # Vite + PWA configuration
│   └── vercel.json            # Vercel deployment config
├── render.yaml                # Render Blueprint (API + DB)
└── LICENSE                    # MIT License
```

---

## 🛠️ Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 19, TypeScript, Vite 8, TailwindCSS 3, React Router 7, Radix UI, Lucide Icons, Zod, React Hook Form, Axios, PWA (Workbox) |
| **Backend** | Python 3.10+, Django 5, Django REST Framework, Django Channels, Daphne (ASGI), SimpleJWT, Celery, WhiteNoise |
| **Database** | PostgreSQL 14+ |
| **Cache / Broker** | Redis (optional locally, recommended for production) |
| **Infra** | Render (backend), Vercel (frontend) |

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">

**Built with ❤️ by [Duvva Sai Vivek](https://github.com/duvvasaivivek)**

*Making campus commutes cheaper, safer, and way less chaotic.*

</div>
