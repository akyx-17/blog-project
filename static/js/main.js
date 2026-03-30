/* ══════════════════════════════════════════════
   READIT — main.js
   Voting, Dropdowns, Theme, Join, Share
══════════════════════════════════════════════ */

// ── Theme ──────────────────────────────────────
const themeToggle = document.getElementById('themeToggle');
const html = document.documentElement;

const savedTheme = localStorage.getItem('theme') || 'light';
html.setAttribute('data-theme', savedTheme);

themeToggle?.addEventListener('click', () => {
  const next = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  html.setAttribute('data-theme', next);
  localStorage.setItem('theme', next);
});

// ── Dropdowns ──────────────────────────────────
function setupDropdown(btnId, dropdownId) {
  const btn  = document.getElementById(btnId);
  const drop = document.getElementById(dropdownId);
  if (!btn || !drop) return;
  
  btn.addEventListener('click', (e) => {
    e.stopPropagation();
    const isOpen = drop.classList.toggle('open');
    btn.setAttribute('aria-expanded', isOpen);
    document.querySelectorAll('.community-dropdown, .user-dropdown').forEach(d => {
      if (d !== drop) {
        d.classList.remove('open');
        if (d === document.getElementById('communityDropdown')) {
          document.getElementById('communityPickerBtn')?.setAttribute('aria-expanded', 'false');
        }
        if (d === document.getElementById('userDropdown')) {
          document.getElementById('userMenuBtn')?.setAttribute('aria-expanded', 'false');
        }
      }
    });
  });
  
  // Keyboard support: Escape to close
  drop.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      drop.classList.remove('open');
      btn.setAttribute('aria-expanded', 'false');
      btn.focus();
    }
  });
}
setupDropdown('communityPickerBtn', 'communityDropdown');
setupDropdown('userMenuBtn',        'userDropdown');

document.addEventListener('click', () => {
  document.querySelectorAll('.community-dropdown, .user-dropdown')
          .forEach(d => {
            d.classList.remove('open');
            if (d === document.getElementById('communityDropdown')) {
              document.getElementById('communityPickerBtn')?.setAttribute('aria-expanded', 'false');
            }
            if (d === document.getElementById('userDropdown')) {
              document.getElementById('userMenuBtn')?.setAttribute('aria-expanded', 'false');
            }
          });
});

// ── CSRF helper ────────────────────────────────
function getCookie(name) {
  const cookies = document.cookie.split(';');
  for (let i = 0; i < cookies.length; i++) {
    const cookie = cookies[i].trim();
    if (cookie.startsWith(name + '=')) {
      return decodeURIComponent(cookie.substring(name.length + 1));
    }
  }
  return '';
}

// ── Voting ─────────────────────────────────────
function castVote(btn) {
  const postId = parseInt(btn.dataset.post);
  const val    = parseInt(btn.dataset.val);

  // Validate inputs
  if (!Number.isInteger(postId) || postId <= 0) {
    console.error('Invalid post ID');
    return;
  }
  if (![1, -1].includes(val)) {
    console.error('Invalid vote value');
    return;
  }

  fetch(`/vote/${postId}/${val}`, {
    method: 'POST',
    headers: { 'X-CSRFToken': getCookie('csrf_token') }
  })
  .then(r => r.json())
  .then(data => {
    if (data.error) {
      console.error('Vote error:', data.error);
      return;
    }
    const scoreEl = document.getElementById(`score-${postId}`);
    if (scoreEl) scoreEl.textContent = data.score;

    const card  = btn.closest('.post-card, .post-expanded');
    if (card) {
      const upBtn   = card.querySelector('.vote-btn.upvote');
      const downBtn = card.querySelector('.vote-btn.downvote');
      const wasActive = btn.classList.contains('active');
      upBtn?.classList.remove('active');
      downBtn?.classList.remove('active');
      if (!wasActive) btn.classList.add('active');
    }
  })
  .catch(err => console.error('Vote error:', err));
}

// ── Reply toggle ───────────────────────────────
function toggleReply(commentId) {
  const form = document.getElementById(`reply-${commentId}`);
  if (!form) return;
  const isHidden = form.style.display === 'none' || form.style.display === '';
  form.style.display = isHidden ? 'block' : 'none';
  if (isHidden) form.querySelector('textarea')?.focus();
}

// ── Share ──────────────────────────────────────
function sharePost(url) {
  if (navigator.share) {
    navigator.share({ url });
  } else if (navigator.clipboard) {
    navigator.clipboard.writeText(url).then(() => showToast('Link copied!'));
  } else {
    prompt('Copy link:', url);
  }
}

