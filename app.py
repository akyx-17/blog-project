import os, re, random
from datetime import datetime, timedelta
from flask import (Flask, render_template, redirect, url_for, flash,
                   request, abort, jsonify, session)
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_migrate import Migrate
from sqlalchemy import func, case
from slugify import slugify as _slugify

from config import Config
from models import db, User, UserInfo, PasswordResetToken, Post, Vote, Comment, CommentReply, Community, CommunityMember, Tag, post_tags
from forms  import RegisterForm, LoginForm, PostForm, CommentForm, CommunityForm, ProfileForm, SearchForm, PasswordResetRequestForm, PasswordResetForm
from logger_config import setup_logging, log_request_summary
from sanitizer import sanitize_html

app = Flask(__name__)
app.config.from_object(Config)

# Initialize logging
setup_logging(app)
log_request_summary(app)
db.init_app(app)
migrate = Migrate(app, db)

login_manager = LoginManager(app)
login_manager.login_view    = 'login'
login_manager.login_message = 'Please log in to do that.'
login_manager.login_message_category = 'info'

AVATAR_COLORS = ['#FF4500','#FF6534','#46D160','#0DD3BB','#25B79F',
                 '#A06EFF','#FFB000','#FF585B','#0079D3','#FF66AC']

@login_manager.user_loader
def load_user(uid): return User.query.get(int(uid))

