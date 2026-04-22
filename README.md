# Framework Template

Reusable template for B2C SaaS apps. Used by the App Orchestrator to scaffold new applications.

## Structure

```
framework-template/
├── RULES.md              ← READ THIS FIRST (Dev Agent guide)
├── backend/              ← Python FastAPI backend
│   ├── core/            ← DO NOT MODIFY (auth, DB, middleware)
│   ├── api/
│   │   ├── core/        ← DO NOT MODIFY (auth routes, health)
│   │   └── app/         ← ADD new routes here
│   ├── models/app/      ← ADD new models here
│   ├── tests/
│   │   ├── core/        ← DO NOT MODIFY (template tests)
│   │   └── app/         ← ADD new tests here
│   ├── main.py          ← FastAPI entry point
│   └── requirements.txt
├── frontend/             ← React Native + Expo
│   ├── components/      ← DO NOT MODIFY (shared UI)
│   ├── hooks/           ← DO NOT MODIFY (useApi, useAuth)
│   ├── screens/
│   │   ├── auth/        ← DO NOT MODIFY (login/signup)
│   │   └── app/         ← ADD new screens here
│   ├── theme/           ← DO NOT MODIFY (PAW tokens)
│   └── package.json
├── supabase-migrations/
│   ├── 000_core.sql     ← DO NOT MODIFY (users, auth)
│   └── 001+.sql         ← ADD new migrations here
└── .github/workflows/    ← DO NOT MODIFY (CI/CD)
```

## The Core 10

Baked into this template:

1. **Auth system** - JWT-based authentication
2. **Database layer** - Supabase connection
3. **Error handling** - Structured responses
4. **API middleware** - CORS, validation
5. **User model** - Users table with auth
6. **Frontend auth state** - useAuth hook
7. **API client** - useApi hook
8. **UI components** - Shared component library
9. **Navigation** - React Navigation setup
10. **Deployment** - GitHub Actions → Vercel

## For Dev Agent

Read `RULES.md` before making any changes. Key rules:

- Never modify `core/` directories
- Add new code in `app/` directories only
- Write tests for everything new
- Follow naming conventions
- Keep coverage above 80%

## Setup

### Backend
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env  # Add your Supabase credentials
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm start
```

### Database
Run migrations in Supabase:
```bash
supabase db push
```
