"""
Create simple datasets for Python & React learning platform (Windows Compatible)
No emojis, no complex dependencies - just the essential data
"""

import os
import json

def create_python_examples():
    """Create Python web development examples."""
    
    print("Creating Python Web Development Examples...")
    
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
        }
    ]
    
    # Save dataset
    output_path = os.path.join(os.path.dirname(__file__), 'app', 'data', 'python_web_development.json')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(python_examples, f, indent=2, ensure_ascii=False)
    
    print(f"Python web development examples saved to: {output_path}")
    print(f"Total examples: {len(python_examples)}")
    
    return python_examples

def create_react_examples():
    """Create React frontend examples."""
    
    print("Creating React Frontend Examples...")
    
    react_examples = [
        {
            "id": "react_hooks_1",
            "title": "useState Hook - Form Management",
            "description": "Complete form handling with useState hook",
            "difficulty": "beginner",
            "topic": "react_hooks",
            "category": "frontend",
            "code": '''import React, { useState } from 'react';

function ContactForm() {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    message: ''
  });
  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    
    // Clear error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const validateForm = () => {
    const newErrors = {};
    
    if (!formData.name.trim()) {
      newErrors.name = 'Name is required';
    }
    
    if (!formData.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/\\S+@\\S+\\.\\S+/.test(formData.email)) {
      newErrors.email = 'Email is invalid';
    }
    
    if (!formData.message.trim()) {
      newErrors.message = 'Message is required';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) return;
    
    setIsSubmitting(true);
    try {
      const response = await fetch('/api/contact', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      });
      
      if (response.ok) {
        alert('Message sent successfully!');
        setFormData({ name: '', email: '', message: '' });
      }
    } catch (error) {
      alert('Error sending message');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="max-w-md mx-auto">
      <div className="mb-4">
        <label htmlFor="name" className="block text-sm font-medium mb-1">
          Name
        </label>
        <input
          type="text"
          id="name"
          name="name"
          value={formData.name}
          onChange={handleChange}
          className="w-full px-3 py-2 border rounded-md"
        />
        {errors.name && <p className="text-red-500 text-sm mt-1">{errors.name}</p>}
      </div>
      
      <div className="mb-4">
        <label htmlFor="email" className="block text-sm font-medium mb-1">
          Email
        </label>
        <input
          type="email"
          id="email"
          name="email"
          value={formData.email}
          onChange={handleChange}
          className="w-full px-3 py-2 border rounded-md"
        />
        {errors.email && <p className="text-red-500 text-sm mt-1">{errors.email}</p>}
      </div>
      
      <div className="mb-4">
        <label htmlFor="message" className="block text-sm font-medium mb-1">
          Message
        </label>
        <textarea
          id="message"
          name="message"
          value={formData.message}
          onChange={handleChange}
          rows="4"
          className="w-full px-3 py-2 border rounded-md"
        />
        {errors.message && <p className="text-red-500 text-sm mt-1">{errors.message}</p>}
      </div>
      
      <button
        type="submit"
        disabled={isSubmitting}
        className="w-full bg-blue-500 text-white py-2 px-4 rounded-md hover:bg-blue-600 disabled:opacity-50"
      >
        {isSubmitting ? 'Sending...' : 'Send Message'}
      </button>
    </form>
  );
}

export default ContactForm;''',
            "explanation": "This example shows complete form management with useState, including validation, error handling, and API integration.",
            "concepts": ["useState", "Form Handling", "Validation", "API Integration"],
            "use_cases": ["Contact Forms", "User Registration", "Data Collection"],
            "related_topics": ["useEffect", "Custom Hooks", "Form Libraries"]
        }
    ]
    
    # Save dataset
    output_path = os.path.join(os.path.dirname(__file__), 'app', 'data', 'react_frontend_examples.json')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(react_examples, f, indent=2, ensure_ascii=False)
    
    print(f"React frontend examples saved to: {output_path}")
    print(f"Total examples: {len(react_examples)}")
    
    return react_examples

