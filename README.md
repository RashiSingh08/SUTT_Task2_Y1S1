# CabPool

## Setup
```
uv sync
cp .env.example .env
uv run manage.py migrate
uv run manage.py createsuperuser
uv run manage.py load_cabs data/cabs.csv
uv run manage.py runserver
```

## TODO
- Live link
- Google sign-in setup and OAuth flow
- Making a coordinator (give the `rides.coordinate` permission)
- Schema diagram and reasons
- Delete behaviour; ranking students past 5th year
- Concurrency approach
- Tricky situations 1 to 6
- Deployment
