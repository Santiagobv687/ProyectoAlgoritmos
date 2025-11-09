# hierarchical_clustering_analyzer.py - Requerimiento 4: Clustering Jerárquico
"""
Implementación del Requerimiento 4: Clustering Jerárquico para Análisis de Automatización

Este módulo implementa tres algoritmos de agrupamiento jerárquico para construir dendrogramas
que representen la similitud entre abstracts científicos relacionados con automatización.

Algoritmos implementados:
1. Ward Linkage - Minimiza varianza intra-cluster
2. Complete Linkage - Máxima distancia entre clusters  
3. Average Linkage - Distancia promedio entre clusters

Autores: Proyecto Algoritmos - Universidad 2024
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Any, Optional
import re
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Scikit-learn para clustering y métricas
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score
from sklearn.metrics.pairwise import cosine_distances, euclidean_distances, manhattan_distances

# Scipy para clustering jerárquico y dendrogramas
from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
from scipy.spatial.distance import pdist, squareform

# NLTK para preprocesamiento de texto
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer, WordNetLemmatizer

class HierarchicalClusteringAnalyzer:
    """
    Analizador de clustering jerárquico para abstracts científicos relacionados con automatización.
    
    Implementa tres algoritmos de clustering jerárquico con evaluación de coherencia
    y generación de dendrogramas para análisis visual de similitudes.
    """
    
    def __init__(self):
        """Inicializa el analizador con configuraciones por defecto."""
        
        # Configuración de algoritmos de clustering
        self.clustering_methods = {
            'ward': {
                'name': 'Ward Linkage',
                'description': 'Minimiza la varianza intra-cluster (solo con distancia euclidiana)',
                'scipy_method': 'ward',
                'sklearn_linkage': 'ward'
            },
            'complete': {
                'name': 'Complete Linkage', 
                'description': 'Usa la máxima distancia entre puntos de diferentes clusters',
                'scipy_method': 'complete',
                'sklearn_linkage': 'complete'
            },
            'average': {
                'name': 'Average Linkage',
                'description': 'Usa la distancia promedio entre todos los pares de puntos',
                'scipy_method': 'average', 
                'sklearn_linkage': 'average'
            }
        }
        
        # Palabras clave relacionadas con automatización
        self.automation_keywords = [
            'automation', 'automated', 'automatic', 'robotic', 'robotics',
            'autonomous', 'self-driving', 'machine learning', 'artificial intelligence',
            'ai', 'deep learning', 'neural network', 'computer vision',
            'natural language processing', 'nlp', 'algorithmic', 'algorithm',
            'intelligent system', 'smart system', 'cyber-physical', 'iot',
            'internet of things', 'industrial automation', 'process automation',
            'workflow automation', 'task automation', 'intelligent agent',
            'expert system', 'decision support', 'optimization', 'control system'
        ]
        
        # Configuración de preprocesamiento
        self.stemmer = PorterStemmer()
        self.lemmatizer = WordNetLemmatizer()
        
        # Configuración TF-IDF
        self.tfidf_config = {
            'max_features': 1000,
            'min_df': 2,
            'max_df': 0.8,
            'ngram_range': (1, 2),
            'stop_words': 'english'
        }
        
        # Métricas de distancia disponibles
        self.distance_metrics = {
            'cosine': cosine_distances,
            'euclidean': euclidean_distances, 
            'manhattan': manhattan_distances
        }
        
        # Almacenamiento de resultados
        self.filtered_articles = []
        self.preprocessed_texts = []
        self.tfidf_matrix = None
        self.vectorizer = None
        self.clustering_results = {}
        self.evaluation_metrics = {}
        
        print("🌳 HierarchicalClusteringAnalyzer inicializado correctamente")
        print(f"   📊 Algoritmos disponibles: {list(self.clustering_methods.keys())}")
        print(f"   🔍 Palabras clave de automatización: {len(self.automation_keywords)}")
    
    def filter_automation_articles(self, articles: List[Any], 
                                 custom_keywords: Optional[List[str]] = None,
                                 min_keyword_matches: int = 1) -> List[Any]:
        """
        Filtra artículos relacionados con automatización basándose en palabras clave.
        
        Args:
            articles: Lista de artículos con atributos title y abstract
            custom_keywords: Palabras clave personalizadas (opcional)
            min_keyword_matches: Número mínimo de coincidencias requeridas
            
        Returns:
            Lista de artículos filtrados relacionados con automatización
        """
        print(f"🔍 Filtrando artículos relacionados con automatización...")
        print(f"   📚 Total de artículos a analizar: {len(articles)}")
        
        # Usar palabras clave personalizadas si se proporcionan
        keywords = custom_keywords if custom_keywords else self.automation_keywords
        keywords_pattern = '|'.join([re.escape(kw.lower()) for kw in keywords])
        
        filtered = []
        
        for article in articles:
            # Combinar título y abstract para búsqueda
            text_content = ""
            if hasattr(article, 'title') and article.title:
                text_content += article.title.lower() + " "
            if hasattr(article, 'abstract') and article.abstract:
                text_content += article.abstract.lower()
            
            # Contar coincidencias de palabras clave
            matches = len(re.findall(keywords_pattern, text_content))
            
            if matches >= min_keyword_matches:
                filtered.append(article)
                
        self.filtered_articles = filtered
        
        print(f"   ✅ Artículos filtrados: {len(filtered)} de {len(articles)}")
        print(f"   📊 Criterio: mínimo {min_keyword_matches} palabras clave de automatización")
        
        if len(filtered) < 3:
            print("   ⚠️ Pocos artículos filtrados para clustering jerárquico significativo")
            print("   💡 Considera reducir min_keyword_matches o ampliar keywords")
            
        return filtered
    
    def preprocess_texts(self, articles: List[Any], 
                        use_stemming: bool = True,
                        use_lemmatization: bool = False,
                        remove_numbers: bool = True,
                        min_word_length: int = 3) -> List[str]:
        """
        Preprocesa los textos de los abstracts para clustering.
        
        Args:
            articles: Lista de artículos filtrados
            use_stemming: Si aplicar stemming a las palabras
            use_lemmatization: Si aplicar lemmatización (alternativo a stemming)
            remove_numbers: Si eliminar números del texto
            min_word_length: Longitud mínima de palabras a conservar
            
        Returns:
            Lista de textos preprocesados
        """
        print(f"🔧 Preprocesando {len(articles)} abstracts para clustering...")
        
        try:
            # Descargar recursos NLTK si es necesario
            nltk_downloads = ['stopwords', 'punkt', 'wordnet']
            for resource in nltk_downloads:
                try:
                    nltk.data.find(f'tokenizers/{resource}')
                except LookupError:
                    print(f"   📥 Descargando recurso NLTK: {resource}")
                    nltk.download(resource, quiet=True)
        except:
            print("   ⚠️ Advertencia: Algunos recursos NLTK no están disponibles")
        
        # Obtener stopwords en inglés
        try:
            stop_words = set(stopwords.words('english'))
        except:
            stop_words = set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'])
            print("   ⚠️ Usando stopwords básicas (NLTK no disponible)")
        
        # Agregar stopwords técnicas comunes
        technical_stops = {'paper', 'study', 'research', 'analysis', 'approach', 'method', 
                          'result', 'conclusion', 'abstract', 'introduction', 'discussion'}
        stop_words.update(technical_stops)
        
        preprocessed_texts = []
        
        for i, article in enumerate(articles):
            try:
                # Extraer texto del abstract (y título si es necesario)
                text = ""
                if hasattr(article, 'abstract') and article.abstract:
                    text = article.abstract
                elif hasattr(article, 'title') and article.title:
                    text = article.title  # Fallback al título si no hay abstract
                
                if not text:
                    print(f"   ⚠️ Artículo {i+1} sin texto válido, usando placeholder")
                    text = "no abstract available"
                
                # Limpieza básica
                text = text.lower()
                
                # Eliminar caracteres especiales (mantener solo letras, números y espacios)
                text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
                
                # Eliminar números si se especifica
                if remove_numbers:
                    text = re.sub(r'\d+', '', text)
                
                # Eliminar espacios múltiples
                text = re.sub(r'\s+', ' ', text).strip()
                
                # Tokenización
                try:
                    tokens = word_tokenize(text)
                except:
                    tokens = text.split()  # Fallback simple
                
                # Filtrar tokens
                filtered_tokens = []
                for token in tokens:
                    # Filtrar por longitud y stopwords
                    if (len(token) >= min_word_length and 
                        token not in stop_words and 
                        token.isalpha()):
                        filtered_tokens.append(token)
                
                # Aplicar stemming o lemmatización
                processed_tokens = []
                for token in filtered_tokens:
                    if use_lemmatization:
                        try:
                            processed_token = self.lemmatizer.lemmatize(token)
                        except:
                            processed_token = token
                    elif use_stemming:
                        try:
                            processed_token = self.stemmer.stem(token)
                        except:
                            processed_token = token
                    else:
                        processed_token = token
                    
                    processed_tokens.append(processed_token)
                
                # Reconstruir texto preprocesado
                preprocessed_text = ' '.join(processed_tokens)
                
                # Validar que el texto no esté vacío
                if not preprocessed_text.strip():
                    preprocessed_text = "empty_text"
                
                preprocessed_texts.append(preprocessed_text)
                
            except Exception as e:
                print(f"   ❌ Error procesando artículo {i+1}: {e}")
                preprocessed_texts.append("error_processing_text")
        
        self.preprocessed_texts = preprocessed_texts
        
        print(f"   ✅ Preprocesamiento completado")
        print(f"   📊 Configuración: stemming={use_stemming}, lemmatization={use_lemmatization}")
        print(f"   🔤 Longitud mínima de palabra: {min_word_length}")
        
        # Estadísticas del preprocesamiento
        avg_length = np.mean([len(text.split()) for text in preprocessed_texts])
        print(f"   📈 Promedio de palabras por abstract: {avg_length:.1f}")
        
        return preprocessed_texts
    
    def create_tfidf_matrix(self, texts: List[str], custom_config: Optional[Dict] = None) -> np.ndarray:
        """
        Crea la matriz TF-IDF para los textos preprocesados.
        
        Args:
            texts: Lista de textos preprocesados
            custom_config: Configuración personalizada para TF-IDF (opcional)
            
        Returns:
            Matriz TF-IDF como array numpy
        """
        print(f"📊 Creando matriz TF-IDF para {len(texts)} documentos...")
        
        # Usar configuración personalizada si se proporciona
        config = custom_config if custom_config else self.tfidf_config
        
        try:
            # Crear vectorizador TF-IDF
            self.vectorizer = TfidfVectorizer(**config)
            
            # Generar matriz TF-IDF
            self.tfidf_matrix = self.vectorizer.fit_transform(texts)
            
            # Convertir a array denso para clustering
            tfidf_dense = self.tfidf_matrix.toarray()
            
            print(f"   ✅ Matriz TF-IDF creada exitosamente")
            print(f"   📏 Dimensiones: {tfidf_dense.shape}")
            print(f"   🔤 Vocabulario: {len(self.vectorizer.vocabulary_)} términos únicos")
            print(f"   📊 Densidad: {(tfidf_dense > 0).sum() / tfidf_dense.size:.3f}")
            
            # Estadísticas adicionales
            feature_names = self.vectorizer.get_feature_names_out()
            print(f"   🔝 Primeros términos: {list(feature_names[:10])}")
            
            return tfidf_dense
            
        except Exception as e:
            print(f"   ❌ Error creando matriz TF-IDF: {e}")
            raise
    
    def perform_hierarchical_clustering(self, 
                                      tfidf_matrix: np.ndarray,
                                      distance_metric: str = 'cosine',
                                      n_clusters_range: Tuple[int, int] = (2, 10)) -> Dict[str, Any]:
        """
        Realiza clustering jerárquico con los tres algoritmos implementados.
        
        Args:
            tfidf_matrix: Matriz TF-IDF de documentos
            distance_metric: Métrica de distancia ('cosine', 'euclidean', 'manhattan')
            n_clusters_range: Rango de número de clusters a evaluar (min, max)
            
        Returns:
            Diccionario con resultados de clustering para cada algoritmo
        """
        print(f"🌳 Ejecutando clustering jerárquico con {len(self.clustering_methods)} algoritmos...")
        print(f"   📐 Métrica de distancia: {distance_metric}")
        print(f"   📊 Rango de clusters: {n_clusters_range[0]}-{n_clusters_range[1]}")
        
        results = {}
        
        # Calcular matriz de distancias
        print(f"   🔧 Calculando matriz de distancias...")
        
        if distance_metric == 'cosine':
            distance_matrix = cosine_distances(tfidf_matrix)
        elif distance_metric == 'euclidean':
            distance_matrix = euclidean_distances(tfidf_matrix)
        elif distance_metric == 'manhattan':
            distance_matrix = manhattan_distances(tfidf_matrix)
        else:
            raise ValueError(f"Métrica de distancia no soportada: {distance_metric}")
        
        # Convertir a condensed distance matrix para scipy
        condensed_distances = pdist(tfidf_matrix, metric=distance_metric)
        
        # Procesar cada algoritmo de clustering
        for method_key, method_info in self.clustering_methods.items():
            print(f"\n   🔍 Procesando: {method_info['name']}")
            
            try:
                method_results = {
                    'name': method_info['name'],
                    'description': method_info['description'],
                    'linkage_matrix': None,
                    'dendrograms': {},
                    'cluster_evaluations': {},
                    'best_n_clusters': None,
                    'best_score': None
                }
                
                # Crear linkage matrix para dendrograma
                if method_key == 'ward' and distance_metric != 'euclidean':
                    print(f"     ⚠️ Ward requiere distancia euclidiana, cambiando métrica...")
                    ward_distances = pdist(tfidf_matrix, metric='euclidean')
                    linkage_matrix = linkage(ward_distances, method='ward')
                else:
                    linkage_matrix = linkage(condensed_distances, method=method_info['scipy_method'])
                
                method_results['linkage_matrix'] = linkage_matrix
                
                # Evaluar diferentes números de clusters
                best_score = -1
                best_n_clusters = n_clusters_range[0]
                
                for n_clusters in range(n_clusters_range[0], n_clusters_range[1] + 1):
                    try:
                        # Obtener labels de clusters
                        cluster_labels = fcluster(linkage_matrix, n_clusters, criterion='maxclust')
                        
                        # Calcular métricas de evaluación (si hay más de 1 cluster)
                        if len(set(cluster_labels)) > 1 and len(set(cluster_labels)) < len(cluster_labels):
                            
                            # Silhouette Score (mayor es mejor)
                            silhouette = silhouette_score(tfidf_matrix, cluster_labels)
                            
                            # Calinski-Harabasz Score (mayor es mejor)
                            calinski = calinski_harabasz_score(tfidf_matrix, cluster_labels)
                            
                            # Davies-Bouldin Score (menor es mejor)
                            davies_bouldin = davies_bouldin_score(tfidf_matrix, cluster_labels)
                            
                            # Score combinado (normalizado)
                            combined_score = (silhouette + calinski/1000) - davies_bouldin/10
                            
                            method_results['cluster_evaluations'][n_clusters] = {
                                'silhouette_score': silhouette,
                                'calinski_harabasz_score': calinski,
                                'davies_bouldin_score': davies_bouldin,
                                'combined_score': combined_score,
                                'cluster_labels': cluster_labels.tolist(),
                                'n_unique_clusters': len(set(cluster_labels))
                            }
                            
                            # Actualizar mejor configuración
                            if combined_score > best_score:
                                best_score = combined_score
                                best_n_clusters = n_clusters
                        
                    except Exception as e:
                        print(f"     ⚠️ Error evaluando {n_clusters} clusters: {e}")
                        continue
                
                method_results['best_n_clusters'] = best_n_clusters
                method_results['best_score'] = best_score
                
                print(f"     ✅ {method_info['name']} completado")
                print(f"        🏆 Mejor configuración: {best_n_clusters} clusters (score: {best_score:.3f})")
                
                results[method_key] = method_results
                
            except Exception as e:
                print(f"     ❌ Error en {method_info['name']}: {e}")
                continue
        
        self.clustering_results = results
        
        print(f"\n🎯 Clustering jerárquico completado para {len(results)} algoritmos")
        return results
    
    def generate_dendrograms_data(self) -> Dict[str, Any]:
        """
        Genera los datos necesarios para crear dendrogramas.
        
        Returns:
            Diccionario con datos de dendrogramas para cada algoritmo
        """
        print("🌲 Preparando datos para dendrogramas...")
        
        dendrogram_data = {}
        
        for method_key, results in self.clustering_results.items():
            if results['linkage_matrix'] is not None:
                try:
                    # Generar datos del dendrograma sin mostrarlo
                    dendro_data = dendrogram(
                        results['linkage_matrix'],
                        no_plot=True,
                        distance_sort='descending',
                        show_leaf_counts=True
                    )
                    
                    dendrogram_data[method_key] = {
                        'linkage_matrix': results['linkage_matrix'],
                        'dendrogram_data': dendro_data,
                        'method_name': results['name']
                    }
                    
                    print(f"   ✅ Dendrograma preparado: {results['name']}")
                    
                except Exception as e:
                    print(f"   ❌ Error preparando dendrograma {results['name']}: {e}")
        
        return dendrogram_data
    
    def evaluate_clustering_coherence(self) -> Dict[str, Any]:
        """
        Evalúa la coherencia de los diferentes algoritmos de clustering.
        
        Returns:
            Diccionario con evaluación comparativa de algoritmos
        """
        print("📊 Evaluando coherencia de algoritmos de clustering...")
        
        evaluation_summary = {
            'best_algorithm': None,
            'best_score': -float('inf'),
            'algorithm_rankings': [],
            'detailed_comparison': {}
        }
        
        algorithm_scores = []
        
        for method_key, results in self.clustering_results.items():
            if results['best_score'] is not None:
                
                # Métricas del mejor clustering para este algoritmo
                best_eval = results['cluster_evaluations'][results['best_n_clusters']]
                
                detailed_metrics = {
                    'algorithm': results['name'],
                    'method_key': method_key,
                    'best_n_clusters': results['best_n_clusters'],
                    'silhouette_score': best_eval['silhouette_score'],
                    'calinski_harabasz_score': best_eval['calinski_harabasz_score'],
                    'davies_bouldin_score': best_eval['davies_bouldin_score'],
                    'combined_score': best_eval['combined_score'],
                    'n_unique_clusters': best_eval['n_unique_clusters']
                }
                
                evaluation_summary['detailed_comparison'][method_key] = detailed_metrics
                
                algorithm_scores.append({
                    'method_key': method_key,
                    'name': results['name'],
                    'score': results['best_score']
                })
        
        # Ordenar algoritmos por rendimiento
        algorithm_scores.sort(key=lambda x: x['score'], reverse=True)
        evaluation_summary['algorithm_rankings'] = algorithm_scores
        
        if algorithm_scores:
            evaluation_summary['best_algorithm'] = algorithm_scores[0]['method_key']
            evaluation_summary['best_score'] = algorithm_scores[0]['score']
        
        self.evaluation_metrics = evaluation_summary
        
        print("   📈 Evaluación de coherencia completada:")
        for i, algo in enumerate(algorithm_scores):
            rank_icon = "🥇" if i == 0 else "🥈" if i == 1 else "🥉"
            print(f"   {rank_icon} {i+1}. {algo['name']}: {algo['score']:.3f}")
        
        return evaluation_summary
    
    def get_cluster_analysis_summary(self) -> Dict[str, Any]:
        """
        Genera un resumen completo del análisis de clustering.
        
        Returns:
            Diccionario con resumen completo del análisis
        """
        summary = {
            'analysis_metadata': {
                'timestamp': datetime.now().isoformat(),
                'total_articles_analyzed': len(self.filtered_articles),
                'automation_keywords_used': len(self.automation_keywords),
                'algorithms_compared': len(self.clustering_methods),
                'tfidf_features': self.tfidf_matrix.shape[1] if self.tfidf_matrix is not None else 0
            },
            'filtering_results': {
                'original_articles': 'N/A',  # Se actualizará en la GUI
                'filtered_articles': len(self.filtered_articles),
                'filter_efficiency': 'N/A'
            },
            'preprocessing_results': {
                'texts_processed': len(self.preprocessed_texts),
                'average_text_length': np.mean([len(text.split()) for text in self.preprocessed_texts]) if self.preprocessed_texts else 0,
                'vocabulary_size': len(self.vectorizer.vocabulary_) if self.vectorizer else 0
            },
            'clustering_results': self.clustering_results,
            'evaluation_metrics': self.evaluation_metrics,
            'dendrogram_data': self.generate_dendrograms_data()
        }
        
        return summary
    
    def export_results_to_json(self, filename: str = None) -> str:
        """
        Exporta los resultados del análisis a formato JSON.
        
        Args:
            filename: Nombre del archivo (opcional, se genera automáticamente si no se especifica)
            
        Returns:
            Ruta del archivo exportado
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"hierarchical_clustering_analysis_{timestamp}.json"
        
        try:
            import json
            
            # Obtener resumen completo
            export_data = self.get_cluster_analysis_summary()
            
            # Limpiar datos no serializables (linkage matrices, etc.)
            clean_data = self._clean_for_json_export(export_data)
            
            # Exportar con encoding UTF-8
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(clean_data, f, indent=2, ensure_ascii=False, default=str)
            
            print(f"📁 Resultados exportados a: {filename}")
            return filename
            
        except Exception as e:
            print(f"❌ Error exportando resultados: {e}")
            raise
    
    def _clean_for_json_export(self, data: Any) -> Any:
        """
        Limpia los datos para exportación JSON eliminando objetos no serializables.
        
        Args:
            data: Datos a limpiar
            
        Returns:
            Datos limpios para exportación JSON
        """
        if isinstance(data, dict):
            cleaned = {}
            for key, value in data.items():
                if key in ['linkage_matrix', 'dendrogram_data']:
                    # Convertir matrices numpy a listas o skip
                    if isinstance(value, np.ndarray):
                        cleaned[key] = f"numpy_array_shape_{value.shape}"
                    else:
                        cleaned[key] = "complex_object_skipped"
                else:
                    cleaned[key] = self._clean_for_json_export(value)
            return cleaned
        elif isinstance(data, list):
            return [self._clean_for_json_export(item) for item in data]
        elif isinstance(data, np.ndarray):
            return data.tolist()
        elif isinstance(data, (np.integer, np.floating)):
            return float(data)
        else:
            return data

