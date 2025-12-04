import os

class Config:
    # VULNERABLE: Weak secret key
    SECRET_KEY = '12345'  
    
    # VULNERABLE: Debug mode enabled in production
    DEBUG = True
    
    # Database Configuration (VULNERABLE: Hardcoded)
    DB_HOST = 'localhost'
    DB_USER = 'root'
    DB_PASSWORD = 'root'
    DB_NAME = 'healthcare_db'
    
    # JWT Configuration (VULNERABLE: Weak settings)
    JWT_SECRET_KEY = 'jwt-secret-key-123'  # VULNERABLE: Weak key
    JWT_TOKEN_LOCATION = ['headers']
    JWT_ACCESS_TOKEN_EXPIRES = False  # VULNERABLE: No expiration
    
    # File Upload Configuration (VULNERABLE: No restrictions)
    UPLOAD_FOLDER = 'static/uploads'
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB - VULNERABLE: Too large
    ALLOWED_EXTENSIONS = set()  # VULNERABLE: All file types allowed
    
    # CORS (VULNERABLE: Allows all origins)
    CORS_ORIGINS = '*'