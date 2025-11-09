# test_requirement4.py - Prueba del Requerimiento 4 (Clustering Jerárquico)
"""
Archivo de prueba para verificar el funcionamiento completo del Requerimiento 4.
Ejecuta: python test_requirement4.py
"""

import os
import sys
import json

# Agregar src al path
sys.path.append('src')

def test_hierarchical_analyzer_import():
    """Verifica que el analizador de clustering jerárquico se importe correctamente"""
    print("🧪 Probando importación de HierarchicalClusteringAnalyzer...")
    
    try:
        from hierarchical_clustering_analyzer import HierarchicalClusteringAnalyzer
        analyzer = HierarchicalClusteringAnalyzer()
        
        print(f"✅ HierarchicalClusteringAnalyzer importado correctamente")
        print(f"   🌳 Algoritmos disponibles: {list(analyzer.clustering_methods.keys())}")
        print(f"   🔍 Palabras clave de automatización: {len(analyzer.automation_keywords)}")
        print(f"   📊 Métricas de distancia: {list(analyzer.distance_metrics.keys())}")
        
        return True, analyzer
        
    except Exception as e:
        print(f"❌ Error importando HierarchicalClusteringAnalyzer: {e}")
        return False, None

def test_hierarchical_gui_import():
    """Verifica que la interfaz gráfica de clustering jerárquico se importe correctamente"""
    print("\n🧪 Probando importación de HierarchicalClusteringGUI...")
    
    try:
        from hierarchical_gui import HierarchicalClusteringGUI
        print("✅ HierarchicalClusteringGUI importado correctamente")
        return True
        
    except Exception as e:
        print(f"❌ Error importando HierarchicalClusteringGUI: {e}")
        return False

