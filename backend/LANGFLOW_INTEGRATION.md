# Langflow Integration for Programming Q&A

This document describes the Langflow integration for AI-powered programming assistance in your learning app.

## Overview

Langflow has been integrated to provide intelligent programming Q&A capabilities, allowing users to:
- Ask programming questions and get AI-generated responses
- Get code reviews and suggestions for improvement
- Learn programming concepts with detailed explanations
- Receive debugging help and best practices guidance

## Architecture

### Backend Components

1. **ProgrammingQAService** (`app/services/programming_qa_service.py`)
   - Core service handling AI interactions
   - Integrates with OpenAI's GPT models
   - Provides three main functions:
     - `ask_programming_question()` - General programming questions
     - `get_programming_suggestions()` - Code review and suggestions
     - `explain_concept()` - Programming concept explanations

2. **API Endpoints** (`app/api/v1/endpoints/programming_qa.py`)
   - `/api/v1/programming-qa/ask` - Ask programming questions
   - `/api/v1/programming-qa/review-code` - Code review requests
   - `/api/v1/programming-qa/explain-concept` - Concept explanations
   - `/api/v1/programming-qa/health` - Service health check

3. **Langflow Workflow** (`langflow_workflows/programming_qa_flow.json`)
   - Visual workflow configuration for the programming assistant
   - Defines the flow from user input to AI response
   - Configurable system prompts and model parameters

### Frontend Components

1. **Programming Q&A Tab** (`app/(tabs)/programming-qa.tsx`)
   - React Native interface for interacting with the AI
   - Quick action buttons for common tasks
   - Real-time chat interface with typing indicators
   - Suggestion chips for follow-up questions

## Features

### 🤖 AI-Powered Responses
- Intelligent programming question answering
- Context-aware responses based on user's programming level
- Code examples and explanations

### 🔍 Code Review
- Automated code analysis and suggestions
- Best practices recommendations
- Performance optimization tips
- Security considerations

### 📚 Concept Explanation
- Detailed explanations of programming concepts
- Code examples and use cases
- Related concepts and learning paths
- Practice exercises and challenges

### 💡 Smart Suggestions
- Follow-up question suggestions
- Related topic recommendations
- Quick action buttons for common tasks

## API Usage

### Ask Programming Question
```bash
POST /api/v1/programming-qa/ask
Content-Type: application/json
Authorization: Bearer <token>

{
  "question": "What is the difference between let and const in JavaScript?",
  "context": "I'm learning JavaScript basics"
}
```

### Code Review
```bash
POST /api/v1/programming-qa/review-code
Content-Type: application/json
Authorization: Bearer <token>

{
  "code_snippet": "function add(a, b) { return a + b; }",
  "language": "javascript"
}
```

### Explain Concept
```bash
POST /api/v1/programming-qa/explain-concept
Content-Type: application/json
Authorization: Bearer <token>

{
  "concept": "recursion",
  "language": "javascript"
}
```

## Configuration

### Environment Variables
```bash
OPENAI_API_KEY=your_openai_api_key_here
```

### Langflow Configuration
The Langflow workflow is configured in `langflow_workflows/programming_qa_flow.json` and includes:
- Input node for user questions
- System prompt configuration
- OpenAI model settings
- Output formatting

## Testing

Run the test script to verify the integration:
```bash
cd backend
python test_programming_qa.py
```

This will test:
- Basic programming questions
- Code review functionality
- Concept explanations

## Usage in Frontend

The Programming Q&A tab provides:
1. **Quick Actions**: Pre-defined buttons for common tasks
2. **Chat Interface**: Real-time conversation with the AI
3. **Suggestion Chips**: Follow-up question recommendations
4. **Typing Indicators**: Visual feedback during AI processing

## Error Handling

The service includes comprehensive error handling:
- API connection failures
- Authentication errors
- Rate limiting
- Invalid input validation
- Graceful fallbacks

## Performance Considerations

- Async/await for non-blocking operations
- Request timeout handling
- Response caching (can be implemented)
- Rate limiting for API calls

## Future Enhancements

1. **Custom Workflows**: Create specialized workflows for different programming languages
2. **Learning Paths**: Track user progress and suggest personalized learning paths
3. **Code Execution**: Integrate code execution capabilities
4. **Collaborative Features**: Share code snippets and solutions
5. **Advanced Analytics**: Track learning patterns and effectiveness

## Troubleshooting

### Common Issues

1. **API Key Not Set**
   - Ensure `OPENAI_API_KEY` is set in environment variables
   - Check the service health endpoint

2. **Connection Errors**
   - Verify backend server is running
   - Check network connectivity
   - Ensure proper CORS configuration

3. **Authentication Issues**
   - Verify user token is valid
   - Check authentication middleware

### Debug Mode

Enable debug logging by setting:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Support

For issues or questions about the Langflow integration:
1. Check the service health endpoint
2. Review the application logs
3. Test with the provided test script
4. Verify environment configuration
