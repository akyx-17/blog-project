# Readit - A Comprehensive Reddit Clone Blog Platform

## Project Overview

**Readit** is a fully functional social news aggregation and discussion website built as a learning project. It allows users to create accounts, post content, vote on posts and comments, join communities (subreddits), and engage in discussions. The application is designed for demonstrating best practices in web development, security, and database design.

This project serves as a practical example of building a scalable web application using Python and modern web frameworks. It's suitable for demonstrating skills in backend development, database management, user authentication, and frontend integration.

## Key Features and Functionality

### 1. User Authentication and Management
- **Registration and Login**: Secure user registration with email validation and password hashing.
- **Password Reset**: Email-based password recovery system.
- **User Profiles**: Public profiles showing user activity, karma, and post history.
- **Admin Panel**: Administrative dashboard for managing users, posts, and site moderation.
- **Why**: Essential for any social platform to ensure user identity and security.

### 2. Content Creation and Management
- **Posts**: Support for text posts and link posts with titles, content, and metadata.
- **Draft System**: Save posts as drafts before publishing.
- **NSFW Flagging**: Mark content as not safe for work.
- **Slug-based URLs**: SEO-friendly URLs generated from post titles.
- **Why**: Core functionality for user-generated content platforms.

### 3. Community System
- **Community Creation**: Users can create and manage their own communities.
- **Membership**: Join/leave communities with subscription tracking.
- **Community-specific Posts**: Posts are categorized by community.
- **Why**: Organizes content into topics, improving discoverability and user engagement.

### 4. Voting and Scoring System
- **Upvote/Downvote**: Users can vote on posts and comments.
- **Dynamic Scoring**: Real-time score calculation (upvotes - downvotes).
- **Vote Tracking**: Prevents multiple votes per user per item.
- **Why**: Gamification element that promotes quality content and community moderation.

### 5. Hierarchical Comment System
- **Comments and Replies**: Nested comment threads with unlimited depth.
- **Comment Voting**: Separate voting on comments.
- **Threaded Discussions**: Maintains conversation flow.
- **Why**: Enables in-depth discussions and community interaction.

### 6. Search and Discovery
- **Full-text Search**: Search across posts, comments, and communities.
- **Tag/Flair System**: Categorize posts with custom tags.
- **Why**: Helps users find relevant content in a large platform.

### 7. Security and Safety
- **HTML Sanitization**: Prevents XSS attacks by cleaning user input.
- **CSRF Protection**: Secures forms against cross-site request forgery.
- **Password Hashing**: Uses secure hashing algorithms.
- **Why**: Critical for protecting users and maintaining platform integrity.

### 8. User Experience Enhancements
- **Responsive Design**: Works on desktop and mobile devices.
- **Dark Mode Toggle**: User preference for interface theme.
- **AJAX Interactions**: Smooth voting and commenting without page reloads.
- **Why**: Improves usability and modern web standards.

## Technologies Used and Rationale

### Backend Framework: Flask
- **What**: A lightweight WSGI web application framework in Python.
- **Why**: Chosen for its simplicity, flexibility, and minimal boilerplate. Flask allows rapid development while providing extensibility through extensions. It's ideal for projects where you want control over components without the overhead of full-stack frameworks like Django.
- **How**: Handles routing, request/response processing, session management, and integrates with other components.

### Database: SQLAlchemy with SQLite
- **What**: SQLAlchemy is an Object-Relational Mapping (ORM) library; SQLite is the relational database for development/lightweight deployments.
- **Why**: SQLAlchemy provides a high-level interface for database operations, reducing SQL boilerplate and preventing injection attacks. SQLite is chosen for development due to zero-configuration, file-based persistence, and ease of setup. The ORM approach makes the code more maintainable and database-agnostic (can switch to PostgreSQL/MySQL in production).
- **How**: Defines models as Python classes that map to database tables. Handles relationships, queries, and migrations.
- **Database Location**: `app.db` file in project root (auto-created on first run)

### Authentication: Flask-Login
- **What**: A Flask extension for user session management.
- **Why**: Provides secure user authentication without reinventing the wheel. Handles login/logout, session persistence, and user loading.
- **How**: Integrates with the User model to manage authenticated sessions across requests.

### Forms and Validation: Flask-WTF
- **What**: Flask integration for WTForms, a flexible forms validation library.
- **Why**: Ensures secure form handling with CSRF protection and client-side validation. Prevents common web vulnerabilities.
- **How**: Defines form classes with validation rules that are used in templates and processed in routes.

### Database Migrations: Flask-Migrate (Alembic)
- **What**: Handles database schema changes and versioning.
- **Why**: Essential for evolving database structure without data loss. Tracks changes and allows rollbacks.
- **How**: Generates migration scripts based on model changes and applies them to the database.

### Other Key Libraries
- **python-dotenv**: Loads environment variables from .env file.
  - **Why**: Keeps sensitive configuration (API keys, database credentials) out of source code.
- **python-slugify**: Converts text to URL-friendly slugs.
  - **Why**: Creates clean, SEO-friendly URLs from post titles.
- **cryptography**: Provides secure password hashing.
  - **Why**: Ensures passwords are stored securely using industry-standard algorithms.
- **email-validator**: Validates email addresses.
  - **Why**: Prevents invalid emails during registration.
- **gunicorn**: WSGI HTTP Server for production deployment.
  - **Why**: Serves the Flask app in production environments efficiently.

## Project Structure and Architecture

### Directory Layout
```
blog/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── models.py              # Database models
├── forms.py               # WTForms definitions
├── setup_database.py      # Database initialization script
├── sanitizer.py           # HTML sanitization utilities
├── logger_config.py       # Logging configuration
├── requirements.txt       # Python dependencies
├── migrations/            # Database migration files
├── static/                # Static assets (CSS, JS, images)
├── templates/             # Jinja2 templates
├── instance/              # Instance-specific data
└── logs/                  # Application logs
```

### Application Architecture
- **MVC Pattern**: Models (database), Views (templates), Controllers (routes in app.py)
- **Separation of Concerns**: Business logic in models, presentation in templates, routing in app.py
- **Modular Design**: Related functionality grouped in blueprints (though currently in single file)

## Database Schema and Design Decisions

### Core Tables

1. **users** - User authentication data
   - Stores login credentials with hashed passwords
   - Unique constraints on username and email

2. **user_info** - Extended user profile information
   - Separated for better normalization and flexibility
   - Includes karma calculation, admin status, avatar colors

3. **posts** - Main content storage
   - Supports different post types (text/link)
   - Includes voting scores and metadata

4. **votes** - Voting records
   - Many-to-many relationship between users and posts/comments
   - Enforces one vote per user per item

5. **comments** and **comment_replies** - Discussion system
   - Hierarchical structure for nested conversations
   - Separate tables for performance and clarity

6. **communities** and **community_members** - Community management
   - Users can create and join communities
   - Tracks memberships and community metadata

7. **tags** and **post_tags** - Content categorization
   - Flexible tagging system for posts
   - Many-to-many relationship for multiple tags per post

### Design Rationale
- **Normalization**: Reduces data redundancy and improves integrity
- **Relationships**: Properly modeled foreign keys and constraints
- **Indexing**: Strategic indexes on frequently queried columns (e.g., usernames, post slugs)
- **Scalability**: Schema designed to handle growth in users and content

## Python Dependencies

### Core Framework & Database
- **Flask** (3.0+) - Web framework
- **Flask-SQLAlchemy** (3.0+) - ORM with SQLAlchemy
- **Flask-Migrate** (4.0+) - Database migrations (Alembic)
- **Flask-Login** (0.6+) - User authentication & sessions
- **Flask-WTF** (1.1+) - Forms with CSRF protection

### Security & Validation
- **Werkzeug** (2.3+) - Password hashing utilities
- **python-slugify** (7.0+) - Generate URL slugs
- **email-validator** (2.0+) - Email validation
- **bleach** (6.0+) - HTML sanitization (XSS prevention)

### Utilities
- **python-dotenv** (1.0+) - Load .env environment variables
- **cryptography** (40.0+) - Cryptographic libraries

### Full requirements.txt
See `requirements.txt` file for complete list with pinned versions.

