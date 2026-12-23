from enum import Enum

class VectorDBEnums(Enum):
    QDRANT = "QDRANT"  # vector database and build by Rust
    
class DistanceMethodEnums(Enum):
    COSINE = "cosine"
    DOT = "dot"