# Abadanesh Frontend

React + TypeScript + Vite frontend for Abadanesh. Currently implements reporter sign-in.

## Prerequisites
- Node.js 20.19+ (or 22.12+)
- Backend running at `http://localhost:8000` (see the root README)

## Setup
```bash
cd frontend
npm install
```
Create `frontend/.env` file and add:
```
VITE_API_URL=http://localhost:8000
```

## Run
```bash
npm run dev
```
Opens at `http://localhost:5173`.

## Tests
```bash
npx vitest run
```

## Structure
```
src/
├── api/     # axios client and backend calls (login, getMe)
├── auth/    # token storage / auth context
├── pages/   # LoginPage, HomePage
└── tests/   # Vitest setup and tests
```