# Funciones auxiliares para uso independiente
def quick_hierarchical_analysis(articles: List[Any], 
                               custom_keywords: Optional[List[str]] = None,
                               distance_metric: str = 'cosine',
                               max_features: int = 500) -> Dict[str, Any]:
    """
    Función de conveniencia para análisis rápido de clustering jerárquico.
    
    Args:
        articles: Lista de artículos a analizar
        custom_keywords: Palabras clave personalizadas para filtrado (opcional)
        distance_metric: Métrica de distancia a usar
        max_features: Número máximo de features TF-IDF
        
    Returns:
        Diccionario con resultados del análisis rápido
    """
    print("🚀 Iniciando análisis rápido de clustering jerárquico...")
    
    # Crear analizador
    analyzer = HierarchicalClusteringAnalyzer()
    
    # Configurar TF-IDF para análisis rápido
    analyzer.tfidf_config['max_features'] = max_features
    
    # Pipeline completo
    filtered_articles = analyzer.filter_automation_articles(articles, custom_keywords)
    
    if len(filtered_articles) < 3:
        return {
            'error': 'Insufficient articles for clustering analysis',
            'filtered_count': len(filtered_articles),
            'minimum_required': 3
        }
    
    preprocessed_texts = analyzer.preprocess_texts(filtered_articles)
    tfidf_matrix = analyzer.create_tfidf_matrix(preprocessed_texts)
    clustering_results = analyzer.perform_hierarchical_clustering(tfidf_matrix, distance_metric)
    evaluation = analyzer.evaluate_clustering_coherence()
    
    return analyzer.get_cluster_analysis_summary()

