from app.core.rbac import require_roles


def test_require_roles_callable():
    dep = require_roles('OrgAdmin')
    assert callable(dep)
