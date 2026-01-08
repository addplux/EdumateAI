"""
Create Stack Overflow Q&A dataset for programming concept explanations
This provides curated Q&A pairs for programming concepts and explanations
"""

import os
import sys
import json

# Add the app directory to the Python path
sys.path.append(os.path.dirname(__file__))

def create_stackoverflow_dataset():
    """Create a curated Stack Overflow Q&A dataset."""
    
    print("📚 Creating Stack Overflow Q&A Dataset...")
    print("=" * 60)
    
    # Curated Stack Overflow-style Q&A pairs
    qa_pairs = [
        # Python Concepts
        {
            "id": "so_python_1",
            "question": "What is the difference between a list and a tuple in Python?",
            "answer": """Lists and tuples are both sequence types in Python, but they have key differences:

**Lists:**
- Mutable (can be modified after creation)
- Created with square brackets: `[1, 2, 3]`
- Can add, remove, or modify elements
- Use more memory
- Slower for iteration

**Tuples:**
- Immutable (cannot be modified after creation)
- Created with parentheses: `(1, 2, 3)`
- Cannot add, remove, or modify elements
- Use less memory
- Faster for iteration

**Example:**
```python
# List - mutable
my_list = [1, 2, 3]
my_list.append(4)  # OK
my_list[0] = 10    # OK

# Tuple - immutable
my_tuple = (1, 2, 3)
my_tuple.append(4)  # Error!
my_tuple[0] = 10    # Error!
```

**When to use which:**
- Use lists when you need to modify the collection
- Use tuples when you need a fixed, unchangeable sequence (like coordinates, database records)""",
            "tags": ["python", "data-structures", "lists", "tuples"],
            "difficulty": "beginner",
            "topic": "python_basics",
            "programming_concept": "data_structures",
            "code_examples": [
                "my_list = [1, 2, 3]",
                "my_tuple = (1, 2, 3)",
                "my_list.append(4)",
                "my_tuple[0] = 10  # Error!"
            ]
        },
        
        {
            "id": "so_python_2",
            "question": "How do I use list comprehensions in Python?",
            "answer": """List comprehensions provide a concise way to create lists. They're more readable and often faster than traditional loops.

**Basic Syntax:**
```python
[expression for item in iterable if condition]
```

**Examples:**

1. **Simple list comprehension:**
```python
# Traditional way
squares = []
for x in range(10):
    squares.append(x**2)

# List comprehension
squares = [x**2 for x in range(10)]
```

2. **With condition:**
```python
# Even numbers only
evens = [x for x in range(20) if x % 2 == 0]
```

3. **Nested comprehensions:**
```python
# Flatten a 2D list
matrix = [[1, 2], [3, 4], [5, 6]]
flattened = [item for row in matrix for item in row]
```

4. **Dictionary comprehensions:**
```python
# Create a dictionary
squares_dict = {x: x**2 for x in range(5)}
```

**Benefits:**
- More readable
- Often faster than loops
- Functional programming style
- Less code

**When to use:**
- Simple transformations
- Filtering data
- Creating new lists from existing ones""",
            "tags": ["python", "list-comprehension", "functional-programming"],
            "difficulty": "intermediate",
            "topic": "python_advanced",
            "programming_concept": "functional_programming",
            "code_examples": [
                "[x**2 for x in range(10)]",
                "[x for x in range(20) if x % 2 == 0]",
                "{x: x**2 for x in range(5)}"
            ]
        },
        
        {
            "id": "so_python_3",
            "question": "What are decorators in Python and how do I use them?",
            "answer": """Decorators are a powerful Python feature that allows you to modify or extend the behavior of functions or classes without permanently modifying them.

**Basic Concept:**
A decorator is a function that takes another function as input and returns a modified version of that function.

**Simple Example:**
```python
def my_decorator(func):
    def wrapper():
        print("Something before the function")
        func()
        print("Something after the function")
    return wrapper

@my_decorator
def say_hello():
    print("Hello!")

say_hello()
# Output:
# Something before the function
# Hello!
# Something after the function
```

**Common Use Cases:**

1. **Timing functions:**
```python
import time

def timing_decorator(func):
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"{func.__name__} took {end - start:.2f} seconds")
        return result
    return wrapper

@timing_decorator
def slow_function():
    time.sleep(1)
    return "Done"
```

2. **Logging:**
```python
def log_calls(func):
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__} with args: {args}")
        result = func(*args, **kwargs)
        print(f"{func.__name__} returned: {result}")
        return result
    return wrapper
```

3. **Authentication:**
```python
def require_auth(func):
    def wrapper(*args, **kwargs):
        if not user_is_authenticated():
            return "Access denied"
        return func(*args, **kwargs)
    return wrapper
```

**Built-in Decorators:**
- `@property` - Create getter/setter methods
- `@staticmethod` - Static methods
- `@classmethod` - Class methods
- `@functools.wraps` - Preserve function metadata""",
            "tags": ["python", "decorators", "advanced", "functions"],
            "difficulty": "advanced",
            "topic": "python_advanced",
            "programming_concept": "metaprogramming",
            "code_examples": [
                "@my_decorator",
                "def timing_decorator(func):",
                "@property",
                "@staticmethod"
            ]
        },
        
        # React Concepts
        {
            "id": "so_react_1",
            "question": "What is the difference between useState and useEffect in React?",
            "answer": """`useState` and `useEffect` are both React hooks, but they serve different purposes:

**useState:**
- Manages component state
- Returns current state value and setter function
- Triggers re-render when state changes
- Used for storing data that can change

**useEffect:**
- Handles side effects (API calls, subscriptions, DOM manipulation)
- Runs after render
- Can depend on state/props changes
- Used for operations that affect things outside the component

**useState Example:**
```jsx
function Counter() {
  const [count, setCount] = useState(0);
  
  return (
    <div>
      <p>Count: {count}</p>
      <button onClick={() => setCount(count + 1)}>
        Increment
      </button>
    </div>
  );
}
```

**useEffect Example:**
```jsx
function UserProfile({ userId }) {
  const [user, setUser] = useState(null);
  
  useEffect(() => {
    // This runs after every render
    fetchUser(userId).then(setUser);
  }, [userId]); // Only run when userId changes
  
  return user ? <div>{user.name}</div> : <div>Loading...</div>;
}
```

**Key Differences:**
- **useState**: For state management
- **useEffect**: For side effects
- **useState**: Synchronous
- **useEffect**: Can be asynchronous
- **useState**: Direct state updates
- **useEffect**: Indirect effects on component

**When to use which:**
- Use `useState` when you need to store and update data
- Use `useEffect` when you need to perform operations based on state/props changes""",
            "tags": ["react", "hooks", "usestate", "useeffect"],
            "difficulty": "intermediate",
            "topic": "react_hooks",
            "programming_concept": "state_management",
            "code_examples": [
                "const [count, setCount] = useState(0)",
                "useEffect(() => { fetchData(); }, [dependency])",
                "setCount(count + 1)",
                "useEffect(() => {}, [])"
            ]
        },
        
        {
            "id": "so_react_2",
            "question": "How do I handle forms in React?",
            "answer": """Form handling in React involves managing form state and handling user input. Here are the main approaches:

**1. Controlled Components (Recommended):**
```jsx
function ContactForm() {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    message: ''
  });
  
  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };
  
  const handleSubmit = (e) => {
    e.preventDefault();
    console.log('Form data:', formData);
    // Handle form submission
  };
  
  return (
    <form onSubmit={handleSubmit}>
      <input
        type="text"
        name="name"
        value={formData.name}
        onChange={handleChange}
        placeholder="Name"
      />
      <input
        type="email"
        name="email"
        value={formData.email}
        onChange={handleChange}
        placeholder="Email"
      />
      <textarea
        name="message"
        value={formData.message}
        onChange={handleChange}
        placeholder="Message"
      />
      <button type="submit">Submit</button>
    </form>
  );
}
```

**2. Form Validation:**
```jsx
function ValidatedForm() {
  const [formData, setFormData] = useState({ email: '', password: '' });
  const [errors, setErrors] = useState({});
  
  const validateForm = () => {
    const newErrors = {};
    
    if (!formData.email) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Email is invalid';
    }
    
    if (!formData.password) {
      newErrors.password = 'Password is required';
    } else if (formData.password.length < 6) {
      newErrors.password = 'Password must be at least 6 characters';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };
  
  const handleSubmit = (e) => {
    e.preventDefault();
    if (validateForm()) {
      // Submit form
    }
  };
  
  return (
    <form onSubmit={handleSubmit}>
      <input
        type="email"
        value={formData.email}
        onChange={(e) => setFormData({...formData, email: e.target.value})}
      />
      {errors.email && <span className="error">{errors.email}</span>}
      
      <input
        type="password"
        value={formData.password}
        onChange={(e) => setFormData({...formData, password: e.target.value})}
      />
      {errors.password && <span className="error">{errors.password}</span>}
      
      <button type="submit">Submit</button>
    </form>
  );
}
```

**3. Using Form Libraries:**
```jsx
// With Formik
import { Formik, Form, Field, ErrorMessage } from 'formik';

function FormikForm() {
  return (
    <Formik
      initialValues={{ email: '', password: '' }}
      validate={values => {
        const errors = {};
        if (!values.email) {
          errors.email = 'Required';
        } else if (!/\S+@\S+\.\S+/.test(values.email)) {
          errors.email = 'Invalid email';
        }
        return errors;
      }}
      onSubmit={(values, { setSubmitting }) => {
        setTimeout(() => {
          alert(JSON.stringify(values, null, 2));
          setSubmitting(false);
        }, 400);
      }}
    >
      {({ isSubmitting }) => (
        <Form>
          <Field type="email" name="email" />
          <ErrorMessage name="email" component="div" />
          
          <Field type="password" name="password" />
          <ErrorMessage name="password" component="div" />
          
          <button type="submit" disabled={isSubmitting}>
            Submit
          </button>
        </Form>
      )}
    </Formik>
  );
}
```

**Best Practices:**
- Use controlled components for most cases
- Validate on both client and server
- Provide clear error messages
- Consider using form libraries for complex forms
- Handle loading states during submission""",
            "tags": ["react", "forms", "validation", "controlled-components"],
            "difficulty": "intermediate",
            "topic": "react_forms",
            "programming_concept": "form_handling",
            "code_examples": [
                "const [formData, setFormData] = useState({})",
                "onChange={handleChange}",
                "onSubmit={handleSubmit}",
                "value={formData.email}"
            ]
        },
        
        # Programming Concepts
        {
            "id": "so_concept_1",
            "question": "What is the difference between synchronous and asynchronous programming?",
            "answer": """Understanding synchronous vs asynchronous programming is crucial for modern development:

**Synchronous Programming:**
- Code executes line by line, in order
- Each operation blocks until it completes
- Simple to understand and debug
- Can cause performance issues with slow operations

**Asynchronous Programming:**
- Code doesn't wait for slow operations to complete
- Non-blocking execution
- Better performance and user experience
- More complex to understand and debug

**Synchronous Example (Python):**
```python
import time

def fetch_data():
    print("Fetching data...")
    time.sleep(2)  # Simulate slow operation
    return "Data received"

def process_data():
    print("Processing data...")
    time.sleep(1)
    return "Data processed"

# Synchronous execution
data = fetch_data()  # Waits 2 seconds
result = process_data()  # Waits 1 second
print(f"Total time: 3 seconds")
```

**Asynchronous Example (Python with asyncio):**
```python
import asyncio
import time

async def fetch_data():
    print("Fetching data...")
    await asyncio.sleep(2)  # Non-blocking sleep
    return "Data received"

async def process_data():
    print("Processing data...")
    await asyncio.sleep(1)
    return "Data processed"

# Asynchronous execution
async def main():
    data = await fetch_data()  # Waits 2 seconds
    result = await process_data()  # Waits 1 second
    print(f"Total time: 3 seconds")

# Or run concurrently
async def main_concurrent():
    data, result = await asyncio.gather(
        fetch_data(),
        process_data()
    )
    print(f"Total time: 2 seconds (concurrent)")

asyncio.run(main_concurrent())
```

**JavaScript Examples:**

**Synchronous:**
```javascript
function fetchData() {
    console.log("Fetching data...");
    // Simulate slow operation
    const start = Date.now();
    while (Date.now() - start < 2000) {}
    return "Data received";
}

function processData() {
    console.log("Processing data...");
    const start = Date.now();
    while (Date.now() - start < 1000) {}
    return "Data processed";
}

// Synchronous execution
const data = fetchData();  // Blocks for 2 seconds
const result = processData();  // Blocks for 1 second
console.log("Total time: 3 seconds");
```

**Asynchronous:**
```javascript
async function fetchData() {
    console.log("Fetching data...");
    await new Promise(resolve => setTimeout(resolve, 2000));
    return "Data received";
}

async function processData() {
    console.log("Processing data...");
    await new Promise(resolve => setTimeout(resolve, 1000));
    return "Data processed";
}

// Asynchronous execution
async function main() {
    const data = await fetchData();  // Waits 2 seconds
    const result = await processData();  // Waits 1 second
    console.log("Total time: 3 seconds");
}

// Or run concurrently
async function mainConcurrent() {
    const [data, result] = await Promise.all([
        fetchData(),
        processData()
    ]);
    console.log("Total time: 2 seconds (concurrent)");
}

mainConcurrent();
```

**When to use which:**
- **Synchronous**: Simple operations, file I/O, calculations
- **Asynchronous**: Network requests, database operations, user interactions
- **Modern apps**: Mostly asynchronous for better performance""",
            "tags": ["programming", "async", "sync", "concepts"],
            "difficulty": "intermediate",
            "topic": "programming_concepts",
            "programming_concept": "async_programming",
            "code_examples": [
                "await fetchData()",
                "Promise.all([fetchData(), processData()])",
                "async function main() {}",
                "setTimeout(() => {}, 1000)"
            ]
        },
        
        {
            "id": "so_concept_2",
            "question": "What are design patterns and why are they important?",
            "answer": """Design patterns are reusable solutions to common problems in software design. They provide a template for solving recurring issues in a consistent way.

**Why Design Patterns Matter:**
- **Reusability**: Proven solutions to common problems
- **Communication**: Shared vocabulary among developers
- **Best Practices**: Encapsulate expert knowledge
- **Maintainability**: Easier to understand and modify code
- **Scalability**: Help structure large applications

**Common Design Patterns:**

**1. Singleton Pattern:**
Ensures a class has only one instance and provides global access to it.

```python
class DatabaseConnection:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.connection = "Database connected"
            self.initialized = True

# Usage
db1 = DatabaseConnection()
db2 = DatabaseConnection()
print(db1 is db2)  # True - same instance
```

**2. Observer Pattern:**
Defines a one-to-many dependency between objects so that when one object changes state, all dependents are notified.

```python
class Subject:
    def __init__(self):
        self._observers = []
        self._state = None
    
    def attach(self, observer):
        self._observers.append(observer)
    
    def detach(self, observer):
        self._observers.remove(observer)
    
    def notify(self):
        for observer in self._observers:
            observer.update(self)
    
    def set_state(self, state):
        self._state = state
        self.notify()

class Observer:
    def update(self, subject):
        print(f"Observer updated with state: {subject._state}")

# Usage
subject = Subject()
observer1 = Observer()
observer2 = Observer()

subject.attach(observer1)
subject.attach(observer2)
subject.set_state("New state")  # Both observers notified
```

**3. Factory Pattern:**
Creates objects without specifying their exact class.

```python
class Animal:
    def speak(self):
        pass

class Dog(Animal):
    def speak(self):
        return "Woof!"

class Cat(Animal):
    def speak(self):
        return "Meow!"

class AnimalFactory:
    @staticmethod
    def create_animal(animal_type):
        if animal_type == "dog":
            return Dog()
        elif animal_type == "cat":
            return Cat()
        else:
            raise ValueError(f"Unknown animal type: {animal_type}")

# Usage
factory = AnimalFactory()
dog = factory.create_animal("dog")
cat = factory.create_animal("cat")
print(dog.speak())  # Woof!
print(cat.speak())  # Meow!
```

**4. Strategy Pattern:**
Defines a family of algorithms, encapsulates each one, and makes them interchangeable.

```python
class PaymentStrategy:
    def pay(self, amount):
        pass

class CreditCardPayment(PaymentStrategy):
    def pay(self, amount):
        return f"Paid ${amount} with Credit Card"

class PayPalPayment(PaymentStrategy):
    def pay(self, amount):
        return f"Paid ${amount} with PayPal"

class PaymentProcessor:
    def __init__(self, strategy):
        self.strategy = strategy
    
    def process_payment(self, amount):
        return self.strategy.pay(amount)

# Usage
processor = PaymentProcessor(CreditCardPayment())
result = processor.process_payment(100)
print(result)  # Paid $100 with Credit Card
```

**Benefits of Using Design Patterns:**
- **Code Reusability**: Don't reinvent the wheel
- **Maintainability**: Easier to modify and extend
- **Team Communication**: Shared understanding
- **Best Practices**: Proven solutions
- **Scalability**: Structure for growth

**When to Use Patterns:**
- **Don't overuse**: Not every problem needs a pattern
- **Recognize common problems**: Look for recurring issues
- **Start simple**: Add patterns when complexity grows
- **Team consensus**: Ensure everyone understands the patterns used""",
            "tags": ["design-patterns", "software-architecture", "best-practices"],
            "difficulty": "advanced",
            "topic": "software_design",
            "programming_concept": "architecture",
            "code_examples": [
                "class Singleton:",
                "def __new__(cls):",
                "class Observer:",
                "class Factory:"
            ]
        }
    ]
    
    # Save dataset
    output_path = os.path.join(os.path.dirname(__file__), 'app', 'data', 'stackoverflow_qa.json')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(qa_pairs, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Stack Overflow Q&A saved to: {output_path}")
    print(f"📊 Total Q&A pairs: {len(qa_pairs)}")
    
    return qa_pairs

def create_stackoverflow_service():
    """Create a service class for Stack Overflow Q&A."""
    
    service_code = '''
"""
Stack Overflow Q&A Service
Provides access to programming Q&A pairs for concept explanations
"""

import json
import os
import random
from typing import List, Dict, Optional

class StackOverflowService:
    def __init__(self):
        self.dataset_path = os.path.join(os.path.dirname(__file__), 'data', 'stackoverflow_qa.json')
        self.qa_pairs = self._load_qa_pairs()
    
    def _load_qa_pairs(self) -> List[Dict]:
        """Load Q&A pairs from JSON file."""
        try:
            with open(self.dataset_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print("⚠️  Stack Overflow Q&A dataset not found. Run create_stackoverflow_dataset.py first.")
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
        """Get Q&A pairs by topic."""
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

# Create global instance
stackoverflow_service = StackOverflowService()
'''
    
    # Save service file
    service_path = os.path.join(os.path.dirname(__file__), 'app', 'services', 'stackoverflow_service.py')
    os.makedirs(os.path.dirname(service_path), exist_ok=True)
    
    with open(service_path, 'w', encoding='utf-8') as f:
        f.write(service_code)
    
    print(f"\n🔧 Stack Overflow service created: {service_path}")

def main():
    """Run the complete Stack Overflow Q&A integration."""
    
    print("📚 Stack Overflow Q&A Dataset Creation")
    print("=" * 60)
    
    # Create dataset
    qa_pairs = create_stackoverflow_dataset()
    
    # Create service
    create_stackoverflow_service()
    
    if qa_pairs:
        print("\n🎯 Summary:")
        print(f"✅ Created {len(qa_pairs)} Q&A pairs")
        print("✅ Created Stack Overflow service")
        print("✅ Ready for integration with your AI tutor")
        
        print("\n📋 Usage Examples:")
        print("""
# In your tutor service:
from app.services.stackoverflow_service import stackoverflow_service

# Get a random Q&A pair
qa = stackoverflow_service.get_random_qa()

# Get Q&A by topic
python_qa = stackoverflow_service.get_qa_by_topic("python_basics")

# Search for specific concepts
qa = stackoverflow_service.search_qa("useState")

# Get explanation for concept
explanation = stackoverflow_service.get_explanation_for_concept("data_structures")
        """)
        
        print("\n🚀 Next Steps:")
        print("1. Test the service with your AI tutor")
        print("2. Use Q&A pairs for concept explanations")
        print("3. Integrate with your programming Q&A")
        print("4. Add more Q&A pairs over time")
    
    else:
        print("\n❌ Failed to create Stack Overflow Q&A dataset")

if __name__ == "__main__":
    main()
