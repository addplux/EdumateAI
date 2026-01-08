"""
Create React component examples dataset
This provides comprehensive React examples for frontend learning
"""

import os
import sys
import json

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

def create_react_examples_dataset():
    """Create a comprehensive React examples dataset."""
    
    print("⚛️ Creating React Examples Dataset...")
    print("=" * 60)
    
    # Comprehensive React examples
    react_examples = [
        # Basic Hooks
        {
            "id": "react_useState_1",
            "title": "useState Hook - Counter",
            "description": "Basic state management with useState hook",
            "difficulty": "beginner",
            "topic": "hooks",
            "code": '''import React, { useState } from 'react';

function Counter() {
  const [count, setCount] = useState(0);

  return (
    <div>
      <p>Count: {count}</p>
      <button onClick={() => setCount(count + 1)}>
        Increment
      </button>
      <button onClick={() => setCount(count - 1)}>
        Decrement
      </button>
    </div>
  );
}

export default Counter;''',
            "explanation": "useState hook manages component state. It returns an array with the current state value and a setter function.",
            "use_cases": ["State management", "Interactive components", "Form handling"],
            "related_concepts": ["useEffect", "useReducer", "State lifting"]
        },
        
        {
            "id": "react_useEffect_1",
            "title": "useEffect Hook - Data Fetching",
            "description": "Fetching data with useEffect hook",
            "difficulty": "intermediate",
            "topic": "hooks",
            "code": '''import React, { useState, useEffect } from 'react';

function UserProfile({ userId }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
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
  }, [userId]);

  if (loading) return <div>Loading...</div>;
  if (!user) return <div>User not found</div>;

  return (
    <div>
      <h1>{user.name}</h1>
      <p>Email: {user.email}</p>
    </div>
  );
}

export default UserProfile;''',
            "explanation": "useEffect hook handles side effects like data fetching. The dependency array [userId] ensures the effect runs when userId changes.",
            "use_cases": ["API calls", "Subscriptions", "DOM manipulation"],
            "related_concepts": ["useState", "Custom hooks", "Error handling"]
        },
        
        {
            "id": "react_components_1",
            "title": "Custom Component - Button",
            "description": "Creating reusable custom components",
            "difficulty": "beginner",
            "topic": "components",
            "code": '''import React from 'react';

function Button({ 
  children, 
  variant = 'primary', 
  size = 'medium', 
  onClick, 
  disabled = false 
}) {
  const baseClasses = 'px-4 py-2 rounded font-medium transition-colors';
  
  const variantClasses = {
    primary: 'bg-blue-500 text-white hover:bg-blue-600',
    secondary: 'bg-gray-200 text-gray-800 hover:bg-gray-300',
    danger: 'bg-red-500 text-white hover:bg-red-600'
  };
  
  const sizeClasses = {
    small: 'px-2 py-1 text-sm',
    medium: 'px-4 py-2',
    large: 'px-6 py-3 text-lg'
  };

  return (
    <button
      className={`${baseClasses} ${variantClasses[variant]} ${sizeClasses[size]}`}
      onClick={onClick}
      disabled={disabled}
    >
      {children}
    </button>
  );
}

export default Button;''',
            "explanation": "Custom components accept props to customize behavior. This Button component is reusable with different variants and sizes.",
            "use_cases": ["Reusable UI", "Design system", "Component library"],
            "related_concepts": ["Props", "PropTypes", "Default props"]
        },
        
        {
            "id": "react_forms_1",
            "title": "Controlled Form Component",
            "description": "Handling form inputs with controlled components",
            "difficulty": "intermediate",
            "topic": "forms",
            "code": '''import React, { useState } from 'react';

function ContactForm() {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    message: ''
  });
  const [errors, setErrors] = useState({});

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
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Email is invalid';
    }
    
    if (!formData.message.trim()) {
      newErrors.message = 'Message is required';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    
    if (validateForm()) {
      console.log('Form submitted:', formData);
      // Handle form submission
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
        className="w-full bg-blue-500 text-white py-2 px-4 rounded-md hover:bg-blue-600"
      >
        Submit
      </button>
    </form>
  );
}

export default ContactForm;''',
            "explanation": "Controlled components have their value controlled by React state. This allows for validation and controlled updates.",
            "use_cases": ["User input", "Form validation", "Data collection"],
            "related_concepts": ["useState", "Event handling", "Validation"]
        },
        
        {
            "id": "react_context_1",
            "title": "Context API - Theme Provider",
            "description": "Managing global state with Context API",
            "difficulty": "intermediate",
            "topic": "context",
            "code": '''import React, { createContext, useContext, useState } from 'react';

// Create context
const ThemeContext = createContext();

// Theme provider component
function ThemeProvider({ children }) {
  const [theme, setTheme] = useState('light');
  
  const toggleTheme = () => {
    setTheme(prev => prev === 'light' ? 'dark' : 'light');
  };
  
  const value = {
    theme,
    toggleTheme,
    isDark: theme === 'dark'
  };
  
  return (
    <ThemeContext.Provider value={value}>
      {children}
    </ThemeContext.Provider>
  );
}

// Custom hook to use theme
function useTheme() {
  const context = useContext(ThemeContext);
  if (!context) {
    throw new Error('useTheme must be used within ThemeProvider');
  }
  return context;
}

// Component that uses theme
function ThemedButton() {
  const { theme, toggleTheme } = useTheme();
  
  return (
    <button
      onClick={toggleTheme}
      className={`px-4 py-2 rounded ${
        theme === 'dark' 
          ? 'bg-gray-800 text-white hover:bg-gray-700' 
          : 'bg-white text-gray-800 hover:bg-gray-100'
      }`}
    >
      Switch to {theme === 'light' ? 'dark' : 'light'} theme
    </button>
  );
}

// App component
function App() {
  return (
    <ThemeProvider>
      <div className="min-h-screen bg-white dark:bg-gray-900">
        <header className="p-4 border-b">
          <h1 className="text-xl font-bold">My App</h1>
          <ThemedButton />
        </header>
        <main className="p-4">
          <p>Content goes here...</p>
        </main>
      </div>
    </ThemeProvider>
  );
}

export default App;''',
            "explanation": "Context API allows sharing state across components without prop drilling. Perfect for global state like themes, user authentication, etc.",
            "use_cases": ["Global state", "Theme management", "User authentication"],
            "related_concepts": ["useContext", "Provider pattern", "State management"]
        },
        
        {
            "id": "react_custom_hooks_1",
            "title": "Custom Hook - useLocalStorage",
            "description": "Creating reusable custom hooks",
            "difficulty": "advanced",
            "topic": "custom_hooks",
            "code": '''import { useState, useEffect } from 'react';

function useLocalStorage(key, initialValue) {
  // Get from local storage then parse stored json or return initialValue
  const [storedValue, setStoredValue] = useState(() => {
    try {
      const item = window.localStorage.getItem(key);
      return item ? JSON.parse(item) : initialValue;
    } catch (error) {
      console.error(`Error reading localStorage key "${key}":`, error);
      return initialValue;
    }
  });

  // Return a wrapped version of useState's setter function that persists the new value to localStorage
  const setValue = (value) => {
    try {
      // Allow value to be a function so we have the same API as useState
      const valueToStore = value instanceof Function ? value(storedValue) : value;
      setStoredValue(valueToStore);
      window.localStorage.setItem(key, JSON.stringify(valueToStore));
    } catch (error) {
      console.error(`Error setting localStorage key "${key}":`, error);
    }
  };

  return [storedValue, setValue];
}

// Example usage
function Settings() {
  const [name, setName] = useLocalStorage('name', '');
  const [email, setEmail] = useLocalStorage('email', '');
  const [theme, setTheme] = useLocalStorage('theme', 'light');

  return (
    <div>
      <h2>Settings</h2>
      
      <div className="mb-4">
        <label className="block text-sm font-medium mb-1">Name:</label>
        <input
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          className="w-full px-3 py-2 border rounded-md"
        />
      </div>
      
      <div className="mb-4">
        <label className="block text-sm font-medium mb-1">Email:</label>
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="w-full px-3 py-2 border rounded-md"
        />
      </div>
      
      <div className="mb-4">
        <label className="block text-sm font-medium mb-1">Theme:</label>
        <select
          value={theme}
          onChange={(e) => setTheme(e.target.value)}
          className="w-full px-3 py-2 border rounded-md"
        >
          <option value="light">Light</option>
          <option value="dark">Dark</option>
        </select>
      </div>
      
      <p className="text-sm text-gray-600">
        All settings are automatically saved to localStorage!
      </p>
    </div>
  );
}

export default Settings;''',
            "explanation": "Custom hooks allow you to extract component logic into reusable functions. This useLocalStorage hook persists state to localStorage.",
            "use_cases": ["State persistence", "Reusable logic", "Cross-component state"],
            "related_concepts": ["useState", "useEffect", "Hook composition"]
        },
        
        {
            "id": "react_router_1",
            "title": "React Router - Navigation",
            "description": "Client-side routing with React Router",
            "difficulty": "intermediate",
            "topic": "routing",
            "code": '''import React from 'react';
import { BrowserRouter, Routes, Route, Link, useParams } from 'react-router-dom';

// Home component
function Home() {
  return (
    <div>
      <h1>Welcome to My App</h1>
      <p>This is the home page.</p>
    </div>
  );
}

// About component
function About() {
  return (
    <div>
      <h1>About Us</h1>
      <p>Learn more about our company.</p>
    </div>
  );
}

// User profile component with dynamic routing
function UserProfile() {
  const { userId } = useParams();
  
  return (
    <div>
      <h1>User Profile</h1>
      <p>Viewing profile for user: {userId}</p>
    </div>
  );
}

// Navigation component
function Navigation() {
  return (
    <nav className="bg-gray-800 text-white p-4">
      <div className="flex space-x-4">
        <Link to="/" className="hover:text-blue-300">Home</Link>
        <Link to="/about" className="hover:text-blue-300">About</Link>
        <Link to="/users/123" className="hover:text-blue-300">User 123</Link>
        <Link to="/users/456" className="hover:text-blue-300">User 456</Link>
      </div>
    </nav>
  );
}

// Main App component
function App() {
  return (
    <BrowserRouter>
      <div>
        <Navigation />
        <main className="p-4">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/about" element={<About />} />
            <Route path="/users/:userId" element={<UserProfile />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;''',
            "explanation": "React Router enables client-side routing. Routes are defined with path patterns and corresponding components.",
            "use_cases": ["Single page applications", "Navigation", "Dynamic routing"],
            "related_concepts": ["BrowserRouter", "Routes", "Link", "useParams"]
        },
        
        {
            "id": "react_performance_1",
            "title": "React.memo - Performance Optimization",
            "description": "Optimizing component re-renders with React.memo",
            "difficulty": "advanced",
            "topic": "performance",
            "code": '''import React, { useState, memo, useMemo, useCallback } from 'react';

// Expensive component that we want to memoize
const ExpensiveComponent = memo(({ data, onUpdate }) => {
  console.log('ExpensiveComponent rendered');
  
  // Simulate expensive computation
  const processedData = useMemo(() => {
    console.log('Processing data...');
    return data.map(item => ({
      ...item,
      processed: true,
      timestamp: Date.now()
    }));
  }, [data]);
  
  return (
    <div>
      <h3>Processed Data ({processedData.length} items)</h3>
      <ul>
        {processedData.slice(0, 5).map((item, index) => (
          <li key={index}>
            {item.name} - {item.processed ? 'Processed' : 'Not processed'}
          </li>
        ))}
      </ul>
      <button onClick={() => onUpdate(Math.random())}>
        Update Data
      </button>
    </div>
  );
});

// Parent component
function PerformanceDemo() {
  const [count, setCount] = useState(0);
  const [data, setData] = useState([
    { id: 1, name: 'Item 1' },
    { id: 2, name: 'Item 2' },
    { id: 3, name: 'Item 3' }
  ]);
  
  // Memoize the callback to prevent unnecessary re-renders
  const handleDataUpdate = useCallback((newValue) => {
    setData(prev => [...prev, { id: Date.now(), name: `Item ${newValue}` }]);
  }, []);
  
  return (
    <div className="p-4">
      <h2>Performance Optimization Demo</h2>
      
      <div className="mb-4">
        <p>Count: {count}</p>
        <button 
          onClick={() => setCount(count + 1)}
          className="bg-blue-500 text-white px-4 py-2 rounded mr-2"
        >
          Increment Count
        </button>
        <button 
          onClick={() => setData([...data, { id: Date.now(), name: 'New Item' }])}
          className="bg-green-500 text-white px-4 py-2 rounded"
        >
          Add Data Item
        </button>
      </div>
      
      <ExpensiveComponent data={data} onUpdate={handleDataUpdate} />
      
      <div className="mt-4 p-4 bg-gray-100 rounded">
        <h4>Performance Tips:</h4>
        <ul className="list-disc list-inside">
          <li>React.memo prevents re-renders when props haven't changed</li>
          <li>useMemo memoizes expensive calculations</li>
          <li>useCallback memoizes function references</li>
          <li>Check console to see when components render</li>
        </ul>
      </div>
    </div>
  );
}

export default PerformanceDemo;''',
            "explanation": "React.memo, useMemo, and useCallback help optimize performance by preventing unnecessary re-renders and recalculations.",
            "use_cases": ["Performance optimization", "Large lists", "Expensive computations"],
            "related_concepts": ["React.memo", "useMemo", "useCallback", "Profiling"]
        }
    ]
    
    # Save dataset
    output_path = os.path.join(os.path.dirname(__file__), 'app', 'data', 'react_examples.json')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(react_examples, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 React examples saved to: {output_path}")
    print(f"📊 Total examples: {len(react_examples)}")
    
    return react_examples

def create_react_service():
    """Create a service class for React examples."""
    
    service_code = '''
"""
React Examples Service
Provides access to React component examples and patterns
"""

import json
import os
import random
from typing import List, Dict, Optional

class ReactExamplesService:
    def __init__(self):
        self.dataset_path = os.path.join(os.path.dirname(__file__), 'data', 'react_examples.json')
        self.examples = self._load_examples()
    
    def _load_examples(self) -> List[Dict]:
        """Load examples from JSON file."""
        try:
            with open(self.dataset_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print("⚠️  React examples dataset not found. Run create_react_examples_dataset.py first.")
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
        """Get examples by topic (hooks, components, forms, etc.)."""
        return [e for e in self.examples if e['topic'] == topic]
    
    def get_examples_by_difficulty(self, difficulty: str) -> List[Dict]:
        """Get examples by difficulty level."""
        return [e for e in self.examples if e['difficulty'] == difficulty]
    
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
        
        for example in self.examples:
            topic = example.get('topic', 'unknown')
            difficulty = example.get('difficulty', 'unknown')
            
            topics[topic] = topics.get(topic, 0) + 1
            difficulties[difficulty] = difficulties.get(difficulty, 0) + 1
        
        return {
            "total": len(self.examples),
            "topics": topics,
            "difficulties": difficulties
        }

# Create global instance
react_examples_service = ReactExamplesService()
'''
    
    # Save service file
    service_path = os.path.join(os.path.dirname(__file__), 'app', 'services', 'react_examples_service.py')
    os.makedirs(os.path.dirname(service_path), exist_ok=True)
    
    with open(service_path, 'w', encoding='utf-8') as f:
        f.write(service_code)
    
    print(f"\n🔧 React examples service created: {service_path}")

def main():
    """Run the complete React examples integration."""
    
    print("⚛️ React Examples Dataset Creation")
    print("=" * 60)
    
    # Create dataset
    examples = create_react_examples_dataset()
    
    # Create service
    create_react_service()
    
    if examples:
        print("\n🎯 Summary:")
        print(f"✅ Created {len(examples)} React examples")
        print("✅ Created React examples service")
        print("✅ Ready for integration with your AI tutor")
        
        print("\n📋 Usage Examples:")
        print("""
# In your tutor service:
from app.services.react_examples_service import react_examples_service

# Get a random example
example = react_examples_service.get_random_example()

# Get examples by topic
hooks_examples = react_examples_service.get_examples_by_topic("hooks")

# Search for specific concepts
examples = react_examples_service.search_examples("useState")
        """)
        
        print("\n🚀 Next Steps:")
        print("1. Test the service with your AI tutor")
        print("2. Integrate with your programming Q&A")
        print("3. Add to your React learning content")
    
    else:
        print("\n❌ Failed to create React examples dataset")

if __name__ == "__main__":
    main()