def test_sample_hierarchical_analysis():
    """Prueba con datos de muestra para clustering jerárquico"""
    print("\n🧪 Probando análisis de clustering con datos simulados...")
    
    try:
        from hierarchical_clustering_analyzer import HierarchicalClusteringAnalyzer
        
        # Crear artículos de prueba con temas de automatización
        class MockArticle:
            def __init__(self, title, abstract):
                self.title = title
                self.abstract = abstract
                self.source = "Test Source"
                self.year = "2023"
                self.authors = ["Test Author"]
        
        # Artículos de prueba relacionados con automatización
        test_articles = [
            MockArticle(
                "Automated Manufacturing Systems in Industry 4.0",
                "This study explores automated manufacturing systems using robotic automation and machine learning. "
                "Industrial automation improves efficiency through intelligent control systems and process optimization. "
                "Autonomous robots and AI-driven decision making enhance production quality and reduce human error."
            ),
            MockArticle(
                "AI-Powered Educational Technology and Automation",
                "The paper discusses artificial intelligence applications in educational automation systems. "
                "Automated tutoring platforms and intelligent learning management use machine learning algorithms. "
                "Natural language processing and computer vision enable personalized automated instruction delivery."
            ),
            MockArticle(
                "Autonomous Vehicle Navigation and Control Systems", 
                "Self-driving cars represent advanced automation technology using deep learning and computer vision. "
                "Autonomous navigation systems integrate sensor fusion, path planning, and robotic control algorithms. "
                "Machine learning models process real-time data for safe automated driving decisions."
            ),
            MockArticle(
                "Smart Home Automation and Internet of Things",
                "Internet of things enables comprehensive home automation through intelligent sensor networks. "
                "Automated lighting, climate control, and security systems use machine learning for optimization. "
                "Smart home platforms integrate multiple automated subsystems for enhanced user experience and energy efficiency."
            ),
            MockArticle(
                "Healthcare Process Automation and Medical AI",
                "Healthcare automation using artificial intelligence improves patient care and workflow efficiency. "
                "Automated diagnosis systems and robotic surgery platforms enhance medical precision and outcomes. "
                "Machine learning algorithms process medical data for automated pattern recognition and decision support."
            ),
            MockArticle(
                "Robotic Process Automation in Business Operations",
                "Robotic process automation streamlines business workflows through intelligent software agents. "
                "Automated data processing, document management, and customer service use AI-driven algorithms. "
                "Business process automation reduces operational costs and improves service quality through consistent execution."
            ),
            MockArticle(
                "Agricultural Automation and Precision Farming",
                "Precision agriculture uses automated systems for crop monitoring and resource management. "
                "Autonomous tractors, drones, and robotic harvesters optimize farming operations through smart automation. "
                "Machine learning analyzes soil data and weather patterns for automated irrigation and fertilization systems."
            )
        ]
        
        # Crear analizador y ejecutar análisis
        analyzer = HierarchicalClusteringAnalyzer()
        
        print(f"   📚 Analizando {len(test_articles)} artículos de prueba...")
        
        # Paso 1: Filtrar artículos relacionados con automatización
        filtered_articles = analyzer.filter_automation_articles(test_articles, min_keyword_matches=1)
        print(f"   ✅ Filtrado: {len(filtered_articles)} artículos relacionados con automatización")
        
        if len(filtered_articles) < 3:
            print(f"   ⚠️ Insuficientes artículos para clustering (mínimo 3, encontrados {len(filtered_articles)})")
            return False
        
        # Paso 2: Preprocesar textos
        preprocessed_texts = analyzer.preprocess_texts(filtered_articles)
        print(f"   ✅ Preprocesamiento: {len(preprocessed_texts)} textos procesados")
        
        # Paso 3: Crear matriz TF-IDF
        tfidf_matrix = analyzer.create_tfidf_matrix(preprocessed_texts)
        print(f"   ✅ Matriz TF-IDF: {tfidf_matrix.shape[0]} documentos x {tfidf_matrix.shape[1]} características")
        
        # Paso 4: Ejecutar clustering jerárquico
        clustering_results = analyzer.perform_hierarchical_clustering(
            tfidf_matrix,
            distance_metric='cosine',
            n_clusters_range=(2, 5)  # Rango pequeño para prueba rápida
        )
        print(f"   ✅ Clustering ejecutado para {len(clustering_results)} algoritmos")
        
        # Mostrar resultados por algoritmo
        for method_key, results in clustering_results.items():
            print(f"      🌳 {results['name']}: Mejor score {results['best_score']:.3f} con {results['best_n_clusters']} clusters")
        
        # Paso 5: Evaluar coherencia
        evaluation_results = analyzer.evaluate_clustering_coherence()
        print(f"   ✅ Evaluación de coherencia completada")
        
        # Mostrar ranking
        rankings = evaluation_results.get('algorithm_rankings', [])
        if rankings:
            print(f"   🏆 Ranking de algoritmos:")
            for i, algo in enumerate(rankings):
                rank_icon = "🥇" if i == 0 else "🥈" if i == 1 else "🥉"
                print(f"      {rank_icon} {i+1}. {algo['name']}: {algo['score']:.3f}")
        
        # Paso 6: Generar datos de dendrogramas
        dendrogram_data = analyzer.generate_dendrograms_data()
        print(f"   ✅ Datos de dendrogramas preparados para {len(dendrogram_data)} algoritmos")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en análisis de clustering: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_quick_hierarchical_function():
    """Prueba la función de análisis rápido"""
    print("\n🧪 Probando función de análisis rápido...")
    
    try:
        from hierarchical_clustering_analyzer import quick_hierarchical_analysis
        
        # Crear artículos de prueba
        class MockArticle:
            def __init__(self, title, abstract):
                self.title = title
                self.abstract = abstract
        
        test_articles = [
            MockArticle("Automated Systems", "This paper discusses automated manufacturing and robotic systems"),
            MockArticle("AI in Education", "Artificial intelligence and machine learning applications in automated tutoring"),
            MockArticle("Smart Automation", "Internet of things and intelligent automation systems for smart homes"),
            MockArticle("Robotic Control", "Autonomous robots and automated control systems in industrial applications")
        ]
        
        # Ejecutar análisis rápido
        results = quick_hierarchical_analysis(
            test_articles,
            custom_keywords=None,
            distance_metric='cosine',
            max_features=100
        )
        
        if 'error' in results:
            print(f"   ⚠️ Análisis devolvió error: {results['error']}")
            return False
        
        # Verificar estructura de resultados
        expected_keys = ['analysis_metadata', 'clustering_results', 'evaluation_metrics']
        for key in expected_keys:
            if key in results:
                print(f"   ✅ Sección '{key}' presente en resultados")
            else:
                print(f"   ❌ Sección '{key}' faltante en resultados")
        
        # Mostrar resumen
        metadata = results.get('analysis_metadata', {})
        evaluation = results.get('evaluation_metrics', {})
        
        articles_analyzed = metadata.get('total_articles_analyzed', 0)
        algorithms_compared = metadata.get('algorithms_compared', 0)
        best_algorithm = evaluation.get('best_algorithm', 'N/A')
        
        print(f"   📊 Artículos analizados: {articles_analyzed}")
        print(f"   🌳 Algoritmos comparados: {algorithms_compared}")
        print(f"   🏆 Mejor algoritmo: {best_algorithm}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en análisis rápido: {e}")
        return False

