# Learning App Backend

A comprehensive Python FastAPI backend for a learning application with AI tutoring capabilities, integrated with Supabase for authentication and storage.

## Features

- **Authentication & User Management**: JWT-based auth with Supabase integration
- **Course Management**: Create, manage, and track learning courses
- **AI Tutoring**: OpenAI-powered chat system for personalized learning
- **Progress Tracking**: Detailed analytics and progress monitoring
- **Real-time Chat**: WebSocket support for live tutoring sessions
- **Content Generation**: AI-powered quiz and lesson content creation

## Tech Stack

- **FastAPI**: Modern, fast web framework for building APIs
- **Supabase**: Backend-as-a-Service for authentication and database
- **SQLAlchemy**: Python SQL toolkit and ORM
- **OpenAI**: AI services for tutoring and content generation
- **PostgreSQL**: Primary database (via Supabase)
- **Redis**: Caching and background tasks
- **WebSockets**: Real-time communication

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── auth.py          # Authentication routes
│   │       │   ├── home.py          # Dashboard/home routes
│   │       │   ├── learn.py         # Learning/course routes
│   │       │   ├── tutor.py         # AI tutoring routes
│   │       │   └── progress.py      # Progress tracking routes
│   │       └── api.py               # API router
│   ├── core/
│   │   ├── config.py                # Configuration settings
│   │   ├── database.py              # Database setup
│   │   ├── security.py              # JWT and password handling
│   │   └── supabase_client.py       # Supabase client setup
│   ├── models/
│   │   ├── user.py                  # User model
│   │   ├── course.py                # Course and lesson models
│   │   ├── progress.py              # Progress tracking models
│   │   └── tutor.py                 # Tutoring session models
│   ├── schemas/
│   │   ├── user.py                  # User Pydantic schemas
│   │   ├── course.py                # Course Pydantic schemas
│   │   └── tutor.py                 # Tutor Pydantic schemas
│   └── services/
│       └── ai_service.py            # AI service integration
├── main.py                          # FastAPI application entry point
├── requirements.txt                 # Python dependencies
└── env.example                      # Environment variables template
```

## Setup Instructions

### 1. Environment Setup

1. **Clone the repository** and navigate to the backend directory:
   ```bash
   cd backend
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### 2. Environment Configuration

1. **Copy the environment template**:
   ```bash
   cp env.example .env
   ```

2. **Configure your environment variables** in `.env`:
   ```env
   # Supabase Configuration
   SUPABASE_URL=your_supabase_url_here
   SUPABASE_ANON_KEY=your_supabase_anon_key_here
   SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key_here

   # JWT Configuration
   JWT_SECRET_KEY=your_jwt_secret_key_here
   JWT_ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30

   # OpenAI Configuration
   OPENAI_API_KEY=your_openai_api_key_here

   # Database Configuration
   DATABASE_URL=postgresql://user:password@localhost:5432/learning_app

   # Redis Configuration
   REDIS_URL=redis://localhost:6379

   # App Configuration
   APP_NAME=Learning App Backend
   DEBUG=True
   CORS_ORIGINS=["http://localhost:3000", "exp://localhost:19000"]
   ```

### 3. Supabase Setup

