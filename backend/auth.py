"""
CivicResolve AI — Authentication & RBAC
JWT-based authentication with role-based access control for multi-tier governance.
"""
import jwt
import bcrypt
import datetime
import functools
from flask import request, jsonify, g
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


def hash_password(password: str) -> str:
    """Hash password with bcrypt."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=config.BCRYPT_ROUNDS)).decode('utf-8')


def verify_password(password: str, hashed: str) -> bool:
    """Verify password against bcrypt hash."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


def generate_token(user_id: int, username: str, role: str, jurisdiction: str = "") -> str:
    """Generate JWT token with role claims."""
    payload = {
        "user_id": user_id,
        "username": username,
        "role": role,
        "jurisdiction": jurisdiction,
        "iat": datetime.datetime.utcnow(),
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=config.JWT_EXPIRY_HOURS)
    }
    return jwt.encode(payload, config.JWT_SECRET, algorithm="HS256")


def decode_token(token: str) -> dict:
    """Decode and validate JWT token."""
    try:
        return jwt.decode(token, config.JWT_SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def get_current_user():
    """Extract current user from Authorization header."""
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return None
    token = auth_header[7:]
    return decode_token(token)


def require_auth(f):
    """Decorator: require valid JWT token."""
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({"error": "Authentication required", "code": "AUTH_REQUIRED"}), 401
        g.current_user = user
        return f(*args, **kwargs)
    return decorated


def require_role(*allowed_roles):
    """Decorator: require specific role(s) for access.
    Implements RBAC — officials see only jurisdiction-relevant data,
    higher authorities see aggregated analytics only."""
    def decorator(f):
        @functools.wraps(f)
        def decorated(*args, **kwargs):
            user = get_current_user()
            if not user:
                return jsonify({"error": "Authentication required", "code": "AUTH_REQUIRED"}), 401
            if user['role'] not in allowed_roles and user['role'] != 'system_admin':
                return jsonify({
                    "error": "Insufficient permissions",
                    "code": "FORBIDDEN",
                    "required_roles": list(allowed_roles),
                    "your_role": user['role']
                }), 403
            g.current_user = user
            return f(*args, **kwargs)
        return decorated
    return decorator


def get_role_level(role: str) -> int:
    """Get the hierarchical level of a role."""
    role_info = config.ROLES.get(role, {})
    return role_info.get("level", 0)


def can_view_jurisdiction(user_role: str, user_jurisdiction: str, target_jurisdiction: str) -> bool:
    """Check if a user's role/jurisdiction allows viewing target jurisdiction data."""
    level = get_role_level(user_role)
    if level >= 5:  # Central/Admin — can see everything
        return True
    if level >= 4:  # State — can see state-level and below
        return target_jurisdiction.startswith("State-") or target_jurisdiction.startswith("District-") or \
               target_jurisdiction.startswith("Municipality-") or target_jurisdiction.startswith("Panchayath-")
    if level >= 3:  # District — can see district and below
        return user_jurisdiction in target_jurisdiction or target_jurisdiction.startswith(user_jurisdiction.split("-")[0])
    if level >= 2:  # Local officer — only own jurisdiction
        return user_jurisdiction == target_jurisdiction
    return False  # Citizens don't view jurisdiction data
