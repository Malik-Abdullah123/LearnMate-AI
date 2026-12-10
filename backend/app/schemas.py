from pydantic import BaseModel, Field
class ChatRequest(BaseModel):
    chat_id: str
    question: str = Field(min_length=1, max_length=4000)