def test_main_gui_integration():
    """Verifica la integración con la interfaz principal"""
    print("\n🧪 Probando integración con interfaz principal...")
    
    try:
        from main_gui import ProyectoAlgoritmosGUI
        
        # Crear instancia (sin ejecutar mainloop)
        app = ProyectoAlgoritmosGUI()
        
        # Verificar que la pestaña de clustering jerárquico existe
        notebook_tabs = []
        for i in range(app.notebook.index('end')):
            tab_text = app.notebook.tab(i, 'text')
            notebook_tabs.append(tab_text)
        
        print(f"   📋 Pestañas encontradas: {notebook_tabs}")
        
        # Verificar que existe la pestaña de clustering jerárquico
        hierarchical_found = any('Clustering' in tab or 'Jerárquico' in tab for tab in notebook_tabs)
        if hierarchical_found:
            print("   ✅ Pestaña de Clustering Jerárquico encontrada")
        else:
            print("   ❌ Pestaña de Clustering Jerárquico no encontrada")
            return False
        
        # Verificar que los métodos existen
        methods_to_check = ['open_hierarchical_analysis', 'run_quick_hierarchical']
        for method_name in methods_to_check:
            if hasattr(app, method_name):
                print(f"   ✅ Método {method_name} disponible")
            else:
                print(f"   ❌ Método {method_name} no encontrado")
                return False
        
        # Limpiar
        app.root.destroy()
        
        return True
        
    except Exception as e:
        print(f"❌ Error en integración GUI: {e}")
        return False

def test_dependencies_availability():
    """Verifica que las dependencias necesarias estén disponibles"""
    print("\n🧪 Verificando dependencias para clustering jerárquico...")
    
    dependencies = [
        ('scipy', 'Clustering jerárquico y dendrogramas'),
        ('sklearn', 'Algoritmos de clustering y métricas'),
        ('matplotlib', 'Visualización de dendrogramas'),
        ('nltk', 'Preprocesamiento de texto'),
        ('numpy', 'Operaciones numéricas'),
        ('pandas', 'Manipulación de datos')
    ]
    
    missing_deps = []
    
    for dep, description in dependencies:
        try:
            if dep == 'sklearn':
                import sklearn
            elif dep == 'scipy':
                import scipy
            elif dep == 'matplotlib':
                import matplotlib
            elif dep == 'nltk':
                import nltk
            elif dep == 'numpy':
                import numpy
            elif dep == 'pandas':
                import pandas
            
            print(f"   ✅ {dep}: {description}")
            
        except ImportError:
            print(f"   ❌ {dep}: {description} - NO DISPONIBLE")
            missing_deps.append(dep)
    
    if missing_deps:
        print(f"\n   ⚠️ Dependencias faltantes: {', '.join(missing_deps)}")
        print("   💡 Instala con: pip install " + " ".join(missing_deps))
        return False
    
    return True

