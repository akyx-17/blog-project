"""
Input sanitization utilities for Readit.
Prevents XSS and other injection attacks.
"""

import bleach
from urllib.parse import urlparse

# Allowed HTML tags and attributes for rich text content
ALLOWED_TAGS = ['p', 'br', 'strong', 'em', 'u', 'code', 'pre', 'blockquote', 'a', 'ul', 'ol', 'li']
ALLOWED_ATTRIBUTES = {'a': ['href', 'title', 'target']}

def sanitize_html(text, allowed_tags=ALLOWED_TAGS, allowed_attrs=ALLOWED_ATTRIBUTES):
    """
    Sanitize HTML content to prevent XSS attacks.
    
    Args:
        text (str): Raw HTML text to sanitize
        allowed_tags (list): HTML tags to allow
        allowed_attrs (dict): Attributes to allow per tag
        
    Returns:
        str: Sanitized HTML
    """
    if not text:
        return ""
    
    # Clean HTML
    cleaned = bleach.clean(text, tags=allowed_tags, attributes=allowed_attrs, strip=True)
    
    # Additional linkify (convert URLs to links)
    return bleach.linkify(cleaned, callbacks=[_nofollow_callback], skip_tags=['code', 'pre'])

def _nofollow_callback(attrs, new=False):
    """Add rel="nofollow" to external links."""
    p = urlparse(attrs['href'])
    
    # Check if link is external
    if p.netloc and p.netloc != 'readit.local':
        if 'rel' in attrs:
            if 'nofollow' not in attrs['rel']:
                attrs['rel'].append('nofollow')
        else:
            attrs['rel'] = ['nofollow']
    
    return attrs

def sanitize_username(username):
    """
    Validate and sanitize username.
    
    Args:
        username (str): Raw username
        
    Returns:
        str: Sanitized username or empty string if invalid
    """
    if not username:
        return ""
    
    # Remove dangerous characters, only allow alphanumeric, dash, underscore
    import re
    username = re.sub(r'[^a-zA-Z0-9_-]', '', username)
    
    # Limit length
    return username[:30]

def sanitize_url(url):
    """
    Validate and sanitize URL.
    
    Args:
        url (str): Raw URL
        
    Returns:
        str: Validated URL or empty string if invalid
    """
    if not url:
        return ""
    
    # Check protocol
    if not url.startswith(('http://', 'https://')):
        return ""
    
    # Basic length check
    if len(url) > 2000:
        return ""
    
    # Don't allow javascript: or data: URLs
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            return ""
    except Exception:
        return ""
    
    return url

def sanitize_email(email):
    """
    Validate and sanitize email.
    
    Args:
        email (str): Raw email
        
    Returns:
        str: Validated email or empty string if invalid
    """
    if not email:
        return ""
    
    email = email.lower().strip()
    
    # Basic validation
    if '@' not in email or len(email) < 5 or len(email) > 254:
        return ""
    
    return email