function showToast(msg) {
  let stack = document.querySelector('.flash-stack');
  if (!stack) {
    stack = document.createElement('div');
    stack.className = 'flash-stack';
    document.body.appendChild(stack);
  }
  const toast = document.createElement('div');
  toast.className = 'flash flash-success';
  toast.innerHTML = `<span>${escapeHtml(msg)}</span><button class="flash-close" aria-label="Close notification" type="button">×</button>`;
  stack.appendChild(toast);
  
  // Event delegation for close button
  const closeBtn = toast.querySelector('.flash-close');
  closeBtn?.addEventListener('click', () => toast.remove());
  
  // Auto-dismiss
  const dismissTimeout = setTimeout(() => toast.remove(), 3000);
  
  // Clear timeout if manually closed
  closeBtn?.addEventListener('click', () => clearTimeout(dismissTimeout));
}

// ── HTML escape helper (for security) ────────
function escapeHtml(text) {
  const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  return text.replace(/[&<>"']/g, m => map[m]);
}

// ── Join community (AJAX) ──────────────────────
function toggleJoin(btn) {
  const commName = btn.dataset.community;
  fetch(`/c/${commName}/join`, {
    method: 'POST',
    headers: { 'X-CSRFToken': getCookie('csrf_token') }
  })
  .then(r => r.json())
  .then(data => {
    if (data.joined) {
      btn.textContent = 'Joined';
      btn.classList.add('joined');
    } else {
      btn.textContent = 'Join';
      btn.classList.remove('joined');
    }
  })
  .catch(err => console.error('Join error:', err));
}

// ── Submit page: switch post type ─────────────
function switchType(btn, type) {
  // Validate type
  if (!['text', 'link'].includes(type)) {
    console.error('Invalid post type');
    return;
  }
  
  document.querySelectorAll('.type-tab').forEach(t => {
    t.classList.remove('active');
    t.setAttribute('aria-selected', 'false');
  });
  btn.classList.add('active');
  btn.setAttribute('aria-selected', 'true');
  
  const inp = document.getElementById('postTypeInput');
  if (inp) inp.value = type;
  const text = document.querySelector('.text-section');
  const link = document.querySelector('.link-section');
  if (text) {
    text.style.display = type === 'text' ? 'block' : 'none';
    if (type === 'text') text.querySelector('textarea')?.focus();
  }
  if (link) {
    link.style.display = type === 'link' ? 'block' : 'none';
    if (type === 'link') link.querySelector('input')?.focus();
  }
}

// ── Auto-dismiss flashes ───────────────────────
document.querySelectorAll('.flash').forEach(f => {
  const timeout = setTimeout(() => f?.remove(), 4000);
  const closeBtn = f.querySelector('button');
  if (closeBtn) {
    closeBtn.addEventListener('click', () => {
      clearTimeout(timeout);
      f.remove();
    });
  }
});

// ── Ensure flash-stack exists ──────────────────
if (!document.querySelector('.flash-stack')) {
  const stack = document.createElement('div');
  stack.className = 'flash-stack';
  document.body.appendChild(stack);
}

// ── Tab navigation on submit page ──────────────
document.addEventListener('DOMContentLoaded', () => {
  const tablist = document.querySelector('[role="tablist"]');
  if (tablist) {
    const tabs = tablist.querySelectorAll('[role="tab"]');
    
    tabs.forEach((tab, index) => {
      // Remove old inline onclick handlers by delegating to this handler
      tab.addEventListener('click', (e) => {
        const type = tab.dataset.type;
        if (type) {
          // Remove click handler by calling switchType with proper validation
          tabs.forEach(t => {
            t.classList.remove('active');
            t.setAttribute('aria-selected', 'false');
          });
          tab.classList.add('active');
          tab.setAttribute('aria-selected', 'true');
          
          const inp = document.getElementById('postTypeInput');
          if (inp) inp.value = type;
          
          const text = document.getElementById('text-section');
          const link = document.getElementById('link-section');
          if (text) {
            text.style.display = type === 'text' ? 'block' : 'none';
            if (type === 'text') text.querySelector('textarea')?.focus();
          }
          if (link) {
            link.style.display = type === 'link' ? 'block' : 'none';
            if (type === 'link') link.querySelector('input')?.focus();
          }
        }
      });
      
      // Keyboard navigation for tabs
      tab.addEventListener('keydown', (e) => {
        let targetTab = null;
        if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
          targetTab = tabs[index + 1] || tabs[0];
        } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
          targetTab = tabs[index - 1] || tabs[tabs.length - 1];
        }
        if (targetTab) {
          e.preventDefault();
          targetTab.click();
          targetTab.focus();
        }
      });
    });
  }
});

// ── Share button event delegation ──────────────
document.addEventListener('click', (e) => {
  if (e.target.closest('#share-btn')) {
    const url = window.location.href;
    if (navigator.share) {
      navigator.share({ url }).catch(err => console.error('Share error:', err));
    } else if (navigator.clipboard) {
      navigator.clipboard.writeText(url).then(() => showToast('Link copied to clipboard!'));
    } else {
      prompt('Copy link:', url);
    }
  }
});