# ── Admin decorator ────────────────────────────────────────────────────────────
from functools import wraps
def admin_required(f):
    """Decorator to require admin privileges."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.info.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

# ── Helpers ────────────────────────────────────────────────────────────────────
def unique_slug(text, model, existing_id=None):
    base = _slugify(text) or 'post'
    slug, n = base, 1
    while True:
        q = model.query.filter_by(slug=slug)
        if existing_id: q = q.filter(model.id != existing_id)
        if not q.first(): return slug
        slug = f"{base}-{n}"; n += 1

def hot_score(ups, downs, date):
    """Reddit-style hot ranking."""
    score = ups - downs
    order = 0
    if score > 0:  order = 1
    elif score < 0: order = -1
    sign  = 1 if score > 0 else (-1 if score < 0 else 0)
    z     = max(abs(score), 1)
    import math
    epoch = datetime(1970, 1, 1)
    seconds = (date - epoch).total_seconds() - 1134028003
    return round(sign * math.log10(z) + seconds / 45000, 7)

def get_sorted_posts(query, sort='hot'):
    if sort == 'new':
        return query.order_by(Post.created_at.desc())
    elif sort == 'top':
        return query.order_by(Post.score.desc())
    else:  # hot: age-weighted score (newer high-score posts bubble up)
        # SQLite doesn't support greatest(). Use SQLAlchemy case() to clamp age >= 1.
        age_seconds = func.strftime('%s', 'now') - func.strftime('%s', Post.created_at)
        safe_age = case((age_seconds > 1, age_seconds), else_=1)
        hot_value = Post.score / func.pow(safe_age + 2, 1.5)
        return query.order_by(hot_value.desc())

def time_ago(dt):
    diff = datetime.utcnow() - dt
    if diff.days > 365: return f"{diff.days//365}y ago"
    if diff.days > 30:  return f"{diff.days//30}mo ago"
    if diff.days > 0:   return f"{diff.days}d ago"
    h = diff.seconds // 3600
    if h > 0:           return f"{h}h ago"
    m = diff.seconds // 60
    return f"{m}m ago" if m > 0 else "just now"

app.jinja_env.globals['time_ago'] = time_ago

# ── Context processor ──────────────────────────────────────────────────────────
@app.context_processor
def inject_globals():
    top_communities = Community.query.order_by(Community.id).limit(10).all()
    search_form = SearchForm()
    return dict(top_communities=top_communities, search_form=search_form)

# ── Auth ───────────────────────────────────────────────────────────────────────
@app.route('/register', methods=['GET','POST'])
def register():
    if current_user.is_authenticated: return redirect(url_for('index'))
    form = RegisterForm()
    if form.validate_on_submit():
        u = User(username=form.username.data, email=form.email.data)
        u.set_password(form.password.data)
        db.session.add(u)
        db.session.flush()  # Get the user ID
        
        # Create UserInfo
        ui = UserInfo(id=u.id, avatar_color=random.choice(AVATAR_COLORS))
        db.session.add(ui)
        db.session.commit()
        
        app.logger.info(f"New user registered: {u.username} ({u.email})")
        flash('Account created! Welcome to Readit.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        # Check both email and username
        u = User.query.filter_by(email=form.identifier.data).first()
        if not u:
            u = User.query.filter_by(username=form.identifier.data).first()
        if u and u.check_password(form.password.data):
            login_user(u, remember=form.remember.data)
            app.logger.info(f"User {u.username} logged in")
            return redirect(request.args.get('next') or url_for('index'))
        app.logger.warning(f"Failed login attempt for: {form.identifier.data}")
        flash('Wrong email/username or password.', 'danger')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user(); return redirect(url_for('index'))
# ── Password reset ───────────────────────────────────────────────────────────────────
def _get_user_by_identifier(identifier):
    user = User.query.filter_by(email=identifier).first()
    if not user:
        user = User.query.filter_by(username=identifier).first()
    return user

@app.route('/forgot-password', methods=['GET','POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    form = PasswordResetRequestForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data, email=form.email.data).first()
        session['reset_user_id'] = user.id
        return redirect(url_for('reset_password_direct'))

    return render_template('forgot_password.html', form=form)


@app.route('/reset-password-direct', methods=['GET','POST'])
def reset_password_direct():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    user_id = session.get('reset_user_id')
    if not user_id:
        flash('Invalid reset request.', 'danger')
        return redirect(url_for('forgot_password'))
    
    user = User.query.get(user_id)
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('forgot_password'))
    
    form = PasswordResetForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        db.session.commit()
        session.pop('reset_user_id', None)
        flash('Password updated successfully! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('reset_password_direct.html', form=form, username=user.username)


@app.route('/reset-password/<token>', methods=['GET','POST'])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    prt = PasswordResetToken.query.filter_by(token=token).first()
    if not prt or prt.expires_at < datetime.utcnow():
        if prt:
            db.session.delete(prt); db.session.commit()
        flash('Password reset link is invalid or has expired.', 'danger')
        return redirect(url_for('forgot_password'))

    form = PasswordResetForm()
    if form.validate_on_submit():
        user = User.query.get(prt.user_id)
        if user:
            user.set_password(form.password.data)
            db.session.delete(prt)
            db.session.commit()
            flash('Your password has been reset. You can now log in.', 'success')
            return redirect(url_for('login'))
        flash('User not found. Please register.', 'danger')
        return redirect(url_for('register'))

    return render_template('reset_password.html', form=form)
# ── Home / Feed ────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    sort = request.args.get('sort', 'hot')
    try:
        page = max(1, int(request.args.get('page', 1)))  # Ensure page >= 1
    except (ValueError, TypeError):
        page = 1
    
    # Limit page size
    per_page = min(int(request.args.get('per_page', app.config['POSTS_PER_PAGE'])), 100)
    
    # Build query based on user authentication
    if current_user.is_authenticated:
        # Show public posts + own posts + posts user has access to
        base_q = Post.query.filter(
            Post.published == True
        ).filter(
            (Post.visibility == 'public') |
            (Post.user_id == current_user.info.id) |
            (Post.allowed_users.any(UserInfo.id == current_user.info.id))
        )
    else:
        # Show only public posts to unauthenticated users
        base_q = Post.query.filter_by(published=True, visibility='public')
    
    pagination = get_sorted_posts(base_q, sort).paginate(page=page, per_page=per_page, error_out=False)
    posts = pagination.items
    has_prev = pagination.has_prev
    has_next = pagination.has_next
    total = pagination.total
    return render_template('index.html', posts=posts, sort=sort, page=page,
                           has_prev=has_prev, has_next=has_next, total=total,
                           community=None)

# ── Search ─────────────────────────────────────────────────────────────────────
@app.route('/search')
def search():
    q = request.args.get('q', '').strip()
    if not q: return redirect(url_for('index'))

    tag_filter = Post.tags.any(Tag.name.ilike(f'%{q}%'))
    text_filter = (Post.title.ilike(f'%{q}%')) | (Post.content.ilike(f'%{q}%'))
    full_text_filter = text_filter | tag_filter
    
    # Build query based on user authentication for posts
    if current_user.is_authenticated:
        posts = Post.query.filter(
            Post.published == True,
            full_text_filter,
            (Post.visibility == 'public') |
            (Post.user_id == current_user.info.id) |
            (Post.allowed_users.any(UserInfo.id == current_user.info.id))
        ).order_by(Post.created_at.desc()).all()
    else:
        posts = Post.query.filter(
            Post.published == True,
            Post.visibility == 'public',
            full_text_filter
        ).order_by(Post.created_at.desc()).all()

    subs = Community.query.filter(
        (Community.name.ilike(f'%{q}%')) | (Community.display_name.ilike(f'%{q}%'))
    ).all()
    return render_template('search.html', posts=posts, subs=subs, q=q)

# ── Communities ─────────────────────────────────────────────────────────────────
@app.route('/c/<name>')
def community(name):
    comm = Community.query.filter_by(name=name).first_or_404()
    sort = request.args.get('sort', 'hot')
    try:
        page = max(1, int(request.args.get('page', 1)))  # Ensure page >= 1
    except (ValueError, TypeError):
        page = 1
    
    # Limit page size
    per_page = min(int(request.args.get('per_page', app.config['POSTS_PER_PAGE'])), 100)
    
    # Filter by visibility
    if current_user.is_authenticated:
        base_q = Post.query.filter(
            Post.published == True,
            Post.community_id == comm.id,
            (Post.visibility == 'public') |
            (Post.user_id == current_user.info.id) |
            (Post.allowed_users.any(UserInfo.id == current_user.info.id))
        )
    else:
        base_q = Post.query.filter_by(published=True, community_id=comm.id, visibility='public')
    
    pagination = get_sorted_posts(base_q, sort).paginate(page=page, per_page=per_page, error_out=False)
    posts = pagination.items
    has_prev = pagination.has_prev
    has_next = pagination.has_next
    is_member = False
    if current_user.is_authenticated:
        is_member = CommunityMember.query.filter_by(
            user_id=current_user.info.id, community_id=comm.id).first() is not None
    return render_template('community.html', community=comm, posts=posts, sort=sort,
                           page=page, has_prev=has_prev, has_next=has_next,
                           is_member=is_member)

@app.route('/c/<name>/join', methods=['POST'])
@login_required
def join_community(name):
    comm = Community.query.filter_by(name=name).first_or_404()
    existing = CommunityMember.query.filter_by(user_id=current_user.info.id, community_id=comm.id).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
        return jsonify({'joined': False, 'count': comm.member_count})
    m = CommunityMember(user_id=current_user.info.id, community_id=comm.id)
    db.session.add(m); db.session.commit()
    return jsonify({'joined': True, 'count': comm.member_count})

@app.route('/communities', methods=['GET','POST'])
def communities():
    form = CommunityForm()
    if form.validate_on_submit():
        if not current_user.is_authenticated:
            return redirect(url_for('login'))
        # validate name
        clean = re.sub(r'[^a-zA-Z0-9_]', '', form.name.data)
        if Community.query.filter_by(name=clean).first():
            flash('Community name already taken.', 'danger')
        else:
            comm = Community(name=clean, display_name=form.display_name.data,
                            description=form.description.data,
                            banner_color=form.banner_color.data or '#FF4500',
                            creator_id=current_user.info.id)
            db.session.add(comm)
            # auto-join creator
            db.session.flush()
            m = CommunityMember(user_id=current_user.info.id, community_id=comm.id)
            db.session.add(m)
            db.session.commit()
            flash(f'{clean} community created!', 'success')
            return redirect(url_for('community', name=clean))
    communities_list = Community.query.order_by(Community.id).all()
    return render_template('communities.html', form=form, communities=communities_list)

# ── Posts ──────────────────────────────────────────────────────────────────────
@app.route('/submit', methods=['GET','POST'])
@login_required
def submit():
    form = PostForm()
    communities_list = Community.query.all()
    form.community.choices = [(0, '— Choose a community —')] + [(c.id, c.name) for c in communities_list]
    # Populate allowed_users with all registered users
    all_users = UserInfo.query.all()
    form.allowed_users.choices = [(u.id, u.user.username) for u in all_users]
    if form.validate_on_submit():
        slug = unique_slug(form.title.data, Post)
        # Sanitize content to prevent XSS
        content = sanitize_html(form.content.data) if form.content.data else ''
        post = Post(
            title=form.title.data, slug=slug,
            content=content,
            post_type=form.post_type.data,
            link_url=form.link_url.data or '',
            is_nsfw=form.is_nsfw.data,
            published=form.published.data,
            user_id=current_user.info.id,
            community_id=form.community.data if form.community.data != 0 else None,
            visibility=form.visibility.data,
            upvotes=1, downvotes=0, score=1
        )
        # Add allowed users for private posts
        if form.visibility.data == 'private' and form.allowed_users.data:
            for user_id in form.allowed_users.data:
                user = UserInfo.query.get(user_id)
                if user:
                    post.allowed_users.append(user)
        if form.tags.data:
            for t in [x.strip() for x in form.tags.data.split(',') if x.strip()]:
                tag = Tag.query.filter_by(name=t).first()
                if not tag:
                    tag = Tag(name=t, slug=_slugify(t) or t)
                    db.session.add(tag)
                post.tags.append(tag)
        db.session.add(post)
        # auto upvote own post
        db.session.flush()
        vote = Vote(value=1, user_id=current_user.info.id, post_id=post.id)
        db.session.add(vote)
        db.session.commit()
        app.logger.info(f"User {current_user.id} created post: {post.slug}")
        flash('Post published!', 'success')
        return redirect(url_for('post_detail', slug=post.slug))
    comm_name = request.args.get('comm')
    if comm_name:
        comm = Community.query.filter_by(name=comm_name).first()
        if comm: form.community.data = comm.id
    return render_template('submit.html', form=form)

@app.route('/post/<slug>', methods=['GET','POST'])
def post_detail(slug):
    post = Post.query.filter_by(slug=slug, published=True).first_or_404()
    
    # Check if user has permission to view this post
    if current_user.is_authenticated:
        if not post.can_view(current_user.info.id):
            abort(403)
    else:
        # Non-authenticated users can only view public posts
        if post.visibility != 'public':
            abort(403)
    
    form = CommentForm()
    if form.validate_on_submit():
        if not current_user.is_authenticated:
            return redirect(url_for('login'))
        parent_id = request.form.get('parent_id', type=int)
        # Sanitize comment content to prevent XSS
        sanitized_content = sanitize_html(form.content.data) if form.content.data else ''
        c = Comment(content=sanitized_content, user_id=current_user.info.id,
                    post_id=post.id, parent_id=parent_id, score=1)
        db.session.add(c)
        db.session.commit()
        app.logger.info(f"User {current_user.id} commented on post {post.slug}")
        flash('Comment posted!', 'success')
        return redirect(url_for('post_detail', slug=slug) + '#comments')
    user_vote = post.user_vote(current_user.info.id) if current_user.is_authenticated else 0
    top_comments = Comment.query.filter_by(post_id=post.id, parent_id=None)\
                         .order_by(Comment.score.desc()).all()
    return render_template('post.html', post=post, form=form,
                           user_vote=user_vote, top_comments=top_comments)

@app.route('/post/<slug>/edit', methods=['GET','POST'])
@login_required
def edit_post(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    if post.author != current_user.info and not current_user.info.is_admin: abort(403)
    form = PostForm(obj=post)
    communities_list = Community.query.all()
    all_users = UserInfo.query.all()
    form.community.choices = [(0,'— Choose a community —')] + [(c.id,c.name) for c in communities_list]
    form.allowed_users.choices = [(u.id, u.user.username) for u in all_users]
    if request.method == 'GET':
        form.community.data = post.community_id or 0
        form.tags.data = ', '.join(t.name for t in post.tags)
        form.post_type.data = post.post_type
        form.visibility.data = post.visibility
        form.allowed_users.data = [u.id for u in post.allowed_users]
    if form.validate_on_submit():
        post.title     = form.title.data
        post.slug      = unique_slug(form.title.data, Post, post.id)
        post.content   = sanitize_html(form.content.data) if form.content.data else ''
        post.link_url  = form.link_url.data or ''
        post.post_type = form.post_type.data
        post.is_nsfw   = form.is_nsfw.data
        post.published = form.published.data
        post.visibility = form.visibility.data
        post.community_id = form.community.data if form.community.data != 0 else None
        # Update allowed users
        post.allowed_users = []
        if form.visibility.data == 'private' and form.allowed_users.data:
            for user_id in form.allowed_users.data:
                user = UserInfo.query.get(user_id)
                if user:
                    post.allowed_users.append(user)
        post.tags = []
        if form.tags.data:
            for t in [x.strip() for x in form.tags.data.split(',') if x.strip()]:
                tag = Tag.query.filter_by(name=t).first()
                if not tag:
                    tag = Tag(name=t, slug=_slugify(t) or t); db.session.add(tag)
                post.tags.append(tag)
        db.session.commit()
        return redirect(url_for('post_detail', slug=post.slug))
    return render_template('edit_post.html', form=form, post=post)

@app.route('/post/<slug>/delete', methods=['POST'])
@login_required
def delete_post(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    if post.author != current_user.info and not current_user.info.is_admin: abort(403)
    comm_name = post.community.name if post.community else None
    db.session.delete(post); db.session.commit()
    if comm_name: return redirect(url_for('community', name=comm_name))
    return redirect(url_for('index'))

# ── Voting ─────────────────────────────────────────────────────────────────────
@app.route('/vote/<int:post_id>/<value>', methods=['POST'])
@login_required
def vote(post_id, value):
    try:
        value = int(value)
    except ValueError:
        return jsonify({'error': 'invalid'}), 400
    if value not in (1, -1): return jsonify({'error': 'invalid'}), 400
    post = Post.query.get_or_404(post_id)
    existing = Vote.query.filter_by(user_id=current_user.info.id, post_id=post_id).first()
    if existing:
        if existing.value == value:          # un-vote
            post.upvotes   -= (1 if value == 1 else 0)
            post.downvotes -= (1 if value == -1 else 0)
            db.session.delete(existing)
        else:                                # flip vote
            post.upvotes   += (1 if value == 1 else -1)
            post.downvotes += (1 if value == -1 else -1)
            existing.value = value
    else:                                    # new vote
        post.upvotes   += (1 if value == 1 else 0)
        post.downvotes += (1 if value == -1 else 0)
        db.session.add(Vote(value=value, user_id=current_user.info.id, post_id=post_id))
    post.score = post.upvotes - post.downvotes
    db.session.commit()
    app.logger.info(f"User {current_user.info.id} voted on post {post_id} with value {value}")
    return jsonify({'score': post.score, 'upvotes': post.upvotes, 'downvotes': post.downvotes})

# ── User profiles ─────────────────────────────────────────────────────────────
@app.route('/u/<username>')
def user_profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    tab  = request.args.get('tab', 'posts')
    
    # Show all posts if viewing own profile, otherwise only public posts
    if current_user.is_authenticated and current_user == user:
        posts = Post.query.filter_by(user_id=user.id, published=True).order_by(Post.created_at.desc()).all()
    else:
        posts = Post.query.filter_by(user_id=user.id, published=True, visibility='public').order_by(Post.created_at.desc()).all()
    
    comments = Comment.query.filter_by(user_id=user.id).order_by(Comment.created_at.desc()).limit(50).all()
    return render_template('user_profile.html', user=user, posts=posts, comments=comments, tab=tab)

@app.route('/settings', methods=['GET','POST'])
@login_required
def settings():
    form = ProfileForm(obj=current_user.info)
    if form.validate_on_submit():
        current_user.username = form.username.data
        current_user.info.bio = form.bio.data
        db.session.commit()
        flash('Settings saved!', 'success')
        return redirect(url_for('settings'))
    my_posts = Post.query.filter_by(user_id=current_user.id).order_by(Post.created_at.desc()).all()
    return render_template('settings.html', form=form, my_posts=my_posts)

# ── Admin routes ───────────────────────────────────────────────────────────────
@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    """Admin dashboard with site statistics and management tools."""
    stats = {
        'total_users': User.query.count(),
        'total_posts': Post.query.count(),
        'total_comments': Comment.query.count(),
        'total_communities': Community.query.count(),
    }
    users = User.query.order_by(User.created_at.desc()).limit(50).all()
    flagged_posts = Post.query.filter_by(is_flagged=True).order_by(Post.created_at.desc()).all()
    
    # Simple activity log (in real implementation, use a separate Activity model)
    recent_logs = []
    
    return render_template('admin/dashboard.html', stats=stats, users=users,
                           flagged_posts=flagged_posts, recent_logs=recent_logs)

@app.route('/admin/user/<int:user_id>/ban', methods=['POST'])
@login_required
@admin_required
def admin_ban_user(user_id):
    """Ban a user from the platform."""
    user = User.query.get_or_404(user_id)
    if user.info.is_admin:
        flash('Cannot ban an admin user', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    user.info.is_banned = True
    db.session.commit()
    app.logger.warning(f"User {current_user.info.id} banned user {user_id}")
    flash(f'User {user.username} has been banned.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/user/<int:user_id>/unban', methods=['POST'])
@login_required
@admin_required
def admin_unban_user(user_id):
    """Unban a user from the platform."""
    user = User.query.get_or_404(user_id)
    user.info.is_banned = False
    db.session.commit()
    app.logger.warning(f"User {current_user.info.id} unbanned user {user_id}")
    flash(f'User {user.username} has been unbanned.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/post/<int:post_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_post(post_id):
    """Delete a post as an admin."""
    post = Post.query.get_or_404(post_id)
    slug = post.slug
    db.session.delete(post)
    db.session.commit()
    app.logger.warning(f"Admin {current_user.id} deleted post {post_id}")
    flash('Post deleted.', 'success')
    return redirect(url_for('admin_dashboard'))

# ── Error handlers ─────────────────────────────────────────────────────────────
@app.errorhandler(403)
def e403(e):
    app.logger.warning(f"403 Forbidden: {request.path} - User: {current_user.id if current_user.is_authenticated else 'Anonymous'}")
    return render_template('errors/403.html'), 403

@app.errorhandler(400)
def e400(e):
    app.logger.error(f"400 Bad Request: {request.path} - {str(e)}")
    return jsonify({'error': 'Bad request'}), 400

@app.errorhandler(500)
def e500(e):
    db.session.rollback()
    app.logger.error(f"500 Internal Server Error: {request.path} - {str(e)}", exc_info=True)
    flash('Something went wrong. Our team has been notified.', 'danger')
    return render_template('errors/500.html' if os.path.exists('templates/errors/500.html') else 'errors/404.html'), 500

@app.errorhandler(429)
def ratelimit_handler(e):
    app.logger.warning(f"Rate limit exceeded: {request.path} - User: {current_user.id if current_user.is_authenticated else request.remote_addr}")
    flash('Too many requests. Please slow down.', 'danger')
    return jsonify({'error': 'Rate limit exceeded'}), 429

# ── CLI commands ───────────────────────────────────────────────────────────────
@app.cli.command('init-db')
def init_db():
    db.create_all()
    # seed default communities
    if not Community.query.first():
        for data in [
            ('announcements','Announcements','Official announcements.','#FF4500'),
            ('general','General','General discussion about everything.','#0079D3'),
            ('technology','Technology','The latest in tech news.','#46D160'),
            ('askreddit','AskReddit','Ask the community anything!','#FFB000'),
            ('programming','Programming','Code, algorithms, and software development.','#0084FF'),
            ('gaming','Gaming','Discuss games, consoles, and esports.','#FF4500'),
            ('science','Science','Discovery and discussion of scientific topics.','#00BEBE'),
            ('movies','Movies','Film news, reviews, and recommendations.','#D9007F'),
            ('books','Books','Fiction, nonfiction, and reading lists.','#6A5AFF'),
            ('music','Music','Artists, albums, and live performances.','#25B79F'),
        ]:
            db.session.add(Community(name=data[0], display_name=data[1],
                                     description=data[2], banner_color=data[3]))
        db.session.commit()
    print('Database initialised with seed data.')

if __name__ == '__main__':
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(debug=debug_mode)