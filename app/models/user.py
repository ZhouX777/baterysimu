import json
import os
import hashlib
from datetime import datetime
from typing import Dict, List, Optional


class User:
    def __init__(self, user_id: str = None, username: str = None, email: str = None,
                 password_hash: str = None, created_at: str = None):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.created_at = created_at or datetime.now().isoformat()

    @staticmethod
    def hash_password(password: str) -> str:
        """对密码进行哈希处理"""
        return hashlib.sha256(password.encode()).hexdigest()

    def check_password(self, password: str) -> bool:
        """验证密码"""
        return self.password_hash == self.hash_password(password)

    def to_dict(self) -> Dict:
        """转换为字典格式"""
        return {
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'password_hash': self.password_hash,
            'created_at': self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'User':
        """从字典创建用户对象"""
        return cls(
            user_id=data.get('user_id'),
            username=data.get('username'),
            email=data.get('email'),
            password_hash=data.get('password_hash'),
            created_at=data.get('created_at')
        )


class UserManager:
    def __init__(self, data_file: str = 'data/users.json'):
        self.data_file = data_file
        self._ensure_data_file()

    def _ensure_data_file(self):
        """确保数据文件存在"""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        if not os.path.exists(self.data_file):
            with open(self.data_file, 'w') as f:
                json.dump({}, f)

    def _load_users(self) -> Dict[str, Dict]:
        """加载用户数据"""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def _save_users(self, users: Dict[str, Dict]):
        """保存用户数据"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=2, ensure_ascii=False)

    def create_user(self, username: str, email: str, password: str) -> Optional[User]:
        """创建新用户"""
        users = self._load_users()

        # 检查用户名和邮箱是否已存在
        for user_data in users.values():
            if user_data['username'] == username:
                raise ValueError("Username already exists")
            if user_data['email'] == email:
                raise ValueError("Email already exists")

        # 生成用户ID
        user_id = hashlib.md5(f"{username}{email}{datetime.now()}".encode()).hexdigest()

        # 创建用户
        user = User(
            user_id=user_id,
            username=username,
            email=email,
            password_hash=User.hash_password(password)
        )

        # 保存用户
        users[user_id] = user.to_dict()
        self._save_users(users)

        return user

    def get_user_by_username(self, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        users = self._load_users()
        for user_data in users.values():
            if user_data['username'] == username:
                return User.from_dict(user_data)
        return None

    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """根据用户ID获取用户"""
        users = self._load_users()
        user_data = users.get(user_id)
        if user_data:
            return User.from_dict(user_data)
        return None

    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """验证用户登录"""
        user = self.get_user_by_username(username)
        if user and user.check_password(password):
            return user
        return None