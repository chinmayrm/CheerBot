# CheerBot Deployment Guide

## Environment Variables Setup

### Local Development (.env file)

1. **Copy .env.example to .env**
   ```bash
   copy .env.example .env
   ```

2. **Update .env with your values**
   ```
   OPENROUTER_API_KEY=sk-or-v1-your-actual-key-here
   SECRET_KEY=generate-a-long-random-string-here
   ```

### Required Environment Variables

1. **OPENROUTER_API_KEY**
   - Get your API key from https://openrouter.ai/
   - Format: `sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`
   - Local: Set in `.env` file
   - Production: Set in Render dashboard: Environment → Add Environment Variable

2. **SECRET_KEY**
   - Generate a secure random string (32+ characters)
   - Example: `your-super-secret-key-here-make-it-long-and-random`
   - Local: Set in `.env` file  
   - Production: Set in Render dashboard: Environment → Add Environment Variable

### Render.com Setup

1. **Connect Repository**
   - Connect your GitHub repo to Render
   - Select "Web Service"

2. **Build Settings**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`

3. **Environment Variables**
   - Go to Environment tab
   - Add both `OPENROUTER_API_KEY` and `SECRET_KEY`
   - Click "Save Changes"

## Troubleshooting 500 Errors

### Check Render Logs

1. Go to your Render dashboard
2. Click on your service
3. Go to "Logs" tab
4. Look for error messages

### Common Issues

1. **Missing Environment Variables**
   ```
   Error: OpenRouter API key not configured
   ```
   **Solution**: Add `OPENROUTER_API_KEY` in Render environment variables

2. **Invalid API Key**
   ```
   Error: 401 Unauthorized
   ```
   **Solution**: Check your OpenRouter API key is correct and has credits

3. **Database Issues**
   ```
   Error: unable to open database file
   ```
   **Solution**: Database files are automatically created on first run

### Testing Locally

1. Set environment variables:
   ```bash
   set OPENROUTER_API_KEY=your-api-key-here
   set SECRET_KEY=your-secret-key-here
   ```

2. Run the test script:
   ```bash
   python test_env.py
   ```

3. Run the app:
   ```bash
   python app.py
   ```

### Debug Mode

To get more detailed logs in production:

1. In Render environment variables:
   - Add `FLASK_ENV` = `development`
   - Add `FLASK_DEBUG` = `1`

2. Check logs for detailed error information

## Quick Checklist

- [ ] OpenRouter API key is set correctly
- [ ] SECRET_KEY is set and long enough
- [ ] requirements.txt includes all dependencies
- [ ] Render deployment completed successfully
- [ ] Environment variables saved in Render dashboard
- [ ] App logs show successful startup

## Support

If you continue having issues:

1. Check the Render logs for specific error messages
2. Verify your OpenRouter API key at https://openrouter.ai/
3. Test the environment variables using the test script
4. Make sure your OpenRouter account has sufficient credits