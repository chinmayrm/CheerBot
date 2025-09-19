# AI Chatbot with User Authentication

A sophisticated Flask-based AI chatbot application featuring multiple personalities, mood-based dynamic backgrounds, conversation memory, and user authentication.

## Features

### 🤖 AI Integration
- **OpenRouter API**: Powered by GPT-3.5-turbo through OpenRouter
- **Multiple Personalities**: Choose from different AI personalities (supportive, secretive, creative, analytical, sarcastic)
- **Context Awareness**: Maintains conversation context across messages

### 🎨 Dynamic UI
- **Mood-Based Backgrounds**: Background colors change based on message sentiment
- **Personality Themes**: Visual themes adapt to selected AI personality
- **Responsive Design**: Works seamlessly on desktop and mobile devices
- **Modern Interface**: Clean, intuitive chat interface with animations

### 💾 Memory System
- **Persistent Conversations**: User conversations are saved and remembered
- **User-Specific Memory**: Each user has their own conversation history
- **Context Building**: Previous messages inform AI responses
- **Memory Management**: Automatic cleanup to prevent excessive storage

### 🔐 User Authentication
- **Secure Registration/Login**: Username, email, and password authentication
- **Session Management**: Secure cookie-based sessions (7-day expiration)
- **Password Security**: PBKDF2 password hashing with salt
- **User Isolation**: Each user's data is completely separate

### 🗄️ Database
- **SQLite Database**: Lightweight, file-based database for users and sessions
- **User Management**: Store user credentials, registration dates, login history
- **Session Tracking**: Manage active sessions with expiration dates

## Installation

### Prerequisites
- Python 3.7+
- OpenRouter API Key ([Get one here](https://openrouter.ai/))

### Setup
1. **Clone/Download the project**
   ```bash
   git clone <repository-url>
   cd flask-chatbot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API Key**
   - Open `app.py`
   - Replace the `OPENROUTER_API_KEY` with your actual API key
   - Or set it as an environment variable: `export OPENROUTER_API_KEY="your-key-here"`

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the chatbot**
   - Open your browser to `http://localhost:5000`
   - Register a new account or use guest mode

## File Structure

```
flask-chatbot/
├── app.py                 # Main Flask application
├── auth.py               # Authentication system
├── requirements.txt      # Python dependencies
├── users.db             # SQLite database (created automatically)
├── templates/
│   ├── index.html       # Main chat interface
│   ├── login.html       # Login page
│   └── register.html    # Registration page
├── static/
│   └── style.css        # Styling and animations
└── conversation_memory_user_*.json  # User-specific memory files
```

## API Endpoints

### Authentication
- `GET /login` - Login page
- `GET /register` - Registration page  
- `POST /api/login` - User login
- `POST /api/register` - User registration
- `POST /api/logout` - User logout
- `GET /api/user` - Get current user info

### Chat
- `GET /` - Main chat interface
- `POST /chat` - Send message to AI
- `POST /clear_memory` - Clear conversation history
- `GET /health` - Health check endpoint

## Personalities

The chatbot includes 5 distinct personalities:

1. **Default - Supportive Friend** 🤗
   - Warm, encouraging, empathetic
   - Focus on emotional support and positivity

2. **Secretive - Mysterious Guide** 🤫
   - Cryptic, intriguing responses
   - Speaks in riddles and metaphors

3. **Creative - Artistic Soul** 🎨
   - Imaginative, expressive, artistic
   - Encourages creativity and self-expression

4. **Analytical - Logical Thinker** 🤔
   - Data-driven, logical, systematic
   - Provides structured analysis and solutions

5. **Sarcastic - Witty Companion** 😏
   - Humorous, sarcastic, playful
   - Uses wit and humor in responses

## Hosting Options

### Free Hosting Services

#### 1. **Render** (Recommended)
- **Pros**: Easy deployment, PostgreSQL support, automatic SSL
- **Cons**: Limited free tier (750 hours/month)
- **Setup**:
  1. Create account at [render.com](https://render.com)
  2. Connect GitHub repository
  3. Add environment variables
  4. Deploy with one click

#### 2. **Railway**
- **Pros**: Simple deployment, good free tier, database included
- **Cons**: Limited to $5 free credit monthly
- **Setup**:
  1. Visit [railway.app](https://railway.app)
  2. Deploy from GitHub
  3. Add environment variables
  4. Automatic deployment

#### 3. **Vercel** (Serverless)
- **Pros**: Excellent for frontend, global CDN
- **Cons**: Serverless limitations, database challenges
- **Note**: May require modifications for serverless deployment

#### 4. **Heroku** (Limited Free Tier)
- **Pros**: Popular platform, easy scaling
- **Cons**: Free tier discontinued, now paid only
- **Alternative**: Consider for paid deployment

### Deployment Preparation

#### For Render/Railway:
1. **Create Procfile**:
   ```
   web: gunicorn app:app
   ```

2. **Update requirements.txt**:
   ```
   Flask==2.3.3
   requests==2.31.0
   gunicorn==21.2.0
   Werkzeug==2.3.7
   ```

3. **Environment Variables**:
   - `OPENROUTER_API_KEY`: Your OpenRouter API key
   - `SECRET_KEY`: Change from default in production
   - `PORT`: Usually set automatically by hosting platform

4. **Database Migration**:
   - SQLite works for small deployments
   - Consider PostgreSQL for production (Render offers free PostgreSQL)

#### Production Considerations:
- Change `app.secret_key` to a secure random value
- Set `secure=True` for cookies in HTTPS environments
- Consider rate limiting for API endpoints
- Add logging for production monitoring
- Implement proper error handling

## Security Features

- **Password Hashing**: PBKDF2 with 100,000 iterations
- **Session Security**: HTTPOnly cookies, 7-day expiration
- **Input Validation**: Username/email validation, password requirements
- **SQL Injection Protection**: SQLite parameterized queries
- **User Isolation**: Complete separation of user data

## Troubleshooting

### Common Issues:

1. **API Key Error**
   - Verify OpenRouter API key is correct
   - Check API key has sufficient credits
   - Ensure proper environment variable setup

2. **Database Issues**
   - Delete `users.db` to reset database
   - Check file permissions in deployment directory
   - Verify SQLite is available in hosting environment

3. **Memory Files**
   - Clear `conversation_memory_*.json` files if corrupted
   - Check disk space for memory file storage
   - Verify file write permissions

4. **Authentication Problems**
   - Clear browser cookies
   - Check session expiration (7 days)
   - Verify database connection

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the [MIT License](LICENSE).

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the code comments
3. Create an issue in the repository
4. Contact the development team

---

**Happy Chatting!** 🚀