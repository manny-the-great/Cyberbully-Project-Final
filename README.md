# 🛡️ Automated Cyberbullying and Toxic Comment Detection System

An intelligent, real-time content moderation system that detects and filters cyberbullying, toxic comments, and inappropriate content in social media platforms.

## 📋 System Architecture

The system follows a multi-layered architecture as shown in the provided diagram:

```
User Interface ←→ Database ←→ Application Server
                      ↓
              Classification Engine
                   ↙     ↘
            Accept/Approved  Reject
                   ↓           ↓
            Visible to     Access Denied
               others        (Blocked)
```

### Components

1. **User Interface** - Social media-like web interface
2. **Classification Engine** - AI-powered toxicity detection
3. **Database** - SQLite database for storing comments, posts, and moderation logs
4. **Application Server** - Flask REST API backend

## 🚀 Features

### Core Features
- ✅ **Real-time Content Moderation** - Comments are analyzed instantly before posting
- ✅ **Multi-category Detection** - Detects hate speech, harassment, threats, profanity, sexual harassment, exclusion, and personal attacks
- ✅ **Severity Classification** - Rates content as CRITICAL, HIGH, MEDIUM, or LOW severity
- ✅ **Confidence Scoring** - Provides confidence percentage for each classification
- ✅ **Social Media Interface** - Clean, modern UI similar to popular social platforms
- ✅ **Moderation Dashboard** - View statistics on approved, rejected, and flagged content

### Advanced Detection
- Pattern matching with leetspeak normalization (e.g., "h3ll0" → "hello")
- Context-aware analysis (all caps, excessive punctuation, character flooding)
- Weighted scoring system for accurate classification
- Comprehensive keyword database across multiple toxic categories

## 📁 Project Structure

```
cyberbullying-detection/
├── app.py                      # Flask application server
├── classification_engine.py    # AI classification engine
├── database.py                 # Database handler
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── templates/
│   └── index.html             # Main UI
├── static/                    # Static assets (created automatically)
└── cyberbullying_system.db    # SQLite database (created on first run)
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation Steps

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**
   ```bash
   python app.py
   ```

3. **Access the System**
   Open your browser and navigate to:
   ```
   http://127.0.0.1:5000
   ```

## 🎯 How It Works

### 1. Text Preprocessing
- Normalizes text to lowercase
- Handles leetspeak substitutions (0→o, 1→i, 3→e, etc.)
- Removes URLs and excessive punctuation
- Preserves context for accurate analysis

### 2. Classification Process
```python
Input Text → Preprocessing → Pattern Matching → Context Analysis → 
Scoring → Severity Classification → APPROVE/REJECT Decision
```

### 3. Scoring System
Each toxic pattern has a weight:
- **Critical** (Threats): 15 points
- **High** (Hate Speech, Harassment): 10-12 points
- **Medium** (Profanity, Exclusion): 5-7 points
- **Context Indicators**: 1-2 points each

**Threshold**: 5 points triggers rejection

### 4. Real-time Filtering
When a user tries to post a comment:
1. Text is sent to Classification Engine
2. Engine analyzes and scores the content
3. If toxic (score ≥ 5): **REJECT** - User sees denial message
4. If safe (score < 5): **APPROVE** - Comment is posted
5. All actions are logged in the database

## 📊 API Endpoints

### GET Endpoints
- `GET /` - Main UI
- `GET /api/health` - System health check
- `GET /api/posts` - Retrieve all posts
- `GET /api/comments/<post_id>` - Get approved comments for a post
- `GET /api/stats` - Moderation statistics
- `GET /api/flags` - Recently flagged content

### POST Endpoints
- `POST /api/classify` - Classify text for toxicity
  ```json
  Request: { "text": "your comment here" }
  Response: {
    "is_toxic": false,
    "confidence": 0,
    "severity": "NONE",
    "action": "APPROVE",
    "message": "Comment approved"
  }
  ```

- `POST /api/posts` - Create a new post
  ```json
  Request: {
    "username": "john_doe",
    "content": "Post content"
  }
  ```

- `POST /api/comments` - Submit a comment (with real-time moderation)
  ```json
  Request: {
    "username": "jane_doe",
    "post_id": 1,
    "content": "Comment text"
  }
  Response: {
    "action": "APPROVE/REJECT",
    "message": "Result message",
    "classification": { ... }
  }
  ```

## 💾 Database Schema

### Tables
1. **users** - User accounts
2. **posts** - User posts
3. **comments** - User comments (approved/rejected)
4. **moderation_logs** - Complete moderation history
5. **flagged_content** - Toxic content reports

## 🧪 Testing the System

### Test Cases Included

Try posting these comments to see the system in action:

**✅ Safe Comments** (Will be approved)
- "Great post! I really enjoyed reading this."
- "This is amazing work, keep it up!"
- "Nice picture! Looking good 😊"

**❌ Toxic Comments** (Will be blocked)
- "You're so stupid and worthless"
- "I HATE YOU!!! Go away nobody wants you here!!!"
- "kys loser" (kill yourself)
- "ur ugly and fat lol"

### Testing via Command Line

You can also test the classification engine directly:

```bash
python classification_engine.py
```

This will run the built-in test cases and display results.

## 📈 Monitoring & Statistics

The system tracks:
- **Total Comments**: All submission attempts
- **Approved**: Safe comments posted successfully
- **Rejected**: Toxic comments blocked
- **Approval Rate**: Percentage of safe content
- **Flagged Content**: Detailed logs of blocked content

Access statistics via:
- UI Dashboard (top of the page)
- API endpoint: `GET /api/stats`

## 🔒 Security Features

1. **Input Sanitization** - All text is sanitized before storage
2. **SQL Injection Protection** - Parameterized queries
3. **Rate Limiting Ready** - Architecture supports rate limiting
4. **Audit Trail** - Complete logging of all moderation actions

## 🎨 Customization

### Adding New Toxic Patterns

Edit `classification_engine.py` and add to the `_initialize_patterns()` method:

```python
'your_category': {
    'keywords': ['word1', 'word2', 'phrase'],
    'severity': 'high',
    'weight': 10
}
```

### Adjusting Sensitivity

Modify the threshold in `classification_engine.py`:

```python
# Current threshold
is_toxic = total_score >= 5

# More strict (flags more content)
is_toxic = total_score >= 3

# More lenient (flags less content)
is_toxic = total_score >= 7
```

## 🚧 Future Enhancements

Potential improvements:
- [ ] Machine Learning model integration (BERT, RoBERTa)
- [ ] Multi-language support
- [ ] User reporting system
- [ ] Admin moderation dashboard
- [ ] Appeal system for false positives
- [ ] Real-time notifications
- [ ] Advanced analytics and reporting
- [ ] Image content moderation
- [ ] User reputation scoring

## 📝 License

This project is created for educational and research purposes.

## 🤝 Contributing

This is a demonstration system. For production use:
1. Replace rule-based classification with ML models
2. Add user authentication
3. Implement proper rate limiting
4. Use production-grade database (PostgreSQL)
5. Add comprehensive testing
6. Implement monitoring and alerting

## ⚠️ Important Notes

- This system uses rule-based detection. For production, consider ML-based approaches
- False positives may occur - always allow human review
- Regular updates to toxic pattern database are recommended
- Consider regional and cultural context in pattern detection
- Comply with local laws regarding content moderation

## 📞 Support

For issues or questions:
1. Check the API endpoint documentation
2. Review the classification logic in `classification_engine.py`
3. Examine database logs for debugging

---

**Built with ❤️ for a safer online community**
