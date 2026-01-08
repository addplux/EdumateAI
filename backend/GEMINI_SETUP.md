# Gemini API Setup Guide

This guide shows how to set up Google's Gemini API for the Programming Q&A service.

## 🚀 Quick Setup

### 1. Get Your Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your API key

### 2. Configure Environment Variables

Create a `.env` file in the `backend` directory:

```bash
# Copy the example file
cp env.example .env
```

Edit the `.env` file and add your Gemini API key:

```bash
# Google Gemini Configuration
GEMINI_API_KEY=your_actual_gemini_api_key_here

# Other required variables
SUPABASE_URL=your_supabase_url
SUPABASE_ANON_KEY=your_supabase_anon_key
JWT_SECRET_KEY=your_jwt_secret_key
```

### 3. Run the Backend

```bash
cd backend
.\venv\Scripts\Activate.ps1
python main.py
```

## ✅ Benefits of Using Gemini

- **Free Tier**: Generous free usage limits
- **Fast Responses**: Quick response times
- **High Quality**: Excellent code understanding
- **Multilingual**: Supports multiple programming languages
- **No Rate Limits**: More generous than OpenAI's free tier

## 🔧 Configuration Options

The service uses `gemini-1.5-flash` by default, which is:
- Fast and efficient
- Good for general programming tasks
- Cost-effective

You can modify the model in `app/services/programming_qa_service.py`:

```python
# Change the model if needed
self.model = genai.GenerativeModel('gemini-1.5-pro')  # More capable but slower
```

## 🧪 Testing

Test the integration:

```bash
python test_programming_qa.py
```

## 📊 API Usage

The Programming Q&A service provides these endpoints:

- `POST /api/v1/programming-qa/ask` - Ask programming questions
- `POST /api/v1/programming-qa/review-code` - Code review
- `POST /api/v1/programming-qa/explain-concept` - Concept explanations
- `GET /api/v1/programming-qa/health` - Health check

## 🚨 Troubleshooting

### Common Issues

1. **"Gemini model not available"**
   - Check if `GEMINI_API_KEY` is set in your `.env` file
   - Verify the API key is correct

2. **"API key not found"**
   - Make sure the `.env` file is in the `backend` directory
   - Check that the environment variable name is correct

3. **Rate limiting**
   - Gemini has generous limits, but if you hit them, wait a moment and try again

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 💡 Tips

- Gemini works best with clear, specific prompts
- The service automatically handles context and conversation flow
- Code examples are formatted with proper syntax highlighting
- Responses include educational explanations, not just answers

## 🔄 Migration from OpenAI

If you were using OpenAI before:

1. Remove `OPENAI_API_KEY` from your `.env` file
2. Add `GEMINI_API_KEY` to your `.env` file
3. Restart the backend server
4. The API endpoints remain the same - no frontend changes needed!

## 📈 Performance

Gemini 1.5 Flash typically provides:
- Response time: 1-3 seconds
- High accuracy for programming questions
- Good code analysis and suggestions
- Educational explanations

The service is now ready to provide intelligent programming assistance using Google's Gemini AI!