if __name__ == "__main__":
    # Código de prueba básico
    print("🧪 Ejecutando pruebas básicas del HierarchicalClusteringAnalyzer...")
    
    # Crear datos de prueba simulados
    class MockArticle:
        def __init__(self, title, abstract):
            self.title = title
            self.abstract = abstract
    
    test_articles = [
        MockArticle(
            "Automated Manufacturing Systems",
            "This paper presents automated manufacturing systems using robotic automation. "
            "Industrial automation and machine learning algorithms improve efficiency in production lines."
        ),
        MockArticle(
            "AI in Educational Technology", 
            "Artificial intelligence and automated tutoring systems enhance learning experiences. "
            "Intelligent agents and natural language processing enable personalized education."
        ),
        MockArticle(
            "Autonomous Vehicle Navigation",
            "Self-driving cars use computer vision and deep learning for autonomous navigation. "
            "Robotic control systems and algorithmic decision making ensure safe automation."
        ),
        MockArticle(
            "Smart Home Automation",
            "Internet of things and intelligent systems enable home automation. "
            "Automated lighting and climate control using machine learning optimization."
        ),
        MockArticle(
            "Process Automation in Healthcare",
            "Workflow automation and expert systems improve healthcare delivery. "
            "Automated diagnosis and intelligent decision support systems assist medical professionals."
        )
    ]
    
    # Ejecutar análisis rápido
    try:
        results = quick_hierarchical_analysis(test_articles)
        print("✅ Análisis rápido completado exitosamente")
        print(f"📊 Artículos analizados: {results['analysis_metadata']['total_articles_analyzed']}")
        print(f"🏆 Mejor algoritmo: {results['evaluation_metrics']['best_algorithm']}")
    except Exception as e:
        print(f"❌ Error en pruebas básicas: {e}")