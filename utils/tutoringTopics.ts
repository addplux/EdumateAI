/**
 * Tutoring Topics Structure
 * Organized by difficulty levels with sub-topics for AI tutoring
 */

export type DifficultyLevel = 'beginner' | 'intermediate' | 'advanced';

export interface Subtopic {
  id: string;
  title: string;
  description: string;
  icon: string;
  prompt: string;
  estimatedTime: string;
  prerequisites?: string[];
}

export interface TopicCategory {
  id: string;
  title: string;
  description: string;
  icon: string;
  color: string;
  subtopics: Subtopic[];
}

export interface DifficultyLevelData {
  level: DifficultyLevel;
  title: string;
  description: string;
  color: string;
  icon: string;
  categories: TopicCategory[];
}

export const tutoringTopics: DifficultyLevelData[] = [
  {
    level: 'beginner',
    title: 'Beginner',
    description: 'Perfect for those just starting their coding journey',
    color: '#4ecdc4',
    icon: '🌱',
    categories: [
      {
        id: 'python-basics',
        title: 'Python Basics',
        description: 'Learn the fundamentals of Python programming',
        icon: '🐍',
        color: '#3776ab',
        subtopics: [
          {
            id: 'variables',
            title: 'Variables & Data Types',
            description: 'Understanding variables, strings, numbers, and booleans',
            icon: '📝',
            prompt: 'Teach me about Python variables and data types. Explain how to declare variables, different data types (strings, integers, floats, booleans), and type conversion.',
            estimatedTime: '15 min',
          },
          {
            id: 'operators',
            title: 'Operators & Expressions',
            description: 'Mathematical and logical operators in Python',
            icon: '🔢',
            prompt: 'Explain Python operators including arithmetic, comparison, logical, and assignment operators. Show examples of expressions and operator precedence.',
            estimatedTime: '20 min',
          },
          {
            id: 'control-flow',
            title: 'Control Flow',
            description: 'If statements, loops, and conditionals',
            icon: '🔄',
            prompt: 'Teach me Python control flow: if-else statements, for loops, while loops, break and continue statements. Include examples and best practices.',
            estimatedTime: '25 min',
          },
          {
            id: 'functions',
            title: 'Functions',
            description: 'Creating and using functions',
            icon: '⚙️',
            prompt: 'Explain Python functions: how to define functions, parameters, return values, default arguments, and function scope. Show practical examples.',
            estimatedTime: '30 min',
          },
          {
            id: 'lists-dicts',
            title: 'Lists & Dictionaries',
            description: 'Working with collections and data structures',
            icon: '📚',
            prompt: 'Teach me about Python lists and dictionaries. Cover creating, accessing, modifying, and common operations. Include list comprehensions and dictionary methods.',
            estimatedTime: '35 min',
          },
        ],
      },
      {
        id: 'react-basics',
        title: 'React Basics',
        description: 'Introduction to React and component-based development',
        icon: '⚛️',
        color: '#61dafb',
        subtopics: [
          {
            id: 'components',
            title: 'Components & JSX',
            description: 'Understanding React components and JSX syntax',
            icon: '🧩',
            prompt: 'Explain React components and JSX. Cover functional components, JSX syntax, props, and component composition. Show examples of creating and using components.',
            estimatedTime: '25 min',
          },
          {
            id: 'props',
            title: 'Props & State',
            description: 'Passing data with props and managing component state',
            icon: '📦',
            prompt: 'Teach me about React props and state. Explain how to pass props, use useState hook, update state, and the difference between props and state.',
            estimatedTime: '30 min',
          },
          {
            id: 'events',
            title: 'Event Handling',
            description: 'Handling user interactions and events',
            icon: '👆',
            prompt: 'Explain React event handling: onClick, onChange, form handling, event objects, and preventing default behavior. Include practical examples.',
            estimatedTime: '20 min',
          },
          {
            id: 'conditional',
            title: 'Conditional Rendering',
            description: 'Rendering content based on conditions',
            icon: '🔀',
            prompt: 'Teach me conditional rendering in React: using if statements, ternary operators, logical AND operator, and when to use each approach.',
            estimatedTime: '20 min',
          },
          {
            id: 'lists-keys',
            title: 'Lists & Keys',
            description: 'Rendering lists of data in React',
            icon: '📋',
            prompt: 'Explain how to render lists in React: using map(), keys, and best practices for rendering dynamic lists. Include examples with arrays of objects.',
            estimatedTime: '25 min',
          },
        ],
      },
      {
        id: 'javascript-basics',
        title: 'JavaScript Basics',
        description: 'Core JavaScript concepts and syntax',
        icon: '📜',
        color: '#f7df1e',
        subtopics: [
          {
            id: 'js-variables',
            title: 'Variables & Let/Const',
            description: 'Understanding var, let, and const',
            icon: '🔤',
            prompt: 'Explain JavaScript variables: var, let, const, hoisting, scope, and when to use each. Cover block scope, function scope, and temporal dead zone.',
            estimatedTime: '20 min',
          },
          {
            id: 'js-functions',
            title: 'Functions & Arrow Functions',
            description: 'Function declarations, expressions, and arrow functions',
            icon: '➡️',
            prompt: 'Teach me JavaScript functions: function declarations, function expressions, arrow functions, parameters, arguments, and this binding differences.',
            estimatedTime: '30 min',
          },
          {
            id: 'arrays',
            title: 'Arrays & Array Methods',
            description: 'Working with arrays and common array methods',
            icon: '🗂️',
            prompt: 'Explain JavaScript arrays: creating arrays, accessing elements, common methods (map, filter, reduce, forEach), and array destructuring.',
            estimatedTime: '35 min',
          },
          {
            id: 'objects',
            title: 'Objects & Object Methods',
            description: 'Working with objects and object methods',
            icon: '📦',
            prompt: 'Teach me JavaScript objects: object literals, accessing properties, methods, this keyword, object destructuring, and spread operator.',
            estimatedTime: '30 min',
          },
        ],
      },
    ],
  },
  {
    level: 'intermediate',
    title: 'Intermediate',
    description: 'Build on fundamentals with more advanced concepts',
    color: '#ffd93d',
    icon: '🚀',
    categories: [
      {
        id: 'python-intermediate',
        title: 'Python Intermediate',
        description: 'Advanced Python concepts and patterns',
        icon: '🐍',
        color: '#3776ab',
        subtopics: [
          {
            id: 'classes',
            title: 'Classes & OOP',
            description: 'Object-oriented programming in Python',
            icon: '🏗️',
            prompt: 'Explain Python classes and object-oriented programming: creating classes, instances, methods, inheritance, encapsulation, and polymorphism. Show practical examples.',
            estimatedTime: '45 min',
          },
          {
            id: 'decorators',
            title: 'Decorators & Generators',
            description: 'Advanced Python features',
            icon: '✨',
            prompt: 'Teach me Python decorators and generators. Explain how decorators work, creating custom decorators, generator functions, yield keyword, and when to use them.',
            estimatedTime: '40 min',
          },
          {
            id: 'modules',
            title: 'Modules & Packages',
            description: 'Organizing code with modules and packages',
            icon: '📦',
            prompt: 'Explain Python modules and packages: importing modules, creating packages, __init__.py, namespace packages, and best practices for code organization.',
            estimatedTime: '30 min',
          },
          {
            id: 'exceptions',
            title: 'Exception Handling',
            description: 'Error handling and exception management',
            icon: '⚠️',
            prompt: 'Teach me Python exception handling: try-except blocks, different exception types, raising exceptions, custom exceptions, and best practices for error handling.',
            estimatedTime: '35 min',
          },
          {
            id: 'file-io',
            title: 'File I/O & JSON',
            description: 'Reading and writing files',
            icon: '📁',
            prompt: 'Explain file operations in Python: reading files, writing files, file modes, context managers (with statement), and working with JSON data.',
            estimatedTime: '30 min',
          },
        ],
      },
      {
        id: 'react-intermediate',
        title: 'React Intermediate',
        description: 'Advanced React patterns and hooks',
        icon: '⚛️',
        color: '#61dafb',
        subtopics: [
          {
            id: 'hooks',
            title: 'React Hooks',
            description: 'useState, useEffect, and custom hooks',
            icon: '🪝',
            prompt: 'Teach me React hooks: useState, useEffect, useCallback, useMemo, useRef, and custom hooks. Explain when and how to use each hook with examples.',
            estimatedTime: '50 min',
          },
          {
            id: 'context',
            title: 'Context API',
            description: 'Managing global state with Context',
            icon: '🌐',
            prompt: 'Explain React Context API: creating context, Provider component, useContext hook, when to use context vs props, and avoiding prop drilling.',
            estimatedTime: '40 min',
          },
          {
            id: 'routing',
            title: 'Routing & Navigation',
            description: 'Building multi-page applications',
            icon: '🧭',
            prompt: 'Teach me React routing: React Router, routes, navigation, URL parameters, nested routes, and programmatic navigation. Include examples.',
            estimatedTime: '45 min',
          },
          {
            id: 'forms',
            title: 'Forms & Validation',
            description: 'Handling forms and user input validation',
            icon: '📝',
            prompt: 'Explain React forms: controlled components, form handling, validation, error messages, and form libraries. Show examples of login and registration forms.',
            estimatedTime: '40 min',
          },
          {
            id: 'api-calls',
            title: 'API Calls & Data Fetching',
            description: 'Fetching data from APIs',
            icon: '🌐',
            prompt: 'Teach me how to fetch data in React: fetch API, axios, useEffect for data fetching, loading states, error handling, and async/await patterns.',
            estimatedTime: '35 min',
          },
        ],
      },
      {
        id: 'backend-intermediate',
        title: 'Backend Development',
        description: 'Building APIs and server-side applications',
        icon: '🔧',
        color: '#4ecdc4',
        subtopics: [
          {
            id: 'fastapi',
            title: 'FastAPI Basics',
            description: 'Building REST APIs with FastAPI',
            icon: '⚡',
            prompt: 'Explain FastAPI: creating a FastAPI app, routes, request/response models, path parameters, query parameters, and testing APIs. Show examples.',
            estimatedTime: '45 min',
          },
          {
            id: 'database',
            title: 'Database Integration',
            description: 'Working with databases in Python',
            icon: '💾',
            prompt: 'Teach me database integration: SQLAlchemy ORM, database models, CRUD operations, relationships, migrations, and connecting to PostgreSQL/MySQL.',
            estimatedTime: '50 min',
          },
          {
            id: 'authentication',
            title: 'Authentication & Security',
            description: 'Implementing user authentication',
            icon: '🔐',
            prompt: 'Explain authentication: JWT tokens, password hashing, user registration, login, protected routes, and security best practices. Include examples.',
            estimatedTime: '50 min',
          },
        ],
      },
    ],
  },
  {
    level: 'advanced',
    title: 'Advanced',
    description: 'Master advanced concepts and best practices',
    color: '#ff6b6b',
    icon: '🎓',
    categories: [
      {
        id: 'python-advanced',
        title: 'Python Advanced',
        description: 'Advanced Python patterns and optimization',
        icon: '🐍',
        color: '#3776ab',
        subtopics: [
          {
            id: 'async',
            title: 'Async & Await',
            description: 'Asynchronous programming in Python',
            icon: '⚡',
            prompt: 'Explain Python async/await: coroutines, event loops, async functions, await keyword, asyncio library, and building async applications. Show practical examples.',
            estimatedTime: '60 min',
          },
          {
            id: 'design-patterns',
            title: 'Design Patterns',
            description: 'Common design patterns in Python',
            icon: '🎨',
            prompt: 'Teach me Python design patterns: Singleton, Factory, Observer, Strategy, and Decorator patterns. Explain when to use each pattern with examples.',
            estimatedTime: '55 min',
          },
          {
            id: 'testing',
            title: 'Testing & TDD',
            description: 'Writing tests and test-driven development',
            icon: '🧪',
            prompt: 'Explain testing in Python: unittest, pytest, writing test cases, fixtures, mocking, test-driven development, and best practices for testing.',
            estimatedTime: '50 min',
          },
          {
            id: 'performance',
            title: 'Performance Optimization',
            description: 'Optimizing Python code performance',
            icon: '⚡',
            prompt: 'Teach me Python performance optimization: profiling, caching, memory management, optimization techniques, and when to optimize.',
            estimatedTime: '45 min',
          },
        ],
      },
      {
        id: 'react-advanced',
        title: 'React Advanced',
        description: 'Advanced React patterns and optimization',
        icon: '⚛️',
        color: '#61dafb',
        subtopics: [
          {
            id: 'state-management',
            title: 'State Management',
            description: 'Redux, Zustand, and state management patterns',
            icon: '🗄️',
            prompt: 'Explain state management in React: Redux, Zustand, state management patterns, when to use global state, and best practices. Include examples.',
            estimatedTime: '60 min',
          },
          {
            id: 'performance-optimization',
            title: 'Performance Optimization',
            description: 'Optimizing React applications',
            icon: '⚡',
            prompt: 'Teach me React performance optimization: React.memo, useMemo, useCallback, code splitting, lazy loading, and performance best practices.',
            estimatedTime: '50 min',
          },
          {
            id: 'testing-react',
            title: 'Testing React',
            description: 'Testing React components and applications',
            icon: '🧪',
            prompt: 'Explain testing React: Jest, React Testing Library, testing components, user interactions, mocking, and test-driven development in React.',
            estimatedTime: '55 min',
          },
          {
            id: 'advanced-patterns',
            title: 'Advanced Patterns',
            description: 'Higher-order components, render props, and more',
            icon: '🎯',
            prompt: 'Teach me advanced React patterns: Higher-Order Components (HOCs), Render Props, Compound Components, and when to use each pattern.',
            estimatedTime: '50 min',
          },
        ],
      },
      {
        id: 'fullstack-advanced',
        title: 'Full-Stack Advanced',
        description: 'Building production-ready full-stack applications',
        icon: '🏗️',
        color: '#4ecdc4',
        subtopics: [
          {
            id: 'microservices',
            title: 'Microservices Architecture',
            description: 'Designing and building microservices',
            icon: '🔀',
            prompt: 'Explain microservices architecture: design principles, service communication, API gateways, deployment, and when to use microservices vs monoliths.',
            estimatedTime: '65 min',
          },
          {
            id: 'deployment',
            title: 'Deployment & DevOps',
            description: 'Deploying applications to production',
            icon: '🚀',
            prompt: 'Teach me deployment: Docker, containerization, CI/CD pipelines, cloud deployment (AWS, Heroku, Vercel), environment variables, and best practices.',
            estimatedTime: '60 min',
          },
          {
            id: 'scalability',
            title: 'Scalability & Optimization',
            description: 'Building scalable applications',
            icon: '📈',
            prompt: 'Explain scalability: database optimization, caching strategies, load balancing, horizontal scaling, and building applications that scale.',
            estimatedTime: '55 min',
          },
        ],
      },
    ],
  },
];

/**
 * Get topics by difficulty level
 */
export function getTopicsByDifficulty(level: DifficultyLevel): DifficultyLevelData | undefined {
  return tutoringTopics.find((topic) => topic.level === level);
}

/**
 * Get all subtopics for a category
 */
export function getSubtopicsByCategory(
  difficulty: DifficultyLevel,
  categoryId: string
): Subtopic[] | undefined {
  const difficultyData = getTopicsByDifficulty(difficulty);
  const category = difficultyData?.categories.find((cat) => cat.id === categoryId);
  return category?.subtopics;
}

/**
 * Get a specific subtopic
 */
export function getSubtopic(
  difficulty: DifficultyLevel,
  categoryId: string,
  subtopicId: string
): Subtopic | undefined {
  const subtopics = getSubtopicsByCategory(difficulty, categoryId);
  return subtopics?.find((subtopic) => subtopic.id === subtopicId);
}

