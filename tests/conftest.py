import locale

from dbutils import TEST_DB_NAME, create_db, db_connection, setup_db, teardown_db
from psycopg import errors
import pytest

from pgspecial.main import PGSpecial

locale.setlocale(locale.LC_ALL, "")


@pytest.fixture(scope="module")
def connection():
    create_db(TEST_DB_NAME)
    connection = db_connection(TEST_DB_NAME)
    setup_db(connection)
    yield connection
    teardown_db(connection)
    connection.close()


@pytest.fixture
def postgres_fdw(connection):
    try:
        connection.execute("CREATE EXTENSION postgres_fdw")
    except errors.DuplicateObject:
        # Leave an existing installation in place.
        yield
    except (errors.InsufficientPrivilege, errors.UndefinedFile, errors.FeatureNotSupported) as exc:
        pytest.skip(f"Unable to create the postgres_fdw extension: {exc}")
    else:
        try:
            yield
        finally:
            connection.execute("DROP EXTENSION postgres_fdw")


@pytest.fixture
def cursor(connection):
    with connection.cursor() as cur:
        return cur


@pytest.fixture
def executor(connection):
    cur = connection.cursor()
    pgspecial = PGSpecial()

    def query_runner(sql):
        results = []
        for title, rows, headers, status in pgspecial.execute(cur=cur, sql=sql):
            if rows:
                results.extend((title, list(rows), headers, status))
            else:
                results.extend((title, None, headers, status))
        return results

    return query_runner
