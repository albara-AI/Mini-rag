from enum import Enum

class LLMEnums(Enum):
    OPENAI  = "OPENAI"
    COHERE  = "COHERE"
    

class OpenAIEnums(Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"

class CoHereEnums(Enum):
    SYSTEM = "SYSTEM"
    USER = "USER"
    ASSISTANT = "CHATBOT"
    
    DOCUMENT = "search_document"  # Value of cohere
    QUERY = "search_query"
          
class DocumentTypeEnum(Enum):   #General
    DOCUMENT = "document"
    QUERY = "query"