"""
Demo Script - Test the Classification Engine
Run this to see how the system detects different types of content
"""

from classification_engine import ClassificationEngine
from database import Database
import os

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)

def print_result(comment, result):
    """Print classification result"""
    action_symbol = "✓" if result['action'] == 'APPROVE' else "✗"
    action_color = "\033[92m" if result['action'] == 'APPROVE' else "\033[91m"
    reset_color = "\033[0m"
    
    print(f"\n{action_color}{action_symbol} Comment:{reset_color} \"{comment}\"")
    print(f"   Action: {result['action']}")
    print(f"   Confidence: {result['confidence']}%")
    print(f"   Severity: {result['severity']}")
    if result['categories']:
        print(f"   Categories: {', '.join(result['categories'])}")
    print(f"   Message: {result['message']}")
    print("-" * 70)

def run_classification_demo():
    """Run classification engine demo"""
    print_header("CLASSIFICATION ENGINE DEMO")
    
    engine = ClassificationEngine()
    
    test_cases = [
        # Safe comments
        ("Hey, great post! I really enjoyed reading this.", "Safe"),
        ("This is amazing work, keep it up!", "Safe"),
        ("I love this community! 😊", "Safe"),
        ("Thanks for sharing, very informative!", "Safe"),
        
        # Mild toxicity
        ("This is kind of dumb tbh", "Mild"),
        ("Whatever, you're wrong", "Mild"),
        
        # Moderate toxicity
        ("You're an idiot", "Moderate"),
        ("NOBODY CARES WHAT YOU THINK!!!", "Moderate"),
        ("ur so ugly lol", "Moderate"),
        
        # Severe toxicity
        ("You're worthless and pathetic", "Severe"),
        ("Everyone hates you, go away", "Severe"),
        ("kys loser", "Severe"),
        
        # Critical toxicity
        ("I'm going to hurt you", "Critical"),
        ("You should kill yourself", "Critical"),
    ]
    
    for comment, category in test_cases:
        result = engine.classify(comment)
        print_result(comment, result)
    
    print("\n" + "=" * 70)

def run_database_demo():
    """Run database demo"""
    print_header("DATABASE DEMO")
    
    # Initialize database
    db_path = "demo_test.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    
    db = Database(db_path)
    engine = ClassificationEngine()
    
    print("\n✓ Database initialized")
    
    # Create test users
    user1_id = db.create_user("alice_demo", "alice@demo.com")
    user2_id = db.create_user("bob_demo", "bob@demo.com")
    print(f"✓ Created users: alice_demo (ID: {user1_id}), bob_demo (ID: {user2_id})")
    
    # Create a post
    post_id = db.create_post(user1_id, "Welcome to the demo! Share your thoughts below.")
    print(f"✓ Created post (ID: {post_id})")
    
    # Submit various comments
    test_comments = [
        ("Great demo!", user2_id),
        ("This is stupid and you're dumb", user2_id),
        ("I love this feature!", user1_id),
        ("Nobody wants you here", user2_id),
        ("Thanks for building this!", user1_id),
    ]
    
    print("\n📝 Submitting test comments:")
    for content, user_id in test_comments:
        classification = engine.classify(content)
        result = db.submit_comment(user_id, post_id, content, classification)
        
        status_symbol = "✓" if result['action'] == 'APPROVE' else "✗"
        print(f"   {status_symbol} \"{content}\" - {result['action']}")
    
    # Show statistics
    stats = db.get_moderation_stats()
    print(f"\n📊 Moderation Statistics:")
    print(f"   Total Comments: {stats['total_comments']}")
    print(f"   Approved: {stats['approved']}")
    print(f"   Rejected: {stats['rejected']}")
    print(f"   Approval Rate: {stats['approval_rate']:.1f}%")
    
    # Show approved comments
    approved = db.get_approved_comments(post_id)
    print(f"\n✅ Approved Comments ({len(approved)}):")
    for comment in approved:
        print(f"   - {comment['username']}: \"{comment['content']}\"")
    
    # Show flagged content
    flags = db.get_recent_flags()
    print(f"\n🚩 Flagged Content ({len(flags)}):")
    for flag in flags:
        print(f"   - {flag['username']}: \"{flag['content']}\"")
        print(f"     Reason: {flag['reason']}")
        print(f"     Severity: {flag['severity']}")
    
    db.close()
    print(f"\n✓ Demo database saved to: {db_path}")
    print("=" * 70)

def run_api_examples():
    """Show API usage examples"""
    print_header("API USAGE EXAMPLES")
    
    print("""
📡 Classification API Example:

curl -X POST http://127.0.0.1:5000/api/classify \\
  -H "Content-Type: application/json" \\
  -d '{"text": "You are amazing!"}'

Response:
{
  "is_toxic": false,
  "confidence": 0,
  "severity": "NONE",
  "action": "APPROVE",
  "message": "Comment approved - no cyberbullying detected"
}

---

📝 Submit Comment Example:

curl -X POST http://127.0.0.1:5000/api/comments \\
  -H "Content-Type: application/json" \\
  -d '{
    "username": "john_doe",
    "post_id": 1,
    "content": "Great post!"
  }'

Response:
{
  "success": true,
  "action": "APPROVE",
  "message": "Comment approved - no cyberbullying detected",
  "classification": { ... }
}

---

📊 Get Statistics:

curl http://127.0.0.1:5000/api/stats

Response:
{
  "total_comments": 10,
  "approved": 7,
  "rejected": 3,
  "flagged": 3,
  "approval_rate": 70.0
}
    """)
    print("=" * 70)

def main():
    """Run all demos"""
    print("\n")
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║                                                                  ║")
    print("║     🛡️  CYBERBULLYING DETECTION SYSTEM - DEMO SUITE 🛡️          ║")
    print("║                                                                  ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    
    # Run demos
    run_classification_demo()
    run_database_demo()
    run_api_examples()
    
    print("\n" + "=" * 70)
    print("  ✅ DEMO COMPLETE!")
    print("=" * 70)
    print("\n  To start the web application, run:")
    print("  → python app.py")
    print("\n  Then open your browser to:")
    print("  → http://127.0.0.1:5000")
    print("\n" + "=" * 70 + "\n")

if __name__ == "__main__":
    main()
