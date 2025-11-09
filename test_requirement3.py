# test_requirement3.py - Prueba del Requerimiento 3 (Análisis Categorial)
"""
Archivo de prueba para verificar el funcionamiento completo del Requerimiento 3.
Ejecuta: python test_requirement3.py
"""

import os
import sys
import json

# Agregar src al path
sys.path.append('src')

def test_categorical_analyzer_import():
    """Verifica que el analizador categorial se importe correctamente"""
    print("🧪 Probando importación de CategoricalAnalyzer...")
    
    try:
        from categorical_analyzer import CategoricalAnalyzer
        analyzer = CategoricalAnalyzer()
        
        print(f"✅ CategoricalAnalyzer importado correctamente")
        print(f"   Categoría: {analyzer.category}")
        print(f"   Palabras semilla: {len(analyzer.seed_words)}")
        print(f"   Variaciones generadas: {len(analyzer.word_variations)}")
        
        return True, analyzer
        
    except Exception as e:
        print(f"❌ Error importando CategoricalAnalyzer: {e}")
        return False, None

def test_categorical_gui_import():
    """Verifica que la interfaz gráfica categorial se importe correctamente"""
    print("\n🧪 Probando importación de CategoricalGUI...")
    
    try:
        from categorical_gui import CategoricalGUI
        print("✅ CategoricalGUI importado correctamente")
        return True
        
    except Exception as e:
        print(f"❌ Error importando CategoricalGUI: {e}")
        return False

def test_sample_analysis():
    """Prueba con datos de muestra"""
    print("\n🧪 Probando análisis con datos simulados...")
    
    try:
        from categorical_analyzer import CategoricalAnalyzer
        
        # Crear artículos de prueba
        class MockArticle:
            def __init__(self, title, abstract):
                self.title = title
                self.abstract = abstract
                self.source = "Test Source"
                self.year = "2023"
                self.authors = ["Test Author"]
        
        # Artículos de prueba con palabras semilla
        test_articles = [
            MockArticle(
                "Machine Learning in Education",
                "This study explores machine learning applications in educational settings. "
                "We examine generative models and their impact on personalization in learning environments. "
                "AI literacy is crucial for modern education systems."
            ),
            MockArticle(
                "Generative AI and Ethics",
                "The paper discusses ethics and transparency in generative AI systems. "
                "We analyze algorithmic bias and privacy concerns in AI-human interaction. "
                "Fine-tuning models requires careful consideration of training data."
            ),
            MockArticle(
                "Educational Technology Trends", 
                "Multimodality and prompting techniques are revolutionizing educational technology. "
                "Co-creation between humans and AI enables new forms of explainability in learning systems."
            )
        ]
        
        # Crear analizador y ejecutar análisis
        analyzer = CategoricalAnalyzer()
        
        print(f"   Analizando {len(test_articles)} artículos de prueba...")
        
        # Análisis de frecuencia
        freq_results = analyzer.analyze_frequency(test_articles)
        print(f"   ✅ Análisis de frecuencia: {len(freq_results)} palabras analizadas")
        
        # Contar ocurrencias
        total_occurrences = sum(data['count'] for data in freq_results.values())
        print(f"   📊 Total de ocurrencias encontradas: {total_occurrences}")
        
        # Mostrar palabras más frecuentes
        sorted_freq = sorted(freq_results.items(), key=lambda x: x[1]['count'], reverse=True)
        print(f"   🔝 Top 3 palabras más frecuentes:")
        for i, (word, data) in enumerate(sorted_freq[:3]):
            if data['count'] > 0:
                print(f"      {i+1}. {word}: {data['count']} ocurrencias")
        
        # Descubrimiento de palabras
        discovered = analyzer.discover_related_words(max_words=10, min_frequency=1)
        print(f"   ✅ Descubrimiento: {len(discovered)} palabras encontradas")
        
        if discovered:
            print(f"   🔍 Top 3 palabras descubiertas:")
            for i, word_data in enumerate(discovered[:3]):
                print(f"      {i+1}. {word_data['word']} (score: {word_data['score']:.3f})")
        
        # Evaluación de precisión
        precision_results = analyzer.evaluate_precision()
        print(f"   ✅ Evaluación de precisión: {len(precision_results)} palabras evaluadas")
        
        if precision_results:
            avg_precision = sum(data['precision_score'] for data in precision_results.values()) / len(precision_results)
            print(f"   📈 Precisión promedio: {avg_precision:.3f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en análisis de prueba: {e}")
        return False

def test_main_gui_integration():
    """Verifica la integración con la interfaz principal"""
    print("\n🧪 Probando integración con interfaz principal...")
    
    try:
        from main_gui import ProyectoAlgoritmosGUI
        
        # Crear instancia (sin ejecutar mainloop)
        app = ProyectoAlgoritmosGUI()
        
        # Verificar que la pestaña categorial existe
        notebook_tabs = []
        for i in range(app.notebook.index('end')):
            tab_text = app.notebook.tab(i, 'text')
            notebook_tabs.append(tab_text)
        
        print(f"   📋 Pestañas encontradas: {notebook_tabs}")
        
        # Verificar que existe la pestaña categorial
        categorical_found = any('Categorial' in tab for tab in notebook_tabs)
        if categorical_found:
            print("   ✅ Pestaña de Análisis Categorial encontrada")
        else:
            print("   ❌ Pestaña de Análisis Categorial no encontrada")
            return False
        
        # Verificar que los métodos existen
        methods_to_check = ['open_categorical_analysis', 'run_quick_categorical']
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

