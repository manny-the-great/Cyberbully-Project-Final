"""
Database Module - Handles storage of comments, users, and moderation logs
Uses SQLite for simplicity (can be replaced with PostgreSQL/MySQL in production)
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional
import os


class Database:
    """
    Database handler for the cyberbullying detection system
    """
    
    def __init__(self, db_path: str = "cyberbullying_system.db"):
        self.db_path = db_path
        self.connection = None
        self.initialize_database()
    
    def get_connection(self):
        """Get or create database connection"""
        if self.connection is None:
            self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
        return self.connection
    
    def initialize_database(self):
        """Create all necessary tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active'
            )
        ''')
        
        # Posts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                post_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'visible',
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Comments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                comment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER,
                user_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                is_toxic BOOLEAN DEFAULT 0,
                toxicity_score REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (post_id) REFERENCES posts(post_id),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Moderation logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS moderation_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                comment_id INTEGER,
                user_id INTEGER,
                content TEXT NOT NULL,
                classification_result TEXT NOT NULL,
                action TEXT NOT NULL,
                severity TEXT,
                categories TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (comment_id) REFERENCES comments(comment_id),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Flagged content table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS flagged_content (
                flag_id INTEGER PRIMARY KEY AUTOINCREMENT,
                comment_id INTEGER,
                user_id INTEGER,
                reason TEXT NOT NULL,
                severity TEXT,
                flagged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reviewed BOOLEAN DEFAULT 0,
                FOREIGN KEY (comment_id) REFERENCES comments(comment_id),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        conn.commit()
        print("✓ Database initialized successfully")
    
    def create_user(self, username: str, email: str) -> Optional[int]:
        """Create a new user"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, email) VALUES (?, ?)",
                (username, email)
            )
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            print(f"User {username} already exists")
            return None
    
    def get_user(self, username: str) -> Optional[Dict]:
        """Get user by username"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def create_post(self, user_id: int, content: str) -> int:
        """Create a new post"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO posts (user_id, content, status) VALUES (?, ?, 'visible')",
            (user_id, content)
        )
        conn.commit()
        return cursor.lastrowid
    
    def get_posts(self, limit: int = 50) -> List[Dict]:
        """Get recent posts"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.*, u.username 
            FROM posts p
            JOIN users u ON p.user_id = u.user_id
            WHERE p.status = 'visible'
            ORDER BY p.created_at DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]
    
    def submit_comment(self, user_id: int, post_id: Optional[int], 
                      content: str, classification_result: Dict) -> Dict:
        """
        Submit a comment with classification result
        Returns: {comment_id, status, action}
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        is_toxic = classification_result['is_toxic']
        toxicity_score = classification_result['toxicity_score']
        action = classification_result['action']
        
        # Set status based on classification
        status = 'rejected' if is_toxic else 'approved'
        
        # Insert comment
        cursor.execute('''
            INSERT INTO comments 
            (post_id, user_id, content, status, is_toxic, toxicity_score)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (post_id, user_id, content, status, is_toxic, toxicity_score))
        
        comment_id = cursor.lastrowid
        
        # Log moderation action
        self.log_moderation(
            comment_id=comment_id,
            user_id=user_id,
            content=content,
            classification_result=classification_result
        )
        
        # If toxic, add to flagged content
        if is_toxic:
            self.flag_content(
                comment_id=comment_id,
                user_id=user_id,
                reason=classification_result['message'],
                severity=classification_result['severity']
            )
        
        conn.commit()
        
        return {
            'comment_id': comment_id,
            'status': status,
            'action': action,
            'message': classification_result['message']
        }
    
    def log_moderation(self, comment_id: int, user_id: int, 
                      content: str, classification_result: Dict):
        """Log moderation action"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO moderation_logs 
            (comment_id, user_id, content, classification_result, action, severity, categories)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            comment_id,
            user_id,
            content,
            json.dumps(classification_result),
            classification_result['action'],
            classification_result['severity'],
            json.dumps(classification_result['categories'])
        ))
        conn.commit()
    
    def flag_content(self, comment_id: int, user_id: int, 
                    reason: str, severity: str):
        """Flag toxic content"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO flagged_content (comment_id, user_id, reason, severity)
            VALUES (?, ?, ?, ?)
        ''', (comment_id, user_id, reason, severity))
        conn.commit()
    
    def get_approved_comments(self, post_id: Optional[int] = None, 
                             limit: int = 100) -> List[Dict]:
        """Get approved comments"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if post_id:
            cursor.execute('''
                SELECT c.*, u.username 
                FROM comments c
                JOIN users u ON c.user_id = u.user_id
                WHERE c.post_id = ? AND c.status = 'approved'
                ORDER BY c.created_at DESC
                LIMIT ?
            ''', (post_id, limit))
        else:
            cursor.execute('''
                SELECT c.*, u.username 
                FROM comments c
                JOIN users u ON c.user_id = u.user_id
                WHERE c.status = 'approved'
                ORDER BY c.created_at DESC
                LIMIT ?
            ''', (limit,))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def get_moderation_stats(self) -> Dict:
        """Get moderation statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total comments
        cursor.execute("SELECT COUNT(*) as total FROM comments")
        total = cursor.fetchone()['total']
        
        # Approved comments
        cursor.execute("SELECT COUNT(*) as approved FROM comments WHERE status = 'approved'")
        approved = cursor.fetchone()['approved']
        
        # Rejected comments
        cursor.execute("SELECT COUNT(*) as rejected FROM comments WHERE status = 'rejected'")
        rejected = cursor.fetchone()['rejected']
        
        # Flagged content
        cursor.execute("SELECT COUNT(*) as flagged FROM flagged_content")
        flagged = cursor.fetchone()['flagged']
        
        return {
            'total_comments': total,
            'approved': approved,
            'rejected': rejected,
            'flagged': flagged,
            'approval_rate': (approved / total * 100) if total > 0 else 0
        }
    
    def get_recent_flags(self, limit: int = 20) -> List[Dict]:
        """Get recently flagged content"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT f.*, c.content, u.username 
            FROM flagged_content f
            JOIN comments c ON f.comment_id = c.comment_id
            JOIN users u ON f.user_id = u.user_id
            ORDER BY f.flagged_at DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            self.connection = None


# Example usage
if __name__ == "__main__":
    db = Database()
    
    # Create test users
    user1_id = db.create_user("alice", "alice@example.com")
    user2_id = db.create_user("bob", "bob@example.com")
    
    print(f"Created users: Alice (ID: {user1_id}), Bob (ID: {user2_id})")
    
    # Create a test post
    if user1_id:
        post_id = db.create_post(user1_id, "Check out my new project!")
        print(f"Created post ID: {post_id}")
    
    # Get stats
    stats = db.get_moderation_stats()
    print(f"\nModeration Stats: {stats}")
