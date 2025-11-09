# categorical_analyzer.py - Análisis Categorial de Frecuencia de Palabras (Requerimiento 3)
import re
import json
from collections import Counter, defaultdict
from datetime import datetime
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.stem import WordNetLemmatizer
import string

# Descargar recursos NLTK necesarios
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords') 
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)

class CategoricalAnalyzer:
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        # Definir la categoría y palabras asociadas del requerimiento
        self.category = "Concepts of Generative AI in Education"
        self.seed_words = [
            "Generative models", "Prompting", "Machine learning", "Multimodality", 
            "Fine-tuning", "Training data", "Algorithmic bias", "Explainability", 
            "Transparency", "Ethics", "Privacy", "Personalization", 
            "Human-AI interaction", "AI literacy", "Co-creation"
        ]
        
        # Crear variaciones de las palabras para búsqueda más robusta
        self.word_variations = self._create_word_variations()
        
        # Resultados del análisis
        self.frequency_results = {}
        self.discovered_words = []
        self.precision_scores = {}
        self.abstracts_analyzed = []
    
    def _create_word_variations(self):
        """Crea variaciones de las palabras semilla para búsqueda más robusta"""
        variations = {}
        
        for word_phrase in self.seed_words:
            variations[word_phrase] = []
            
            # Agregar la frase original
            variations[word_phrase].append(word_phrase.lower())
            
            # Agregar variaciones comunes
            if "ai" in word_phrase.lower():
                variations[word_phrase].extend([
                    word_phrase.lower().replace("ai", "artificial intelligence"),
                    word_phrase.lower().replace("ai", "a.i."),
                    word_phrase.lower().replace("ai", "AI")
                ])
            
            # Agregar variaciones de palabras individuales
            words = word_phrase.split()
            if len(words) > 1:
                # Buscar también palabras individuales importantes
                for word in words:
                    if word.lower() not in ["the", "of", "and", "in", "to", "for"]:
                        variations[word_phrase].append(word.lower())
            
            # Agregar plurales y variaciones
            base_phrase = word_phrase.lower()
            variations[word_phrase].extend([
                base_phrase + "s",
                base_phrase.replace("y", "ies") if base_phrase.endswith("y") else base_phrase,
                base_phrase.replace("ing", "") if base_phrase.endswith("ing") else base_phrase + "ing"
            ])
        
        return variations
    
    def analyze_frequency(self, articles):
        """Analiza la frecuencia de las palabras semilla en los abstracts"""
        print("🔍 Analizando frecuencia de palabras semilla...")
        
        self.abstracts_analyzed = []
        self.frequency_results = {}
        
        # Inicializar contadores
        for word_phrase in self.seed_words:
            self.frequency_results[word_phrase] = {
                'count': 0,
                'articles': [],
                'contexts': []
            }
        
        # Procesar cada artículo
        for i, article in enumerate(articles):
            if not hasattr(article, 'abstract') or not article.abstract:
                continue
                
            abstract_text = article.abstract.lower()
            self.abstracts_analyzed.append({
                'id': i,
                'title': article.title,
                'abstract': article.abstract,
                'clean_abstract': abstract_text
            })
            
            # Buscar cada palabra/frase semilla
            for word_phrase in self.seed_words:
                count_in_article = 0
                contexts_found = []
                
                # Buscar todas las variaciones de la palabra/frase
                for variation in self.word_variations[word_phrase]:
                    # Búsqueda de frase exacta
                    pattern = r'\b' + re.escape(variation) + r'\b'
                    matches = re.findall(pattern, abstract_text)
                    
                    if matches:
                        count_in_article += len(matches)
                        
                        # Extraer contexto (oración completa donde aparece)
                        sentences = sent_tokenize(article.abstract)
                        for sentence in sentences:
                            if variation in sentence.lower():
                                contexts_found.append(sentence.strip())
                
                if count_in_article > 0:
                    self.frequency_results[word_phrase]['count'] += count_in_article
                    self.frequency_results[word_phrase]['articles'].append({
                        'id': i,
                        'title': article.title,
                        'count': count_in_article
                    })
                    self.frequency_results[word_phrase]['contexts'].extend(contexts_found)
        
        # Calcular estadísticas adicionales
        total_articles = len(self.abstracts_analyzed)
        for word_phrase in self.seed_words:
            articles_with_word = len(self.frequency_results[word_phrase]['articles'])
            self.frequency_results[word_phrase]['frequency_percent'] = (
                (articles_with_word / total_articles * 100) if total_articles > 0 else 0
            )
        
        print(f"✅ Análisis completado. {total_articles} abstracts procesados.")
        return self.frequency_results
    
    def discover_related_words(self, max_words=15, min_frequency=2):
        """Descubre nuevas palabras relacionadas usando TF-IDF y co-ocurrencia"""
        print(f"🔍 Descubriendo palabras relacionadas (máximo {max_words})...")
        
        if not self.abstracts_analyzed:
            print("❌ No hay abstracts analizados. Ejecuta primero analyze_frequency()")
            return []
        
        # Preparar textos para análisis
        all_abstracts = [item['clean_abstract'] for item in self.abstracts_analyzed]
        
        # 1. Análisis TF-IDF
        tfidf_words = self._tfidf_analysis(all_abstracts, max_words * 2)
        
        # 2. Análisis de co-ocurrencia
        cooccurrence_words = self._cooccurrence_analysis(all_abstracts, max_words * 2)
        
        # 3. Análisis de n-gramas
        ngram_words = self._ngram_analysis(all_abstracts, max_words)
        
        # 4. Combinar y ranking de palabras candidatas
        candidate_words = {}
        
        # Puntuar palabras TF-IDF
        for word, score in tfidf_words:
            candidate_words[word] = candidate_words.get(word, 0) + score * 0.4
        
        # Puntuar palabras co-ocurrencia
        for word, score in cooccurrence_words:
            candidate_words[word] = candidate_words.get(word, 0) + score * 0.4
        
        # Puntuar n-gramas
        for word, score in ngram_words:
            candidate_words[word] = candidate_words.get(word, 0) + score * 0.2
        
        # 5. Filtrar palabras existentes y stopwords
        filtered_words = {}
        existing_words_lower = [w.lower() for w in self.seed_words]
        
        for word, score in candidate_words.items():
            if (word not in existing_words_lower and 
                word not in self.stop_words and
                len(word) > 2 and
                not word.isdigit() and
                word.count(' ') <= 2):  # Máximo 3 palabras en frase
                
                # Verificar frecuencia mínima
                freq = self._count_word_frequency(word, all_abstracts)
                if freq >= min_frequency:
                    filtered_words[word] = {
                        'score': score,
                        'frequency': freq
                    }
        
        # 6. Seleccionar top palabras
        sorted_words = sorted(
            filtered_words.items(), 
            key=lambda x: (x[1]['score'] * x[1]['frequency']), 
            reverse=True
        )
        
        self.discovered_words = []
        for word, data in sorted_words[:max_words]:
            self.discovered_words.append({
                'word': word,
                'score': data['score'],
                'frequency': data['frequency'],
                'type': self._classify_word_type(word)
            })
        
        print(f"✅ Descubiertas {len(self.discovered_words)} palabras relacionadas.")
        return self.discovered_words
    
    def _tfidf_analysis(self, texts, max_words):
        """Análisis TF-IDF para encontrar términos relevantes"""
        try:
            # Configurar TF-IDF
            vectorizer = TfidfVectorizer(
                max_features=1000,
                ngram_range=(1, 3),
                stop_words='english',
                min_df=2,
                max_df=0.8
            )
            
            tfidf_matrix = vectorizer.fit_transform(texts)
            feature_names = vectorizer.get_feature_names_out()
            
            # Calcular puntuaciones promedio
            mean_scores = np.mean(tfidf_matrix.toarray(), axis=0)
            
            # Crear lista de palabras con puntuaciones
            word_scores = list(zip(feature_names, mean_scores))
            word_scores.sort(key=lambda x: x[1], reverse=True)
            
            return word_scores[:max_words]
            
        except Exception as e:
            print(f"⚠️ Error en análisis TF-IDF: {e}")
            return []
    
    def _cooccurrence_analysis(self, texts, max_words):
        """Análisis de co-ocurrencia con palabras semilla"""
        cooccurrence_scores = defaultdict(int)
        window_size = 5  # Ventana de palabras para co-ocurrencia
        
        # Crear lista de todas las palabras semilla para búsqueda
        all_seed_words = []
        for variations in self.word_variations.values():
            all_seed_words.extend(variations)
        
        for text in texts:
            tokens = word_tokenize(text.lower())
            tokens = [token for token in tokens if token.isalpha()]
            
            # Buscar co-ocurrencias
            for i, token in enumerate(tokens):
                if token in all_seed_words:
                    # Examinar ventana alrededor de la palabra semilla
                    start = max(0, i - window_size)
                    end = min(len(tokens), i + window_size + 1)
                    
                    for j in range(start, end):
                        if i != j:  # No contar la misma palabra
                            candidate = tokens[j]
                            if (candidate not in self.stop_words and 
                                len(candidate) > 2 and 
                                candidate.isalpha()):
                                cooccurrence_scores[candidate] += 1
        
        # Normalizar puntuaciones
        max_score = max(cooccurrence_scores.values()) if cooccurrence_scores else 1
        normalized_scores = [
            (word, score / max_score) 
            for word, score in cooccurrence_scores.items()
        ]
        
        normalized_scores.sort(key=lambda x: x[1], reverse=True)
        return normalized_scores[:max_words]
    
    def _ngram_analysis(self, texts, max_words):
        """Análisis de n-gramas para encontrar frases relevantes"""
        try:
            # Generar bigramas y trigramas
            vectorizer = TfidfVectorizer(
                ngram_range=(2, 3),
                stop_words='english',
                min_df=2,
                max_df=0.7,
                max_features=500
            )
            
            tfidf_matrix = vectorizer.fit_transform(texts)
            feature_names = vectorizer.get_feature_names_out()
            mean_scores = np.mean(tfidf_matrix.toarray(), axis=0)
            
            ngram_scores = list(zip(feature_names, mean_scores))
            ngram_scores.sort(key=lambda x: x[1], reverse=True)
            
            return ngram_scores[:max_words]
            
        except Exception as e:
            print(f"⚠️ Error en análisis de n-gramas: {e}")
            return []
    
    def _count_word_frequency(self, word, texts):
        """Cuenta la frecuencia de una palabra en los textos"""
        count = 0
        word_lower = word.lower()
        
        for text in texts:
            if ' ' in word:  # Es una frase
                count += text.count(word_lower)
            else:  # Es una palabra individual
                tokens = word_tokenize(text.lower())
                count += tokens.count(word_lower)
        
        return count
    
    def _classify_word_type(self, word):
        """Clasifica el tipo de palabra descubierta"""
        if ' ' in word:
            return 'phrase'
        elif any(tech_word in word for tech_word in ['ai', 'ml', 'algorithm', 'model', 'data']):
            return 'technical'
        elif any(edu_word in word for edu_word in ['learn', 'teach', 'student', 'education', 'academic']):
            return 'educational'
        else:
            return 'general'
    
    def evaluate_precision(self):
        """Evalúa qué tan precisas son las nuevas palabras descubiertas"""
        print("📊 Evaluando precisión de palabras descubiertas...")
        
        if not self.discovered_words:
            print("❌ No hay palabras descubiertas. Ejecuta primero discover_related_words()")
            return {}
        
        self.precision_scores = {}
        
        # Crear embeddings simples usando TF-IDF (alternativa a embeddings complejos)
        all_words = self.seed_words + [word['word'] for word in self.discovered_words]
        
        try:
            # Usar abstracts para crear contexto
            all_abstracts = [item['abstract'] for item in self.abstracts_analyzed]
            
            # Crear vectorizador para similitud semántica
            vectorizer = TfidfVectorizer(
                vocabulary=all_words,
                ngram_range=(1, 3),
                stop_words='english'
            )
            
            # Crear corpus con contextos de cada palabra
            word_contexts = {}
            for word in all_words:
                contexts = []
                for abstract in all_abstracts:
                    if word.lower() in abstract.lower():
                        # Extraer oraciones que contienen la palabra
                        sentences = sent_tokenize(abstract)
                        for sentence in sentences:
                            if word.lower() in sentence.lower():
                                contexts.append(sentence)
                
                word_contexts[word] = ' '.join(contexts) if contexts else word
            
            # Calcular similitudes
            for discovered_word_data in self.discovered_words:
                word = discovered_word_data['word']
                similarities = []
                
                # Calcular similitud con cada palabra semilla
                for seed_word in self.seed_words:
                    sim = self._calculate_text_similarity(
                        word_contexts.get(word, word),
                        word_contexts.get(seed_word, seed_word)
                    )
                    similarities.append(sim)
                
                # Métricas de precisión
                max_similarity = max(similarities) if similarities else 0
                avg_similarity = sum(similarities) / len(similarities) if similarities else 0
                
                # Puntuación de precisión combinada
                precision_score = (
                    max_similarity * 0.6 +  # Mejor similitud individual
                    avg_similarity * 0.3 +  # Similitud promedio
                    discovered_word_data['frequency'] / 100 * 0.1  # Bonus por frecuencia
                )
                
                self.precision_scores[word] = {
                    'precision_score': min(precision_score, 1.0),  # Normalizar a [0,1]
                    'max_similarity': max_similarity,
                    'avg_similarity': avg_similarity,
                    'frequency': discovered_word_data['frequency'],
                    'most_similar_seed': self.seed_words[similarities.index(max_similarity)] if similarities else 'N/A',
                    'precision_category': self._categorize_precision(precision_score)
                }
        
        except Exception as e:
            print(f"⚠️ Error calculando precisión: {e}")
            # Fallback: usar frecuencia como proxy de precisión
            for discovered_word_data in self.discovered_words:
                word = discovered_word_data['word']
                freq_score = min(discovered_word_data['frequency'] / 10, 1.0)
                self.precision_scores[word] = {
                    'precision_score': freq_score,
                    'max_similarity': freq_score,
                    'avg_similarity': freq_score,
                    'frequency': discovered_word_data['frequency'],
                    'most_similar_seed': 'Frequency-based',
                    'precision_category': self._categorize_precision(freq_score)
                }
        
        print(f"✅ Precisión evaluada para {len(self.precision_scores)} palabras.")
        return self.precision_scores
    
    def _calculate_text_similarity(self, text1, text2):
        """Calcula similitud entre dos textos usando TF-IDF y coseno"""
        try:
            vectorizer = TfidfVectorizer(
                stop_words='english',
                ngram_range=(1, 2)
            )
            
            tfidf_matrix = vectorizer.fit_transform([text1, text2])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
            return similarity
            
        except Exception:
            # Fallback: similitud simple basada en palabras comunes
            words1 = set(text1.lower().split())
            words2 = set(text2.lower().split())
            intersection = len(words1.intersection(words2))
            union = len(words1.union(words2))
            return intersection / union if union > 0 else 0
    
    def _categorize_precision(self, score):
        """Categoriza la puntuación de precisión"""
        if score >= 0.8:
            return 'Muy Alta'
        elif score >= 0.6:
            return 'Alta'
        elif score >= 0.4:
            return 'Media'
        elif score >= 0.2:
            return 'Baja'
        else:
            return 'Muy Baja'
    
    def generate_report(self):
        """Genera un reporte completo del análisis categorial"""
        report = {
            'metadata': {
                'category': self.category,
                'seed_words': self.seed_words,
                'analysis_date': datetime.now().isoformat(),
                'total_articles_analyzed': len(self.abstracts_analyzed)
            },
            'frequency_analysis': self.frequency_results,
            'discovered_words': self.discovered_words,
            'precision_evaluation': self.precision_scores,
            'summary': self._generate_summary()
        }
        
        return report
    
    def _generate_summary(self):
        """Genera un resumen del análisis"""
        if not self.frequency_results or not self.discovered_words:
            return "Análisis incompleto"
        
        # Estadísticas de frecuencia
        total_occurrences = sum(data['count'] for data in self.frequency_results.values())
        most_frequent = max(self.frequency_results.items(), key=lambda x: x[1]['count'])
        
        # Estadísticas de palabras descubiertas
        avg_precision = (
            sum(data['precision_score'] for data in self.precision_scores.values()) / 
            len(self.precision_scores)
        ) if self.precision_scores else 0
        
        high_precision_words = [
            word for word, data in self.precision_scores.items() 
            if data['precision_score'] >= 0.6
        ]
        
        return {
            'total_seed_word_occurrences': total_occurrences,
            'most_frequent_seed_word': most_frequent[0],
            'most_frequent_count': most_frequent[1]['count'],
            'discovered_words_count': len(self.discovered_words),
            'average_precision': avg_precision,
            'high_precision_words_count': len(high_precision_words),
            'high_precision_words': high_precision_words
        }
    
    def run_complete_analysis(self, articles):
        """Ejecuta el análisis completo del Requerimiento 3"""
        print("🚀 INICIANDO ANÁLISIS CATEGORIAL COMPLETO - REQUERIMIENTO 3")
        print("="*60)
        print(f"Categoría: {self.category}")
        print(f"Palabras semilla: {len(self.seed_words)}")
        print(f"Artículos a analizar: {len(articles)}")
        print("="*60)
        
        # Fase 1: Análisis de frecuencia
        self.analyze_frequency(articles)
        
        # Fase 2: Descubrimiento de palabras relacionadas
        self.discover_related_words()
        
        # Fase 3: Evaluación de precisión
        self.evaluate_precision()
        
        # Generar reporte
        report = self.generate_report()
        
        print("\n🎉 ANÁLISIS CATEGORIAL COMPLETADO")
        print("="*60)
        print(f"📊 Resumen:")
        print(f"   • Total ocurrencias palabras semilla: {report['summary']['total_seed_word_occurrences']}")
        print(f"   • Palabra más frecuente: {report['summary']['most_frequent_seed_word']} ({report['summary']['most_frequent_count']} veces)")
        print(f"   • Nuevas palabras descubiertas: {report['summary']['discovered_words_count']}")
        print(f"   • Precisión promedio: {report['summary']['average_precision']:.3f}")
        print(f"   • Palabras de alta precisión: {report['summary']['high_precision_words_count']}")
        
        return report


if __name__ == "__main__":
    # Prueba básica del analizador
    print("🧪 Probando CategoricalAnalyzer...")
    
    analyzer = CategoricalAnalyzer()
    print(f"✅ Categoría configurada: {analyzer.category}")
    print(f"✅ Palabras semilla: {len(analyzer.seed_words)}")
    print(f"✅ Variaciones de palabras: {len(analyzer.word_variations)}")