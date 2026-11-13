# ENSIASD Frontend

This repository contains the Next.js frontend for the ENSIASD project — a TypeScript + Tailwind CSS app using the App Router and shadcn/ui components.

## Prerequisites

- Node.js 18+ (LTS recommended)
- npm or pnpm (pnpm recommended for deterministic installs)
- Git (for cloning and version control)

## Install

From the project root (where this README lives) run:

```bash
# using npm
npm install

# or using pnpm
pnpm install
```

If you have an `.env.example` file, copy it to `.env.local` and fill any required values:

```bash
cp .env.example .env.local
# then edit .env.local
```

## Development

Start the dev server:

```bash
npm run dev
# or
pnpm dev
```

Open http://localhost:3000 to view the app. The project uses Next.js App Router and Tailwind; changes should hot-reload.

## Build & Production

Build the project for production:

```bash
npm run build
# to start a production server (if configured)
npm run start
```

Note: If you encounter a Turbopack/Turbopack-root error during build complaining that Next.js cannot be found from the `app` directory, ensure:

- `next` is declared in `package.json` dependencies and `node_modules` is installed in the repository root where `package.json` lives.
- Or set `turbopack.root` in `next.config.mjs` to the correct workspace root.

## Scripts

Check `package.json` for available scripts (lint/format/test). Common commands you may find useful:

- `dev` — run dev server
- `build` — production build
- `start` — start production server
- `lint` — run linters
- `format` — run code formatter

## Tailwind / Styling

The project uses Tailwind CSS. If you modify `tailwind.config.js`, restart the dev server to pick up changes.

## Troubleshooting

- Dev server fails to start: ensure Node.js version is compatible and dependencies installed.
- Black/blank page or type errors: run `npm run dev` in the terminal and check the console for TypeScript/React errors, then fix the reported file.
- Production build error related to Turbopack: see the note in the Build section.

## Contributing

- Create a feature branch, run the app locally, and open a PR with changes.
- Run linters/formatters before committing.

## Where to Look

- App entry and routes: `app/`
- Components: `components/`
- Global styles: `app/globals.css`
- Mock/sample data: `lib/`

If you want, I can also run the dev server now to verify the fixes and confirm the modules page renders correctly.
