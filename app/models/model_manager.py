import json
import os
from typing import Dict, Optional
from pathlib import Path
from .battery import BatteryModel


class ModelManager:
    """Model对象管理器 - 管理每个用户的Model实例"""
    
    def __init__(self, data_dir: str = 'data/models'):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self._user_models: Dict[str, BatteryModel] = {}

    def get_user_model(self, user_id: str) -> BatteryModel:
        """获取用户的Model对象，如果不存在则创建新的"""
        if user_id not in self._user_models:
            # 尝试从文件加载
            model = self._load_user_model(user_id)
            if model is None:
                # 创建新的Model对象
                model = BatteryModel(user_id=user_id)
                self._save_user_model(user_id, model)
            
            self._user_models[user_id] = model
        
        return self._user_models[user_id]

    def save_user_model(self, user_id: str, model: BatteryModel = None):
        """保存用户的Model对象"""
        if model is None:
            model = self._user_models.get(user_id)
        
        if model:
            self._save_user_model(user_id, model)
            self._user_models[user_id] = model

    def _load_user_model(self, user_id: str) -> Optional[BatteryModel]:
        """从文件加载用户的Model对象"""
        model_file = self.data_dir / f"{user_id}_model.json"
        
        if not model_file.exists():
            return None
        
        try:
            with open(model_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            model = BatteryModel(user_id=user_id)
            model.from_dict(data)
            return model
            
        except Exception as e:
            print(f"Error loading model for user {user_id}: {e}")
            return None

    def _save_user_model(self, user_id: str, model: BatteryModel):
        """保存用户的Model对象到文件"""
        model_file = self.data_dir / f"{user_id}_model.json"
        
        try:
            with open(model_file, 'w', encoding='utf-8') as f:
                json.dump(model.to_dict(), f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving model for user {user_id}: {e}")

    def clear_user_model(self, user_id: str):
        """清除用户的Model对象"""
        if user_id in self._user_models:
            del self._user_models[user_id]
        
        model_file = self.data_dir / f"{user_id}_model.json"
        if model_file.exists():
            model_file.unlink()

    def reset_user_model(self, user_id: str) -> BatteryModel:
        """重置用户的Model对象"""
        self.clear_user_model(user_id)
        return self.get_user_model(user_id)


# 全局Model管理器实例
model_manager = ModelManager()
