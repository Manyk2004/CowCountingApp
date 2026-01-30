import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

class HistoryManager:
    """Менеджер для работы с историей запросов"""
    
    def __init__(self, history_file: str = "history.json"):
        self.history_file = Path(history_file)
        self.history = self._load_history()
    
    def _load_history(self) -> List[Dict[str, Any]]:
        """Загрузка истории из JSON файла"""
        if self.history_file.exists() and self.history_file.stat().st_size > 0:
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                print("Файл history.json поврежден. Инициализируем пустую историю.")
                return []
        else:
            print("Файл history.json пустой. Инициализируем пустую историю.")
            return []
    
    def _save_history(self):
        """Сохранение истории в JSON файл"""
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, indent=2, ensure_ascii=False)
    
    def add_entry(self, filename: str, detection_results: Dict[str, Any],
                  original_path: str, processed_path: str) -> str:
        """Добавление новой записи в историю"""
        
        entry_id = str(uuid.uuid4())[:8]
        
        entry = {
            "id": entry_id,
            "timestamp": datetime.now().isoformat(),
            "filename": filename,
            "cow_count": detection_results['cow_count'],
            "total_objects": detection_results['total_objects'],
            "confidence_threshold": 0.25,
            "processing_time": detection_results['processing_time'],
            "average_confidence": detection_results['average_confidence'],
            "original_image": original_path.replace("\\", "/"),
            "processed_image": processed_path.replace("\\", "/"),
            "bounding_boxes": detection_results['bounding_boxes']
        }
        
        self.history.append(entry)
        self._save_history()
        
        return entry_id
    
    def get_all_history(self) -> List[Dict[str, Any]]:
        """Получение всей истории"""
        return self.history
    
    def get_entry(self, entry_id: str) -> Dict[str, Any]:
        """Получение конкретной записи по ID"""
        for entry in self.history:
            if entry['id'] == entry_id:
                return entry
        return {}
    
    def clear_history(self):
        """Очистка истории"""
        self.history = []
        self._save_history()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Получение статистики по всем обработкам"""
        if not self.history:
            return {}
        
        total_processed = len(self.history)
        total_cows_detected = sum(entry['cow_count'] for entry in self.history)
        total_processing_time = sum(entry['processing_time'] for entry in self.history)
        
        cow_counts = [entry['cow_count'] for entry in self.history]
        
        stats = {
            "total_processed": total_processed,
            "total_cows_detected": total_cows_detected,
            "average_cows_per_image": total_cows_detected / total_processed if total_processed > 0 else 0,
            "max_cows_in_image": max(cow_counts) if cow_counts else 0,
            "min_cows_in_image": min(cow_counts) if cow_counts else 0,
            "average_processing_time": total_processing_time / total_processed if total_processed > 0 else 0,
            "most_recent": self.history[-1] if self.history else {}
        }
        
        return stats