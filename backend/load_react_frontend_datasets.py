"""
Load React and JavaScript frontend datasets for the learning platform
Focus on React components, hooks, and modern frontend development
"""

import os
import sys
import json

# Add the app directory to the Python path
sys.path.append(os.path.dirname(__file__))

def create_react_frontend_examples():
    """Create comprehensive React frontend examples for learning."""
    
    print("⚛️ Creating React Frontend Examples Dataset...")
    print("=" * 60)
    
    # Comprehensive React frontend examples
    react_examples = [
        # React Hooks Examples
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
        },
        
        {
            "id": "react_hooks_2",
            "title": "useEffect Hook - Data Fetching",
            "description": "Fetching data with useEffect and managing loading states",
            "difficulty": "intermediate",
            "topic": "react_hooks",
            "category": "frontend",
            "code": '''import React, { useState, useEffect } from 'react';

function UserProfile({ userId }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchUser = async () => {
      try {
        setLoading(true);
        setError(null);
        
        const response = await fetch(`/api/users/${userId}`);
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const userData = await response.json();
        setUser(userData);
      } catch (err) {
        setError(err.message);
        console.error('Error fetching user:', err);
      } finally {
        setLoading(false);
      }
    };

    if (userId) {
      fetchUser();
    }
  }, [userId]); // Dependency array ensures effect runs when userId changes

  if (loading) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
        <span className="ml-2">Loading user...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-md p-4">
        <h3 className="text-red-800 font-medium">Error loading user</h3>
        <p className="text-red-600 mt-1">{error}</p>
        <button 
          onClick={() => window.location.reload()}
          className="mt-2 bg-red-500 text-white px-4 py-2 rounded hover:bg-red-600"
        >
          Retry
        </button>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="text-center p-8">
        <p className="text-gray-500">User not found</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center space-x-4">
        <div className="w-16 h-16 bg-blue-500 rounded-full flex items-center justify-center">
          <span className="text-white text-xl font-bold">
            {user.name.charAt(0).toUpperCase()}
          </span>
        </div>
        <div>
          <h2 className="text-2xl font-bold text-gray-900">{user.name}</h2>
          <p className="text-gray-600">{user.email}</p>
          <p className="text-sm text-gray-500">Member since {new Date(user.createdAt).toLocaleDateString()}</p>
        </div>
      </div>
      
      <div className="mt-6">
        <h3 className="text-lg font-semibold mb-2">Profile Information</h3>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="text-sm font-medium text-gray-500">Location</label>
            <p className="text-gray-900">{user.location || 'Not specified'}</p>
          </div>
          <div>
            <label className="text-sm font-medium text-gray-500">Bio</label>
            <p className="text-gray-900">{user.bio || 'No bio available'}</p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default UserProfile;''',
            "explanation": "This example demonstrates proper data fetching with useEffect, including loading states, error handling, and dependency management.",
            "concepts": ["useEffect", "Data Fetching", "Loading States", "Error Handling"],
            "use_cases": ["User Profiles", "Data Display", "API Integration"],
            "related_topics": ["useState", "Custom Hooks", "React Query"]
        },
        
        # React Components Examples
        {
            "id": "react_components_1",
            "title": "Reusable Button Component",
            "description": "Creating a flexible, reusable button component with variants",
            "difficulty": "beginner",
            "topic": "react_components",
            "category": "frontend",
            "code": '''import React from 'react';

const Button = ({ 
  children, 
  variant = 'primary', 
  size = 'medium', 
  disabled = false,
  loading = false,
  onClick,
  className = '',
  type = 'button',
  ...props 
}) => {
  const baseClasses = 'inline-flex items-center justify-center font-medium rounded-md transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed';
  
  const variants = {
    primary: 'bg-blue-600 text-white hover:bg-blue-700 focus:ring-blue-500',
    secondary: 'bg-gray-200 text-gray-900 hover:bg-gray-300 focus:ring-gray-500',
    danger: 'bg-red-600 text-white hover:bg-red-700 focus:ring-red-500',
    success: 'bg-green-600 text-white hover:bg-green-700 focus:ring-green-500',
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
      type={type}
      className={buttonClasses}
      disabled={disabled || loading}
      onClick={onClick}
      {...props}
    >
      {loading && (
        <svg className="animate-spin -ml-1 mr-2 h-4 w-4" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
      )}
      {children}
    </button>
  );
};

// Usage examples
function ButtonExamples() {
  const [loading, setLoading] = useState(false);

  const handleAsyncAction = async () => {
    setLoading(true);
    try {
      await new Promise(resolve => setTimeout(resolve, 2000)); // Simulate API call
      alert('Action completed!');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4 p-6">
      <h2 className="text-2xl font-bold mb-4">Button Component Examples</h2>
      
      <div className="space-x-2">
        <Button variant="primary">Primary Button</Button>
        <Button variant="secondary">Secondary Button</Button>
        <Button variant="danger">Danger Button</Button>
        <Button variant="success">Success Button</Button>
        <Button variant="outline">Outline Button</Button>
      </div>
      
      <div className="space-x-2">
        <Button size="small">Small</Button>
        <Button size="medium">Medium</Button>
        <Button size="large">Large</Button>
      </div>
      
      <div className="space-x-2">
        <Button disabled>Disabled</Button>
        <Button loading={loading} onClick={handleAsyncAction}>
          {loading ? 'Loading...' : 'Async Action'}
        </Button>
      </div>
    </div>
  );
}

export default Button;''',
            "explanation": "This reusable button component demonstrates props, variants, composition, and accessibility best practices.",
            "concepts": ["Component Props", "Variants", "Composition", "Accessibility"],
            "use_cases": ["UI Library", "Design System", "Reusable Components"],
            "related_topics": ["PropTypes", "Default Props", "Component Composition"]
        },
        
        # React State Management
        {
            "id": "react_state_1",
            "title": "Context API - Global State Management",
            "description": "Managing global state with React Context API",
            "difficulty": "intermediate",
            "topic": "react_state_management",
            "category": "frontend",
            "code": '''import React, { createContext, useContext, useReducer } from 'react';

// Define the shape of our state
const initialState = {
  user: null,
  theme: 'light',
  notifications: [],
  loading: false
};

// Action types
const ActionTypes = {
  SET_USER: 'SET_USER',
  SET_THEME: 'SET_THEME',
  ADD_NOTIFICATION: 'ADD_NOTIFICATION',
  REMOVE_NOTIFICATION: 'REMOVE_NOTIFICATION',
  SET_LOADING: 'SET_LOADING'
};

// Reducer function
function appReducer(state, action) {
  switch (action.type) {
    case ActionTypes.SET_USER:
      return { ...state, user: action.payload };
    
    case ActionTypes.SET_THEME:
      return { ...state, theme: action.payload };
    
    case ActionTypes.ADD_NOTIFICATION:
      return {
        ...state,
        notifications: [...state.notifications, action.payload]
      };
    
    case ActionTypes.REMOVE_NOTIFICATION:
      return {
        ...state,
        notifications: state.notifications.filter(n => n.id !== action.payload)
      };
    
    case ActionTypes.SET_LOADING:
      return { ...state, loading: action.payload };
    
    default:
      return state;
  }
}

// Create context
const AppContext = createContext();

// Provider component
export function AppProvider({ children }) {
  const [state, dispatch] = useReducer(appReducer, initialState);

  const actions = {
    setUser: (user) => dispatch({ type: ActionTypes.SET_USER, payload: user }),
    setTheme: (theme) => dispatch({ type: ActionTypes.SET_THEME, payload: theme }),
    addNotification: (notification) => dispatch({ 
      type: ActionTypes.ADD_NOTIFICATION, 
      payload: { ...notification, id: Date.now() }
    }),
    removeNotification: (id) => dispatch({ 
      type: ActionTypes.REMOVE_NOTIFICATION, 
      payload: id 
    }),
    setLoading: (loading) => dispatch({ type: ActionTypes.SET_LOADING, payload: loading })
  };

  return (
    <AppContext.Provider value={{ state, actions }}>
      {children}
    </AppContext.Provider>
  );
}

// Custom hook to use context
export function useApp() {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error('useApp must be used within AppProvider');
  }
  return context;
}

// Example components using the context
function Header() {
  const { state, actions } = useApp();
  
  const toggleTheme = () => {
    actions.setTheme(state.theme === 'light' ? 'dark' : 'light');
  };

  return (
    <header className={`p-4 ${state.theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-white text-gray-900'}`}>
      <div className="flex justify-between items-center">
        <h1 className="text-xl font-bold">My App</h1>
        <div className="flex items-center space-x-4">
          {state.user && (
            <span>Welcome, {state.user.name}!</span>
          )}
          <button
            onClick={toggleTheme}
            className="px-3 py-1 bg-blue-500 text-white rounded hover:bg-blue-600"
          >
            {state.theme === 'light' ? 'Dark' : 'Light'} Mode
          </button>
        </div>
      </div>
    </header>
  );
}

function NotificationCenter() {
  const { state, actions } = useApp();

  const removeNotification = (id) => {
    actions.removeNotification(id);
  };

  return (
    <div className="fixed top-4 right-4 space-y-2">
      {state.notifications.map(notification => (
        <div
          key={notification.id}
          className={`p-3 rounded shadow-lg ${
            notification.type === 'error' ? 'bg-red-100 text-red-800' :
            notification.type === 'success' ? 'bg-green-100 text-green-800' :
            'bg-blue-100 text-blue-800'
          }`}
        >
          <div className="flex justify-between items-start">
            <div>
              <p className="font-medium">{notification.title}</p>
              <p className="text-sm">{notification.message}</p>
            </div>
            <button
              onClick={() => removeNotification(notification.id)}
              className="ml-2 text-gray-500 hover:text-gray-700"
            >
              ×
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}

function App() {
  return (
    <AppProvider>
      <div className="min-h-screen">
        <Header />
        <NotificationCenter />
        <main className="p-4">
          <p>Your app content goes here...</p>
        </main>
      </div>
    </AppProvider>
  );
}

export default App;''',
            "explanation": "This example shows how to use React Context API with useReducer for complex state management, including user authentication, theme switching, and notifications.",
            "concepts": ["Context API", "useReducer", "Global State", "State Management"],
            "use_cases": ["User Authentication", "Theme Management", "Notifications"],
            "related_topics": ["Redux", "Zustand", "State Lifting"]
        },
        
        # React API Integration
        {
            "id": "react_api_1",
            "title": "API Integration with Custom Hooks",
            "description": "Building custom hooks for API integration and data fetching",
            "difficulty": "intermediate",
            "topic": "react_api_integration",
            "category": "frontend",
            "code": '''import React, { useState, useEffect, useCallback } from 'react';

// Custom hook for API calls
function useApi(url, options = {}) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchData = useCallback(async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(url, {
        headers: {
          'Content-Type': 'application/json',
          ...options.headers
        },
        ...options
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      setData(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [url, options]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  return { data, loading, error, refetch: fetchData };
}

// Custom hook for mutations (POST, PUT, DELETE)
function useMutation(url, options = {}) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const mutate = useCallback(async (payload) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(url, {
        method: options.method || 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...options.headers
        },
        body: JSON.stringify(payload)
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      setData(result);
      return result;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, [url, options]);

  return { mutate, data, loading, error };
}

// Example usage components
function UserList() {
  const { data: users, loading, error, refetch } = useApi('/api/users');

  if (loading) return <div>Loading users...</div>;
  if (error) return <div>Error: {error}</div>;

  return (
    <div>
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-xl font-bold">Users</h2>
        <button 
          onClick={refetch}
          className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
        >
          Refresh
        </button>
      </div>
      
      <div className="grid gap-4">
        {users?.map(user => (
          <div key={user.id} className="p-4 border rounded-lg">
            <h3 className="font-semibold">{user.name}</h3>
            <p className="text-gray-600">{user.email}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

function CreateUser() {
  const { mutate: createUser, loading, error } = useMutation('/api/users', {
    method: 'POST'
  });
  
  const [formData, setFormData] = useState({
    name: '',
    email: ''
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await createUser(formData);
      alert('User created successfully!');
      setFormData({ name: '', email: '' });
    } catch (err) {
      alert('Error creating user');
    }
  };

  return (
    <form onSubmit={handleSubmit} className="max-w-md mx-auto">
      <h2 className="text-xl font-bold mb-4">Create User</h2>
      
      <div className="mb-4">
        <label className="block text-sm font-medium mb-1">Name</label>
        <input
          type="text"
          value={formData.name}
          onChange={(e) => setFormData({...formData, name: e.target.value})}
          className="w-full px-3 py-2 border rounded-md"
          required
        />
      </div>
      
      <div className="mb-4">
        <label className="block text-sm font-medium mb-1">Email</label>
        <input
          type="email"
          value={formData.email}
          onChange={(e) => setFormData({...formData, email: e.target.value})}
          className="w-full px-3 py-2 border rounded-md"
          required
        />
      </div>
      
      {error && (
        <div className="mb-4 text-red-600 text-sm">{error}</div>
      )}
      
      <button
        type="submit"
        disabled={loading}
        className="w-full bg-green-500 text-white py-2 px-4 rounded-md hover:bg-green-600 disabled:opacity-50"
      >
        {loading ? 'Creating...' : 'Create User'}
      </button>
    </form>
  );
}

function App() {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">API Integration Examples</h1>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <UserList />
        <CreateUser />
      </div>
    </div>
  );
}

export default App;''',
            "explanation": "This example demonstrates custom hooks for API integration, including data fetching and mutations, with proper error handling and loading states.",
            "concepts": ["Custom Hooks", "API Integration", "Data Fetching", "Mutations"],
            "use_cases": ["CRUD Operations", "Data Management", "Backend Integration"],
            "related_topics": ["React Query", "SWR", "Axios"]
        }
    ]
    
    # Save dataset
    output_path = os.path.join(os.path.dirname(__file__), 'app', 'data', 'react_frontend_examples.json')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(react_examples, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 React frontend examples saved to: {output_path}")
    print(f"📊 Total examples: {len(react_examples)}")
    
    return react_examples

def create_react_frontend_service():
    """Create a service for React frontend examples."""
    
    service_code = '''
"""
React Frontend Examples Service
Provides access to React component examples and frontend patterns
"""

import json
import os
import random
from typing import List, Dict, Optional

class ReactFrontendService:
    def __init__(self):
        self.dataset_path = os.path.join(os.path.dirname(__file__), 'data', 'react_frontend_examples.json')
        self.examples = self._load_examples()
    
    def _load_examples(self) -> List[Dict]:
        """Load examples from JSON file."""
        try:
            with open(self.dataset_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print("⚠️  React frontend examples dataset not found. Run load_react_frontend_datasets.py first.")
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
    
    def get_examples_by_topic(self, topic: str) -> List[Dict]:
        """Get examples by topic (hooks, components, state_management, etc.)."""
        return [e for e in self.examples if e['topic'] == topic]
    
    def get_examples_by_difficulty(self, difficulty: str) -> List[Dict]:
        """Get examples by difficulty level."""
        return [e for e in self.examples if e['difficulty'] == difficulty]
    
    def get_examples_by_concept(self, concept: str) -> List[Dict]:
        """Get examples by programming concept."""
        return [e for e in self.examples if concept in e.get('concepts', [])]
    
    def search_examples(self, keyword: str) -> List[Dict]:
        """Search examples by keyword in title or description."""
        keyword = keyword.lower()
        return [e for e in self.examples 
                if keyword in e['title'].lower() or keyword in e['description'].lower()]
    
    def get_example_count(self) -> int:
        """Get total number of examples."""
        return len(self.examples)
    
    def get_dataset_stats(self) -> Dict:
        """Get dataset statistics."""
        if not self.examples:
            return {"total": 0}
        
        topics = {}
        difficulties = {}
        concepts = {}
        
        for example in self.examples:
            topic = example.get('topic', 'unknown')
            difficulty = example.get('difficulty', 'unknown')
            
            topics[topic] = topics.get(topic, 0) + 1
            difficulties[difficulty] = difficulties.get(difficulty, 0) + 1
            
            for concept in example.get('concepts', []):
                concepts[concept] = concepts.get(concept, 0) + 1
        
        return {
            "total": len(self.examples),
            "topics": topics,
            "difficulties": difficulties,
            "concepts": concepts
        }

# Create global instance
react_frontend_service = ReactFrontendService()
'''
    
    # Save service file
    service_path = os.path.join(os.path.dirname(__file__), 'app', 'services', 'react_frontend_service.py')
    os.makedirs(os.path.dirname(service_path), exist_ok=True)
    
    with open(service_path, 'w', encoding='utf-8') as f:
        f.write(service_code)
    
    print(f"\n🔧 React frontend service created: {service_path}")

def main():
    """Run the complete React frontend dataset integration."""
    
    print("⚛️ React Frontend Examples Dataset Creation")
    print("=" * 60)
    
    # Create dataset
    examples = create_react_frontend_examples()
    
    # Create service
    create_react_frontend_service()
    
    if examples:
        print("\n🎯 Summary:")
        print(f"✅ Created {len(examples)} React frontend examples")
        print("✅ Created React frontend service")
        print("✅ Ready for integration with your AI tutor")
        
        print("\n📋 Usage Examples:")
        print("""
# In your tutor service:
from app.services.react_frontend_service import react_frontend_service

# Get a random React example
example = react_frontend_service.get_random_example()

# Get examples by topic
hooks_examples = react_frontend_service.get_examples_by_topic("react_hooks")

# Search for specific concepts
examples = react_frontend_service.search_examples("useState")
        """)
        
        print("\n🚀 Next Steps:")
        print("1. Test the service with your AI tutor")
        print("2. Use for React frontend learning")
        print("3. Integrate with your programming Q&A")
        print("4. Add to your React curriculum")
    
    else:
        print("\n❌ Failed to create React frontend examples dataset")

if __name__ == "__main__":
    main()
