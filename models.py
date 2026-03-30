from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

post_tags = db.Table('post_tags',
    db.Column('post_id', db.Integer, db.ForeignKey('posts.id', ondelete='CASCADE'), primary_key=True),
    db.Column('tag_id',  db.Integer, db.ForeignKey('tags.id',  ondelete='CASCADE'), primary_key=True)
)

post_access = db.Table('post_access',
    db.Column('post_id', db.Integer, db.ForeignKey('posts.id', ondelete='CASCADE'), primary_key=True),
    db.Column('user_id', db.Integer, db.ForeignKey('user_info.id', ondelete='CASCADE'), primary_key=True)
)

class User(UserMixin, db.Model):
    """
    User authentication model - contains only login credentials.
    Profile information is stored in UserInfo table.
    """
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80),  unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to profile info
    info = db.relationship('UserInfo', backref='user', uselist=False, cascade='all, delete-orphan')

    def set_password(self, p):
        """Hash and store a password."""
        self.password_hash = generate_password_hash(p)

    def check_password(self, p):
        """Verify a password against the stored hash."""
        return check_password_hash(self.password_hash, p)

    @property
    def post_upvotes(self):
        """Total upvotes received on user's posts."""
        return self.info.post_upvotes

    def __repr__(self):
        """String representation of user."""
        return f'<User {self.username}>'


