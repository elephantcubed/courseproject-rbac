from functools import wraps

from flask import current_app, g, redirect, url_for

from . import authz_baseline, authz_hardened


POLICIES = {
    'baseline': authz_baseline,
    'rbac': authz_hardened,
}


def permission_required(permission):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if g.user is None:
                return redirect(url_for('auth.login'))
            POLICIES[current_app.config['AUTHZ_MODE']].authorize_permission(
                g.user, permission
            )
            return view(*args, **kwargs)
        return wrapped_view
    return decorator


def authorize_todo(todo, action):
    POLICIES[current_app.config['AUTHZ_MODE']].authorize_todo(g.user, todo, action)


def list_all_tasks():
    return POLICIES[current_app.config['AUTHZ_MODE']].list_all_tasks(g.user)
