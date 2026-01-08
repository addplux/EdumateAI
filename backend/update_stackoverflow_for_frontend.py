"""
Update Stack Overflow service specifically for Python & React learning platform
Focus on Python backend and React frontend Q&A pairs
"""

import os
import sys
import json

# Add the app directory to the Python path
sys.path.append(os.path.dirname(__file__))

def create_python_react_qa_dataset():
    """Create Python & React focused Q&A dataset."""
    
    print("📚 Creating Python & React Q&A Dataset...")
    print("=" * 60)
    
    # Python & React focused Q&A pairs
    qa_pairs = [
        # Python Backend Q&A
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

# PUT endpoint - update item
@app.put("/items/{item_id}", response_model=ItemResponse)
async def update_item(item_id: int, item: Item):
    existing_item = next((i for i in items_db if i["id"] == item_id), None)
    if not existing_item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    # Update the item
    for key, value in item.dict().items():
        existing_item[key] = value
    
    return existing_item

# DELETE endpoint - remove item
@app.delete("/items/{item_id}")
async def delete_item(item_id: int):
    global items_db
    items_db = [i for i in items_db if i["id"] != item_id]
    return {"message": "Item deleted successfully"}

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
            "id": "python_flask_1",
            "question": "How do I handle authentication in Flask?",
            "answer": """Flask authentication can be implemented using Flask-Login and JWT tokens. Here's a comprehensive example:

**Basic Flask Authentication Setup:**
```python
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from datetime import timedelta
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///auth.db'
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    
    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

# Registration endpoint
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    # Check if user already exists
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'Username already exists'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already exists'}), 400
    
    # Create new user
    user = User(username=data['username'], email=data['email'])
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': 'User created successfully'}), 201

# Login endpoint
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()
    
    if user and user.check_password(data['password']):
        access_token = create_access_token(identity=user.id)
        return jsonify({
            'access_token': access_token,
            'user_id': user.id,
            'username': user.username
        }), 200
    
    return jsonify({'message': 'Invalid credentials'}), 401

# Protected route
@app.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    return jsonify({
        'id': user.id,
        'username': user.username,
        'email': user.email
    })

# Logout endpoint (client-side token removal)
@app.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    return jsonify({'message': 'Successfully logged out'}), 200

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
```

**Frontend Integration (React):**
```javascript
// Login component
function Login() {
  const [formData, setFormData] = useState({ username: '', password: '' });
  const [token, setToken] = useState(localStorage.getItem('token'));

  const handleLogin = async (e) => {
    e.preventDefault();
    try {
      const response = await fetch('/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      });
      
      const data = await response.json();
      if (response.ok) {
        localStorage.setItem('token', data.access_token);
        setToken(data.access_token);
      }
    } catch (error) {
      console.error('Login failed:', error);
    }
  };

  return (
    <form onSubmit={handleLogin}>
      <input
        type="text"
        placeholder="Username"
        value={formData.username}
        onChange={(e) => setFormData({...formData, username: e.target.value})}
      />
      <input
        type="password"
        placeholder="Password"
        value={formData.password}
        onChange={(e) => setFormData({...formData, password: e.target.value})}
      />
      <button type="submit">Login</button>
    </form>
  );
}
```

**Key Features:**
- **Password Hashing** with bcrypt
- **JWT Tokens** for stateless authentication
- **Protected Routes** with @jwt_required()
- **User Registration** and login
- **Frontend Integration** ready""",
            "tags": ["python", "flask", "authentication", "jwt", "backend"],
            "difficulty": "intermediate",
            "topic": "python_backend",
            "programming_concept": "authentication",
            "code_examples": [
                "from flask_jwt_extended import JWTManager",
                "@jwt_required()",
                "create_access_token(identity=user.id)",
                "bcrypt.generate_password_hash(password)"
            ],
            "related_topics": ["JWT", "OAuth", "Session Management", "Security"]
        },
        
        # React Frontend Q&A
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
        },
        
        {
            "id": "react_components_1",
            "question": "How do I create reusable React components?",
            "answer": """Creating reusable React components involves designing flexible, composable components that can be used in multiple places. Here's how:

**1. Basic Reusable Component:**
```jsx
// Button.jsx
import React from 'react';

const Button = ({ 
  children, 
  variant = 'primary', 
  size = 'medium', 
  disabled = false,
  onClick,
  className = '',
  ...props 
}) => {
  const baseClasses = 'inline-flex items-center justify-center font-medium rounded-md transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed';
  
  const variants = {
    primary: 'bg-blue-600 text-white hover:bg-blue-700 focus:ring-blue-500',
    secondary: 'bg-gray-200 text-gray-900 hover:bg-gray-300 focus:ring-gray-500',
    danger: 'bg-red-600 text-white hover:bg-red-700 focus:ring-red-500',
    outline: 'border border-gray-300 bg-white text-gray-700 hover:bg-gray-50 focus:ring-blue-500'
  };
  
  const sizes = {
    small: 'px-3 py-1.5 text-sm',
    medium: 'px-4 py-2 text-base',
    large: 'px-6 py-3 text-lg'
  };

  const buttonClasses = `${baseClasses} ${variants[variant]} ${sizes[size]} ${className}`;

  return (
    <button
      className={buttonClasses}
      disabled={disabled}
      onClick={onClick}
      {...props}
    >
      {children}
    </button>
  );
};

export default Button;
```

**2. Usage Examples:**
```jsx
// App.jsx
import Button from './components/Button';

function App() {
  const handleClick = () => {
    console.log('Button clicked!');
  };

  return (
    <div className="p-6 space-y-4">
      <h1>Reusable Button Examples</h1>
      
      {/* Different variants */}
      <div className="space-x-2">
        <Button variant="primary">Primary</Button>
        <Button variant="secondary">Secondary</Button>
        <Button variant="danger">Danger</Button>
        <Button variant="outline">Outline</Button>
      </div>
      
      {/* Different sizes */}
      <div className="space-x-2">
        <Button size="small">Small</Button>
        <Button size="medium">Medium</Button>
        <Button size="large">Large</Button>
      </div>
      
      {/* With click handler */}
      <Button onClick={handleClick}>
        Click Me
      </Button>
      
      {/* Disabled state */}
      <Button disabled>
        Disabled
      </Button>
    </div>
  );
}
```

**3. Advanced Reusable Component (Modal):**
```jsx
// Modal.jsx
import React, { useEffect } from 'react';

const Modal = ({ 
  isOpen, 
  onClose, 
  title, 
  children, 
  size = 'medium',
  showCloseButton = true 
}) => {
  // Close modal on Escape key
  useEffect(() => {
    const handleEscape = (e) => {
      if (e.key === 'Escape') onClose();
    };
    
    if (isOpen) {
      document.addEventListener('keydown', handleEscape);
      document.body.style.overflow = 'hidden'; // Prevent background scrolling
    }
    
    return () => {
      document.removeEventListener('keydown', handleEscape);
      document.body.style.overflow = 'unset';
    };
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const sizes = {
    small: 'max-w-md',
    medium: 'max-w-lg',
    large: 'max-w-2xl',
    xlarge: 'max-w-4xl'
  };

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      {/* Backdrop */}
      <div 
        className="fixed inset-0 bg-black bg-opacity-50"
        onClick={onClose}
      />
      
      {/* Modal */}
      <div className="flex min-h-full items-center justify-center p-4">
        <div className={`relative bg-white rounded-lg shadow-xl w-full ${sizes[size]}`}>
          {/* Header */}
          {title && (
            <div className="flex items-center justify-between p-6 border-b">
              <h3 className="text-lg font-semibold">{title}</h3>
              {showCloseButton && (
                <button
                  onClick={onClose}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <span className="sr-only">Close</span>
                  <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              )}
            </div>
          )}
          
          {/* Content */}
          <div className="p-6">
            {children}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Modal;
```

**4. Using the Modal:**
```jsx
// App.jsx
import React, { useState } from 'react';
import Modal from './components/Modal';
import Button from './components/Button';

function App() {
  const [isModalOpen, setIsModalOpen] = useState(false);

  return (
    <div>
      <Button onClick={() => setIsModalOpen(true)}>
        Open Modal
      </Button>
      
      <Modal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title="Confirmation"
        size="medium"
      >
        <p>Are you sure you want to proceed?</p>
        <div className="flex justify-end space-x-2 mt-4">
          <Button variant="secondary" onClick={() => setIsModalOpen(false)}>
            Cancel
          </Button>
          <Button variant="primary" onClick={() => {
            console.log('Confirmed!');
            setIsModalOpen(false);
          }}>
            Confirm
          </Button>
        </div>
      </Modal>
    </div>
  );
}
```

**Key Principles for Reusable Components:**
- **Props Interface**: Clear, well-documented props
- **Default Values**: Sensible defaults for optional props
- **Composition**: Use children prop for content flexibility
- **Accessibility**: Include ARIA attributes and keyboard support
- **Styling**: Use className prop for custom styling
- **Event Handling**: Pass event handlers as props
- **TypeScript**: Add type definitions for better development experience""",
            "tags": ["react", "components", "reusable", "frontend", "ui"],
            "difficulty": "intermediate",
            "topic": "react_frontend",
            "programming_concept": "component_design",
            "code_examples": [
                "const Button = ({ children, variant, onClick }) => {",
                "<Button variant=\"primary\" onClick={handleClick}>",
                "const Modal = ({ isOpen, onClose, children }) => {",
                "export default Button;"
            ],
            "related_topics": ["Props", "Composition", "Accessibility", "TypeScript"]
        },
        
        # Full-Stack Integration Q&A
        {
            "id": "fullstack_1",
            "question": "How do I connect a React frontend to a Python backend?",
            "answer": """Connecting a React frontend to a Python backend involves setting up API communication, handling CORS, and managing state. Here's a complete example:

**1. Python Backend (FastAPI):**
```python
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="React-Python API", version="1.0.0")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False

class TaskCreate(TaskBase):
    pass

class TaskResponse(TaskBase):
    id: int
    
    class Config:
        from_attributes = True

# In-memory storage
tasks_db = []
task_id_counter = 1

# API endpoints
@app.get("/api/tasks", response_model=List[TaskResponse])
async def get_tasks():
    return tasks_db

@app.post("/api/tasks", response_model=TaskResponse, status_code=201)
async def create_task(task: TaskCreate):
    global task_id_counter
    new_task = {
        "id": task_id_counter,
        **task.dict()
    }
    tasks_db.append(new_task)
    task_id_counter += 1
    return new_task

@app.put("/api/tasks/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, task: TaskCreate):
    existing_task = next((t for t in tasks_db if t["id"] == task_id), None)
    if not existing_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    for key, value in task.dict().items():
        existing_task[key] = value
    
    return existing_task

@app.delete("/api/tasks/{task_id}")
async def delete_task(task_id: int):
    global tasks_db
    tasks_db = [t for t in tasks_db if t["id"] != task_id]
    return {"message": "Task deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**2. React Frontend:**
```jsx
// App.jsx
import React, { useState, useEffect } from 'react';

const API_BASE_URL = 'http://localhost:8000/api';

function App() {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Fetch tasks from backend
  const fetchTasks = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${API_BASE_URL}/tasks`);
      if (!response.ok) throw new Error('Failed to fetch tasks');
      const data = await response.json();
      setTasks(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // Create new task
  const createTask = async (taskData) => {
    try {
      const response = await fetch(`${API_BASE_URL}/tasks`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(taskData)
      });
      
      if (!response.ok) throw new Error('Failed to create task');
      const newTask = await response.json();
      setTasks(prev => [...prev, newTask]);
    } catch (err) {
      setError(err.message);
    }
  };

  // Update task
  const updateTask = async (taskId, taskData) => {
    try {
      const response = await fetch(`${API_BASE_URL}/tasks/${taskId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(taskData)
      });
      
      if (!response.ok) throw new Error('Failed to update task');
      const updatedTask = await response.json();
      setTasks(prev => prev.map(t => t.id === taskId ? updatedTask : t));
    } catch (err) {
      setError(err.message);
    }
  };

  // Delete task
  const deleteTask = async (taskId) => {
    try {
      const response = await fetch(`${API_BASE_URL}/tasks/${taskId}`, {
        method: 'DELETE'
      });
      
      if (!response.ok) throw new Error('Failed to delete task');
      setTasks(prev => prev.filter(t => t.id !== taskId));
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    fetchTasks();
  }, []);

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;

  return (
    <div className="max-w-2xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">Task Manager</h1>
      
      <TaskForm onCreateTask={createTask} />
      <TaskList 
        tasks={tasks} 
        onUpdateTask={updateTask}
        onDeleteTask={deleteTask}
      />
    </div>
  );
}

// TaskForm component
function TaskForm({ onCreateTask }) {
  const [formData, setFormData] = useState({
    title: '',
    description: ''
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    if (formData.title.trim()) {
      onCreateTask(formData);
      setFormData({ title: '', description: '' });
    }
  };

  return (
    <form onSubmit={handleSubmit} className="mb-6">
      <div className="flex space-x-2">
        <input
          type="text"
          placeholder="Task title"
          value={formData.title}
          onChange={(e) => setFormData({...formData, title: e.target.value})}
          className="flex-1 px-3 py-2 border rounded-md"
          required
        />
        <input
          type="text"
          placeholder="Description (optional)"
          value={formData.description}
          onChange={(e) => setFormData({...formData, description: e.target.value})}
          className="flex-1 px-3 py-2 border rounded-md"
        />
        <button
          type="submit"
          className="px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600"
        >
          Add Task
        </button>
      </div>
    </form>
  );
}

// TaskList component
function TaskList({ tasks, onUpdateTask, onDeleteTask }) {
  return (
    <div className="space-y-2">
      {tasks.map(task => (
        <div key={task.id} className="flex items-center space-x-2 p-3 border rounded-md">
          <input
            type="checkbox"
            checked={task.completed}
            onChange={(e) => onUpdateTask(task.id, {...task, completed: e.target.checked})}
            className="mr-2"
          />
          <div className="flex-1">
            <h3 className={task.completed ? 'line-through text-gray-500' : ''}>
              {task.title}
            </h3>
            {task.description && (
              <p className="text-sm text-gray-600">{task.description}</p>
            )}
          </div>
          <button
            onClick={() => onDeleteTask(task.id)}
            className="px-3 py-1 bg-red-500 text-white rounded-md hover:bg-red-600"
          >
            Delete
          </button>
        </div>
      ))}
    </div>
  );
}

export default App;
```

**3. Running the Full-Stack App:**
```bash
# Terminal 1 - Start Python backend
cd backend
python main.py
# Backend runs on http://localhost:8000

# Terminal 2 - Start React frontend
cd frontend
npm start
# Frontend runs on http://localhost:3000
```

**Key Integration Points:**
- **CORS Configuration**: Allow React to communicate with Python backend
- **API Endpoints**: RESTful endpoints for CRUD operations
- **Error Handling**: Proper error handling on both sides
- **State Management**: React state synchronized with backend data
- **Real-time Updates**: Frontend updates when backend data changes

This creates a complete full-stack application with Python backend and React frontend!""",
            "tags": ["python", "react", "fastapi", "fullstack", "api"],
            "difficulty": "intermediate",
            "topic": "fullstack_integration",
            "programming_concept": "api_integration",
            "code_examples": [
                "app.add_middleware(CORSMiddleware)",
                "fetch(`${API_BASE_URL}/tasks`)",
                "const response = await fetch(url, options)",
                "setTasks(prev => [...prev, newTask])"
            ],
            "related_topics": ["CORS", "REST API", "State Management", "Error Handling"]
        }
    ]
    
    # Save dataset
    output_path = os.path.join(os.path.dirname(__file__), 'app', 'data', 'python_react_qa.json')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(qa_pairs, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Python & React Q&A saved to: {output_path}")
    print(f"📊 Total Q&A pairs: {len(qa_pairs)}")
    
    return qa_pairs

def create_enhanced_stackoverflow_service():
    """Create enhanced Stack Overflow service for Python & React focus."""
    
    service_code = '''
"""
Enhanced Stack Overflow Service for Python & React Learning Platform
Provides focused Q&A pairs for Python backend and React frontend development
"""

import json
import os
import random
from typing import List, Dict, Optional

class EnhancedStackOverflowService:
    def __init__(self):
        self.dataset_path = os.path.join(os.path.dirname(__file__), 'data', 'python_react_qa.json')
        self.qa_pairs = self._load_qa_pairs()
    
    def _load_qa_pairs(self) -> List[Dict]:
        """Load Q&A pairs from JSON file."""
        try:
            with open(self.dataset_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print("⚠️  Python & React Q&A dataset not found. Run update_stackoverflow_for_frontend.py first.")
            return []
    
    def get_qa_pair(self, qa_id: str) -> Optional[Dict]:
        """Get a specific Q&A pair by ID."""
        for qa in self.qa_pairs:
            if qa['id'] == qa_id:
                return qa
        return None
    
    def get_random_qa(self) -> Optional[Dict]:
        """Get a random Q&A pair."""
        if self.qa_pairs:
            return random.choice(self.qa_pairs)
        return None
    
    def get_qa_by_topic(self, topic: str) -> List[Dict]:
        """Get Q&A pairs by topic (python_backend, react_frontend, fullstack_integration)."""
        return [qa for qa in self.qa_pairs if qa['topic'] == topic]
    
    def get_qa_by_difficulty(self, difficulty: str) -> List[Dict]:
        """Get Q&A pairs by difficulty level."""
        return [qa for qa in self.qa_pairs if qa['difficulty'] == difficulty]
    
    def get_qa_by_concept(self, concept: str) -> List[Dict]:
        """Get Q&A pairs by programming concept."""
        return [qa for qa in self.qa_pairs if qa['programming_concept'] == concept]
    
    def search_qa(self, keyword: str) -> List[Dict]:
        """Search Q&A pairs by keyword in question or answer."""
        keyword = keyword.lower()
        return [qa for qa in self.qa_pairs 
                if keyword in qa['question'].lower() or keyword in qa['answer'].lower()]
    
    def get_qa_by_tags(self, tags: List[str]) -> List[Dict]:
        """Get Q&A pairs that contain any of the specified tags."""
        return [qa for qa in self.qa_pairs 
                if any(tag in qa['tags'] for tag in tags)]
    
    def get_python_qa(self) -> List[Dict]:
        """Get Python-specific Q&A pairs."""
        return [qa for qa in self.qa_pairs if 'python' in qa['tags']]
    
    def get_react_qa(self) -> List[Dict]:
        """Get React-specific Q&A pairs."""
        return [qa for qa in self.qa_pairs if 'react' in qa['tags']]
    
    def get_fullstack_qa(self) -> List[Dict]:
        """Get full-stack integration Q&A pairs."""
        return [qa for qa in self.qa_pairs if qa['topic'] == 'fullstack_integration']
    
    def get_qa_count(self) -> int:
        """Get total number of Q&A pairs."""
        return len(self.qa_pairs)
    
    def get_dataset_stats(self) -> Dict:
        """Get dataset statistics."""
        if not self.qa_pairs:
            return {"total": 0}
        
        topics = {}
        difficulties = {}
        concepts = {}
        tags = {}
        
        for qa in self.qa_pairs:
            topic = qa.get('topic', 'unknown')
            difficulty = qa.get('difficulty', 'unknown')
            concept = qa.get('programming_concept', 'unknown')
            
            topics[topic] = topics.get(topic, 0) + 1
            difficulties[difficulty] = difficulties.get(difficulty, 0) + 1
            concepts[concept] = concepts.get(concept, 0) + 1
            
            for tag in qa.get('tags', []):
                tags[tag] = tags.get(tag, 0) + 1
        
        return {
            "total": len(self.qa_pairs),
            "topics": topics,
            "difficulties": difficulties,
            "concepts": concepts,
            "tags": tags
        }
    
    def get_explanation_for_concept(self, concept: str) -> Optional[Dict]:
        """Get a detailed explanation for a specific programming concept."""
        concept_qa = self.get_qa_by_concept(concept)
        if concept_qa:
            return random.choice(concept_qa)
        return None
    
    def get_python_backend_help(self, topic: str) -> Optional[Dict]:
        """Get Python backend specific help."""
        python_qa = self.get_python_qa()
        topic_qa = [qa for qa in python_qa if topic.lower() in qa['question'].lower()]
        if topic_qa:
            return random.choice(topic_qa)
        return None
    
    def get_react_frontend_help(self, topic: str) -> Optional[Dict]:
        """Get React frontend specific help."""
        react_qa = self.get_react_qa()
        topic_qa = [qa for qa in react_qa if topic.lower() in qa['question'].lower()]
        if topic_qa:
            return random.choice(topic_qa)
        return None

# Create global instance
enhanced_stackoverflow_service = EnhancedStackOverflowService()
'''
    
    # Save service file
    service_path = os.path.join(os.path.dirname(__file__), 'app', 'services', 'enhanced_stackoverflow_service.py')
    os.makedirs(os.path.dirname(service_path), exist_ok=True)
    
    with open(service_path, 'w', encoding='utf-8') as f:
        f.write(service_code)
    
    print(f"\n🔧 Enhanced Stack Overflow service created: {service_path}")

def main():
    """Run the complete Python & React Q&A integration."""
    
    print("📚 Python & React Q&A Dataset Creation")
    print("=" * 60)
    
    # Create dataset
    qa_pairs = create_python_react_qa_dataset()
    
    # Create service
    create_enhanced_stackoverflow_service()
    
    if qa_pairs:
        print("\n🎯 Summary:")
        print(f"✅ Created {len(qa_pairs)} Python & React Q&A pairs")
        print("✅ Created enhanced Stack Overflow service")
        print("✅ Ready for integration with your AI tutor")
        
        print("\n📋 Usage Examples:")
        print("""
# In your tutor service:
from app.services.enhanced_stackoverflow_service import enhanced_stackoverflow_service

# Get Python backend help
python_help = enhanced_stackoverflow_service.get_python_backend_help("fastapi")

# Get React frontend help
react_help = enhanced_stackoverflow_service.get_react_frontend_help("hooks")

# Get full-stack integration help
fullstack_help = enhanced_stackoverflow_service.get_fullstack_qa()

# Search for specific topics
search_results = enhanced_stackoverflow_service.search_qa("authentication")
        """)
        
        print("\n🚀 Next Steps:")
        print("1. Test the service with your AI tutor")
        print("2. Use for Python & React concept explanations")
        print("3. Integrate with your programming Q&A")
        print("4. Add to your full-stack curriculum")
    
    else:
        print("\n❌ Failed to create Python & React Q&A dataset")

if __name__ == "__main__":
    main()
