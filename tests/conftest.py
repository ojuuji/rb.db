from common import DBFILE
import pytest
import re
import sqlite3


def regexp(pattern, value):
    return None if pattern is None or value is None else re.search(pattern, value) is not None


def basename(path):
    return None if path is None else path.rsplit('/', 1)[-1]


@pytest.fixture(scope='session')
def rbdb():
    conn = sqlite3.connect(DBFILE)
    conn.create_function('REGEXP', 2, regexp)
    conn.create_function('BASENAME', 1, basename)
    conn.execute('PRAGMA query_only = ON')
    cur = conn.cursor()

    yield cur

    cur.close()
    conn.close()
