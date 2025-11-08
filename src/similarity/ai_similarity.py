# src/similarity/ai_similarity.py
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class AISimilarity:
    def __init__(self):
        self.model = None
        self.load_models()
    
    def load_models(self):
        """Carga los modelos de IA"""
        try:
            print("🔄 Cargando modelo de IA para similitud semántica...")
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            print("✅ Modelo de IA cargado exitosamente")
        except Exception as e:
            print(f"❌ Error cargando modelo de IA: {e}")
            self.model = None
    
    def transformer_similarity(self, text1, text2):
        """
        Similitud usando Transformers (embeddings semánticos)
        """
        if not text1 or not text2:
            return 0.0
        
        if self.model is None:
            print("⚠️ Modelo de IA no disponible, usando valor por defecto")
            return 0.0
        
        try:
            # Generar embeddings
            embeddings = self.model.encode([text1, text2])
            
            # Calcular similitud coseno
            similarity = cosine_similarity(
                embeddings[0].reshape(1, -1), 
                embeddings[1].reshape(1, -1)
            )
            return similarity[0][0]
        except Exception as e:
            print(f"❌ Error en transformer similarity: {e}")
            return 0.0
    
    def universal_sentence_encoder(self, text1, text2):
        """
        Similitud usando Universal Sentence Encoder (alternativa)
        """
        # Para este ejemplo, usamos el mismo modelo transformer
        # En una implementación real podrías usar tensorflow_hub
        return self.transformer_similarity(text1, text2)
    
    def explain_ai_algorithms(self):
        """Explicación de los algoritmos de IA"""
        explanations = {
            'transformer': [
                "1. Tokenización con WordPiece",
                "2. Generación de embeddings con Transformer",
                "3. Atención multi-cabeza para contexto semántico",
                "4. Pooling para obtener embedding de oración",
                "5. Similitud coseno entre embeddings semánticos",
                "6. Modelo: all-MiniLM-L6-v2 (384 dimensiones)",
                "7. Captura significado semántico no solo léxico"
            ],
            'universal_encoder': [
                "1. Encoding profundo de oraciones completas",
                "2. Modelo transformer pre-entrenado",
                "3. Entrenado con múltiples tareas de NLP",
                "4. Embeddings de alta dimensión (512-1024)",
                "5. Captura similitud semántica y contextual",
                "6. Robust ante variaciones léxicas y sintácticas",
                "7. Evalúa similitud de significado no solo de palabras"
            ]
        }
        return explanations