# 🎓 AI-Powered Python & React Learning Platform

> **Transform programming education with AI tutoring, adaptive learning, and personalized recommendations**

![Platform](https://img.shields.io/badge/Platform-iOS%20%7C%20Android%20%7C%20Web-blue)
![AI](https://img.shields.io/badge/AI-Google%20Gemini-red)
![Focus](https://img.shields.io/badge/Focus-Python%20%26%20React-green)

---

## 🌟 **What Is This?**

A complete, production-ready learning platform that uses **Google Gemini AI** to teach students Python and React through:
- 🤖 **Personalized AI tutoring** that adapts to each student
- 📊 **Performance analytics** that track learning progress
- 🧠 **Adaptive learning** that adjusts difficulty automatically
- 🎥 **Video tutorials** from YouTube
- 📚 **Real code examples** from Kaggle datasets
- 📱 **Beautiful mobile app** built with React Native

---

## ✨ **Key Features**

### 🤖 **Dual AI Tutors**
- **CodeMate** - Your personal coding tutor (Gemini 2.0 Flash Exp)
- **Programming Q&A** - Instant answers (Gemini 2.5 Flash)
- Both specialized in **Python** and **React**

### 🧠 **Adaptive Learning System**
- Analyzes student performance automatically
- Tracks learning pace and consistency
- Identifies strengths and weaknesses
- Provides personalized recommendations
- Predicts readiness to advance

### 📺 **Video Learning**
- **JavaScript Fundamentals** - [Full Course](https://www.youtube.com/watch?v=EerdGm-ehJQ)
- **Data Structures** - [Full Course](https://www.youtube.com/watch?v=CBYHwZcbD-s)
- Cross-platform video player
- Opens in YouTube app or browser

### 📊 **Real Python Dataset**
- Authentic code examples from Kaggle
- Practice challenges
- Industry-standard samples

### 🗄️ **Full Backend**
- FastAPI for high-performance APIs
- Supabase for database and auth
- Comprehensive analytics
- RESTful architecture

### 📱 **Modern Mobile App**
- React Native + Expo
- Beautiful dark UI
- Cross-platform (iOS, Android, Web)
- 6 main screens

---

## 🚀 **Quick Start**

### Prerequisites
- Python 3.13+
- Node.js 16+
- Expo CLI
- Supabase account (free)
- Gemini API key (free)

### 1. Clone & Install
```bash
# Clone the repository
git clone your-repo-url
cd project

# Install frontend dependencies
npm install

# Install backend dependencies
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows
# or: source venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
# Copy example env file
cd backend
copy env.example .env  # Windows
# or: cp env.example .env  # Mac/Linux

# Edit .env with your credentials:
# - GEMINI_API_KEY (get from https://ai.google.dev)
# - SUPABASE_URL (from Supabase dashboard)
# - SUPABASE_ANON_KEY (from Supabase dashboard)
# - SUPABASE_SERVICE_ROLE_KEY (from Supabase dashboard)
```

### 3. Start Backend
```bash
cd backend
.\venv\Scripts\Activate.ps1
python main.py
```
Backend runs on: **http://localhost:8000**

### 4. Start Frontend
```bash
# In project root
npm start
```

### 5. Open App
- Scan QR code with Expo Go app
- Or press `w` for web
- Or press `i` for iOS simulator
- Or press `a` for Android emulator

---

## 📚 **What Students Learn**

### 🐍 **Python Track**
1. **Basics** - Variables, data types, operators
2. **Control Flow** - If/else, loops, iterations
3. **Functions** - Definitions, parameters, returns
4. **Data Structures** - Lists, dicts, tuples, sets
5. **OOP** - Classes, objects, inheritance
6. **Backend** - FastAPI, REST APIs, databases
7. **Advanced** - Async, testing, deployment

### ⚛️ **React Track**
1. **Basics** - JSX, components, props
2. **Hooks** - useState, useEffect, custom hooks
3. **State** - Context API, Redux, Zustand
4. **Routing** - React Router, navigation
5. **API Integration** - Fetch, axios, async data
6. **Mobile** - React Native development
7. **Advanced** - Performance, testing, deployment

### 🌉 **Full-Stack Skills**
- Connect Python backends to React frontends
- Build complete web applications
- RESTful API design
- Authentication systems
- Real-time features
- Production deployment

---

## 🎯 **Course Videos Available**

| Course | Video | Duration | Level |
|--------|-------|----------|-------|
| 🌐 JavaScript Fundamentals | [Watch](https://www.youtube.com/watch?v=EerdGm-ehJQ) | 3 hours | Beginner |
| 🧠 Data Structures | [Watch](https://www.youtube.com/watch?v=CBYHwZcbD-s) | 5 hours | Beginner |

**Total: 8+ hours of video content!**

---

## 📡 **API Documentation**

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - User login

### AI Tutoring
- `POST /api/v1/tutor/ai/chat` - Chat with CodeMate
- `POST /api/v1/tutor/chat/sessions` - Manage chat sessions

### Programming Q&A
- `POST /api/v1/programming-qa/ask` - Ask questions
- `POST /api/v1/programming-qa/review-code` - Code reviews
- `POST /api/v1/programming-qa/explain-concept` - Explain topics

### Analytics & Recommendations
- `POST /api/v1/analytics/track/session` - Track learning
- `POST /api/v1/analytics/track/question` - Track questions
- `GET /api/v1/analytics/performance` - Get analysis
- `GET /api/v1/analytics/recommendations` - AI recommendations

**Full API docs:** http://localhost:8000/docs

---

## 🧪 **Testing**

```bash
cd backend

# Test Supabase connection
python check_supabase.py

# Test Gemini AI
python test_gemini_simple.py

# Test Programming Q&A
python test_programming_qa.py

# Test CodeMate Tutor
python test_codemate_tutor.py

# Test Python/React focus
python test_python_react_focus.py

# Load Python dataset (optional)
pip install kagglehub[pandas-datasets]
python load_kaggle_dataset.py
```

---

## 📖 **Documentation**

Comprehensive guides included:

1. **`QUICK_START.md`** - Get started fast
2. **`COMPLETE_PLATFORM_SUMMARY.md`** - Full overview
3. **`ADAPTIVE_LEARNING.md`** - Performance tracking
4. **`COURSE_VIDEOS.md`** - Video integration
5. **`PYTHON_REACT_FOCUS.md`** - Curriculum
6. **`CODEMATE_AI_SETUP.md`** - AI tutor
7. **`KAGGLE_DATASET_SETUP.md`** - Dataset integration
8. **`SUPABASE_SETUP_GUIDE.md`** - Database setup
9. **`VIDEO_INTEGRATION.md`** - Video details
10. **`FINAL_SUMMARY.md`** - Complete features

---

## 🔧 **Configuration**

### Required Environment Variables
```env
# AI (Required)
GEMINI_API_KEY=your_gemini_api_key

# Supabase (Required)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key

# JWT (Required)
JWT_SECRET_KEY=your_secret_key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# App (Optional)
DEBUG=True
CORS_ORIGINS=["http://localhost:3000", "exp://localhost:19000"]
```

---

## 🎯 **Tech Stack**

**Backend:**
- FastAPI • Python 3.13 • Google Gemini AI • Supabase • SQLAlchemy • Pandas

**Frontend:**
- React Native • Expo • TypeScript • Lucide Icons

**AI & Data:**
- Gemini 2.0 Flash Exp • Gemini 2.5 Flash • Analytics Engine • Kaggle Dataset

---

## 📊 **Platform Stats**

- **AI Models:** 2 (CodeMate + Q&A)
- **Course Videos:** 2 (JavaScript + Data Structures)
- **API Endpoints:** 20+
- **Learning Tracks:** 3 (Python, React, Full-Stack)
- **Difficulty Levels:** 3 (Beginner, Intermediate, Advanced)
- **App Screens:** 6 main tabs
- **Documentation Files:** 10+
- **Supported Platforms:** iOS, Android, Web
- **Total Video Content:** 8+ hours

---

## 🎓 **Perfect For**

- 👨‍🎓 **Students** learning Python and React
- 👩‍🏫 **Teachers** wanting AI-assisted education
- 🏫 **Coding bootcamps** needing scalable platforms
- 🌐 **Online courses** with personalized learning
- 💼 **Companies** training developers

---

## 🌟 **What Makes It Special**

✅ **True AI Intelligence** - Not just chatbots  
✅ **Adaptive Learning** - Adjusts to each student  
✅ **Performance Tracking** - Data-driven insights  
✅ **Multi-Modal** - Videos + AI + Practice  
✅ **Personalized** - Unique path for everyone  
✅ **Python & React** - Full-stack skills  
✅ **Production-Ready** - Scale to thousands  
✅ **Well-Documented** - Easy to maintain  

---

## 📱 **Screenshots**

### App Screens:
- 🏠 **Dashboard** - Progress overview
- 📚 **Learn** - Browse courses, watch videos
- 🤖 **CodeMate** - AI tutor chat
- ❓ **Q&A** - Programming questions
- 📊 **Progress** - Analytics & recommendations
- 👤 **Profile** - User settings

---

## 🚀 **Deployment**

### Backend:
- **Railway** / **Render** / **Heroku**
- Docker support ready
- Environment variables configured

### Frontend:
- **Expo EAS** for mobile apps
- **Vercel** / **Netlify** for web
- Build for iOS/Android stores

---

## 📞 **Support & Resources**

- **API Docs:** http://localhost:8000/docs
- **Gemini AI:** https://ai.google.dev
- **Supabase:** https://supabase.com
- **React Native:** https://reactnative.dev
- **FastAPI:** https://fastapi.tiangolo.com

---

## 🎉 **Get Started Now!**

```bash
# 1. Setup backend
cd backend
.\venv\Scripts\Activate.ps1
python main.py

# 2. Start frontend
npm start

# 3. Open app and start learning!
```

**Your AI-powered Python & React learning platform is ready!** 🐍⚛️🤖🎥🎓

---

## 📄 **License**

[Your License Here]

## 🙏 **Acknowledgments**

- Google Gemini AI
- Supabase
- Expo & React Native
- Kaggle Datasets
- YouTube Educational Content

---

**Built with ❤️ for making programming education accessible to everyone**

