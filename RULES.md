# Framework Template Rules

These rules MUST be followed by the Dev Agent when extending this template.

## Directory Structure

```
template/
├── backend/
│   ├── core/               ← DO NOT MODIFY
│   │   ├── auth.py        ← JWT auth logic
│   │   └── database.py    ← Supabase client
│   ├── api/
│   │   ├── core/           ← DO NOT MODIFY
│   │   │   ├── auth.py    ← Auth bridge (use this in your routes)
│   │   │   ├── supabase.py← Supabase bridge (use this in your routes)
│   │   │   ├── auth_routes.py
│   │   │   └── health_routes.py
│   │   └── app/            ← ADD new routes here
│   │       ├── __init__.py ← Register your routes here
│   │       └── *.py        ← Your new route files
│   ├── models/app/         ← ADD new models here
│   └── tests/app/          ← ADD new tests here
├── frontend/
│   ├── components/         ← DO NOT MODIFY
│   ├── hooks/              ← DO NOT MODIFY
│   ├── screens/
│   │   ├── auth/           ← DO NOT MODIFY
│   │   └── app/            ← ADD new screens here
│   └── theme/              ← DO NOT MODIFY
├── supabase-migrations/
│   ├── 000_core.sql        ← DO NOT MODIFY
│   └── 001+.sql            ← ADD app-specific migrations here
└── infra/                  ← DO NOT MODIFY
```

---

## CRITICAL RULES FOR DEV AGENT

### RULE 1: Authentication Pattern

ALWAYS use this pattern for protected routes:

```python
from fastapi import APIRouter, Depends
from ..core.auth import get_current_user

router = APIRouter()

@router.get("/")
async def my_route(user: dict = Depends(get_current_user)):
    user_id = user["sub"]  # Get user ID like this
    ...
```

❌ NEVER do this:
```python
async def my_route(user=get_current_user):  # WRONG - missing Depends()
    user_id = user.id  # WRONG - use user["sub"] not user.id
```

### RULE 2: Supabase Client Pattern

ALWAYS use this to get the Supabase client:

```python
from ..core.supabase import get_supabase_client

@router.get("/")
async def my_route(user: dict = Depends(get_current_user)):
    supabase = get_supabase_client()
    result = supabase.table("my_table").select("*").execute()
    return result.data
```

### RULE 3: Database Foreign Keys

ALWAYS reference `public.users` NOT `auth.users`:

```sql
-- CORRECT
user_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE

-- WRONG - auth.users is Supabase built-in auth, we use public.users
user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE
```

### RULE 4: Disable RLS on App Tables

ALWAYS disable RLS on app-specific tables:

```sql
CREATE TABLE tasks (...);
ALTER TABLE tasks DISABLE ROW LEVEL SECURITY;  -- ALWAYS add this
```

We use JWT auth + backend-level filtering, not Supabase RLS.

### RULE 5: Route Registration

ALWAYS register new routes in `backend/api/app/__init__.py`:

```python
from fastapi import APIRouter
from .tasks import router as tasks_router
from .your_new_resource import router as your_new_router

app_router = APIRouter()
app_router.include_router(tasks_router)
app_router.include_router(your_new_router)  # Add this
```

### RULE 6: FastAPI Imports

ALWAYS include `Depends` when using dependency injection:

```python
from fastapi import APIRouter, HTTPException, status, Depends
```

### RULE 7: User ID from JWT

The JWT payload is a dict. Get user ID like this:

```python
user_id = user["sub"]  # CORRECT - "sub" is the user's UUID
user_id = user.id      # WRONG - dicts don't have .id attribute
```

---

## File Naming Conventions

- Python route files: `snake_case.py` (e.g., `task_items.py`)
- React Native screens: `PascalCase.tsx` (e.g., `TaskListScreen.tsx`)
- SQL migrations: `NNN_description.sql` (e.g., `001_create_tasks.sql`)

## Migration Numbering

- `000_core.sql` — Template core (DO NOT MODIFY)
- `001_*.sql` — First app-specific migration
- `002_*.sql` — Second app-specific migration (if needed)

## Testing Requirements

- Write tests in `backend/tests/app/`
- Run: `pytest backend/tests/ --cov=backend`
- Target: 80%+ coverage on new code

## What NOT to Touch

- `backend/core/` — Auth and database layer
- `backend/api/core/` — Core routes and bridges
- `frontend/components/` — Shared UI components
- `frontend/hooks/` — Shared hooks
- `frontend/theme/` — Design tokens
- `frontend/screens/auth/` — Login/signup screens
- `supabase-migrations/000_core.sql` — Core schema
- `.github/workflows/` — CI/CD pipeline
