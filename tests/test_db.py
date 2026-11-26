from database.db import init_db
from services.auth import create_user,authenticate
def test_password_authentication():
 init_db()
 ok,msg=create_user('Test Runner','test_runner_civic','test-password-123','user');assert ok or 'already' in msg
 assert authenticate('test_runner_civic','test-password-123') is not None
 assert authenticate('test_runner_civic','wrong-password') is None
