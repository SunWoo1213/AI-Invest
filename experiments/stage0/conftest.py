import copy

import pytest

from tables import load_glossary, load_tables


@pytest.fixture(scope="session")
def pristine_tables():
    return load_tables()


@pytest.fixture
def tables(pristine_tables):
    return copy.deepcopy(pristine_tables)


@pytest.fixture(scope="session")
def glossary():
    return load_glossary()
