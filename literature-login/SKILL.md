---
name: literature-login
description: Literature database login simulation using Chrome DevTools MCP. Includes session management, cookie handling, and authenticated access to Web of Science, Scopus, and other academic databases.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Literature Database Login Simulation Skill

This skill provides capabilities for simulating login to academic databases using Chrome DevTools MCP. It enables authenticated access to restricted resources.

---

## Part 1: Overview

### 1.1 What is Login Simulation?

Login simulation enables:
- Automated browser-based login
- Session persistence
- Cookie management
- Authenticated API access

### 1.2 Available MCP Tools

We use Chrome DevTools MCP for browser automation:

| Tool | Function |
|------|----------|
| mcp_Chrome_DevTools_MCP_navigate_page | Navigate to URL |
| mcp_Chrome_DevTools_MCP_fill | Fill form fields |
| mcp_Chrome_DevTools_MCP_click | Click buttons |
| mcp_Chrome_DevTools_MCP_type_text | Type text |
| mcp_Chrome_DevTools_MCP_get_network_request | Capture requests |

---

## Part 2: Login Workflow

### 2.1 Basic Login Flow

```
[Open Browser] → [Navigate to Login] → [Enter Credentials] → [Submit] → [Capture Cookies]
```

### 2.2 Implementation

```python
async def login_to_database(url: str, credentials: Dict) -> Dict:
    """
    Login to academic database
    
    Args:
        url: Login page URL
        credentials: {'username': '...', 'password': '...'}
        
    Returns:
        Session information
    """
    # Step 1: Open browser and navigate
    await mcp_Chrome_DevTools_MCP_new_page(url=url)
    
    # Step 2: Wait for login form
    await mcp_Chrome_DevTools_MCP_wait_for(
        text=["username", "email", "login"],
        timeout=10000
    )
    
    # Step 3: Fill credentials
    await mcp_Chrome_DevTools_MCP_fill_form(elements=[
        {"uid": "username_field", "value": credentials['username']},
        {"uid": "password_field", "value": credentials['password']}
    ])
    
    # Step 4: Click login button
    await mcp_Chrome_DevTools_MCP_click(uid="login_button")
    
    # Step 5: Wait for redirect
    await mcp_Chrome_DevTools_MCP_wait_for(
        text=["dashboard", "home", "profile"],
        timeout=15000
    )
    
    return {"status": "logged_in", "timestamp": datetime.now().isoformat()}
```

---

## Part 3: Database-Specific Login

### 3.1 Web of Science

```python
WOS_LOGIN_CONFIG = {
    'url': 'https://www.webofscience.com/',
    'login_form': {
        'username_field': 'mat-header-cell-1',
        'password_field': 'mat-input-2',
        'submit_button': 'login-button'
    },
    'post_login_wait': ['search', 'my-research']
}


async def login_wos(credentials: Dict) -> Dict:
    """Login to Web of Science"""
    return await generic_login(WOS_LOGIN_CONFIG, credentials)
```

### 3.2 Scopus

```python
SCOPUS_LOGIN_CONFIG = {
    'url': 'https://www.scopus.com/',
    'login_form': {
        'username_field': 'email-field',
        'password_field': 'password-field',
        'submit_button': 'submit-id'
    },
    'post_login_wait': ['home', 'search']
}


async def login_scopus(credentials: Dict) -> Dict:
    """Login to Scopus"""
    return await generic_login(SCOPUS_LOGIN_CONFIG, credentials)
```

### 3.3 Google Scholar (via cookies)

```python
async def setup_scholar_session(cookies: List[Dict]) -> Dict:
    """
    Setup Google Scholar session with cookies
    
    Args:
        cookies: List of cookie dictionaries
    """
    # Navigate to scholar
    await mcp_Chrome_DevTools_MCP_navigate_page(
        url='https://scholar.google.com/'
    )
    
    # Set cookies
    for cookie in cookies:
        await set_cookie(cookie)
        
    return {'status': 'session_ready'}
```

---

## Part 3: Session Management

### 3.1 Cookie Capture

```python
async def capture_session_cookies() -> List[Dict]:
    """
    Capture current session cookies
    
    Returns:
        List of cookie dictionaries
    """
    # Method 1: Use JavaScript
    cookies = await evaluate_script("""
        document.cookie.split(';').map(c => {
            const [name, value] = c.trim().split('=');
            return {name, value};
        })
    """)
    
    # Method 2: Network request inspection
    requests = await mcp_Chrome_DevTools_MCP_list_network_requests()
    
    # Extract cookies from headers
    auth_cookies = []
    for req in requests:
        if 'auth' in req.get('url', ''):
            cookies = req.get('cookies', [])
            auth_cookies.extend(cookies)
            
    return auth_cookies
```

### 3.2 Session Persistence

