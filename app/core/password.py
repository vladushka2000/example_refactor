import bcrypt
from passlib.context import CryptContext
import hashlib

# Опция 1: Использовать passlib с правильной конфигурацией
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12
)

def hash_password(password: str) -> str:
    """Хеширование пароля с passlib"""
    # Обрезаем до 72 байт если нужно
    password_bytes = password.encode('utf-8')
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
        password = password_bytes.decode('utf-8', errors='ignore')
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверка пароля с passlib"""
    try:
        # Обрезаем до 72 байт если нужно
        password_bytes = plain_password.encode('utf-8')
        if len(password_bytes) > 72:
            password_bytes = password_bytes[:72]
            plain_password = password_bytes.decode('utf-8', errors='ignore')
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return False

# Опция 2: Использовать bcrypt напрямую (если passlib не работает)
def hash_password_bcrypt(password: str) -> str:
    """Хеширование пароля напрямую через bcrypt"""
    password_bytes = password.encode('utf-8')
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')

def verify_password_bcrypt(plain_password: str, hashed_password: str) -> bool:
    """Проверка пароля напрямую через bcrypt"""
    try:
        password_bytes = plain_password.encode('utf-8')
        if len(password_bytes) > 72:
            password_bytes = password_bytes[:72]
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except Exception:
        return False

# Выбираем рабочий метод
try:
    # Пробуем passlib
    test_hash = hash_password("test")
    if verify_password("test", test_hash):
        print("Using passlib for password hashing")
        get_password_hash = hash_password
        verify_password_func = verify_password
    else:
        raise Exception("Passlib verification failed")
except Exception as e:
    print(f"Passlib failed, using bcrypt directly: {e}")
    get_password_hash = hash_password_bcrypt
    verify_password_func = verify_password_bcrypt