import pytest

from sensores.geometria import preparar
from sensores.instancia import cargar_instancia


@pytest.fixture(scope="session")
def estudio():
    return cargar_instancia()


@pytest.fixture(scope="session")
def relaciones(estudio):
    return preparar(estudio)
