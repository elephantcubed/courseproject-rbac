"""Intentionally vulnerable policy for the local-only demonstration."""


def authorize_permission(user, permission):
    pass


def authorize_todo(user, todo, action):
    pass


def list_all_tasks(user):
    return True
