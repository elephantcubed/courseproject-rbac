from flask import abort


ROLE_PERMISSIONS = {
    'user': frozenset({
        'todo:create',
        'todo:list:own',
        'todo:read:own',
        'todo:update:own',
        'todo:delete:own',
    }),
    'admin': frozenset({
        'todo:create',
        'todo:list:any',
        'todo:read:any',
        'todo:update:any',
        'todo:delete:any',
        'admin:tasks',
    }),
}


def has_permission(user, permission):
    return permission in ROLE_PERMISSIONS.get(user.role, frozenset())


def authorize_permission(user, permission):
    if permission == 'todo:list':
        scope = 'any' if user.role == 'admin' else 'own'
        permission = f'todo:list:{scope}'
    if not has_permission(user, permission):
        abort(403)


def authorize_todo(user, todo, action):
    scope = 'any' if user.role == 'admin' else 'own'
    if not has_permission(user, f'todo:{action}:{scope}'):
        abort(403)
    if scope == 'own' and todo.created_by != user.id:
        abort(403)


def list_all_tasks(user):
    return user.role == 'admin'
