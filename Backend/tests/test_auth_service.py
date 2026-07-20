from app.core.security import get_password_hash, verify_password, create_access_token, decode_token

def test_password_hashing():
    password = "secret_password"
    hashed = get_password_hash(password)
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("wrong_password", hashed) is False

def test_jwt_flow():
    user_id = "11111111-1111-1111-1111-111111111111"
    token, jti = create_access_token(user_id)
    assert token is not None
    assert jti is not None
    
    payload = decode_token(token)
    assert payload is not None
    assert payload["sub"] == user_id
    assert payload["jti"] == jti
    assert payload["type"] == "access"
