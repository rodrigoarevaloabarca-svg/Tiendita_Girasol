import pytest


@pytest.fixture(scope="session")
def django_db_setup(django_db_blocker):
    import os
    import tempfile
    from django.conf import settings
    from django.core.management import call_command

    # Create temp database file
    db_file = tempfile.NamedTemporaryFile(suffix=".sqlite3", delete=False)
    db_file.close()
    settings.DATABASES["default"]["NAME"] = db_file.name

    with django_db_blocker.unblock():
        call_command("migrate", "--run-syncdb", verbosity=0)
