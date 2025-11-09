# test_visual_fix.py
"""
Script de prueba para verificar las correcciones del análisis visual.
"""

import sys
import os
sys.path.append('src')

# Importar módulos necesarios
try:
    from models.article import Article
    from visual_analytics_analyzer import VisualAnalyticsAnalyzer, quick_visual_analysis
    print("✅ Importaciones exitosas")
except ImportError as e:
    print(f"❌ Error de importación: {e}")
    sys.exit(1)

def test_visual_analysis():
    """Prueba el análisis visual con objetos Article reales"""
    print("\n🧪 INICIANDO PRUEBAS DE ANÁLISIS VISUAL")
    print("="*50)
    
    # Crear artículos de prueba
    test_articles = [
        Article(
            title="Machine Learning in Healthcare Systems",
            authors=["Smith, John", "García, María"],
            abstract="This paper presents advanced machine learning algorithms for healthcare automation and patient monitoring systems.",
            keywords=["machine learning", "healthcare", "automation", "artificial intelligence"],
            year="2023",
            doi="10.1234/example.2023.001",
            source="Journal of Medical Informatics"
        ),
        Article(
            title="Robotic Process Automation in Financial Services", 
            authors=["Johnson, Robert", "Chen, Wei"],
            abstract="Automated systems for financial process optimization using advanced robotics and intelligent algorithms.",
            keywords=["robotics", "finance", "automation", "process optimization"],
            year="2022",
            doi="10.1234/example.2022.002", 
            source="Financial Technology Review"
        ),
        Article(
            title="Deep Learning for Climate Change Prediction",
            authors=["Anderson, Sarah", "Patel, Raj"],
            abstract="Climate prediction models using deep neural networks and environmental data processing.",
            keywords=["deep learning", "climate change", "neural networks", "environment"],
            year="2024",
            doi="10.1234/example.2024.003",
            source="Environmental Science Journal"
        )
    ]
    
    print(f"📚 Creados {len(test_articles)} artículos de prueba")
    
    try:
        # Probar análisis individual
        print("\n1️⃣ Probando VisualAnalyticsAnalyzer...")
        analyzer = VisualAnalyticsAnalyzer()
        
        # Convertir a diccionarios para el analizador
        article_dicts = [article.to_dict() for article in test_articles]
        analyzer.load_articles(article_dicts)
        
        # Probar análisis geográfico
        print("   🗺️ Probando análisis geográfico...")
        geo_result = analyzer.analyze_geographic_distribution()
        print(f"   ✅ Análisis geográfico exitoso: {len(geo_result['distribution'])} países")
        
        # Probar análisis de palabras
        print("   ☁️ Probando análisis de palabras...")
        word_result = analyzer.analyze_word_frequency()
        print(f"   ✅ Análisis de palabras exitoso: {word_result['total_words']} palabras totales")
        
        # Probar análisis temporal
        print("   📈 Probando análisis temporal...")
        temporal_result = analyzer.analyze_temporal_distribution()
        print(f"   ✅ Análisis temporal exitoso: {len(temporal_result['year_distribution'])} años")
        
    except Exception as e:
        print(f"   ❌ Error en análisis individual: {e}")
        return False
    
    try:
        # Probar función rápida
        print("\n2️⃣ Probando función quick_visual_analysis...")
        results = quick_visual_analysis(test_articles, save_directory="output")
        
        if results['status'] == 'success':
            print(f"   ✅ Análisis rápido exitoso!")
            print(f"   📁 Archivos generados: {len(results['files_generated'])}")
            for file_path in results['files_generated']:
                filename = os.path.basename(file_path)
                print(f"      - {filename}")
        else:
            print(f"   ❌ Análisis rápido falló: {results.get('error', 'Error desconocido')}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error en análisis rápido: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n🎉 ¡TODAS LAS PRUEBAS PASARON!")
    return True

if __name__ == "__main__":
    success = test_visual_analysis()
    if success:
        print("\n✅ Correcciones del análisis visual verificadas exitosamente")
        sys.exit(0)
    else:
        print("\n❌ Las pruebas fallaron, revisa los errores")
        sys.exit(1)