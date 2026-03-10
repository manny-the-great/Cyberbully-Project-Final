# 🚀 Quick Start Guide

## Getting Started in 3 Steps

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Demo (Optional)
See the system in action with test cases:
```bash
python demo.py
```

### Step 3: Start the Application
```bash
python app.py
```

Then open your browser to: **http://127.0.0.1:5000**

---

## What You'll See

### Main Interface
- **Header** with real-time statistics (approved/rejected/safe rate)
- **Post Composer** to create new posts
- **Community Feed** showing all posts and comments

### How to Test

1. **Try posting safe content:**
   - "Great community! Love being here 😊"
   - "This is really helpful, thanks for sharing!"

2. **Try posting toxic content:**
   - "You're stupid and worthless"
   - "Nobody likes you, go away"
   - "kys loser"

### What Happens

**Safe Content (Green ✓)**
- Comment is approved
- Posted to the feed
- Visible to everyone

**Toxic Content (Red ✗)**
- Comment is blocked
- Modal shows why it was rejected
- Not visible to others
- Logged in database

---

## Understanding the Results

When you post a comment, you'll see:

- **Confidence**: How sure the system is (0-100%)
- **Severity**: NONE, LOW, MEDIUM, HIGH, or CRITICAL
- **Categories**: What issues were detected (hate speech, harassment, etc.)
- **Action**: APPROVE or REJECT

---

## API Testing

### Test Classification
```bash
curl -X POST http://127.0.0.1:5000/api/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "You are amazing!"}'
```

### Get Statistics
```bash
curl http://127.0.0.1:5000/api/stats
```

### Get All Posts
```bash
curl http://127.0.0.1:5000/api/posts
```

---

## Troubleshooting

**Port already in use:**
```bash
# Kill the process using port 5000
lsof -ti:5000 | xargs kill -9
# Or change the port in app.py (last line)
```

**Database locked:**
```bash
# Remove the database and restart
rm cyberbullying_system.db
python app.py
```

**Missing dependencies:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Next Steps

1. ✅ Test with various comments
2. ✅ Check the statistics dashboard
3. ✅ Review the API endpoints
4. ✅ Customize toxic patterns (see README.md)
5. ✅ Integrate into your own application

---

**Need help?** Check the full documentation in `README.md`