```python
import json
from pathlib import Path

class SessionManager:
    def __init__(self, storage_path: str = './sessions'):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
    def save_session(self, name: str, session_data: Dict):
        """Save session to file"""
        filepath = self.storage_path / f"{name}.json"
        with open(filepath, 'w') as f:
            json.dump(session_data, f, indent=2)
            
    def load_session(self, name: str) -> Dict:
        """Load session from file"""
        filepath = self.storage_path / f"{name}.json"
        with open(filepath, 'r') as f:
            return json.load(f)
            
    def is_valid(self, session: Dict, max_age_hours: int = 24) -> bool:
        """Check if session is still valid"""
        import time
        session_time = session.get('timestamp', 0)
        current_time = time.time()
        age_hours = (current_time - session_time) / 3600
        return age_hours < max_age_hours
```

---

## Part 4: Handling Challenges

### 4.1 CAPTCHA Handling

```python
async def handle_captcha():
    """
    Handle CAPTCHA challenges
    
    Note: Some CAPTCHAs require human intervention
    """
    # Check for CAPTCHA
    page_snapshot = await mcp_Chrome_DevTools_MCP_take_snapshot()
    
    if 'captcha' in str(page_snapshot).lower():
        # Take screenshot for manual review
        await mcp_Chrome_DevTools_MCP_take_screenshot(
            filePath='captcha_required.png'
        )
        
        # Wait for manual resolution
        print("CAPTCHA required. Please resolve manually.")
        await mcp_Chrome_DevTools_MCP_wait_for(
            text=['search', 'dashboard'],
            timeout=120000  # 2 minutes
        )
        
    return {'captcha_resolved': True}
```

### 4.2 Two-Factor Authentication

```python
async def handle_2fa(backup_code: str = None):
    """
    Handle 2FA if enabled
    
    Args:
        backup_code: Backup code for 2FA
    """
    # Wait for 2FA input
    await mcp_Chrome_DevTools_MCP_wait_for(
        text=['verification code', '2fa', 'authenticator'],
        timeout=30000
    )
    
    if backup_code:
        # Enter backup code
        await mcp_Chrome_DevTools_MCP_fill(
            uid='2fa_input',
            value=backup_code
        )
        await mcp_Chrome_DevTools_MCP_click(uid='verify_button')
        
    return {'2fa_completed': True}
```

---

## Part 5: Rate Limiting

### 5.1 Rate Limit Handling

```python
import time
from functools import wraps

class RateLimiter:
    def __init__(self, max_requests: int, per_seconds: int):
        self.max_requests = max_requests
        self.per_seconds = per_seconds
        self.requests = []
        
    def wait_if_needed(self):
        """Wait if rate limit would be exceeded"""
        now = time.time()
        self.requests = [r for r in self.requests if now - r < self.per_seconds]
        
        if len(self.requests) >= self.max_requests:
            wait_time = self.per_seconds - (now - self.requests[0])
            if wait_time > 0:
                print(f"Rate limit reached. Waiting {wait_time:.1f}s")
                time.sleep(wait_time)
                
        self.requests.append(time.time())


# Database-specific rate limiters
WOS_RATE_LIMITER = RateLimiter(max_requests=10, per_seconds=60)
SCOPUS_RATE_LIMITER = RateLimiter(max_requests=20, per_seconds=60)
```

---

## Part 6: Best Practices

### 6.1 Ethical Guidelines

**Important Notes:**

1. **Terms of Service**: Always respect database ToS
2. **Personal Accounts**: Use personal/institutional credentials only
3. **Rate Limiting**: Don't overwhelm servers
4. **Data Usage**: Use captured data responsibly

### 6.2 Alternative Approaches

| Approach | Pros | Cons |
|----------|------|------|
| Official APIs | Reliable, allowed | May require subscription |
| Institutional Access | Full access | Requires university login |
| Open Access | Free, legal | Limited coverage |

---

## Part 7: Error Handling

### 7.1 Common Errors

```python
LOGIN_ERRORS = {
    'invalid_credentials': 'Username or password incorrect',
    'account_locked': 'Account temporarily locked',
    'ip_blocked': 'IP address blocked',
    'session_expired': 'Session timeout',
    'maintenance': 'Database under maintenance'
}

async def handle_login_error(error_type: str) -> Dict:
    """Handle specific login errors"""
    error_messages = {
        'invalid_credentials': 'Please check your credentials',
        'account_locked': 'Wait 30 minutes and try again',
        'ip_blocked': 'Use institutional network or VPN',
        'session_expired': 'Re-authenticate'
    }
    
    return {
        'error': error_type,
        'message': error_messages.get(error_type, 'Unknown error'),
        'action': 'manual_intervention_needed'
    }
```

---

## Part 8: Example Workflow

### Example: Automated Search with Login

```python
async def authenticated_search(query: str, database: str = 'wos'):
    """
    Perform authenticated search
    
    Args:
        query: Search query
        database: 'wos' or 'scopus'
    """
    # Step 1: Login
    credentials = load_credentials(database)
    login_result = await login_to_database(database, credentials)
    
    if not login_result['success']:
        return login_result
    
    # Step 2: Perform search
    await navigate_to_search(database)
    await perform_search(query)
    
    # Step 3: Capture results
    results = await extract_results()
    
    # Step 4: Logout
    await logout()
    
    return results
```

---

## Invocation Examples

This skill should be invoked when:
- "Login to Web of Science"
- "Access Scopus with authentication"
- "Manage academic database sessions"
- "Handle login challenges"
- "Capture authenticated cookies"
