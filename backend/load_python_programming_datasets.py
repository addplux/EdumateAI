"""
Load Python programming datasets specifically for Python & React learning platform
Focus on Python web development, APIs, and backend programming
"""

import os
import sys
import json
import pandas as pd

# Add the app directory to the Python path
sys.path.append(os.path.dirname(__file__))

def load_python_web_development_dataset():
    """Load Python web development examples from Kaggle."""
    try:
        print("🐍 Loading Python Web Development Dataset...")
        print("=" * 60)
        
        # Install kagglehub if needed
        try:
            import kagglehub
            from kagglehub import KaggleDatasetAdapter
        except ImportError:
            print("⚠️  Installing kagglehub...")
            os.system("pip install kagglehub[pandas-datasets]")
            import kagglehub
            from kagglehub import KaggleDatasetAdapter
        
        # Load Python web development dataset
        print("\n📥 Downloading Python web development examples...")
        df = kagglehub.load_dataset(
            KaggleDatasetAdapter.PANDAS,
            "thedevastator/python-code-instruction-dataset",
            "",
        )
        
        # Filter for web development related examples
        web_dev_examples = []
        for _, row in df.iterrows():
            if any(keyword in str(row.get('instruction', '')).lower() for keyword in [
                'flask', 'django', 'fastapi', 'api', 'web', 'http', 'request', 'response',
                'database', 'sql', 'orm', 'authentication', 'jwt', 'oauth', 'rest',
                'endpoint', 'route', 'middleware', 'deployment', 'server'
            ]):
                web_dev_examples.append({
                    "id": f"python_web_{len(web_dev_examples)}",
                    "title": f"Python Web Development: {row.get('instruction', '')[:50]}...",
                    "instruction": row.get('instruction', ''),
                    "input": row.get('input', ''),
                    "output": row.get('output', ''),
                    "code": row.get('code', ''),
                    "explanation": row.get('explanation', ''),
                    "difficulty": "intermediate",
                    "topic": "python_web_development",
                    "category": "backend",
                    "framework": extract_framework(row.get('instruction', '')),
                    "concepts": extract_python_concepts(row.get('instruction', '')),
                    "source": "Kaggle Python Dataset"
                })
        
        print(f"\n✅ Found {len(web_dev_examples)} Python web development examples")
        
        # Save to local file
        output_path = os.path.join(os.path.dirname(__file__), 'app', 'data', 'python_web_development.json')
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(web_dev_examples, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Dataset saved to: {output_path}")
        
        return web_dev_examples
        
    except Exception as e:
        print(f"\n❌ Error loading Python web development dataset: {e}")
        return None

def extract_framework(instruction):
    """Extract Python framework from instruction."""
    instruction_lower = instruction.lower()
    if 'flask' in instruction_lower:
        return 'Flask'
    elif 'django' in instruction_lower:
        return 'Django'
    elif 'fastapi' in instruction_lower:
        return 'FastAPI'
    elif 'api' in instruction_lower:
        return 'REST API'
    else:
        return 'Python'

def extract_python_concepts(instruction):
    """Extract Python programming concepts from instruction."""
    concepts = []
    instruction_lower = instruction.lower()
    
    concepts = []
    if 'class' in instruction_lower or 'object' in instruction_lower:
        concepts.append('OOP')
    if 'function' in instruction_lower or 'def' in instruction_lower:
        concepts.append('Functions')
    if 'list' in instruction_lower or 'dict' in instruction_lower:
        concepts.append('Data Structures')
    if 'import' in instruction_lower or 'module' in instruction_lower:
        concepts.append('Modules')
    if 'error' in instruction_lower or 'exception' in instruction_lower:
        concepts.append('Error Handling')
    if 'async' in instruction_lower or 'await' in instruction_lower:
        concepts.append('Async Programming')
    if 'test' in instruction_lower or 'unittest' in instruction_lower:
        concepts.append('Testing')
    if 'decorator' in instruction_lower:
        concepts.append('Decorators')
    if 'generator' in instruction_lower or 'yield' in instruction_lower:
        concepts.append('Generators')
    
    return concepts if concepts else ['Python Basics']

def create_python_web_examples():
    """Create additional Python web development examples."""
    
    print("\n🔧 Creating Python Web Development Examples...")
    
    python_examples = [
        {
            "id": "python_flask_1",
            "title": "Flask REST API with SQLAlchemy",
            "instruction": "Create a Flask REST API with SQLAlchemy ORM for user management",
            "code": '''from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@app.route('/users', methods=['GET'])
def get_users():
    users = User.query.all()
    return jsonify([{
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'created_at': user.created_at.isoformat()
    } for user in users])

@app.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    user = User(username=data['username'], email=data['email'])
    db.session.add(user)
    db.session.commit()
    return jsonify({'id': user.id, 'message': 'User created'}), 201

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)''',
            "explanation": "This Flask API demonstrates RESTful endpoints, SQLAlchemy ORM, and JSON responses. Perfect for learning Python web development.",
            "difficulty": "intermediate",
            "topic": "python_web_development",
            "framework": "Flask",
            "concepts": ["REST API", "SQLAlchemy", "JSON", "HTTP Methods"],
            "use_cases": ["User Management", "REST API", "Database Integration"]
        },
        
        {
            "id": "python_fastapi_1",
            "title": "FastAPI with Pydantic Models",
            "instruction": "Create a FastAPI application with Pydantic models for data validation",
            "code": '''from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

app = FastAPI(title="User Management API", version="1.0.0")

class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# In-memory storage for demo
users_db = []
user_id_counter = 1

@app.post("/users/", response_model=UserResponse)
async def create_user(user: UserCreate):
    global user_id_counter
    new_user = {
        "id": user_id_counter,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "created_at": datetime.now()
    }
    users_db.append(new_user)
    user_id_counter += 1
    return new_user

@app.get("/users/", response_model=List[UserResponse])
async def get_users():
    return users_db

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    user = next((u for u in users_db if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user''',
            "explanation": "FastAPI with Pydantic provides automatic validation, documentation, and type safety. Modern Python web development at its best.",
            "difficulty": "intermediate",
            "topic": "python_web_development",
            "framework": "FastAPI",
            "concepts": ["Pydantic", "Type Hints", "Automatic Validation", "API Documentation"],
            "use_cases": ["Modern APIs", "Data Validation", "Type Safety"]
        },
        
        {
            "id": "python_django_1",
            "title": "Django REST Framework API",
            "instruction": "Create a Django REST API with serializers and viewsets",
            "code": '''from django.contrib.auth.models import User
from rest_framework import serializers, viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'date_joined']
        read_only_fields = ['id', 'date_joined']

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    @action(detail=True, methods=['get'])
    def profile(self, request, pk=None):
        user = self.get_object()
        return Response({
            'username': user.username,
            'email': user.email,
            'full_name': f"{user.first_name} {user.last_name}",
            'member_since': user.date_joined
        })
    
    @action(detail=False, methods=['get'])
    def active_users(self, request):
        active_users = User.objects.filter(is_active=True)
        serializer = self.get_serializer(active_users, many=True)
        return Response(serializer.data)''',
            "explanation": "Django REST Framework provides powerful tools for building APIs with serializers, viewsets, and permissions.",
            "difficulty": "advanced",
            "topic": "python_web_development",
            "framework": "Django",
            "concepts": ["Django REST Framework", "Serializers", "ViewSets", "Permissions"],
            "use_cases": ["Enterprise APIs", "Complex Business Logic", "Admin Interfaces"]
        }
    ]
    
    return python_examples

def create_python_service():
    """Create a service for Python web development examples."""
    
    service_code = '''
"""
Python Web Development Service
Provides access to Python web development examples and tutorials
"""

import json
import os
import random
from typing import List, Dict, Optional

class PythonWebDevelopmentService:
    def __init__(self):
        self.dataset_path = os.path.join(os.path.dirname(__file__), 'data', 'python_web_development.json')
        self.examples = self._load_examples()
    
    def _load_examples(self) -> List[Dict]:
        """Load examples from JSON file."""
        try:
            with open(self.dataset_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print("⚠️  Python web development dataset not found. Run load_python_programming_datasets.py first.")
            return []
    
    def get_example(self, example_id: str) -> Optional[Dict]:
        """Get a specific example by ID."""
        for example in self.examples:
            if example['id'] == example_id:
                return example
        return None
    
    def get_random_example(self) -> Optional[Dict]:
        """Get a random example."""
        if self.examples:
            return random.choice(self.examples)
        return None
    
    def get_examples_by_framework(self, framework: str) -> List[Dict]:
        """Get examples by Python framework."""
        return [e for e in self.examples if e['framework'].lower() == framework.lower()]
    
    def get_examples_by_difficulty(self, difficulty: str) -> List[Dict]:
        """Get examples by difficulty level."""
        return [e for e in self.examples if e['difficulty'] == difficulty]
    
    def search_examples(self, keyword: str) -> List[Dict]:
        """Search examples by keyword."""
        keyword = keyword.lower()
        return [e for e in self.examples 
                if keyword in e['instruction'].lower() or keyword in e['title'].lower()]
    
    def get_examples_by_concept(self, concept: str) -> List[Dict]:
        """Get examples by programming concept."""
        return [e for e in self.examples if concept in e.get('concepts', [])]
    
    def get_example_count(self) -> int:
        """Get total number of examples."""
        return len(self.examples)
    
    def get_dataset_stats(self) -> Dict:
        """Get dataset statistics."""
        if not self.examples:
            return {"total": 0}
        
        frameworks = {}
        difficulties = {}
        concepts = {}
        
        for example in self.examples:
            framework = example.get('framework', 'Unknown')
            difficulty = example.get('difficulty', 'Unknown')
            
            frameworks[framework] = frameworks.get(framework, 0) + 1
            difficulties[difficulty] = difficulties.get(difficulty, 0) + 1
            
            for concept in example.get('concepts', []):
                concepts[concept] = concepts.get(concept, 0) + 1
        
        return {
            "total": len(self.examples),
            "frameworks": frameworks,
            "difficulties": difficulties,
            "concepts": concepts
        }

# Create global instance
python_web_service = PythonWebDevelopmentService()
'''
    
    # Save service file
    service_path = os.path.join(os.path.dirname(__file__), 'app', 'services', 'python_web_development_service.py')
    os.makedirs(os.path.dirname(service_path), exist_ok=True)
    
    with open(service_path, 'w', encoding='utf-8') as f:
        f.write(service_code)
    
    print(f"\n🔧 Python web development service created: {service_path}")

def main():
    """Run the complete Python web development dataset integration."""
    
    print("🐍 Python Web Development Dataset Integration")
    print("=" * 60)
    
    # Load dataset from Kaggle
    web_examples = load_python_web_development_dataset()
    
    # Create additional examples
    additional_examples = create_python_web_examples()
    
    # Combine examples
    all_examples = (web_examples or []) + additional_examples
    
    # Create service
    create_python_service()
    
    if all_examples:
        print("\n🎯 Summary:")
        print(f"✅ Loaded {len(all_examples)} Python web development examples")
        print("✅ Created Python web development service")
        print("✅ Ready for integration with your AI tutor")
        
        print("\n📋 Usage Examples:")
        print("""
# In your tutor service:
from app.services.python_web_development_service import python_web_service

# Get a random Python web example
example = python_web_service.get_random_example()

# Get Flask examples
flask_examples = python_web_service.get_examples_by_framework("Flask")

# Search for API examples
api_examples = python_web_service.search_examples("API")
        """)
        
        print("\n🚀 Next Steps:")
        print("1. Test the service with your AI tutor")
        print("2. Use for Python backend learning")
        print("3. Integrate with your programming Q&A")
        print("4. Add to your Python curriculum")
    
    else:
        print("\n❌ Failed to load Python web development dataset")

if __name__ == "__main__":
    main()
