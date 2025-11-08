# src/similarity/classical_similarity.py
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from Levenshtein import distance as lev_distance
import math

class ClassicalSimilarity:
    def __init__(self):
        self.vectorizer_tfidf = TfidfVectorizer()
        self.vectorizer_count = CountVectorizer()
    
    def levenshtein_similarity(self, text1, text2):
        """
        Distancia de Edición (Levenshtein)
        Explicación matemática:
        - Calcula el número mínimo de operaciones (inserción, eliminación, sustitución)
          para convertir text1 en text2
        - Similaridad = 1 - (distancia / max(len(text1), len(text2)))
        """
        if not text1 or not text2:
            return 0.0
        
        dist = lev_distance(text1, text2)
        max_len = max(len(text1), len(text2))
        
        similarity = 1 - (dist / max_len) if max_len > 0 else 0
        return similarity
    
    def jaccard_similarity(self, text1, text2):
        """
        Similitud de Jaccard
        Explicación matemática:
        - J(A,B) = |A ∩ B| / |A ∪ B|
        - Donde A y B son conjuntos de palabras
        - Rango: [0, 1] donde 1 es idéntico
        """
        if not text1 or not text2:
            return 0.0
        
        set1 = set(text1.split())
        set2 = set(text2.split())
        
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        
        return intersection / union if union > 0 else 0
    
    def cosine_similarity_tfidf(self, text1, text2):
        """
        Similitud Coseno con TF-IDF
        Explicación matemática:
        - TF-IDF: Term Frequency-Inverse Document Frequency
        - cos(θ) = (A·B) / (||A|| * ||B||)
        - Donde A y B son vectores TF-IDF
        - Rango: [0, 1] donde 1 es idéntico
        """
        if not text1 or not text2:
            return 0.0
        
        try:
            # Crear matriz TF-IDF
            tfidf_matrix = self.vectorizer_tfidf.fit_transform([text1, text2])
            
            # Calcular similitud coseno
            cosine_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
            return cosine_sim[0][0]
        except:
            return 0.0
    
    def cosine_similarity_bow(self, text1, text2):
        """
        Similitud Coseno con Bag of Words
        Explicación matemática:
        - Bag of Words: Representación de frecuencia de palabras
        - cos(θ) = (A·B) / (||A|| * ||B||)
        - Donde A y B son vectores de frecuencia
        """
        if not text1 or not text2:
            return 0.0
        
        try:
            # Crear matriz de conteo
            count_matrix = self.vectorizer_count.fit_transform([text1, text2])
            
            # Calcular similitud coseno
            cosine_sim = cosine_similarity(count_matrix[0:1], count_matrix[1:2])
            return cosine_sim[0][0]
        except:
            return 0.0
    
    def explain_algorithm(self, algorithm_name, text1, text2):
        """Explicación detallada paso a paso de cada algoritmo"""
        explanations = {
            'levenshtein': self._explain_levenshtein(text1, text2),
            'jaccard': self._explain_jaccard(text1, text2),
            'cosine_tfidf': self._explain_cosine_tfidf(text1, text2),
            'cosine_bow': self._explain_cosine_bow(text1, text2)
        }
        return explanations.get(algorithm_name, "Algoritmo no encontrado")
    
    def _explain_levenshtein(self, text1, text2):
        steps = [
            "1. Convertir textos a secuencias de caracteres",
            f"   Texto 1: '{text1[:30]}...' (longitud: {len(text1)})",
            f"   Texto 2: '{text2[:30]}...' (longitud: {len(text2)})",
            "2. Inicializar matriz de distancia (m+1 x n+1)",
            "3. Llenar primera fila y columna con índices",
            "4. Para cada celda (i,j):",
            "   - Si caracteres iguales: costo = 0, sino costo = 1",
            "   - Calcular: min(arriba+1, izquierda+1, diagonal+costo)",
            "5. Similaridad = 1 - (distancia / max(longitud textos))",
            f"   Distancia Levenshtein: {lev_distance(text1, text2)}",
            f"   Similaridad calculada: {self.levenshtein_similarity(text1, text2):.4f}"
        ]
        return "\n".join(steps)
    
    def _explain_jaccard(self, text1, text2):
        set1 = set(text1.split())
        set2 = set(text2.split())
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        
        steps = [
            "1. Tokenizar textos en conjuntos de palabras",
            f"   Conjunto 1: {len(set1)} palabras únicas",
            f"   Conjunto 2: {len(set2)} palabras únicas",
            "2. Calcular intersección: palabras comunes",
            f"   Intersección: {intersection} palabras",
            "3. Calcular unión: todas las palabras únicas",
            f"   Unión: {union} palabras únicas",
            "4. Similaridad = |intersección| / |unión|",
            "5. Fórmula: J(A,B) = |A ∩ B| / |A ∪ B|",
            f"   Similaridad calculada: {intersection/union if union > 0 else 0:.4f}"
        ]
        return "\n".join(steps)
    
    def _explain_cosine_tfidf(self, text1, text2):
        steps = [
            "1. Calcular TF (Term Frequency) para cada palabra",
            "   TF = frecuencia de palabra en documento / total palabras documento",
            "2. Calcular IDF (Inverse Document Frequency)",
            "   IDF = log(total documentos / documentos con la palabra)",
            "3. Calcular TF-IDF = TF × IDF",
            "4. Crear vectores TF-IDF para ambos textos",
            "5. Calcular similitud coseno entre vectores",
            "   Fórmula: cos(θ) = (A·B) / (||A|| × ||B||)",
            "6. Donde A·B es producto punto, ||A|| es norma del vector A",
            f"   Similaridad calculada: {self.cosine_similarity_tfidf(text1, text2):.4f}"
        ]
        return "\n".join(steps)
    
    def _explain_cosine_bow(self, text1, text2):
        steps = [
            "1. Crear vocabulario con todas las palabras únicas",
            "2. Representar cada texto como vector de frecuencias",
            "   Ejemplo: [freq_palabra1, freq_palabra2, ...]",
            "3. Calcular similitud coseno entre vectores",
            "   Fórmula: cos(θ) = (A·B) / (||A|| × ||B||)",
            "4. Producto punto: suma de (A_i × B_i) para cada dimensión",
            "5. Norma vectorial: raíz cuadrada de suma de cuadrados",
            "6. Similaridad = producto punto / (norma_A × norma_B)",
            f"   Similaridad calculada: {self.cosine_similarity_bow(text1, text2):.4f}"
        ]
        return "\n".join(steps)