def create_qa_pairs():
    """Create Python & React Q&A pairs."""
    
    print("Creating Python & React Q&A Pairs...")
    
    qa_pairs = [
        {
            "id": "python_fastapi_1",
            "question": "How do I create a REST API with FastAPI?",
            "answer": """Creating a REST API with FastAPI is straightforward and powerful. Here's a complete example:

**Basic FastAPI Setup:**
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="My API", version="1.0.0")

# Pydantic models for request/response validation
class Item(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    tax: Optional[float] = None

class ItemResponse(Item):
    id: int

# In-memory storage for demo
items_db = []
item_id_counter = 1

# GET endpoint - retrieve all items
@app.get("/items/", response_model=List[ItemResponse])
async def get_items():
    return items_db

# GET endpoint - retrieve specific item
@app.get("/items/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int):
    item = next((i for i in items_db if i["id"] == item_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

# POST endpoint - create new item
@app.post("/items/", response_model=ItemResponse, status_code=201)
async def create_item(item: Item):
    global item_id_counter
    new_item = {
        "id": item_id_counter,
        **item.dict()
    }
    items_db.append(new_item)
    item_id_counter += 1
    return new_item

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**Key Features:**
- **Automatic API Documentation** at `/docs`
- **Type Validation** with Pydantic models
- **Async Support** for better performance
- **HTTP Status Codes** for proper REST responses
- **Error Handling** with HTTPException

**Running the API:**
```bash
python main.py
# Visit http://localhost:8000/docs for interactive API documentation
```

This creates a complete CRUD API with automatic validation, documentation, and type safety!""",
            "tags": ["python", "fastapi", "rest-api", "backend", "pydantic"],
            "difficulty": "intermediate",
            "topic": "python_backend",
            "programming_concept": "api_development",
            "code_examples": [
                "from fastapi import FastAPI",
                "@app.get('/items/')",
                "class Item(BaseModel):",
                "uvicorn.run(app)"
            ],
            "related_topics": ["Flask", "Django", "REST", "API Design"]
        },
        
        {
            "id": "react_hooks_1",
            "question": "What's the difference between useState and useEffect?",
            "answer": """`useState` and `useEffect` are both React hooks, but they serve different purposes:

**useState - State Management:**
- Manages component state (data that can change)
- Returns current state value and setter function
- Triggers re-render when state changes
- Used for storing data that affects the UI

**useEffect - Side Effects:**
- Handles side effects (API calls, subscriptions, DOM manipulation)
- Runs after render
- Can depend on state/props changes
- Used for operations that affect things outside the component

**useState Example:**
```jsx
function Counter() {
  const [count, setCount] = useState(0);
  const [name, setName] = useState('');

  return (
    <div>
      <p>Count: {count}</p>
      <button onClick={() => setCount(count + 1)}>
        Increment
      </button>
      
      <input 
        value={name}
        onChange={(e) => setName(e.target.value)}
        placeholder="Enter your name"
      />
      <p>Hello, {name}!</p>
    </div>
  );
}
```

**useEffect Example:**
```jsx
function UserProfile({ userId }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    // This runs after every render
    const fetchUser = async () => {
      try {
        const response = await fetch(`/api/users/${userId}`);
        const userData = await response.json();
        setUser(userData);
      } catch (error) {
        console.error('Error fetching user:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchUser();
  }, [userId]); // Only run when userId changes
  
  if (loading) return <div>Loading...</div>;
  if (!user) return <div>User not found</div>;
  
  return (
    <div>
      <h1>{user.name}</h1>
      <p>{user.email}</p>
    </div>
  );
}
```

**Key Differences:**
- **useState**: For state management (synchronous)
- **useEffect**: For side effects (can be asynchronous)
- **useState**: Direct state updates
- **useEffect**: Indirect effects on component
- **useState**: Triggers re-render
- **useEffect**: Runs after render

**When to use which:**
- Use `useState` when you need to store and update data
- Use `useEffect` when you need to perform operations based on state/props changes
- Often used together: `useState` for data, `useEffect` for fetching/updating that data""",
            "tags": ["react", "hooks", "usestate", "useeffect", "frontend"],
            "difficulty": "beginner",
            "topic": "react_frontend",
            "programming_concept": "react_hooks",
            "code_examples": [
                "const [count, setCount] = useState(0)",
                "useEffect(() => { fetchData(); }, [dependency])",
                "setCount(count + 1)",
                "useEffect(() => {}, [])"
            ],
            "related_topics": ["Custom Hooks", "State Management", "Lifecycle Methods"]
        }
    ]
    
    # Save dataset
    output_path = os.path.join(os.path.dirname(__file__), 'app', 'data', 'python_react_qa.json')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(qa_pairs, f, indent=2, ensure_ascii=False)
    
    print(f"Python & React Q&A saved to: {output_path}")
    print(f"Total Q&A pairs: {len(qa_pairs)}")
    
    return qa_pairs

def main():
    """Create all simple datasets."""
    
    print("Creating Simple Datasets for Python & React Learning Platform")
    print("=" * 70)
    
    # Create all datasets
    python_examples = create_python_examples()
    react_examples = create_react_examples()
    qa_pairs = create_qa_pairs()
    
    print("\nSummary:")
    print(f"Created {len(python_examples)} Python web development examples")
    print(f"Created {len(react_examples)} React frontend examples")
    print(f"Created {len(qa_pairs)} Q&A pairs")
    
    print("\nNext Steps:")
    print("1. Start your backend: python main.py")
    print("2. Test in your frontend Programming Q&A tab")
    print("3. Try asking: 'Show me a FastAPI example'")
    print("4. Try asking: 'How do I use React hooks?'")
    
    print("\nTest Questions to Try:")
    print("- 'Create a FastAPI REST API with authentication'")
    print("- 'Show me a React form with validation'")
    print("- 'How do I connect React to Python backend?'")
    print("- 'Give me a Flask web application example'")

if __name__ == "__main__":
    main()
