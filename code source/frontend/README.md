# ENSIASD Frontend

Next.js 16 + React 19 + TypeScript web application for the ENSIASD Academic Management System, built with Tailwind CSS and Radix UI components.

---

## 🚀 Getting Started (Linux First)

### 1. Prerequisites

- **Node.js**: version 18.17+ or 20+ (LTS recommended)
- **Package Manager**: `pnpm` (recommended for fast, deterministic installs) or `npm`

#### Linux (Arch Linux)
```bash
sudo pacman -S nodejs pnpm
```

#### Linux (Ubuntu / Debian)
```bash
sudo apt update
sudo apt install nodejs npm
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

*(If using npm: `npm install`)*

---

### 3. API URL Configuration

The API client currently uses the backend URL hardcoded in `lib/api.ts`:

```ts
const API_BASE_URL = "http://localhost:5000/api/v1"
```

If the backend runs elsewhere, change that constant. Once the `NEXT_PUBLIC_API_URL`
change is merged, create a `.env.local` file instead:

```bash
cp .env.example .env.local
```
*(On Windows: `copy .env.example .env.local`)*

```env
NEXT_PUBLIC_API_URL=http://localhost:5000/api/v1
```

| Variable | Description | Default |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | Base URL pointing to the Flask backend API (only after the env-var change is merged) | `http://localhost:5000/api/v1` |

---

### 4. Running the Development Server

Start the Next.js development server:

```bash
pnpm dev
```
*(Or `npm run dev`)*

Open **`http://localhost:3000`** in your browser. The application supports fast hot-reloading for code edits.

---

## 📦 Building for Production

To create an optimized production build:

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
│   ├── admin/            # Admin dashboard, conflict manager, timetables
│   ├── professor/        # Professor schedules and workload overview
│   ├── student/          # Student weekly timetable view
│   ├── login/            # Authentication login page
│   ├── globals.css       # Global styles & Tailwind directives
│   └── layout.tsx        # Root layout
├── components/           # Reusable UI components
│   ├── ui/               # Core atomic UI elements (buttons, dialogs, inputs)
│   ├── schedule/         # Timetable grid & slot viewers
│   └── conflicts/        # Conflict resolution widgets
├── lib/                  # Shared libraries & utilities
│   ├── api.ts            # API client and request handlers
│   └── utils.ts          # Styling & formatting helpers
├── public/               # Static assets & icons
└── package.json          # Dependencies & scripts
```

---

## 🛠️ Troubleshooting

- **API Requests Fail (`ECONNREFUSED` or 404):**
  Ensure the Flask backend is running on `http://localhost:5000` and that `API_BASE_URL` in `lib/api.ts` (or `NEXT_PUBLIC_API_URL` in `.env.local`, once supported) points to `http://localhost:5000/api/v1`.
- **Port 3000 in Use:**
  Run the dev server on another port:
  ```bash
  pnpm dev -p 3001
  ```
- **Type Checking & Linting:**
  ```bash
  pnpm lint
  ```