class UserInfo(db.Model):
    """
    User profile information - separate from authentication data.
    """
    __tablename__ = 'user_info'
    id            = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True)
    bio           = db.Column(db.Text, default='')
    avatar_color  = db.Column(db.String(7), default='#FF4500')
    upvotes       = db.Column(db.Integer, default=0)
    is_admin      = db.Column(db.Boolean, default=False)
    is_banned     = db.Column(db.Boolean, default=False)
    is_moderator  = db.Column(db.Boolean, default=False)

    # Relationships
    posts         = db.relationship('Post', backref='author', lazy='dynamic', cascade='all, delete-orphan')
    comments      = db.relationship('Comment', backref='author', lazy='dynamic', cascade='all, delete-orphan')
    comment_replies = db.relationship('CommentReply', backref='author', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def post_upvotes(self):
        """Calculate total upvotes from all user posts."""
        return db.session.query(db.func.sum(Post.score)).filter(Post.user_id == self.id).scalar() or 0


class Community(db.Model):
    """
    Community model representing a shared space for posts.
    
    Attributes:
        id (int): Primary key
        name (str): Unique URL-friendly name (e.g., "technology")
        display_name (str): Human-readable name (e.g., "Technology")
        description (str): Community description
        banner_color (str): Hex color for community banner
        created_at (datetime): Community creation timestamp
        creator_id (int): ID of user who created the community
        posts: Relationship to Post model (one-to-many)
        members: Relationship to CommunityMember model (one-to-many)
    
    Properties:
        member_count: Number of members subscribed to this community
    """
    __tablename__ = 'subreddits'  # Keep table name for DB compatibility
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(80), unique=True, nullable=False)
    display_name= db.Column(db.String(80), nullable=False)
    description = db.Column(db.Text, default='')
    banner_color= db.Column(db.String(7), default='#FF4500')
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    creator_id  = db.Column(db.Integer, db.ForeignKey('user_info.id'), nullable=True)
    posts       = db.relationship('Post', backref='community', lazy='dynamic')
    members     = db.relationship('CommunityMember', backref='community', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def member_count(self): return self.members.count()
    @property
    def post_count(self):   return self.posts.filter_by(published=True).count()

    def __repr__(self): return f'<Community c/{self.name}>'


class CommunityMember(db.Model):
    __tablename__ = 'subreddit_members'  # Keep table name for DB compatibility
    user_id      = db.Column(db.Integer, db.ForeignKey('user_info.id'), primary_key=True)
    community_id = db.Column(db.Integer, db.ForeignKey('subreddits.id'), primary_key=True)
    joined_at    = db.Column(db.DateTime, default=datetime.utcnow)


class Tag(db.Model):
    __tablename__ = 'tags'
    id   = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    slug = db.Column(db.String(50), unique=True, nullable=False)


class Post(db.Model):
    """
    Post model representing user-generated content.
    
    Supports both text posts and link posts. Posts can be published or draft status.
    Visibility can be 'public' (anyone can view) or 'private' (authenticated users only).
    
    Attributes:
        id (int): Primary key
        title (str): Post title (max 300 chars)
        slug (str): URL-friendly unique identifier
        content (str): Post body content (sanitized HTML)
        post_type (str): Either 'text' or 'link'
        link_url (str): URL for link posts
        published (bool): Whether post is visible to others
        visibility (str): 'public' or 'private' - who can view the post
        score (int): Voting score (upvotes - downvotes)
        upvotes (int): Total upvotes from users
        downvotes (int): Total downvotes from users
        is_nsfw (bool): Content warning flag
        is_pinned (bool): Whether admin pinned this post
        created_at (datetime): Post creation timestamp
        updated_at (datetime): Last modification timestamp
        user_id (int): ID of post author (references user_info)
        community_id (int): ID of community (optional)
        tags: Relationship to Tag model (many-to-many)
        votes: Relationship to Vote model (one-to-many)
        comments: Relationship to Comment model (one-to-many)
    
    Methods:
        user_vote(user_id): Get the vote value (-1, 0, or 1) from a user
    """
    __tablename__ = 'posts'
    id           = db.Column(db.Integer, primary_key=True)
    title        = db.Column(db.String(300), nullable=False)
    slug         = db.Column(db.String(300), unique=True, nullable=False)
    content      = db.Column(db.Text, nullable=False)
    post_type    = db.Column(db.String(10), default='text')
    link_url     = db.Column(db.String(500), default='')
    published    = db.Column(db.Boolean, default=True)
    visibility   = db.Column(db.String(10), default='public')  # 'public' or 'private'
    score        = db.Column(db.Integer, default=1)
    upvotes      = db.Column(db.Integer, default=1)
    downvotes    = db.Column(db.Integer, default=0)
    is_nsfw      = db.Column(db.Boolean, default=False)
    is_pinned    = db.Column(db.Boolean, default=False)
    is_flagged   = db.Column(db.Boolean, default=False)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at   = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id      = db.Column(db.Integer, db.ForeignKey('user_info.id'), nullable=False)
    community_id = db.Column(db.Integer, db.ForeignKey('subreddits.id'), nullable=True)
    tags         = db.relationship('Tag', secondary=post_tags, backref=db.backref('posts', lazy='dynamic'))
    votes        = db.relationship('Vote', backref='post', lazy='dynamic', cascade='all, delete-orphan')
    comments     = db.relationship('Comment', backref='post', lazy='dynamic', cascade='all, delete-orphan')
    allowed_users = db.relationship('UserInfo', secondary=post_access, backref=db.backref('accessible_posts', lazy='dynamic'))

    def can_view(self, user_id):
        """Check if a user can view this post."""
        if self.visibility == 'public':
            return True
        if user_id == self.user_id:  # Author can always view
            return True
        # Private post - check if user is in allowed list
        return UserInfo.query.filter_by(id=user_id).one().accessible_posts.filter_by(id=self.id).first() is not None

    def user_vote(self, user_id):
        """Get the vote value (-1, 0, or 1) for a specific user."""
        v = Vote.query.filter_by(post_id=self.id, user_id=user_id).first()
        return v.value if v else 0

    def __repr__(self):
        """String representation of post."""
        return f'<Post {self.title[:40]}>'


class Vote(db.Model):
    __tablename__ = 'votes'
    id      = db.Column(db.Integer, primary_key=True)
    value   = db.Column(db.Integer, nullable=False)   # +1 or -1
    user_id = db.Column(db.Integer, db.ForeignKey('user_info.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('posts.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('user_id', 'post_id'),)


class Comment(db.Model):
    """
    Comment model - represents top-level comments on posts.
    Replies to comments are stored in the CommentReply table.
    """
    __tablename__ = 'comments'
    id        = db.Column(db.Integer, primary_key=True)
    content   = db.Column(db.Text, nullable=False)
    score     = db.Column(db.Integer, default=1)
    created_at= db.Column(db.DateTime, default=datetime.utcnow)
    user_id   = db.Column(db.Integer, db.ForeignKey('user_info.id'), nullable=False)
    post_id   = db.Column(db.Integer, db.ForeignKey('posts.id'), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('comments.id'), nullable=True)  # Keep for backward compatibility
    replies   = db.relationship('CommentReply', backref='comment', lazy='dynamic', cascade='all, delete-orphan')
    children  = db.relationship('Comment',
                                backref=db.backref('parent_comment', remote_side=[id]),
                                lazy='dynamic',
                                cascade='all, delete-orphan')


class CommentReply(db.Model):
    """
    CommentReply model - represents replies to comments.
    Separate from Comment table to track reply relationships explicitly.
    """
    __tablename__ = 'comment_replies'
    id         = db.Column(db.Integer, primary_key=True)
    content    = db.Column(db.Text, nullable=False)
    score      = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id    = db.Column(db.Integer, db.ForeignKey('user_info.id'), nullable=False)
    comment_id = db.Column(db.Integer, db.ForeignKey('comments.id'), nullable=False)


class PasswordResetToken(db.Model):
    __tablename__ = 'password_reset_tokens'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    token = db.Column(db.String(128), unique=True, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)

    user = db.relationship('User', backref=db.backref('reset_tokens', cascade='all, delete-orphan'))
