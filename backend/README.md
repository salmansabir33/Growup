# Growup API

Django REST backend. Frontend is separate.

## Setup (Windows)

```powershell
cd D:\Growup
python -m venv .venv
.\.venv\Scripts\activate
pip install -r backend\requirements.txt
cd backend
copy .env.example .env
# edit .env — DB_PASSWORD, SECRET_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py import_hec_universities
python manage.py import_scholarships
python manage.py runserver
```

Admin: http://127.0.0.1:8000/admin/  
Swagger: http://127.0.0.1:8000/swagger/

## API (`/api/`)

| Method | Path | Auth |
|--------|------|------|
| POST | `/auth/register/` | no |
| POST | `/auth/login/` | no → `access`, `refresh` |
| POST | `/auth/refresh/` | no |
| GET | `/me/` | Bearer |
| GET/PUT/PATCH | `/me/education/` | Bearer |
| GET | `/universities/` | Bearer — filters: `search`, `province`, `city`, `sector`, `discipline`, `recognized` |
| GET | `/universities/<id>/` | Bearer |
| GET | `/scholarships/` | Bearer — filters: `search`, `category`, `degree_level`, `deadline_status`, `source` |
| GET | `/scholarships/<id>/` | Bearer |

### Register — College 1st year

```json
{
  "name": "Ali Khan",
  "email": "ali@example.com",
  "password": "SecurePass1",
  "date_of_birth": "2008-05-12",
  "phone": "03001234567",
  "education_level": "college",
  "college_year": "1st",
  "college_group": "pre_engineering",
  "matric_obtained": 980,
  "matric_total": 1100,
  "interests": "Robotics, coding",
  "goal": "Software engineer",
  "hobbies": "Cricket, reading"
}
```

### Register — College 2nd year

```json
{
  "name": "Sara Ahmed",
  "email": "sara@example.com",
  "password": "SecurePass1",
  "date_of_birth": "2007-03-01",
  "phone": "03007654321",
  "education_level": "college",
  "college_year": "2nd",
  "college_group": "pre_medical",
  "first_year_obtained": 420,
  "first_year_total": 550,
  "interests": "Biology",
  "goal": "Doctor",
  "hobbies": "Painting"
}
```

### Register — University

```json
{
  "name": "Hassan Raza",
  "email": "hassan@example.com",
  "password": "SecurePass1",
  "date_of_birth": "2004-11-20",
  "phone": "03111234567",
  "education_level": "university",
  "university_degree": "BS Computer Science",
  "university_semester": 3,
  "cgpa": "3.45",
  "interests": "AI, startups",
  "goal": "Product engineer",
  "hobbies": "Gym, chess"
}
```

`college_group`: `pre_medical` | `pre_engineering` | `ics` | `icom` | `general_science` | `arts` | `a_level`

Header for protected routes: `Authorization: Bearer <access>`
