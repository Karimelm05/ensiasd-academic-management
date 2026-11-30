# ENSIASD Frontend

Next.js 16 + React 19 + TypeScript web application for the ENSIASD Academic Management System, built with Tailwind CSS and Radix UI components.

---

## 🚀 Getting Started (Linux First)

### 1. Prerequisites

- **Node.js**: version 20.9+ (required by Next.js 16)
- **Package Manager**: `pnpm`

#### Linux (Arch Linux)
```bash
sudo pacman -S nodejs pnpm
```

#### Linux (Ubuntu / Debian)
```bash
sudo apt update
# Ubuntu 24.04 ships Node 18, which is too old: install Node 20+ from nodejs.org first
sudo npm install -g pnpm
```

> **Windows Note:** Download and install Node.js (LTS) from [nodejs.org](https://nodejs.org/), then install `pnpm`:
> ```powershell
> npm install -g pnpm
> ```

---

### 2. Installation

Navigate to the `frontend` folder and install dependencies:

```bash
cd "code source/frontend"
pnpm install
```

`pnpm install` may rewrite `pnpm-lock.yaml`, which is out of date (inherited from G1), so `--frozen-lockfile` fails.

Recent pnpm versions stop with `ERR_PNPM_IGNORED_BUILDS` for the `sharp` package. This project does not need it (image optimisation is off), so refuse its build script and install again:

```bash
pnpm approve-builds '!sharp'
pnpm install
```

---

### 3. API URL Configuration

The backend URL `http://localhost:5000/api/v1` is written in two files: `lib/api.ts` (`API_BASE_URL`) and `lib/axios.ts` (`baseURL`). If the backend runs elsewhere, change both.

---

### 4. Running the Development Server

Start the Next.js development server:

```bash
pnpm dev
```

Open **`http://localhost:3000`** in your browser. The application supports fast hot-reloading for code edits.

---

## 📦 Building for Production

**Known issue:** `pnpm build` currently fails while prerendering `/admin/settings` (`ReferenceError: AlertCircle is not defined`, a missing import inherited from G1). That page also fails under `pnpm dev`; the other pages checked load.

```bash
pnpm build
pnpm start
```

---

## 🏗️ Architecture & Navigation

The frontend is structured around Next.js App Router:

```
frontend/
├── app/                  # App Router pages and layouts
│   ├── admin/            # Admin dashboard and management pages (conflicts: admin/schedules/)
│   ├── professor/        # Professor dashboard and schedule
│   ├── student/          # Student dashboard, courses and schedule
│   ├── page.tsx          # Login page
│   ├── globals.css       # Global styles & Tailwind directives
│   └── layout.tsx        # Root layout
├── components/           # Reusable UI components (calendars, sidebar, header)
│   └── ui/               # Core atomic UI elements (buttons, dialogs, inputs)
├── lib/                  # Shared libraries & utilities
│   ├── api.ts            # API client and request handlers
│   ├── axios.ts          # Second API client used by several pages
│   ├── session.ts        # Token storage and 401 handling
│   └── utils.ts          # Styling & formatting helpers
├── public/               # Static assets & icons
└── package.json          # Dependencies & scripts
```

---

## 🛠️ Troubleshooting

- **API Requests Fail (`ECONNREFUSED` or 404):**
  Ensure the Flask backend is running on `http://localhost:5000` and that the URL in `lib/api.ts` and `lib/axios.ts` matches it.
- **Port 3000 in Use:**
  Run the dev server on another port:
  ```bash
  pnpm dev -p 3001
  ```
