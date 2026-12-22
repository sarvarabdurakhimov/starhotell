from io import StringIO

import pytest
from django.core.management import call_command

from apps.users.models import User


def _seed():
    out = StringIO()
    call_command('seed_hms_data', stdout=out)
    return out.getvalue()


@pytest.mark.django_db
def test_seed_has_no_fixed_password_and_keeps_existing(monkeypatch):
    for name in ('SEED_ADMIN_PASSWORD', 'SEED_OWNER_PASSWORD', 'SEED_MANAGER_PASSWORD'):
        monkeypatch.delenv(name, raising=False)
    out = _seed()
    admin = User.objects.get(email='admin@hms.com')
    assert not admin.check_password('AdminPassword123!')
    assert 'New account: admin@hms.com / ' in out

    admin.set_password('Real-secret-1')
    admin.save()
    out = _seed()
    admin.refresh_from_db()
    assert admin.check_password('Real-secret-1')
    assert 'New account' not in out


@pytest.mark.django_db
def test_seed_password_from_env(monkeypatch):
    monkeypatch.setenv('SEED_ADMIN_PASSWORD', 'From-env-pass-1')
    _seed()
    assert User.objects.get(email='admin@hms.com').check_password('From-env-pass-1')