**Install all:**
```bash
pip install -r requirements.txt
```

---


- Python 3.8+
- Virtual Environment (venv)
- Git (optional)

### Step-by-Step Installation

1. **Navigate to Project Directory**
   ```bash
   cd Blog
   ```

2. **Create Virtual Environment** (if not already created)
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Linux/Mac
   source .venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**
   - Create a `.env` file in the root directory
   - Add the following variables:
     ```
     SECRET_KEY=your-secure-random-key-here
     MAIL_SERVER=smtp.gmail.com
     MAIL_PORT=587
     MAIL_USE_TLS=True
     MAIL_USERNAME=your-email@gmail.com
     MAIL_PASSWORD=your-app-password
     MAIL_DEFAULT_SENDER=noreply@readit.example.com
     FLASK_DEBUG=True
     FLASK_ENV=development
     ```

5. **Initialize Database**
   ```bash
   # Option 1: Using Python (recommended)
   python -c "from app import app; from models import db; from app import init_db; 
              app.app_context().push(); db.drop_all(); db.create_all(); init_db()"
   
   # Option 2: Using Flask CLI (if available)
   flask init-db
   ```

6. **Run the Application**
   ```bash
   python app.py
   ```
   Application will start on `http://127.0.0.1:5000`

7. **Access the Application**
   - Open http://127.0.0.1:5000 in your web browser
   - Register a new account or login with an existing account
   - Start creating posts and engaging with the community

### Database Details

**Current Setup:**
- Type: SQLite (file-based)
- Location: `app.db` in project root
- Auto-created on first run
- Best for: Development, testing, small-to-medium deployments

**To switch to PostgreSQL/MySQL (Production):**
Update `SQLALCHEMY_DATABASE_URI` in `config.py`:
```python
# PostgreSQL
SQLALCHEMY_DATABASE_URI = 'postgresql+psycopg2://user:password@localhost/readit_db'

# MySQL
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://user:password@localhost:3306/readit_db'
```

## Seed Data & Initial Communities

When the database is initialized, 10 default communities are automatically created:

### Default Communities

| Community | Display Name | Description | Color |
|-----------|--------------|-------------|-------|
| `announcements` | Announcements | Official announcements and updates | #FF4500 |
| `general` | General | General discussion about everything | #0079D3 |
| `technology` | Technology | The latest in tech news and discussions | #46D160 |
| `askreddit` | AskReddit | Ask the community anything! | #FFB000 |
| `programming` | Programming | Code, algorithms, and software development | #0084FF |
| `gaming` | Gaming | Discuss games, consoles, and esports | #FF4500 |
| `science` | Science | Discovery and discussion of scientific topics | #00BEBE |
| `movies` | Movies | Film news, reviews, and recommendations | #D9007F |
| `books` | Books | Fiction, nonfiction, and reading lists | #6A5AFF |
| `music` | Music | Artists, albums, and live performances | #25B79F |

### Creating New Communities

Users can create custom communities after registration:
1. Navigate to `/communities`
2. Click "Create Community"
3. Fill in: community name, display name, description, banner color
4. Submit form
5. Automatically subscribed as creator and moderator



### User Registration Flow
1. User submits registration form
2. Server validates input (unique username/email, password strength)
3. Password is hashed using Werkzeug
4. User and UserInfo records are created
5. User is redirected to login page

### Post Creation Process
1. Authenticated user fills post form
2. Title is converted to unique slug
3. Content is sanitized for security
4. Post is inserted with initial score of 1 (auto-upvote)
5. Vote record is created for the author
6. Post appears in relevant community and user's profile

### Voting Mechanism
1. User clicks upvote/downvote button
2. AJAX request sent to server
3. Server checks if user already voted on this item
4. If new vote: insert vote record, update score
5. If changing vote: update existing record
6. If removing vote: delete record
7. Score is recalculated and returned to update UI

### Comment System
1. Users can comment on posts and reply to comments
2. Comments are stored in hierarchical structure
3. Each reply links to its parent comment
4. Voting works similarly to posts

## Security Measures Implemented

- **Password Hashing**: Uses PBKDF2 with salt
- **CSRF Protection**: All forms protected against cross-site request forgery
- **XSS Prevention**: HTML content is sanitized before storage/display
- **SQL Injection Prevention**: ORM handles parameterized queries
- **Session Security**: Secure session cookies with proper configuration
- **Input Validation**: Server-side validation on all user inputs

## Deployment Considerations

- **Production Server**: Use Gunicorn instead of Flask's development server
- **Database**: Configure connection pooling for high traffic
- **Static Files**: Serve static assets through a CDN in production
- **Environment Variables**: Never commit secrets to version control
- **Logging**: Implement proper log rotation and monitoring

## Learning Outcomes and Skills Demonstrated

This project showcases proficiency in:
- Full-stack web development with Python
- Database design and ORM usage
- User authentication and security best practices
- RESTful API design (AJAX endpoints)
- Frontend integration with backend
- Version control and deployment practices
- Problem-solving in building complex features

## Future Enhancements

Potential improvements could include:
- Real-time notifications using WebSockets
- Image upload functionality
- Advanced search with filters
- API endpoints for mobile app integration
- Caching layer (Redis) for performance
- Message system between users

This comprehensive README should provide a clear understanding of the Readit project, its architecture, technologies, and implementation details for presentation purposes.
   - `password_hash`: Encrypted password (Werkzeug hashing)
   - `created_at`: Registration timestamp
   
