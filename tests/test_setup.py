import dotenv
import httpx


def test_setup_works():
    assert httpx.__version__
    assert dotenv.load_dotenv
