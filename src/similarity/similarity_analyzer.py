# src/similarity/similarity_analyzer.py
from .classical_similarity import ClassicalSimilarity
from .ai_similarity import AISimilarity
from utils.text_processor import TextProcessor

class SimilarityAnalyzer:
    def __init__(self):
        self.classical = ClassicalSimilarity()
        self.ai = AISimilarity()
        self.processor = TextProcessor()
    
    def analyze_articles(self, articles, selected_indices):
        """
        Analiza similitud entre artículos seleccionados
        """
        if len(selected_indices) < 2:
            return {"error": "Selecciona al menos 2 artículos"}
        
        selected_articles = [articles[i] for i in selected_indices]
        results = {}
        
        # Extraer y preprocesar abstracts
        abstracts = []
        print("\n📝 Preprocesando abstracts...")
        for i, article in enumerate(selected_articles):
            abstract = self.processor.extract_abstract(article)
            processed_abstract = self.processor.preprocess_text(abstract)
            abstracts.append(processed_abstract)
            print(f"   Artículo {i}: {len(processed_abstract.split())} palabras después de preprocesamiento")
        
        # Comparar todos los pares
        print(f"\n🔍 Comparando {len(selected_articles)} artículos...")
        total_comparisons = len(selected_articles) * (len(selected_articles) - 1) // 2
        current_comparison = 0
        
        for i in range(len(selected_articles)):
            for j in range(i + 1, len(selected_articles)):
                current_comparison += 1
                print(f"   Comparación {current_comparison}/{total_comparisons}: Artículo {i} vs {j}")
                
                pair_key = f"{selected_articles[i].title[:30]}... vs {selected_articles[j].title[:30]}..."
                
                results[pair_key] = self._compare_pair(
                    abstracts[i], 
                    abstracts[j],
                    selected_articles[i],
                    selected_articles[j]
                )
        
        return results
    
    def _compare_pair(self, abstract1, abstract2, article1, article2):
        """Compara un par de artículos con todos los algoritmos"""
        comparison = {
            'article1': article1.to_dict(),
            'article2': article2.to_dict(),
            'algorithms': {}
        }
        
        # Algoritmos clásicos
        classical_algorithms = {
            'levenshtein': self.classical.levenshtein_similarity,
            'jaccard': self.classical.jaccard_similarity,
            'cosine_tfidf': self.classical.cosine_similarity_tfidf,
            'cosine_bow': self.classical.cosine_similarity_bow
        }
        
        for name, algorithm in classical_algorithms.items():
            try:
                similarity = algorithm(abstract1, abstract2)
                explanation = self.classical.explain_algorithm(name, abstract1, abstract2)
                
                comparison['algorithms'][name] = {
                    'similarity': round(similarity, 4),
                    'explanation': explanation,
                    'type': 'classical'
                }
            except Exception as e:
                print(f"⚠️ Error en algoritmo {name}: {e}")
                comparison['algorithms'][name] = {
                    'similarity': 0.0,
                    'explanation': f"Error en cálculo: {e}",
                    'type': 'classical'
                }
        
        # Algoritmos de IA
        ai_algorithms = {
            'transformer': self.ai.transformer_similarity,
            'universal_encoder': self.ai.universal_sentence_encoder
        }
        
        for name, algorithm in ai_algorithms.items():
            try:
                similarity = algorithm(abstract1, abstract2)
                explanations = self.ai.explain_ai_algorithms()
                
                comparison['algorithms'][name] = {
                    'similarity': round(similarity, 4),
                    'explanation': "\n".join(explanations.get(name, [])),
                    'type': 'ai'
                }
            except Exception as e:
                print(f"⚠️ Error en algoritmo IA {name}: {e}")
                comparison['algorithms'][name] = {
                    'similarity': 0.0,
                    'explanation': f"Error en cálculo: {e}",
                    'type': 'ai'
                }
        
        return comparison