"""
Authentication Tests

인증 관련 단위 테스트
"""

import pytest
from src.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_totp_secret,
    verify_totp,
)


class TestPasswordHashing:
    """비밀번호 해싱 테스트"""

    def test_hash_password(self):
        """비밀번호 해싱 테스트"""
        password = "test_password_123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert hashed.startswith("$2b$")  # bcrypt prefix

    def test_verify_correct_password(self):
        """올바른 비밀번호 검증"""
        password = "test_password_123"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True

    def test_verify_wrong_password(self):
        """잘못된 비밀번호 검증"""
        password = "test_password_123"
        hashed = get_password_hash(password)
        
        assert verify_password("wrong_password", hashed) is False


class TestJWTTokens:
    """JWT 토큰 테스트"""

    def test_create_access_token(self):
        """Access Token 생성"""
        token = create_access_token(subject=1)
        
        assert token is not None
        assert len(token) > 50

    def test_decode_access_token(self):
        """Access Token 디코딩"""
        user_id = 42
        token = create_access_token(subject=user_id)
        payload = decode_token(token)
        
        assert payload["sub"] == str(user_id)
        assert payload["type"] == "access"

    def test_create_refresh_token(self):
        """Refresh Token 생성"""
        token = create_refresh_token(subject=1)
        payload = decode_token(token)
        
        assert payload["type"] == "refresh"
        assert "jti" in payload  # JWT ID


class TestTOTP:
    """2FA TOTP 테스트"""

    def test_generate_secret(self):
        """TOTP 시크릿 생성"""
        secret = generate_totp_secret()
        
        assert len(secret) == 32  # Base32 encoded

    def test_verify_totp(self):
        """TOTP 코드 검증 (실제 OTP 없이 시크릿 형식만 확인)"""
        import pyotp
        
        secret = generate_totp_secret()
        totp = pyotp.TOTP(secret)
        current_code = totp.now()
        
        assert verify_totp(secret, current_code) is True

    def test_verify_wrong_totp(self):
        """잘못된 TOTP 코드"""
        secret = generate_totp_secret()
        
        assert verify_totp(secret, "000000") is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