1. **Create a Supabase project** at [supabase.com](https://supabase.com)
2. **Get your project URL and API keys** from the Supabase dashboard
3. **Set up the database tables** by running the SQL migrations (see Database Setup section)

### 4. Database Setup

The application uses SQLAlchemy models. You'll need to create the database tables:

1. **Create a PostgreSQL database** (or use Supabase's built-in database)
2. **Update the DATABASE_URL** in your `.env` file
3. **Run the application** - tables will be created automatically on first run

### 5. Running the Application

1. **Start the development server**:
   ```bash
   python main.py
   ```

   Or using uvicorn directly:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Access the API documentation**:
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## API Endpoints

### Authentication (`/api/v1/auth`)
- `POST /register` - Register a new user
- `POST /login` - Login user
- `GET /me` - Get current user info
- `PUT /me` - Update user profile
- `POST /logout` - Logout user
- `POST /refresh` - Refresh access token

### Home/Dashboard (`/api/v1/home`)
- `GET /dashboard` - Get dashboard data
- `GET /recommendations` - Get course recommendations
- `GET /stats` - Get user statistics

### Learning (`/api/v1/learn`)
- `GET /courses` - Get available courses
- `GET /courses/{course_id}` - Get specific course
- `POST /courses/{course_id}/enroll` - Enroll in course
- `GET /courses/{course_id}/lessons` - Get course lessons
- `GET /lessons/{lesson_id}` - Get specific lesson
- `POST /lessons/{lesson_id}/start` - Start lesson
- `POST /lessons/{lesson_id}/complete` - Complete lesson
- `GET /lessons/{lesson_id}/quiz` - Get lesson quiz
- `POST /lessons/{lesson_id}/quiz/submit` - Submit quiz answers
- `POST /courses/generate-content` - Generate AI content
- `POST /courses/generate-quiz` - Generate AI quiz

### Tutoring (`/api/v1/tutor`)
- `POST /chat/sessions` - Create chat session
- `GET /chat/sessions` - Get chat sessions
- `GET /chat/sessions/{session_id}` - Get specific session
- `GET /chat/sessions/{session_id}/messages` - Get session messages
- `POST /chat/sessions/{session_id}/messages` - Send message
- `WebSocket /chat/sessions/{session_id}/ws` - Real-time chat
- `POST /tutoring/sessions` - Create tutoring session
- `GET /tutoring/sessions` - Get tutoring sessions
- `PUT /tutoring/sessions/{session_id}` - Update tutoring session
- `POST /ai/chat` - Direct AI chat
- `DELETE /chat/sessions/{session_id}` - Delete chat session

### Progress (`/api/v1/progress`)
- `GET /overview` - Get progress overview
- `GET /courses` - Get course progress
- `GET /courses/{course_id}` - Get detailed course progress
- `GET /study-sessions` - Get study sessions
- `POST /study-sessions` - Start study session
- `PUT /study-sessions/{session_id}/end` - End study session
- `GET /achievements` - Get achievements
- `GET /analytics` - Get learning analytics
- `POST /ai-analysis` - Get AI learning analysis

## Database Models

### Core Models
- **User**: User profiles and preferences
- **Course**: Learning courses and metadata
- **Lesson**: Individual lessons within courses
- **QuizQuestion**: Quiz questions for lessons

### Progress Models
- **Enrollment**: User course enrollments
- **LessonProgress**: Individual lesson progress
- **StudySession**: Study session tracking
- **UserAnswer**: Quiz answer tracking
- **Achievement**: User achievements and badges

### Tutoring Models
- **ChatSession**: AI chat sessions
- **ChatMessage**: Individual chat messages
- **AIResponse**: AI response tracking
- **TutoringSession**: Structured tutoring sessions

## AI Integration

The backend integrates with OpenAI for:
- **Intelligent Tutoring**: Context-aware responses based on user progress
- **Content Generation**: AI-powered lesson content and quiz questions
- **Progress Analysis**: Personalized learning insights and recommendations
- **Adaptive Learning**: Difficulty adjustment based on performance

## Development

### Adding New Features

1. **Create models** in `app/models/`
2. **Create schemas** in `app/schemas/`
3. **Create endpoints** in `app/api/v1/endpoints/`
4. **Add routes** to `app/api/v1/api.py`

### Testing

```bash
# Run tests (when implemented)
pytest

# Run with coverage
pytest --cov=app
```

### Code Quality

```bash
# Format code
black .

# Sort imports
isort .

# Lint code
flake8 .
```

## Deployment

### Production Setup

1. **Set up production database** (PostgreSQL)
2. **Configure Redis** for caching
3. **Set up environment variables** for production
4. **Use a production WSGI server** like Gunicorn
5. **Set up reverse proxy** with Nginx
6. **Configure SSL certificates**

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.



