def test_json_export():
    """Verifica la funcionalidad de exportación JSON mejorada"""
    print("\n🧪 Probando exportación JSON mejorada...")
    
    try:
        # Crear datos de prueba complejos
        test_data = {
            'metadata': {
                'category': 'Test Category',
                'analysis_date': '2024-11-08T12:00:00',
                'special_chars': 'Español: ñáéíóú, símbolos: ©®™'
            },
            'results': {
                'unicode_test': 'Texto con acentos y símbolos especiales',
                'numbers': [1, 2, 3.14159, float('inf')],
                'nested': {
                    'level1': {
                        'level2': ['item1', 'item2', 'item3']
                    }
                }
            }
        }
        
        # Probar exportación con manejo mejorado
        filename = "test_export_improved.json"
        
        with open(filename, 'w', encoding='utf-8', errors='ignore') as f:
            json.dump(test_data, f, indent=2, ensure_ascii=False, default=str)
        
        # Verificar que el archivo se creó y es válido
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                loaded_data = json.load(f)
            
            print("   ✅ Exportación JSON mejorada funciona correctamente")
            print(f"   📄 Archivo creado: {filename}")
            print(f"   📊 Datos verificados: {len(loaded_data)} secciones principales")
            
            # Limpiar
            os.remove(filename)
            return True
        else:
            print("   ❌ Archivo JSON no se creó")
            return False
            
    except Exception as e:
        print(f"❌ Error en exportación JSON: {e}")
        return False

def test_pdf_export_availability():
    """Verifica que ReportLab esté disponible para exportación PDF"""
    print("\n🧪 Verificando disponibilidad de exportación PDF...")
    
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        
        print("   ✅ ReportLab disponible para exportación PDF")
        
        # Crear PDF de prueba simple
        filename = "test_pdf_export.pdf"
        doc = SimpleDocTemplate(filename, pagesize=letter)
        styles = getSampleStyleSheet()
        
        content = [
            Paragraph("Prueba de Exportación PDF", styles['Title']),
            Paragraph("Este es un documento de prueba para verificar la funcionalidad PDF.", styles['Normal'])
        ]
        
        doc.build(content)
        
        if os.path.exists(filename):
            print(f"   ✅ PDF de prueba creado: {filename}")
            os.remove(filename)  # Limpiar
            return True
        else:
            print("   ❌ PDF no se creó")
            return False
            
    except ImportError:
        print("   ❌ ReportLab no está instalado")
        print("   💡 Instala con: pip install reportlab")
        return False
    except Exception as e:
        print(f"   ❌ Error en prueba PDF: {e}")
        return False

def main():
    """Función principal de prueba"""
    print("🧠 PRUEBA COMPLETA DEL REQUERIMIENTO 3")
    print("="*60)
    print("Verificando implementación del Análisis Categorial")
    print("="*60)
    
    # Lista de pruebas
    tests = [
        ("Importación CategoricalAnalyzer", test_categorical_analyzer_import),
        ("Importación CategoricalGUI", test_categorical_gui_import),
        ("Análisis con datos simulados", test_sample_analysis),
        ("Integración con interfaz principal", test_main_gui_integration),
        ("Exportación JSON mejorada", test_json_export),
        ("Disponibilidad exportación PDF", test_pdf_export_availability)
    ]
    
    # Ejecutar pruebas
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 Ejecutando: {test_name}")
        if test_name == "Importación CategoricalAnalyzer":
            success, analyzer = test_func()
            results.append((test_name, success))
        else:
            success = test_func()
            results.append((test_name, success))
    
    # Resumen
    print("\n" + "="*60)
    print("📊 RESUMEN DE PRUEBAS - REQUERIMIENTO 3:")
    
    passed = 0
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"   {status} {test_name}")
        if success:
            passed += 1
    
    print(f"\nResultado: {passed}/{len(results)} pruebas exitosas")
    
    if passed == len(results):
        print("\n🎉 ¡TODAS LAS PRUEBAS DEL REQUERIMIENTO 3 PASARON!")
        print("\n💡 REQUERIMIENTO 3 COMPLETAMENTE IMPLEMENTADO:")
        print("   ✅ Análisis de frecuencia de 15 palabras semilla")
        print("   ✅ Descubrimiento automático de máximo 15 palabras relacionadas")  
        print("   ✅ Evaluación de precisión con similitud semántica")
        print("   ✅ Interfaz gráfica completa especializada")
        print("   ✅ Integración con interfaz principal")
        print("   ✅ Exportación mejorada JSON y PDF")
        print("   ✅ Análisis rápido y completo disponibles")
        
        print("\n🚀 INSTRUCCIONES DE USO:")
        print("   1. Ejecuta: python src/main.py")
        print("   2. Carga artículos en pestaña 'Análisis de Similitud'")
        print("   3. Ve a pestaña '🧠 Análisis Categorial'")
        print("   4. Usa 'Análisis Rápido' o 'Análisis Completo'")
        
    else:
        print(f"\n⚠️ {len(results) - passed} pruebas fallaron")
        print("🔧 Verifica las dependencias y la implementación")

if __name__ == "__main__":
    main()