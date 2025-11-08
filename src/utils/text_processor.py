# src/utils/text_processor.py
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer
import string
import os

class TextProcessor:
    def __init__(self):
        self._download_nltk_resources()
        try:
            self.stop_words = set(stopwords.words('english'))
            self.stemmer = PorterStemmer()
            self.nltk_available = True
        except:
            self.nltk_available = False
            self._setup_fallback()
            print("⚠️ Usando procesador de texto simplificado (sin NLTK)")
    
    def _download_nltk_resources(self):
        """Descarga todos los recursos necesarios de NLTK"""
        resources = ['punkt', 'stopwords', 'punkt_tab']
        
        for resource in resources:
            try:
                if resource == 'punkt':
                    nltk.data.find('tokenizers/punkt')
                elif resource == 'stopwords':
                    nltk.data.find('corpora/stopwords')
                elif resource == 'punkt_tab':
                    nltk.data.find('tokenizers/punkt_tab')
                print(f"✅ Recurso NLTK '{resource}' disponible")
            except LookupError:
                print(f"📥 Descargando recurso NLTK: {resource}...")
                try:
                    nltk.download(resource, quiet=True)
                    print(f"✅ Recurso NLTK '{resource}' descargado")
                except Exception as e:
                    print(f"❌ Error descargando {resource}: {e}")
    
    def _setup_fallback(self):
        """Configuración alternativa sin NLTK"""
        # Lista básica de stopwords en inglés
        self.stop_words = {
            'a', 'an', 'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
            'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during',
            'before', 'after', 'above', 'below', 'between', 'among', 'is', 'are',
            'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does',
            'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'this', 'that', 'these',
            'those', 'my', 'your', 'his', 'her', 'its', 'our', 'their', 'what',
            'which', 'who', 'whom', 'where', 'when', 'why', 'how', 'all', 'any',
            'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no',
            'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 'can'
        }
        self.stemmer = None
    
    def _simple_tokenize(self, text):
        """Tokenización simple sin NLTK"""
        # Remover puntuación y dividir por espacios
        text = re.sub(r'[^\w\s]', ' ', text)
        return text.split()
    
    def _simple_stem(self, word):
        """Stemming simple sin NLTK"""
        if len(word) <= 3:
            return word
        
        # Reglas básicas de stemming
        if word.endswith('ing'):
            return word[:-3]
        elif word.endswith('ed'):
            return word[:-2]
        elif word.endswith('s'):
            return word[:-1]
        elif word.endswith('ly'):
            return word[:-2]
        
        return word
    
    def preprocess_text(self, text):
        """Limpia y preprocesa el texto para análisis"""
        if not text or not isinstance(text, str):
            return ""
        
        try:
            # Convertir a minúsculas
            text = text.lower().strip()
            
            if not text:
                return ""
            
            if self.nltk_available:
                # Tokenizar con NLTK
                tokens = word_tokenize(text)
                
                # Remover stopwords y aplicar stemming
                processed_tokens = [
                    self.stemmer.stem(token) 
                    for token in tokens 
                    if token not in self.stop_words and len(token) > 2
                ]
            else:
                # Tokenización simple sin NLTK
                tokens = self._simple_tokenize(text)
                
                # Remover stopwords y aplicar stemming simple
                processed_tokens = [
                    self._simple_stem(token)
                    for token in tokens
                    if token not in self.stop_words and len(token) > 2
                ]
            
            return ' '.join(processed_tokens)
            
        except Exception as e:
            print(f"⚠️ Error en preprocesamiento de texto: {e}")
            # Fallback: limpieza básica
            text = text.lower()
            text = re.sub(r'[^\w\s]', ' ', text)
            return ' '.join([word for word in text.split() if len(word) > 2])
    
    def extract_abstract(self, article):
        """Extrae el abstract de un artículo de forma segura"""
        try:
            if hasattr(article, 'abstract') and article.abstract:
                return str(article.abstract)
            return ""
        except:
            return ""