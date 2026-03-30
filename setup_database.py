#!/usr/bin/env python
"""
Database Setup & Maintenance Script
===================================
Single unified script to:
1. Initialize database (create tables)
2. Seed default data
3. Run migrations/schema updates
4. Rename legacy columns

Usage:
    python setup_database.py          # Full setup
    python setup_database.py --init   # Initialize only
    python setup_database.py --migrate # Migrate only
"""

import os
import sys
from dotenv import load_dotenv
from sqlalchemy import text
from app import app, db
from models import Community

# Load environment variables
load_dotenv()


def create_tables():
    """Create all database tables if they don't exist."""
    print("Creating all database tables...")
    with app.app_context():
        db.create_all()
    print("Tables created successfully!")


def seed_default_communities():
    """Seed default communities if database is empty."""
    with app.app_context():
        existing_subs = Community.query.first()
        if existing_subs:
            print("Communities already exist. Skipping seed data.")
            return False

        print("\nSeeding default communities...")
        default_communities = [
            ('announcements', 'Announcements', 'Official announcements.', '#FF4500'),
            ('general', 'General', 'General discussion about everything.', '#0079D3'),
            ('technology', 'Technology', 'The latest in tech news.', '#46D160'),
            ('askreddit', 'AskReddit', 'Ask the community anything!', '#FFB000'),
        ]

        for name, display_name, description, color in default_communities:
            sub = Community(
                name=name,
                display_name=display_name,
                description=description,
                banner_color=color
            )
            db.session.add(sub)
            print(f"  Created community: r/{name}")

        db.session.commit()
        print("Default communities created!")
        return True


def seed_default_users():
    """Seed some default users for quick testing (if missing)."""
    from models import User, UserInfo
    from werkzeug.security import generate_password_hash

    test_users = [
        ('AKKI', 'akki@example.com', 'AkkiTest123'),
        ('akshay', 'akshay@example.com', 'AkshayTest123'),
    ]

    with app.app_context():
        for username, email, password in test_users:
            existing = User.query.filter_by(username=username).first()
            if existing:
                print(f"User {username} already exists, skipping")
                continue

            u = User(username=username, email=email)
            u.password_hash = generate_password_hash(password)
            db.session.add(u)
            db.session.flush()  # get u.id

            ui = UserInfo(id=u.id, avatar_color='#0079D3')
            db.session.add(ui)
            db.session.commit()
            print(f"Created test user: {username} ({email})")

    print("Default test users seeded.")


def migrate_karma_to_upvotes():
    """Rename 'karma' column to 'upvotes' in user_info table (if it exists)."""
    print("\nRunning migrations...")
    
    with app.app_context():
        try:
            # Check if karma column exists
            result = db.session.execute(text("""
                SELECT COLUMN_NAME 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_NAME='user_info' AND COLUMN_NAME='karma'
            """))
            
            if result.fetchone():
                print("  Migrating: karma → upvotes...")
                db.session.execute(text(
                    "ALTER TABLE user_info CHANGE COLUMN karma upvotes INT DEFAULT 0"
                ))
                db.session.commit()
                print("  ✓ Column renamed: karma → upvotes")
                return True
            else:
                print("  ✓ Column 'upvotes' already exists or no migration needed")
                return True
        
        except Exception as e:
            print(f"  ⚠️  Migration skipped: {e}")
            return False


def full_setup():
    """Run complete database setup (tables + seed + migrations)."""
    print("=" * 60)
    print("DATABASE SETUP & INITIALIZATION")
    print("=" * 60)
    
    try:
        # Step 1: Create tables
        create_tables()
        
        # Step 2: Seed communities
        seed_default_communities()
        
        # Step 2.1: Seed local test users
        seed_default_users()

        print("\n" + "=" * 60)
        print("DATABASE SETUP COMPLETE!")
        print("=" * 60)
        print("\nYou can now:")
        print("  1. Register: http://localhost:5000/register")
        print("  2. Login: http://localhost:5000/login")
        print("  3. Create posts: http://localhost:5000/submit")
        print("\nDatabase: MySQL | Host: localhost | DB: readit_db")
        print("=" * 60)
        return True
    
    except Exception as e:
        print(f"\nERROR: {e}")
        return False


def init_only():
    """Initialize database only (without migrations)."""
    print("=" * 60)
    print("DATABASE INITIALIZATION ONLY")
    print("=" * 60)
    
    try:
        create_tables()
        seed_default_communities()
        print("\nInitialization complete!")
        return True
    except Exception as e:
        print(f"\nERROR: {e}")
        return False


def migrate_only():
    """Run migrations only (without full initialization)."""
    print("=" * 60)
    print("DATABASE MIGRATIONS ONLY")
    print("=" * 60)
    
    try:
        migrate_karma_to_upvotes()
        print("\n✅ Migrations complete!")
        return True
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False


if __name__ == '__main__':
    if len(sys.argv) > 1:
        if sys.argv[1] == '--init':
            init_only()
        elif sys.argv[1] == '--migrate':
            migrate_only()
        else:
            print(f"Unknown option: {sys.argv[1]}")
            print("Use: --init (initialize only) or --migrate (migrate only)")
            sys.exit(1)
    else:
        # Default: full setup
        full_setup()
