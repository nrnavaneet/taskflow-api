from typing import List, Dict, Any
from flask import request

class Paginator:
    """Simple pagination utility"""
    
    def __init__(self, items: List[Any], page: int = 1, per_page: int = 20):
        self.items = items
        self.page = page
        self.per_page = per_page
        self.total = len(items)
        self.pages = (self.total + per_page - 1) // per_page if per_page > 0 else 0
    
    def get_page_items(self) -> List[Any]:
        """Get items for current page"""
        start = (self.page - 1) * self.per_page
        end = start + self.per_page
        return self.items[start:end]
    
    def to_dict(self) -> Dict:
        """Convert paginator to dictionary"""
        return {
            'items': self.get_page_items(),
            'pagination': {
                'page': self.page,
                'per_page': self.per_page,
                'total': self.total,
                'pages': self.pages,
                'has_next': self.page < self.pages,
                'has_prev': self.page > 1
            }
        }

def get_pagination_params() -> tuple[int, int]:
    """Get pagination parameters from request"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # TODO: Enforce max per_page limit
    if per_page > 100:
        per_page = 100
    
    return page, per_page

