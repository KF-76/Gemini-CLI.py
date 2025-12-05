from typing import List, Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class ChatHistoryItem:
    role: str
    content: str