2. **`user_info` table** - User profile/metadata
   - `id` (FK to users): User ID (one-to-one relationship)
   - `bio`: User biography
   - `avatar_color`: Random hex color for avatar (#FF4500, #0079D3, etc.)
   - `karma`: Calculated from post scores
   - `is_admin`: Admin flag
   - `is_banned`: Ban status
   - `is_moderator`: Moderator flag

**Data Flow - Account Creation:**
```
User fills Registration Form (register.html)
    ↓
RegisterForm validates: unique username, valid email, password confirmation
    ↓
Create User object: username, email, password_hash
    ↓
INSERT INTO users (username, email, password_hash, created_at)
    ↓
Create UserInfo object: random avatar_color, karma=0
    ↓
INSERT INTO user_info (id, avatar_color, karma, is_admin, is_banned)
    ↓
Account stored in MySQL database - READY TO LOGIN
```

#### **Posts System**
3. **`posts` table** - User-generated content
   - `id` (PK): Post ID
   - `title`: Post title (max 300 chars)
   - `slug` (unique): URL-friendly identifier (auto-generated from title)
   - `content`: Post body (HTML-sanitized to prevent XSS)
   - `post_type`: 'text' or 'link'
   - `link_url`: External URL for link posts
   - `published`: Boolean (True = visible to all, False = draft)
   - `visibility`: 'public' (anyone) or 'private' (authenticated users only)
   - `score`: upvotes - downvotes (updated in real-time)
   - `upvotes`: Total upvotes count
   - `downvotes`: Total downvotes count
   - `is_nsfw`: NSFW content flag
   - `is_pinned`: Admin-pinned status
   - `is_flagged`: Moderation flag
   - `created_at`: Post creation timestamp
   - `updated_at`: Last edit timestamp
   - `user_id` (FK): Post author
   - `community_id` (FK, nullable): Community post belongs to

**Data Flow - Post Creation:**
```
User clicks "Submit" → fills PostForm (submit.html)
    ↓
PostForm validates: title (1-300 chars), content (optional for link posts)
    ↓
Generate unique slug from title (e.g., "My First Post" → "my-first-post")
    ↓
Sanitize content with HTML sanitizer (prevent <script> tags, XSS attacks)
    ↓
Create Post object:
  - title, slug, content (sanitized)
  - post_type (text/link), link_url
  - visibility=public, published=True (by default)
  - score=1, upvotes=1, downvotes=0
  - user_id = current_user.info.id
  - community_id = selected community (or NULL if no community)
    ↓
Process tags: Split comma-separated tags, create Tag objects if new
    ↓
INSERT INTO posts (title, slug, content, post_type, user_id, community_id, score, upvotes...)
    ↓
Auto-upvote user's own post:
  INSERT INTO votes (value=1, user_id, post_id)
    ↓
Post stored in MySQL - PUBLISHED AND VISIBLE
```

#### **Voting/Scoring System**
4. **`votes` table** - User votes on posts
   - `id` (PK): Vote ID
   - `value`: +1 (upvote) or -1 (downvote)
   - `user_id` (FK): Who voted
   - `post_id` (FK): Which post
   - `created_at`: Vote timestamp
   - **Unique Constraint**: (user_id, post_id) - One vote per user per post

**Vote Logic:**
- New post starts with score=1 (auto-upvote by author)
- User can toggle vote on/off or flip (upvote→downvote or vice versa)
- Post score = upvotes - downvotes (updated in real-time)
- Vote endpoint: `/vote/<post_id>/<1or-1>` (AJAX calls)

#### **Comments System**
5. **`comments` table** - Top-level comments on posts
   - `id` (PK): Comment ID
   - `content`: Comment text (sanitized HTML)
   - `score`: upvotes - downvotes (default=1)
   - `created_at`: Timestamp
   - `user_id` (FK): Comment author
   - `post_id` (FK): Which post
   - `parent_id` (nullable): For backward compatibility

6. **`comment_replies` table** - Replies to comments
   - `id` (PK): Reply ID
   - `content`: Reply text (sanitized HTML)
   - `score`: upvotes - downvotes
   - `created_at`: Timestamp
   - `user_id` (FK): Author
   - `comment_id` (FK): Parent comment

**Comment Hierarchy:**
```
Post (id=5)
  ├─ Comment (id=1, parent_id=NULL, post_id=5)
  │   ├─ CommentReply (comment_id=1, id=101)
  │   └─ CommentReply (comment_id=1, id=102)
  └─ Comment (id=2, parent_id=NULL, post_id=5)
      └─ CommentReply (comment_id=2, id=103)
```

#### **Communities**
7. **`communities` table** - Communities/categories
   - `id` (PK): Community ID
   - `name` (unique): URL slug (e.g., "technology")
   - `display_name`: Human-readable name (e.g., "Technology")
   - `description`: Community description
   - `banner_color`: Hex color for styling
   - `created_at`: Timestamp
   - `creator_id` (FK): User who created community
   - Posts in this community have `post.community_id = community.id`

8. **`community_members` table** - Community subscriptions
   - `user_id` (FK, PK): User ID
   - `community_id` (FK, PK): Community ID
   - `joined_at`: Subscription timestamp
   - Composite primary key: (user_id, community_id)

**Community Data Flow:**
```
User creates community → form: name, display_name, description
  ↓
Validate name (alphanumeric only, no spaces)
  ↓
INSERT INTO communities (name, display_name, description, creator_id)
  ↓
Auto-subscribe creator:
  INSERT INTO community_members (user_id, community_id)
  ↓
Community created - accessible at /r/<name>
```

#### **Tags/Flair System**
9. **`tags` table** - Available tags/flair
   - `id` (PK): Tag ID
   - `name` (unique): Tag name (e.g., "Breaking News")
   - `slug` (unique): URL slug

10. **`post_tags` table** - Many-to-many relationship
    - `post_id` (FK, PK): Post ID
    - `tag_id` (FK, PK): Tag ID
    - Composite primary key: (post_id, tag_id)

---

### Data Relationships Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         USERS                               │
├─────────────────────────────────────────────────────────────┤
│ id | username | email | password_hash | created_at          │
├──────────────────────────────────────┬──────────────────────┤
│ 1:1 relationship ↓                   │ 1:N relationships ↓  │
├──────────────────────┬───────────────┴──────────────────────┤
│                      │                                       │
│            USER_INFO │            POSTS                      │
│         (Profile)    │       (Created by user)              │
│  ┌─────────────────┐ │   ┌──────────────────────────┐       │
│  │ id | bio | karma│ │   │ id | title | content     │       │
│  │    | avatar     │ │   │ user_id | community_id   │       │
│  └─────────────────┘ │   │ score | upvotes          │       │
│                      │   └──────────────────────────┘       │
│                      │           ↓                          │
│                      │    ┌─────────────┐                   │
│ VOTES (upvote/down)  │    │  COMMENTS   │                   │
│ ┌────────────────┐   │    │ (replies)   │                   │
│ │user_id │ value │   │    │ post_id     │                   │
│ │post_id │ -1 +1│   │    │ user_id     │                   │
│ └────────────────┘   │    └─────────────┘                   │
│                      │           ↓                          │
│ COMMUNITY_MEMBERS    │    ┌──────────────┐                  │
│ ┌──────────────────┐ │    │ COMMENT_REPLY│                  │
│ │user_id│community ├─┘    │ comment_id   │                  │
│ └──────────────────┘      │ user_id      │                  │
│                           └──────────────┘                  │
└──────────────────────────┬───────────────────────────────────┘
                           │
         ┌─────────────────┘
         │
      COMMUNITIES
   ┌────────────────┐
   │ id | name      │
   │ display_name   │
   │ creator_id     │
   └────────────────┘
```

---

### Database Configuration

**Current Setup (Development):**
- **Type**: SQLite (file-based)
- **Location**: `app.db` in project root
- **Zero Configuration**: Works out-of-the-box
- **Perfect For**: Development, testing, prototyping

**Configuration in config.py:**
```python
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'app.db')
SQLALCHEMY_TRACK_MODIFICATIONS = False
```

**For Production (PostgreSQL):**
```python
SQLALCHEMY_DATABASE_URI = 'postgresql+psycopg2://user:password@localhost:5432/readit_db'
```

**For Production (MySQL):**
```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://user:password@localhost:3306/readit_db'
```



---

## Application Architecture

### Project Structure
```
├── app.py                    Main Flask application & routes
├── models.py                 SQLAlchemy database models
├── forms.py                  WTForms for input validation
├── config.py                 Configuration (database, secrets)
├── logger_config.py          Logging setup
├── sanitizer.py              HTML sanitization for XSS prevention
│
├── templates/                HTML templates (Jinja2)
│   ├── base.html             Base template with navigation
│   ├── register.html         User registration form
│   ├── login.html            User login form
│   ├── index.html            Home feed (all posts)
│   ├── submit.html           Create post form
│   ├── post.html             Post detail & comments
│   ├── edit_post.html        Edit post form
│   ├── community.html        Community feed
│   ├── communities.html      Browse/create communities
│   ├── user_profile.html     Public user profile
│   ├── settings.html         User settings
│   ├── search.html           Search results
│   ├── admin/
│   │   └── dashboard.html    Admin panel
│   ├── errors/
│   │   ├── 403.html          Forbidden
│   │   ├── 404.html          Not found
│   │   └── 500.html          Server error
│   └── partials/             Reusable components
│       ├── post_card.html    Post preview card
│       ├── comment.html      Comment component
│       └── home_sidebar.html Sidebar (trending communities)
│
├── static/                   Static files
│   ├── css/
│   │   └── style.css         Main stylesheet
│   ├── js/
│   │   └── main.js           JavaScript (AJAX voting, dark mode, etc.)
│   └── images/               Images
│
├── requirements.txt          Python dependencies
├── config.py                 Configuration
└── README.md                 This file
```

### Key Files & Their Purpose

#### **Core Application Files**

**app.py** (Main Flask Application - ~650 lines)
- Flask app initialization and configuration
- All route definitions:
  - Authentication: `/register`, `/login`, `/logout`, `/forgot-password`, `/reset-password`
  - Posts: `/submit`, `/post/<slug>`, `/post/<slug>/edit`, `/post/<slug>/delete`
  - Voting: `/vote/<post_id>/<value>` (AJAX endpoint)
  - Communities: `/c/<name>`, `/communities`, `/c/<name>/join`
  - Users: `/u/<username>`, `/settings`
  - Admin: `/admin/*`
  - Search: `/search`
  - Home: `/` (paginated feed)
- Helper functions: `unique_slug()`, `hot_score()`, `get_sorted_posts()`, `time_ago()`
- Error handlers (403, 404, 500, 429)
- CLI command: `init-db` (initializes database with seed communities)

**models.py** (Database Models - ~400 lines)
- **User** - Authentication (id, username, email, password_hash)
- **UserInfo** - Profile data (id, bio, avatar_color, karma, admin/ban flags)
- **Post** - Content (title, slug, content, type, visibility, scores)
- **Vote** - Voting (user_id, post_id, value)
- **Comment** - Comments (content, post_id, user_id)
- **CommentReply** - Nested replies (comment_id, user_id)
- **Community** - Communities (name, display_name, description, banner_color)
- **CommunityMember** - Memberships (user_id, community_id)
- **Tag** - Flair tags (name, slug)
- **post_tags** - Many-to-many (post_id, tag_id)

**forms.py** (Form Validation)
- **RegisterForm** - Registration with CSRF protection
- **LoginForm** - Login form
- **PostForm** - Create/edit posts
- **CommentForm** - Comment input
- **CommunityForm** - Create communities
- **ProfileForm** - User settings
- **SearchForm** - Search input
- **PasswordResetRequestForm** - Forgot password
- **PasswordResetForm** - Reset password

**config.py** (Configuration)
- Flask configuration (SECRET_KEY, DEBUG)
- Database URL (SQLite app.db)
- Environment variable loading (via python-dotenv)
- SQLAlchemy configuration

**sanitizer.py** (Security)
- HTML sanitization function
- Prevents XSS attacks
- Whitelist safe HTML tags
- Strips dangerous tags (scripts, iframes, etc.)

**logger_config.py** (Logging)
- Request logging setup
- Error logging configuration
- Activity logging for debugging

#### **Template Files** (HTML/Jinja2)

**Layout Templates:**
- `base.html` - Base template with navigation, footer, sidebar
- `admin/dashboard.html` - Admin statistics and controls

**Authentication Templates:**
- `register.html` - User registration form
- `login.html` - User login form
- `forgot_password.html` - Password recovery form
- `reset_password.html` - Password reset with token
- `reset_password_direct.html` - Direct password reset form

**Content Templates:**
- `index.html` - Home feed (posts listing)
- `submit.html` - Create/edit post form
- `post.html` - Single post view with comments
- `edit_post.html` - Edit post form

**Community Templates:**
- `communities.html` - Browse and create communities
- `community.html` - Community-specific feed

**User Templates:**
- `user_profile.html` - Public user profile
- `settings.html` - User settings/preferences

**Search & Discovery:**
- `search.html` - Search results page

**Partial Templates:**
- `partials/post_card.html` - Post preview card (reusable)
- `partials/comment.html` - Comment display (reusable)
- `partials/home_sidebar.html` - Sidebar with trending communities

**Error Templates:**
- `errors/403.html` - Forbidden (access denied)
- `errors/404.html` - Not found
- `errors/500.html` - Server error

#### **Static Files**

**CSS:**
- `static/css/style.css` - Main stylesheet (responsive design)

**JavaScript:**
- `static/js/main.js` - Client-side interactions:
  - AJAX voting (no page reload)
  - Form handling
  - UI interactions
  - Dark mode toggle (if implemented)

**Images:**
- `static/images/` - Project images/logo

#### **Configuration Files**

- `requirements.txt` - Python package dependencies
- `.env` - Environment variables (NOT in git)
- `.gitignore` - Files to exclude from version control
- `README.md` - This documentation

#### **Database**

- `app.db` - SQLite database file (auto-created)
- `migrations/` - Alembic migration files (if using Flask-Migrate)

---



---

## Key Features & How They Work

### 1. **Authentication System**
```python
# Password hashing (Werkzeug)
user.set_password(form.password.data)  # Hash & store
user.check_password("plain_password")   # Verify hash

# Login session
from flask_login import LoginManager, login_required
# Decorator @login_required prevents unauthenticated access
```

### 2. **Voting & Scoring**
```python
# User can: upvote (+1), downvote (-1), undo, or flip
# Vote uniqueness: (user_id, post_id) - one vote per user per post
# Auto-upvote on creation: post starts with score=1

score = upvotes - downvotes
# Updated in real-time via AJAX, no page reload needed
```

### 3. **Posts & Content**
```python
# Post types: 'text' (markdown/HTML) or 'link' (external URL)
# Publishing: draft (published=False) or public (published=True)
# Visibility: public (anyone) or private (authenticated users)
# Slug: unique URL identifier, auto-generated from title
# Sanitization: HTML sanitized to prevent XSS attacks
```

### 4. **Communities**
```python
# Format: /c/<name> (like Reddit)
# Created by users, they auto-join
# Members can join/leave
# Posts can belong to specific community
# Community feed at /c/<name>
```

### 5. **Commenting System**
```python
# Hierarchical structure (like Reddit threads)
# Top-level comments (parent_id=NULL)
# Replies to comments (stored in comment_replies table)
# Each comment has score (upvotes - downvotes)
# Displayed on post detail page
```

### 6. **Search Functionality**
```python
# Full-text search across:
#   - Post titles (LIKE queries)
#   - Post content (LIKE queries)
#   - Community names & descriptions
# Results paginated and displayed
```

### 7. **Admin Dashboard**
```python
# Only accessible to users with is_admin=True
# Features:
#   - User statistics (total users, posts, comments, communities)
#   - User list with ban/unban controls
#   - Flagged posts for review
#   - Activity logs
```

---

## Security Features

1. **Password Security**
   - Passwords hashed with Werkzeug (pbkdf2 + salt)
   - Never stored in plain text
   - Check function verifies against hash

2. **XSS Prevention**
   - HTML sanitization on all user content
   - Post content, comments sanitized before storage
   - Only safe HTML tags allowed

3. **CSRF Protection**
   - Flask-WTF provides CSRF tokens
   - All forms include CSRF token
   - POST requests validate token

4. **SQL Injection Prevention**
   - SQLAlchemy parameterized queries
   - No string concatenation in SQL
   - ORM handles escaping

5. **Admin Authorization**
   - `@admin_required` decorator
   - Checks `current_user.info.is_admin`
   - Redirects if not authorized (403 Forbidden)

6. **Authentication Protection**
   - `@login_required` decorator
   - Redirects to login if not authenticated
   - Session management with Flask-Login

---

## Environment Variables (.env)

Create a `.env` file in the project root:

```env
# Flask Configuration
SECRET_KEY=your-secret-key-change-in-production-generate-with-secrets.token_hex()
FLASK_ENV=development
FLASK_DEBUG=True

# Email Configuration (for password reset & notifications)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-specific-password
MAIL_DEFAULT_SENDER=noreply@readit.example.com

# Database (auto-configured for SQLite - file in project root)
# For PostgreSQL/MySQL, update config.py SQLALCHEMY_DATABASE_URI
```

### Generating a Secure SECRET_KEY

```python
import secrets
print(secrets.token_hex(32))
```

### Gmail SMTP Setup

1. Enable 2-Factor Authentication on your Google Account
2. Generate an [App Password](https://myaccount.google.com/apppasswords)
3. Use the 16-character password in .env MAIL_PASSWORD



---



## API Endpoints Reference

### Authentication Routes
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|----------------|
| GET | `/register` | Show registration form | ❌ |
| POST | `/register` | Create new user account | ❌ |
| GET | `/login` | Show login form | ❌ |
| POST | `/login` | Authenticate and create session | ❌ |
| GET | `/logout` | End user session | ✅ |
| GET | `/forgot-password` | Show password reset request form | ❌ |
| POST | `/forgot-password` | Verify username & email, send reset link | ❌ |
| GET | `/reset-password/<token>` | Validate reset token, show form | ❌ |
| POST | `/reset-password/<token>` | Reset password with token | ❌ |

### Post Routes
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|----------------|
| GET | `/` | Home feed (paginated, sortable) | ❌ |
| GET | `/submit` | Show post creation form | ✅ |
| POST | `/submit` | Create new post | ✅ |
| GET | `/post/<slug>` | View single post with comments | ❌ |
| GET | `/post/<slug>/edit` | Show edit post form (author only) | ✅ |
| POST | `/post/<slug>/edit` | Update post (author/admin only) | ✅ |
| POST | `/post/<slug>/delete` | Delete post (author/admin only) | ✅ |

### Voting Routes
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|----------------|
| POST | `/vote/<post_id>/<value>` | Vote on post (value: 1 or -1, AJAX) | ✅ |

### Comment Routes
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|----------------|
| POST | `/post/<slug>` | Add comment to post | ✅ |

### Community Routes
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|----------------|
| GET | `/c/<name>` | View community feed (paginated, sortable) | ❌ |
| GET | `/communities` | Browse & create communities | ❌ |
| POST | `/communities` | Create new community | ✅ |
| POST | `/c/<name>/join` | Join/leave community (toggle, AJAX) | ✅ |

### User Profile Routes
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|----------------|
| GET | `/u/<username>` | View public user profile | ❌ |
| GET | `/settings` | Show user settings page | ✅ |
| POST | `/settings` | Update user profile/settings | ✅ |

### Search Routes
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|----------------|
| GET | `/search?q=<query>` | Search posts and communities | ❌ |

### Admin Routes (Admin-only)
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|----------------|
| GET | `/admin` | Admin dashboard with statistics | ✅ Admin |
| POST | `/admin/user/<user_id>/ban` | Ban user from platform | ✅ Admin |
| POST | `/admin/user/<user_id>/unban` | Unban user from platform | ✅ Admin |
| POST | `/admin/post/<post_id>/delete` | Delete post as admin | ✅ Admin |

### Response Format

**Successful Response:**
```json
{
  "score": 5,
  "upvotes": 7,
  "downvotes": 2
}
```

**Error Response:**
```json
{
  "error": "invalid"
}
```



---

## Complete Feature Reference

### 1. User Registration & Authentication
**Flow:**
1. User visits `/register`
2. Enters username, email, password (with confirmation)
3. Server validates:
   - Username uniqueness
   - Email uniqueness & validity
   - Password strength
4. Password hashed using Werkzeug (PBKDF2 with salt)
5. User and UserInfo records created
6. Auto-assigned random avatar color from 10 predefined colors
7. User redirected to login page

**Features:**
- Email validation using email-validator library
- Duplicate username/email prevention
- CSRF protection on form
- Password confirmation match
- Secure password hashing (never stored in plain text)

---

### 2. Login & Sessions
**Flow:**
1. User visits `/login`
2. Enters email/username and password
3. Server checks credentials (accepts both email OR username)
4. Password verified against stored hash
5. Session created via Flask-Login
6. User redirected to home or previous page
7. Cannot access login page if already authenticated

**Features:**
- Email or username login (flexible)
- "Remember me" functionality
- Session persistence across requests
- Secure cookie-based session management

---

### 3. Password Reset
**Flow:**
1. User clicks "Forgot Password" on login page
2. Enters username and email
3. If match found, session stores user ID
4. User redirected to password reset form
5. Enters new password (with confirmation)
6. Password hashed and updated in database
7. Session cleared, user redirected to login

**Features:**
- Username + email verification (no email sending in current version)
- Password confirmation match
- Immediate login possible after reset

---

### 4. Post Creation & Management
**Features:**
- **Post Types**: Text (with HTML content) or Link (external URL)
- **Publishing**: Draft (private) or Published (visible)
- **Visibility**: 
  - Public (anyone can view)
  - Private (authenticated users only)
- **Slug Generation**: Automatic unique URL from title (e.g., "My First Post" → "my-first-post-1")
- **Content Sanitization**: HTML cleaned to prevent XSS attacks
- **NSFW Flagging**: Mark content as not-safe-for-work
- **Communities**: Associate post with optional community
- **Tags**: Comma-separated tags/flair system
- **Timestamps**: Created & updated timestamps tracked

**Post Flow:**
1. User clicks "Submit" (requires login)
2. Fills form: title, content (optional for links), post type, community
3. Server validates title length (1-300 chars)
4. Auto-generates unique slug from title
5. Sanitizes HTML content
6. Creates Post record with score=1 (auto-upvote)
7. Adds vote record for author
8. Post immediately visible in community feed

**Post Editing:**
- Only author or admin can edit
- Slug regenerated if title changed
- Updated timestamp modified
- Communities & tags can be changed

**Post Deletion:**
- Only author or admin can delete
- Cascades: removes comments, votes, votes on comments
- Redirects to community or home after deletion

---

### 5. Voting System
**Features:**
- **Vote Types**: Upvote (+1), Downvote (-1)
- **Vote Actions**: New vote, flip vote (upvote→downvote), remove vote (undo)
- **Vote Uniqueness**: One vote per user per post (enforced by unique constraint)
- **Real-time Score**: Score = upvotes - downvotes (updated via AJAX)
- **Auto-Upvote**: Posts start with score=1 (author's auto-upvote)
- **No Page Reload**: AJAX-based voting (smooth UX)

**Vote Scenarios:**
| Scenario | Action | Result |
|----------|--------|--------|
| New vote | User clicks upvote (no prior vote) | Vote created, score +1 |
| Flip vote | User upvoted, now clicks downvote | Vote changed, upvotes-1, downvotes+1 |
| Remove vote | User upvoted, clicks same button again | Vote deleted, score -1 |

**Vote Endpoint:**
- `POST /vote/<post_id>/<value>` (AJAX)
- Returns JSON: `{score: X, upvotes: Y, downvotes: Z}`

---

### 6. Comment System
**Features:**
- **Hierarchical Comments**: Top-level comments + nested replies
- **Comment Scoring**: Votes on comments (same as posts)
- **Threaded Discussion**: Replies grouped under parent comment
- **Sanitization**: Comment content sanitized for security
- **Timestamps**: Created timestamps tracked

**Tables:**
- `comments` - Top-level comments (parent_id=NULL)
- `comment_replies` - Replies to comments

**Comment Flow:**
1. User visits post detail page (`/post/<slug>`)
2. Scrolls to comments section
3. Fills comment form with text
4. Clicks "Comment"
5. POST request creates Comment record
6. Comment appears immediately below post
7. Other users can reply to comment
8. Replies displayed threaded under parent

---

### 7. Community System
**Features:**
- **Community Creation**: Users can create communities
- **Community Naming**: Unique alphanumeric names (like Reddit subreddits)
- **Membership**: Join/leave with automatic subscription tracking
- **Metadata**: Display name, description, banner color
- **Community Feed**: View all posts in community (`/c/<name>`)
- **Trending**: Top communities sidebar on home page

**Default 10 Communities:**
Every new database includes these seed communities:
- announcements, general, technology, askreddit
- programming, gaming, science, movies, books, music

**Community Flow:**
1. User clicks "Community" or "Create Community"
2. Fills form: community name (alphanumeric), display name, description, banner color
3. Server validates name uniqueness
4. Creates Community record with creator_id
5. Auto-subscribes creator
6. Redirects to community page (`/c/<name>`)
7. Other users can join via "Join" button

---

### 8. Search Functionality
**Features:**
- **Full-Text Search**: Searches post titles, content, community names
- **Multiple Results**: Shows matching posts and communities
- **Case Insensitive**: Search is case-insensitive (LIKE queries)
- **Access Control**: Only shows posts user has permission to view

**Search Endpoint:**
- `GET /search?q=<query>`
- Searches both posts and communities
- Results paginated

---

### 9. User Profiles
**Features:**
- **Public Profile**: Every user has public profile at `/u/<username>`
- **Profile Information**: Username, bio, avatar color, join date
- **User Activity**: Recent posts and comments (50 most recent)
- **Karma Calculation**: Total score from all user's posts
- **Viewing Rules**:
  - Authenticated user sees own posts (including drafts)
  - Other users see only published public posts
  - Comments always visible if parent post is visible

**Profile Flow:**
1. User navigates to `/u/<username>`
2. Views user's posts and comments
3. Can click post to view full post
4. Can click on other users from posts/comments

---

### 10. User Settings
**Features:**
- **Profile Editing**: Update username, bio
- **My Posts**: View all user's posts
- **Password Change**: Not yet implemented (use /reset-password)
- **Account Deletion**: Not yet implemented

**Settings Flow:**
1. Authenticated user clicks "Settings"
2. Views current username and bio
3. Edits fields
4. Clicks "Save"
5. Profile updated immediately

---

### 11. Admin Dashboard
**Features:**
- **Statistics**: Total users, posts, comments, communities
- **User Management**: List users with ban/unban controls
- **Flagged Posts**: Review posts marked for moderation
- **Activity Logs**: View recent user activity (if implemented)

**Admin Access:**
- Only accessible to users with `is_admin=True`
- Blocked users cannot access (Error 403)
- Admin decorator: `@admin_required`

**Admin Actions:**
- Ban/unban users (sets is_banned flag)
- Delete posts (remove from and view)
- View site statistics



## Quick Start Guide

### First-Time Setup (5 minutes)

```bash
# 1. Navigate to directory
cd Blog

# 2. Activate virtual environment (if not already active)
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

# 3. Install dependencies (if first time)
pip install -r requirements.txt

# 4. Create .env file in root directory (see section above)
# Add: SECRET_KEY, MAIL_* settings

# 5. Start application
python app.py

# 6. Open browser
# http://127.0.0.1:5000
```

### Testing Checklist

**Suggested test flow:**

1. **Register**
   - Navigate to `/register`
   - Create test account: username "testuser", email, password
   - Verify error for duplicate username
   - Check success redirect to login

2. **Login**
   - Go to `/login`
   - Test with email
   - Test with username
   - Test "Remember me" checkbox

3. **Create Community**
   - Click "Communities"
   - Click "Create Community"
   - Enter: name="tech", display="Technology", description="Test"
   - Verify redirect to community page

4. **Create Post**
   - Click "Submit"
   - Fill: title, content (text), select community
   - Verify post appears with slug URL
   - Check created timestamp is recent

5. **Vote**
   - Visit your post
   - Click upvote (score should increase)
   - Click downvote (should change vote)
   - Click again to remove vote
   - Verify score updates live (no page refresh)

6. **Comment**
   - On post detail page, scroll to comments
   - Add comment
   - Verify comment appears immediately
   - Reply to comment

7. **Search**
   - Click search box
   - Search for post title
   - Verify matching posts appear

8. **User Profile**
   - Click on username anywhere
   - View profile page
   - Check posts and comments displayed

9. **Admin Panel** (if you set is_admin=True in database)
   - Navigate to `/admin`
   - Should see dashboard with statistics

### Database Reset

To clear all data and start fresh:

```python
# Run in Python REPL (or create reset script)
from app import app
from models import db
from app import init_db

with app.app_context():
    db.drop_all()
    db.create_all()
    # Optional: seed default data
    from models import Community
    # Create test data...
    db.session.commit()
    print("Database reset and ready")
```

### Troubleshooting

**Issue: "ModuleNotFoundError: No module named ..."**
- Solution: Activate virtual environment, run `pip install -r requirements.txt`

**Issue: "sqlite3.OperationalError: database is locked"**
- Solution: Close other terminals/apps accessing database, restart Flask

**Issue: CSRF token missing in forms**
- Solution: Ensure form includes `{{ form.csrf_token }}`

**Issue: Votes not working (404 on /vote endpoint)**
- Solution: Check user is logged in, post exists, post_id is valid

**Issue: Email not sending**
- Solution: Check .env MAIL_* settings, verify Gmail app password

---



### Get all posts by a user (most recent first)
```python
User.query.filter_by(username='john').first().info.posts.order_by(Post.created_at.desc()).all()
```

### Get top posts in a community
```python
Community.query.filter_by(name='technology').first().posts.filter_by(published=True).order_by(Post.score.desc()).all()
```

### Get comments on a post (threaded)
```python
top_comments = Comment.query.filter_by(post_id=post_id, parent_id=None).order_by(Comment.score.desc()).all()
for comment in top_comments:
    replies = comment.replies.all()  # Get CommentReply objects
```

### Get user's votes
```python
Vote.query.filter_by(user_id=user_id).all()  # All votes by user
```

### Calculate karma (total score from all user's posts)
```python
db.session.query(db.func.sum(Post.score)).filter(Post.user_id==user_id).scalar() or 0
```

## Development Tips & Best Practices

### Code Organization

**By Feature:**
- **Authentication**: routes in `app.py` (/register, /login), forms in `forms.py`, models in `models.py`
- **Posts**: `/submit`, `/post/<slug>`, editor, forms, models, templates
- **Voting**: `/vote/<post_id>/<value>`, Vote model, AJAX in `main.js`
- **Communities**: `/c/<name>`, `/communities`, Community/CommunityMember models

**Adding New Features:**
1. Define model in `models.py`
2. Create form in `forms.py`
3. Add route in `app.py`
4. Create template in `templates/`
5. Add CSS to `static/css/style.css`
6. Add JavaScript interactions to `static/js/main.js`

### Debugging

**Enable SQL Query Logging:**
```python
# In config.py
SQLALCHEMY_ECHO = True
```

**Enable Flask Debug Mode:**
```python
# In .env
FLASK_DEBUG=True
```

**Check Database:**
```python
# Debug Console
from models import db, Post
Post.query.all()  # List all posts
Post.query.filter_by(user_id=1).all()  # Posts by user 1
```

### Performance Optimization Tips

1. **Database Indexing**: Add indexes to frequently queried columns
2. **Query Optimization**: Use `.paginate()` instead of fetching all results
3. **Caching**: Consider Redis for frequently accessed data
4. **Static Files**: Serve CSS/JS through CDN in production
5. **Lazy Loading**: Use `lazy='dynamic'` for relationships

### Testing Recommendations

**Unit Tests:** Test models, forms, validators
**Integration Tests:** Test routes, database operations
**Security Tests:** Test authentication, authorization, XSS prevention

---

## Frequently Asked Questions (FAQ)

**Q: How do I make a user an admin?**
A: Update `is_admin` flag in database:
```python
from models import User
user = User.query.filter_by(username='username').first()
user.info.is_admin = True
db.session.commit()
```

**Q: How do I delete a user?**
A: Users cascade delete (User deletion removes UserInfo, posts, votes, comments):
```python
db.session.delete(user)
db.session.commit()
```

**Q: Can I change database to PostgreSQL?**
A: Yes! Update `SQLALCHEMY_DATABASE_URI` in `config.py` and install `psycopg2`:
```bash
pip install psycopg2-binary
```

**Q: How do I implement email notifications?**
A: Current setup has mail configuration. Send emails in routes:
```python
from flask_mail import Mail, Message
mail.send(Message('subject', recipients=['email@example.com']))
```

**Q: Can users delete their own accounts?**
A: Not yet implemented. Can add at `/settings/delete-account` route.

**Q: How is karma calculated?**
A: Karma = sum of scores on all user's posts. Calculated via property in UserInfo model.

---

## Future Enhancement Ideas

**High Priority:**
- [ ] User messaging system (DM between users)
- [ ] Image/media uploads for posts
- [ ] Real-time notifications (WebSockets)
- [ ] Advanced search filters (by date, community, user)
- [ ] User saved/bookmarked posts

**Medium Priority:**
- [ ] Awards/badges system
- [ ] Moderation tools (mute, remove comment)
- [ ] Community moderator system
- [ ] Post reporting/flagging
- [ ] User follow system

**Low Priority:**
- [ ] Mobile app (React Native)
- [ ] API (RESTful endpoints for external apps)
- [ ] Analytics dashboard
- [ ] Trending algorithm improvements
- [ ] Multi-language support

---

## Project Statistics

- **Total Models**: 10 (User, UserInfo, Post, Vote, Comment, CommentReply, Community, CommunityMember, Tag, PasswordResetToken)
- **Total Tables**: 12 (includes post_tags, post_access many-to-many)
- **Total Routes**: 30+ (auth, posts, voting, communities, user, admin, search, error handlers)
- **Total Templates**: 20+
- **Total Lines of Code**: ~1500 (app.py, models.py, forms.py combined)
- **Default Communities**: 10 (announcements, general, technology, askreddit, programming, gaming, science, movies, books, music)

---

## License & Attribution

This project is a learning project demonstrating Reddit-like functionality. 
- For educational purposes only
- Feel free to use as template for your own projects
- Modify and distribute as needed

---

## Support & Contributions

**Issues:**
- Check existing GitHub issues
- Create detailed bug reports with steps to reproduce

**Contributing:**
- Fork the repository
- Create feature branch (`git checkout -b feature/amazing-feature`)
- Commit changes (`git commit -m 'Add amazing feature'`)
- Push to branch (`git push origin feature/amazing-feature`)
- Open Pull Request

---

## Changelog

### Version 1.0.0 (Current)
- ✅ User authentication (register, login, logout, password reset)
- ✅ Post creation and management (CRUD)
- ✅ Voting system (upvote/downvote with AJAX)
- ✅ Comments and nested replies
- ✅ Communities and membership
- ✅ User profiles
- ✅ Search functionality
- ✅ Admin dashboard
- ✅ Security features (XSS prevention, CSRF protection, password hashing)
- ✅ 10 default seed communities

### Version 1.1.0 (Planned)
- [ ] Real-time notifications
- [ ] Image uploads
- [ ] User messaging
- [ ] Post scheduling
- [ ] Advanced search filters

---

## Contact & Questions

For questions about the project:
- Review this README thoroughly
- Check GitHub issues
- See inline code comments for implementation details

---

**Last Updated**: March 2026
**Status**: Production-ready for learning/demonstration
**Python Version**: 3.8+



### 3-Layer Architecture

```
┌─────────────────────────────────────────┐
│  FRONTEND (HTML/CSS/JavaScript)         │
│  - User Interface (HTML Templates)      │
│  - Styling (CSS)                        │
│  - Interactions (AJAX, Dark Mode)       │
└────────────────┬────────────────────────┘
                 │ HTTP Request
                 ▼
┌─────────────────────────────────────────┐
│  BACKEND (Flask Python)                 │
│  - app.py (Routes & Logic)              │
│  - forms.py (Validation)                │
│  - models.py (Data Structure)           │
│  - sanitizer.py (Security)              │
└────────────────┬────────────────────────┘
                 │ SQL Query
                 ▼
┌─────────────────────────────────────────┐
│  DATABASE (MySQL)                       │
│  - 10 Tables (Users, Posts, Votes...)   │
│  - Persistent Data Storage              │
│  - readit_db Database                   │
└─────────────────────────────────────────┘
```

### Project Structure Summary

**Core Python Files:**
- `app.py` - Main Flask app with all routes (URLs)
- `models.py` - Database table definitions (10 tables)
- `forms.py` - User input validation & constraints
- `config.py` - Database connection settings
- `sanitizer.py` - XSS attack prevention
- `logger_config.py` - Application logging
- `requirements.txt` - Python dependencies

**Folders:**
- `templates/` - HTML files (what users see)
- `static/` - CSS, JavaScript, Images
- `venv/` - Python virtual environment

---

## 📊 Complete Data Flow - Step by Step

### **SCENARIO 1: User Registers & Creates Account**

```
STEP 1: USER VISITS REGISTRATION PAGE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Browser → GET /register
           ↓
Flask renders: register.html template
           ↓
User sees: Registration form (username, email, password fields)


STEP 2: USER SUBMITS REGISTRATION FORM
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
User fills form and clicks "Sign Up"
           ↓
Browser sends: POST /register
               Data: {username: "john", email: "john@example.com", password: "..."}
           ↓
Flask receives request in register() function
           ↓
RegisterForm validates:
  ✓ Username length (3-20 chars)
  ✓ Email format valid
  ✓ Username not already taken (SELECT users WHERE username='john')
  ✓ Email not already taken (SELECT users WHERE email='john@example.com')
  ✓ Password matches confirmation
           ↓
If validation passes:
  1. Hash password with Werkzeug (+ salt)
  2. Create User object: username='john', email='john@example.com', password_hash='$2b$12$...'
  3. INSERT INTO users (username, email, password_hash, created_at)
           ↓
  4. Get user ID from database (now id=5)
  5. Create UserInfo object: id=5, avatar_color='#FF4500', karma=0
  6. INSERT INTO user_info (id, avatar_color, karma, is_admin, is_banned)
           ↓
✅ ACCOUNT CREATED IN MYSQL
           ↓
Flask redirects to: /login page
           ↓
User sees: "Account created! Login here"


STEP 3: USER LOGS IN
━━━━━━━━━━━━━━━━━━━
Browser → GET /login
User fills: "john" (username/email), password
           ↓
Browser sends: POST /login
               Data: {identifier: "john", password: "..."}
           ↓
Flask receives request in login() function
           ↓
Query database: SELECT * FROM users WHERE username='john' OR email='john'
           ↓
User found! Becomes: User(id=5, username='john', ...)
           ↓
Check password: user.check_password("entered_password")
  - Compares with stored hash
  - Match? YES ✅
           ↓
Flask-Login creates session:
  - Sets session cookie in browser
  - current_user.is_authenticated = True
  - current_user.id = 5
           ↓
✅ USER LOGGED IN
           ↓
Flask redirects to: / (home feed)
```

### **SCENARIO 2: User Creates Post**

```
STEP 1: USER CLICKS "SUBMIT" BUTTON
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Browser → GET /submit
           ↓
Flask routes to submit() function
           ↓
Check: Is user logged in? @login_required
  YES ✅ (current_user.is_authenticated = True)
           ↓
Load all communities: SELECT * FROM communities
Query returns: [Community('technology'), Community('general'), ...]
           ↓
Render: submit.html template
           ↓
User sees: 
  - Title field
  - Content field
  - Post Type: Text / Link radio buttons
  - Community: Dropdown with [— Choose —, r/technology, r/general, ...]
  - Tags field
  - NSFW checkbox
  - "Post now" checkbox


STEP 2: USER FILLS FORM & SUBMITS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
User enters:
  - Title: "Hello World"
  - Content: "This is my first post!"
  - Community: "technology" (community_id=2)
  - Tags: "news, tech"
           ↓
Clicks "Post" button
           ↓
Browser sends: POST /submit
               Data: {title: "Hello World", content: "...", community: 2, ...}
           ↓
Flask receives in submit() function
           ↓
Validate PostForm:
  ✓ Title length (1-300 chars)
  ✓ Post type valid (text/link)
  ✓ If link type: URL is valid
           ↓
Process data:
  1. Generate unique slug from title:
     "Hello World" → "hello-world"
     Query: SELECT * FROM posts WHERE slug='hello-world'
     Not found? Use it! ✅
           ↓
  2. Sanitize content (prevent XSS):
     "<p>This is my first post!</p>" (safe)
     → Passed through sanitizer.sanitize_html()
           ↓
  3. Create Post object:
     Post(
       title="Hello World",
       slug="hello-world",
       content="<p>This is my first post!</p>",
       post_type="text",
       user_id=5,              # current_user
       community_id=2,         # technology
       score=1,
       upvotes=1,
       downvotes=0,
       published=True,
       created_at=datetime.utcnow()
     )
           ↓
  4. Insert into database:
     INSERT INTO posts (
       title, slug, content, user_id, community_id, score, upvotes, downvotes, created_at
     ) VALUES (...)
           ↓
     MySQL returns: post.id = 45 (new post ID)
           ↓
  5. Process tags: Split "news, tech" by comma
     For each tag:
       SELECT * FROM tags WHERE name='news'
       If not found: INSERT INTO tags (name='news', slug='news')
       INSERT INTO post_tags (post_id=45, tag_id=1)
           ↓
  6. Auto-upvote your own post:
     INSERT INTO votes (value=1, user_id=5, post_id=45)
           ↓
✅ POST CREATED IN MYSQL (Post ID: 45)
           ↓
Flask redirects to: /post/hello-world
           ↓
User sees: Their new post displayed!
           - Title: "Hello World"
           - Content: "This is my first post!"
           - Author: "john"
           - Upvotes: 1 (their own)
           - Posted in: r/technology
```

### **SCENARIO 3: Another User Votes on Post**

```
STEP 1: USER VIEWS POST
━━━━━━━━━━━━━━━━━━━━━━
Another user visits: GET /post/hello-world
           ↓
Flask routes to post_detail() function with slug='hello-world'
           ↓
Query: SELECT * FROM posts WHERE slug='hello-world' AND published=True
           ↓
Post found! Post(id=45, title="Hello World", score=1, upvotes=1, ...)
           ↓
Flask also gets current user's vote:
  Query: SELECT * FROM votes WHERE user_id=3 AND post_id=45
           ↓
No vote found yet. user_vote = 0 (neutral)
           ↓
Render: post.html with post data
           ↓
User sees: 
  - Post content
  - Upvote button (clickable)
  - Score: 1
  - Comment section


STEP 2: USER CLICKS UPVOTE
━━━━━━━━━━━━━━━━━━━━━━━━━
User clicks "⬆ Upvote" button
           ↓
JavaScript (main.js) intercepts click:
  - Prevents page reload
  - Sends: AJAX POST /vote/45/1
           ↓
Flask receives in vote() function with post_id=45, value=1
           ↓
Validate request:
  ✓ User is authenticated? YES (@login_required)
  ✓ Post exists? Query: SELECT * FROM posts WHERE id=45 - YES
  ✓ Value is ±1? YES
           ↓
Check existing vote:
  Query: SELECT * FROM votes WHERE user_id=3 AND post_id=45
           ↓
No existing vote found!
           ↓
This is a NEW VOTE:
  INSERT INTO votes (value=1, user_id=3, post_id=45)
           ↓
  Increment upvotes: post.upvotes = 1 + 1 = 2
           ↓
  Recalculate score: post.score = 2 - 0 = 2
           ↓
  UPDATE posts SET score=2, upvotes=2 WHERE id=45
           ↓
✅ VOTE RECORDED IN MYSQL
           ↓
Flask returns: JSON response
  {
    "score": 2,
    "upvotes": 2,
    "downvotes": 0
  }
           ↓
JavaScript updates HTML in browser:
  - Score display: "1" → "2"
  - Upvote button: highlighted/color change
           ↓
✅ NO PAGE RELOAD NEEDED (Real-time update!)


STEP 3: SAME USER CLICKS UPVOTE AGAIN (TOGGLE OFF)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
User clicks "⬆ Upvote" again to undo
           ↓
AJAX POST /vote/45/1
           ↓
Flask checks existing vote:
  Query: SELECT * FROM votes WHERE user_id=3 AND post_id=45
           ↓
Vote FOUND with value=1 (they already upvoted)
           ↓
Same value? YES (trying to vote +1 again = undo)
           ↓
DELETE FROM votes WHERE user_id=3 AND post_id=45
           ↓
  Decrement upvotes: post.upvotes = 2 - 1 = 1
           ↓
  Recalculate score: post.score = 1 - 0 = 1
           ↓
  UPDATE posts SET score=1, upvotes=1 WHERE id=45
           ↓
✅ VOTE REMOVED
           ↓
Flask returns: JSON {score: 1, upvotes: 1, downvotes: 0}
           ↓
JavaScript updates display:
  - Score: "2" → "1"
  - Upvote button: unhighlighted


STEP 4: SAME USER CLICKS DOWNVOTE (FLIP VOTE)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
User clicks "⬇ Downvote"
           ↓
AJAX POST /vote/45/-1
           ↓
Flask checks existing vote:
  Query: SELECT * FROM votes WHERE user_id=3 AND post_id=45
           ↓
No vote found (we deleted it)
           ↓
This is a NEW DOWNVOTE:
  INSERT INTO votes (value=-1, user_id=3, post_id=45)
           ↓
  Increment downvotes: post.downvotes = 0 + 1 = 1
           ↓
  Recalculate score: post.score = 1 - 1 = 0
           ↓
  UPDATE posts SET score=0, downvotes=1 WHERE id=45
           ↓
Flask returns: JSON {score: 0, upvotes: 1, downvotes: 1}
           ↓
✅ DOWNVOTE RECORDED
```

### **SCENARIO 4: User Comments on Post**

```
STEP 1: USER TYPES COMMENT
━━━━━━━━━━━━━━━━━━━━━━━━━
Still on: /post/hello-world page
           ↓
User sees: "What are your thoughts?" text field (below post)
           ↓
User types: "Great post! Love this content."
           ↓
Clicks "Comment" button
           ↓
Browser sends: POST /post/hello-world
               Data: {content: "Great post! Love this content."}
           ↓
Flask routes to post_detail() function (same route, POST method)
           ↓
Load post: SELECT * FROM posts WHERE slug='hello-world'
           ↓
Validate CommentForm:
  ✓ Content not empty
  ✓ Content length < 10,000 chars
           ↓
Process comment:
  1. Sanitize content:
     "Great post! Love this content." → (already safe, no HTML)
           ↓
  2. Create Comment object:
     Comment(
       content="Great post! Love this content.",
       user_id=3,
       post_id=45,
       parent_id=None,  # Top-level comment
       score=1
     )
           ↓
  3. INSERT INTO comments (content, user_id, post_id, parent_id, score)
           ↓
✅ COMMENT CREATED
           ↓
Flask renders post.html again with new comment
           ↓
User sees: Their comment displayed with:
  - Author: "other_user"
  - Content: "Great post! Love this content."
  - Time: "just now"
  - Nested reply option


STEP 2: ORIGINAL AUTHOR REPLIES TO COMMENT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Original author (john) types reply under that comment
           ↓
Clicks "Reply" under the comment
           ↓
Browser sends: POST /post/hello-world
               Data: {content: "Thanks!", parent_id: 1}
           ↓
Flask validates comment form
           ↓
Create CommentReply object:
  CommentReply(
    content="Thanks!",
    user_id=5,
    comment_id=1,  # Reply to comment 1
    score=1
  )
           ↓
INSERT INTO comment_replies (content, user_id, comment_id, score)
           ↓
✅ NESTED REPLY CREATED
           ↓
Page re-renders showing:
  Comment 1: "Great post! Love this content." - other_user
    └─ Reply: "Thanks!" - john (original author)
```

---

## 🔐 How Security Works

```
┌─────────────────────────────────────────┐
│  PASSWORD SECURITY                      │
├─────────────────────────────────────────┤
│ User enters password: "MyPass123!"       │
│              ↓                          │
│ Werkzeug hashes it:                     │
│ $2b$12$LQv3c1yqBWV...                   │
│              ↓                          │
│ Stored in MySQL: password_hash          │
│ (NEVER plain text!)                     │
│              ↓                          │
│ Login: Compare new hash with stored ✓   │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  XSS PREVENTION                         │
├─────────────────────────────────────────┤
│ User types: "<script>alert('hacked')</script>"
│              ↓                          │
│ Sanitizer removes dangerous tags        │
│              ↓                          │
│ Stored: Safe HTML only                  │
│ Script CANNOT execute ✓                 │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  AUTHENTICATION                         │
├─────────────────────────────────────────┤
│ @login_required decorator               │
│   - Checks: current_user.is_authenticated
│   - If False: Redirects to /login       │
│              ✓ Protected routes         │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  AUTHORIZATION (ADMIN ONLY)             │
├─────────────────────────────────────────┤
│ @admin_required decorator               │
│   - Checks: current_user.info.is_admin  │
│   - If False: Returns 403 Forbidden     │
│              ✓ Only admins can ban      │
└─────────────────────────────────────────┘
```

---

## ✅ Complete Summary

### **Every Action Follows This Pattern:**

```
1. USER ACTION (Click button, fill form)
        ↓
2. BROWSER (HTML form sent to /route)
        ↓
3. FLASK (Validate → Process → Query DB)
        ↓
4. MYSQL (Insert/Update/Select data)
        ↓
5. RESPONSE (HTML page or JSON data)
        ↓
6. BROWSER (Display result to user)
```

### **Key Takeaways:**

- ✅ Frontend → Backend → Database (3-layer)
- ✅ All data stored permanently in MySQL
- ✅ Passwords NEVER stored in plain text
- ✅ User content sanitized before storage
- ✅ Voting & comments update in real-time (AJAX)
- ✅ Authentication required for sensitive actions
- ✅ Admin-only features protected with decorators
- ✅ Unique database constraints prevent duplicates

---

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes
4. Run tests
5. Submit a pull request

## License

MIT License