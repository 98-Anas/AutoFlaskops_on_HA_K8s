"""Password hashing on sign-up and checking on login."""
from unittest.mock import MagicMock, patch

from werkzeug.security import generate_password_hash

from app import password_matches


def test_hashed_password_matches():
    stored = generate_password_hash('s3cret-pass')
    assert password_matches(stored, 's3cret-pass')
    assert not password_matches(stored, 'wrong')


def test_legacy_plain_password_still_matches():
    assert password_matches('ahmed', 'ahmed')
    assert not password_matches('ahmed', 'ahmed2')


def test_empty_values_never_match():
    assert not password_matches('', '')
    assert not password_matches(None, 'x')
    assert not password_matches(generate_password_hash('x'), '')


@patch('app.mysql.connect')
def test_signup_stores_a_hash_not_the_password(mock_connect, client):
    cursor = MagicMock()
    cursor.fetchall.return_value = []
    mock_connect.return_value.cursor.return_value = cursor

    client.post('/signUp', data={
        'inputName': 'Test User',
        'inputEmail': 'test@example.com',
        'inputPassword': 'plain-password',
    })

    name, args = cursor.callproc.call_args[0]
    assert name == 'sp_createUser'
    stored = args[2]
    assert stored != 'plain-password'
    assert password_matches(stored, 'plain-password')
    # Fits the widened user_password column
    assert len(stored) <= 255


@patch('app.mysql.connect')
def test_login_with_hashed_password(mock_connect, client):
    cursor = MagicMock()
    cursor.fetchall.return_value = [
        [7, 'Test User', 'test@example.com', generate_password_hash('pw-123')]
    ]
    mock_connect.return_value.cursor.return_value = cursor

    ok = client.post('/validateLogin', data={
        'inputEmail': 'test@example.com', 'inputPassword': 'pw-123'})
    assert ok.status_code == 302

    bad = client.post('/validateLogin', data={
        'inputEmail': 'test@example.com', 'inputPassword': 'nope'})
    assert b'Wrong Email address or Password' in bad.data


@patch('app.mysql.connect')
def test_database_error_text_is_not_shown(mock_connect, client):
    mock_connect.side_effect = Exception("secret host db-01:3306 refused")
    response = client.post('/validateLogin', data={
        'inputEmail': 'a@b.c', 'inputPassword': 'x'})
    assert b'db-01' not in response.data