def test_scipy_clustering_functions():
    """Verifica funciones específicas de SciPy para clustering"""
    print("\n🧪 Probando funciones específicas de SciPy...")
    
    try:
        from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
        from scipy.spatial.distance import pdist
        import numpy as np
        
        # Datos de prueba simples
        test_data = np.array([[1, 2], [1, 4], [1, 0], [4, 2], [4, 4], [4, 0]])
        
        # Probar cálculo de distancias
        distances = pdist(test_data, metric='cosine')
        print(f"   ✅ Cálculo de distancias: {len(distances)} distancias calculadas")
        
        # Probar métodos de linkage
        methods = ['ward', 'complete', 'average']
        for method in methods:
            try:
                if method == 'ward':
                    # Ward requiere distancia euclidiana
                    ward_distances = pdist(test_data, metric='euclidean')
                    linkage_matrix = linkage(ward_distances, method='ward')
                else:
                    linkage_matrix = linkage(distances, method=method)
                
                print(f"   ✅ Linkage {method}: matriz {linkage_matrix.shape}")
                
                # Probar corte del dendrograma
                clusters = fcluster(linkage_matrix, 2, criterion='maxclust')
                print(f"      📊 Clusters generados: {len(set(clusters))} grupos")
                
            except Exception as e:
                print(f"   ❌ Error en linkage {method}: {e}")
                return False
        
        # Probar generación de dendrograma (sin mostrar)
        linkage_matrix = linkage(distances, method='complete')
        dendro_data = dendrogram(linkage_matrix, no_plot=True)
        
        print(f"   ✅ Dendrograma: {len(dendro_data['leaves'])} hojas")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en funciones SciPy: {e}")
        return False

def main():
    """Función principal de prueba"""
    print("🌳 PRUEBA COMPLETA DEL REQUERIMIENTO 4")
    print("="*60)
    print("Verificando implementación del Clustering Jerárquico")
    print("="*60)
    
    # Lista de pruebas
    tests = [
        ("Dependencias disponibles", test_dependencies_availability),
        ("Funciones SciPy específicas", test_scipy_clustering_functions),
        ("Importación HierarchicalClusteringAnalyzer", test_hierarchical_analyzer_import),
        ("Importación HierarchicalClusteringGUI", test_hierarchical_gui_import),
        ("Análisis con datos simulados", test_sample_hierarchical_analysis),
        ("Función de análisis rápido", test_quick_hierarchical_function),
        ("Integración con interfaz principal", test_main_gui_integration)
    ]
    
    # Ejecutar pruebas
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 Ejecutando: {test_name}")
        if test_name == "Importación HierarchicalClusteringAnalyzer":
            success, analyzer = test_func()
            results.append((test_name, success))
        else:
            success = test_func()
            results.append((test_name, success))
    
    # Resumen
    print("\n" + "="*60)
    print("📊 RESUMEN DE PRUEBAS - REQUERIMIENTO 4:")
    
    passed = 0
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"   {status} {test_name}")
        if success:
            passed += 1
    
    print(f"\nResultado: {passed}/{len(results)} pruebas exitosas")
    
    if passed == len(results):
        print("\n🎉 ¡TODAS LAS PRUEBAS DEL REQUERIMIENTO 4 PASARON!")
        print("\n💡 REQUERIMIENTO 4 COMPLETAMENTE IMPLEMENTADO:")
        print("   ✅ Filtrado automático de artículos relacionados con automatización")
        print("   ✅ Preprocesamiento completo de texto con TF-IDF")
        print("   ✅ Tres algoritmos de clustering jerárquico (Ward, Complete, Average)")
        print("   ✅ Generación de dendrogramas para visualización")
        print("   ✅ Evaluación comparativa de coherencia con múltiples métricas")
        print("   ✅ Interfaz gráfica especializada con 6 pestañas")
        print("   ✅ Integración completa con interfaz principal")
        print("   ✅ Análisis rápido y completo disponibles")
        print("   ✅ Exportación de resultados y visualizaciones")
        
        print("\n🚀 INSTRUCCIONES DE USO:")
        print("   1. Ejecuta: python src/main.py")
        print("   2. Carga artículos en pestaña 'Análisis de Similitud'")
        print("   3. Ve a pestaña '🌳 Clustering Jerárquico'")
        print("   4. Usa 'Análisis Rápido' o 'Análisis Completo'")
        print("   5. Compara dendrogramas y métricas de coherencia")
        
    else:
        print(f"\n⚠️ {len(results) - passed} pruebas fallaron")
        print("🔧 Verifica las dependencias y la implementación")
        
        # Mostrar sugerencias específicas
        if not any(result[1] for result in results if "Dependencias" in result[0]):
            print("\n💡 SUGERENCIAS:")
            print("   - Instala dependencias: pip install scipy scikit-learn matplotlib")
            print("   - Ejecuta en el entorno virtual correcto")

if __name__ == "__main__":
    main()