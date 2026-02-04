from pydantic import BaseModel
from typing import Any, Literal, Optional

class UIEvent(BaseModel):
    type: Literal[
        "status",
        "product_results",
        "text",
        "filter_suggestions",
        "cart_view"
    ]
    data: Any
    meta: Optional[dict] = None




# from pydantic import BaseModel
# from typing import Any, Literal, Optional

# class UIEvent(BaseModel):
#     type: Literal["status", "product_results", "text"]
#     data: Any
#     meta: Optional[dict] = None
