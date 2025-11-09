# test_requirement5.py
"""
Test suite para el Requerimiento 5: Análisis Visual de Producción Científica
"""

import os
import sys
import unittest
from datetime import datetime

# Añadir el directorio src al path para importar módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

class TestRequirement5(unittest.TestCase):
    """Conjunto de pruebas para validar el Requerimiento 5."""
    
    def setUp(self):
        """Configuración inicial para las pruebas."""
        self.test_articles = [
            {
                'title': 'Machine Learning Applications in Automated Manufacturing',
                'abstract': 'This paper presents machine learning algorithms for manufacturing automation and process optimization.',
                'keywords': 'machine learning, automation, manufacturing, optimization, artificial intelligence',
                'author': 'Smith, John - MIT, Cambridge, MA, USA',
                'authors': ['Smith, John - MIT, Cambridge, MA, USA'],
                'year': 2023,
                'journal': 'Journal of Manufacturing Systems',
                'affiliation': 'Massachusetts Institute of Technology, USA'
            },
            {
                'title': 'Robotic Process Automation in Financial Services',
                'abstract': 'Automated systems for financial process optimization using robotics and intelligent algorithms.',
                'keywords': 'robotics, finance, automation, process optimization, rpa',
                'author': 'García, María - Universidad Complutense Madrid, Spain',
                'authors': ['García, María - Universidad Complutense Madrid, Spain'],
                'year': 2022,
                'journal': 'Financial Technology Review',
                'affiliation': 'Universidad Complutense Madrid, Spain'
            },
            {
                'title': 'AI-Powered Educational Technology and Learning Automation',
                'abstract': 'Artificial intelligence applications in educational technology for automated learning assessment.',
                'keywords': 'artificial intelligence, education, automation, learning, assessment',
                'author': 'Chen, Wei - Tsinghua University, Beijing, China',
                'authors': ['Chen, Wei - Tsinghua University, Beijing, China'],
                'year': 2024,
                'journal': 'Educational Technology Research',
                'affiliation': 'Tsinghua University, China'
            },
            {
                'title': 'Autonomous Vehicle Navigation and Control Systems',
                'abstract': 'Advanced control systems for autonomous vehicle navigation using machine learning and computer vision.',
                'keywords': 'autonomous vehicles, navigation, control systems, computer vision',
                'author': 'Johnson, Sarah - Stanford University, CA, USA',
                'authors': ['Johnson, Sarah - Stanford University, CA, USA'],
                'year': 2023,
                'journal': 'IEEE Transactions on Vehicular Technology',
                'affiliation': 'Stanford University, USA'
            },
            {
                'title': 'Smart Home Automation and IoT Integration',
                'abstract': 'Internet of Things integration in smart home automation systems for energy efficiency.',
                'keywords': 'iot, smart home, automation, energy efficiency, sensors',
                'author': 'Mueller, Hans - ETH Zurich, Switzerland',
                'authors': ['Mueller, Hans - ETH Zurich, Switzerland'],
                'year': 2022,
                'journal': 'Smart Cities and IoT',
                'affiliation': 'ETH Zurich, Switzerland'
            },
            {
                'title': 'Healthcare Process Automation and Medical AI',
                'abstract': 'Medical artificial intelligence for healthcare process automation and patient care optimization.',
                'keywords': 'healthcare, medical ai, automation, patient care, diagnosis',
                'author': 'Patel, Raj - University of Cambridge, UK',
                'authors': ['Patel, Raj - University of Cambridge, UK'],
                'year': 2024,
                'journal': 'Journal of Medical Systems',
                'affiliation': 'University of Cambridge, UK'
            },
            {
                'title': 'Agricultural Automation and Precision Farming',
                'abstract': 'Precision farming techniques using automation and sensor technologies for crop optimization.',
                'keywords': 'agriculture, precision farming, automation, sensors, crop optimization',
                'author': 'Tanaka, Hiroshi - University of Tokyo, Japan',
                'authors': ['Tanaka, Hiroshi - University of Tokyo, Japan'],
                'year': 2023,
                'journal': 'Precision Agriculture',
                'affiliation': 'University of Tokyo, Japan'
            }
        ]
    
    def test_1_dependencies_available(self):
        """Test 1: Verificar que todas las dependencias necesarias estén disponibles"""
        print("\n🔍 Test 1: Verificando dependencias...")
        
        dependencies = [
            ('wordcloud', 'WordCloud'),
            ('folium', 'Folium'), 
            ('matplotlib', 'Matplotlib'),
            ('seaborn', 'Seaborn'),
            ('reportlab', 'ReportLab'),
            ('pandas', 'Pandas'),
            ('numpy', 'NumPy'),
            ('nltk', 'NLTK')
        ]
        
        missing_deps = []
        
        for dep_name, display_name in dependencies:
            try:
                __import__(dep_name)
                print(f"   ✅ {display_name} disponible")
            except ImportError:
                missing_deps.append(display_name)
                print(f"   ❌ {display_name} NO disponible")
        
        self.assertEqual(len(missing_deps), 0, 
                        f"Dependencias faltantes: {', '.join(missing_deps)}")
        print("   🎉 ¡Todas las dependencias están disponibles!")
    
    def test_2_visual_analytics_analyzer_import(self):
        """Test 2: Verificar que el analizador principal se puede importar"""
        print("\n🔍 Test 2: Verificando importación del analizador...")
        
        try:
            from visual_analytics_analyzer import VisualAnalyticsAnalyzer
            print("   ✅ VisualAnalyticsAnalyzer importado correctamente")
            
            # Verificar que se puede instanciar
            analyzer = VisualAnalyticsAnalyzer()
            self.assertIsNotNone(analyzer)
            print("   ✅ Instancia creada correctamente")
            
            # Verificar métodos principales
            methods = [
                'load_articles',
                'analyze_geographic_distribution',
                'analyze_word_frequency', 
                'analyze_temporal_distribution',
                'generate_geographic_heatmap',
                'generate_wordcloud',
                'generate_temporal_timeline',
                'export_to_pdf',
                'run_complete_analysis'
            ]
            
            for method in methods:
                self.assertTrue(hasattr(analyzer, method), 
                              f"Método {method} no encontrado")
                print(f"   ✅ Método {method} disponible")
            
        except ImportError as e:
            self.fail(f"Error importando VisualAnalyticsAnalyzer: {e}")
    
    def test_3_visual_analytics_gui_import(self):
        """Test 3: Verificar que la interfaz gráfica se puede importar"""
        print("\n🔍 Test 3: Verificando importación de la GUI...")
        
        try:
            from visual_analytics_gui import VisualAnalyticsGUI
            print("   ✅ VisualAnalyticsGUI importado correctamente")
            
            # Verificar que se puede crear instancia (sin ejecutar)
            # No ejecutamos mainloop para evitar ventana en tests
            self.assertTrue(callable(VisualAnalyticsGUI))
            print("   ✅ Clase GUI disponible para instanciación")
            
        except ImportError as e:
            self.fail(f"Error importando VisualAnalyticsGUI: {e}")
    
    def test_4_geographic_analysis(self):
        """Test 4: Verificar análisis geográfico con datos de prueba"""
        print("\n🔍 Test 4: Verificando análisis geográfico...")
        
        try:
            from visual_analytics_analyzer import VisualAnalyticsAnalyzer
            
            analyzer = VisualAnalyticsAnalyzer()
            analyzer.load_articles(self.test_articles)
            
            # Ejecutar análisis geográfico
            geo_results = analyzer.analyze_geographic_distribution()
            
            # Verificar estructura de resultados
            expected_keys = ['distribution', 'country_articles', 'unknown_count', 
                           'coordinates', 'total_identified', 'total_articles']
            
            for key in expected_keys:
                self.assertIn(key, geo_results, f"Clave {key} faltante en resultados geográficos")
                print(f"   ✅ Clave {key} presente")
            
            # Verificar que se identificaron algunos países
            self.assertGreater(geo_results['total_identified'], 0, 
                             "No se identificaron países")
            print(f"   ✅ {geo_results['total_identified']} países identificados")
            
            # Verificar países específicos de los datos de prueba
            distribution = geo_results['distribution']
            expected_countries = ['United States', 'Spain', 'China', 'Switzerland', 'United Kingdom', 'Japan']
            
            found_countries = []
            for country in expected_countries:
                if country in distribution:
                    found_countries.append(country)
                    print(f"   ✅ País {country} identificado: {distribution[country]} artículos")
            
            self.assertGreater(len(found_countries), 0, 
                             "No se encontraron países esperados")
            
        except Exception as e:
            self.fail(f"Error en análisis geográfico: {e}")
    
    def test_5_word_frequency_analysis(self):
        """Test 5: Verificar análisis de frecuencia de palabras"""
        print("\n🔍 Test 5: Verificando análisis de palabras...")
        
        try:
            from visual_analytics_analyzer import VisualAnalyticsAnalyzer
            
            analyzer = VisualAnalyticsAnalyzer()
            analyzer.load_articles(self.test_articles)
            
            # Ejecutar análisis de palabras
            word_results = analyzer.analyze_word_frequency()
            
            # Verificar estructura de resultados
            expected_keys = ['all_words', 'abstract_words', 'keyword_words', 
                           'total_words', 'unique_words', 'total_abstracts', 'total_keywords']
            
            for key in expected_keys:
                self.assertIn(key, word_results, f"Clave {key} faltante en resultados de palabras")
                print(f"   ✅ Clave {key} presente")
            
            # Verificar que se encontraron palabras
            self.assertGreater(word_results['total_words'], 0, 
                             "No se procesaron palabras")
            print(f"   ✅ {word_results['total_words']} palabras procesadas")
            
            self.assertGreater(word_results['unique_words'], 0, 
                             "No se encontraron palabras únicas")
            print(f"   ✅ {word_results['unique_words']} palabras únicas")
            
            # Verificar palabras específicas relacionadas con automatización
            all_words = word_results['all_words']
            automation_words = ['automation', 'machine', 'learning', 'artificial', 'intelligence']
            
            found_words = []
            for word in automation_words:
                if word in all_words:
                    found_words.append(word)
                    print(f"   ✅ Palabra '{word}' encontrada: {all_words[word]} ocurrencias")
            
            self.assertGreater(len(found_words), 0, 
                             "No se encontraron palabras de automatización esperadas")
            
        except Exception as e:
            self.fail(f"Error en análisis de palabras: {e}")
    
    def test_6_temporal_analysis(self):
        """Test 6: Verificar análisis temporal"""
        print("\n🔍 Test 6: Verificando análisis temporal...")
        
        try:
            from visual_analytics_analyzer import VisualAnalyticsAnalyzer
            
            analyzer = VisualAnalyticsAnalyzer()
            analyzer.load_articles(self.test_articles)
            
            # Ejecutar análisis temporal
            temporal_results = analyzer.analyze_temporal_distribution()
            
            # Verificar estructura de resultados
            expected_keys = ['year_distribution', 'journal_distribution', 'year_journal_matrix',
                           'complete_year_data', 'articles_by_year', 'year_range', 
                           'total_years', 'total_journals']
            
            for key in expected_keys:
                self.assertIn(key, temporal_results, f"Clave {key} faltante en resultados temporales")
                print(f"   ✅ Clave {key} presente")
            
            # Verificar que se identificaron años
            self.assertGreater(temporal_results['total_years'], 0, 
                             "No se identificaron años")
            print(f"   ✅ {temporal_results['total_years']} años identificados")
            
            # Verificar años específicos
            year_distribution = temporal_results['year_distribution']
            expected_years = [2022, 2023, 2024]
            
            found_years = []
            for year in expected_years:
                if year in year_distribution:
                    found_years.append(year)
                    print(f"   ✅ Año {year}: {year_distribution[year]} publicaciones")
            
            self.assertGreater(len(found_years), 0, 
                             "No se encontraron años esperados")
            
            # Verificar que se identificaron revistas
            self.assertGreater(temporal_results['total_journals'], 0, 
                             "No se identificaron revistas")
            print(f"   ✅ {temporal_results['total_journals']} revistas identificadas")
            
        except Exception as e:
            self.fail(f"Error en análisis temporal: {e}")
    
    def test_7_quick_analysis_function(self):
        """Test 7: Verificar función de análisis rápido"""
        print("\n🔍 Test 7: Verificando función de análisis rápido...")
        
        try:
            from visual_analytics_analyzer import quick_visual_analysis
            
            # Crear directorio temporal para pruebas
            test_dir = "test_output"
            os.makedirs(test_dir, exist_ok=True)
            
            # Ejecutar análisis rápido
            results = quick_visual_analysis(
                self.test_articles,
                save_directory=test_dir
            )
            
            # Verificar estructura de resultados
            self.assertIn('status', results, "Falta clave 'status' en resultados")
            self.assertIn('files_generated', results, "Falta clave 'files_generated' en resultados")
            
            print(f"   ✅ Estado del análisis: {results['status']}")
            print(f"   ✅ Archivos generados: {len(results['files_generated'])}")
            
            # Verificar que se generaron algunos archivos
            self.assertGreater(len(results['files_generated']), 0, 
                             "No se generaron archivos")
            
            # Verificar tipos de archivos esperados
            file_extensions = {}
            for file_path in results['files_generated']:
                if os.path.exists(file_path):
                    ext = os.path.splitext(file_path)[1].lower()
                    file_extensions[ext] = file_extensions.get(ext, 0) + 1
                    print(f"   ✅ Archivo generado: {os.path.basename(file_path)}")
            
            print(f"   📊 Resumen de archivos: {dict(file_extensions)}")
            
            # Limpiar archivos de prueba
            import shutil
            if os.path.exists(test_dir):
                try:
                    shutil.rmtree(test_dir)
                    print(f"   🧹 Directorio de prueba limpiado")
                except:
                    print(f"   ⚠️ No se pudo limpiar directorio de prueba")
            
        except Exception as e:
            self.fail(f"Error en análisis rápido: {e}")
    
    def test_8_main_gui_integration(self):
        """Test 8: Verificar integración con interfaz principal"""
        print("\n🔍 Test 8: Verificando integración con GUI principal...")
        
        try:
            from main_gui import ProyectoAlgoritmosGUI
            
            # Verificar que se puede importar sin errores
            self.assertTrue(callable(ProyectoAlgoritmosGUI))
            print("   ✅ GUI principal importada correctamente")
            
            # Verificar que los métodos del Requerimiento 5 están disponibles
            # (No podemos instanciar la GUI en tests, pero podemos verificar los métodos en la clase)
            
            # Verificar que los nombres de métodos están en el código
            import inspect
            
            gui_methods = ['open_visual_analytics', 'run_quick_visual_analytics']
            
            # Leer el archivo fuente para verificar métodos
            gui_file = os.path.join('src', 'main_gui.py')
            if os.path.exists(gui_file):
                with open(gui_file, 'r', encoding='utf-8') as f:
                    gui_content = f.read()
                
                for method in gui_methods:
                    if f"def {method}(" in gui_content:
                        print(f"   ✅ Método {method} encontrado en GUI principal")
                    else:
                        self.fail(f"Método {method} no encontrado en GUI principal")
            
        except ImportError as e:
            self.fail(f"Error importando GUI principal: {e}")


def run_tests():
    """Ejecuta todos los tests del Requerimiento 5."""
    print("🚀 EJECUTANDO TESTS DEL REQUERIMIENTO 5")
    print("=" * 60)
    print("📋 Análisis Visual de Producción Científica")
    print("=" * 60)
    
    # Configurar test suite
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestRequirement5)
    
    # Ejecutar tests
    runner = unittest.TextTestRunner(verbosity=0)
    result = runner.run(suite)
    
    # Resumen final
    print("\n" + "=" * 60)
    if result.wasSuccessful():
        print("🎉 ¡TODAS LAS PRUEBAS DEL REQUERIMIENTO 5 PASARON!")
        print(f"✅ Tests ejecutados: {result.testsRun}")
        print(f"✅ Tests exitosos: {result.testsRun - len(result.failures) - len(result.errors)}")
    else:
        print("❌ ALGUNAS PRUEBAS FALLARON")
        print(f"📊 Tests ejecutados: {result.testsRun}")
        print(f"❌ Failures: {len(result.failures)}")
        print(f"❌ Errors: {len(result.errors)}")
        
        if result.failures:
            print("\n🔍 FAILURES:")
            for test, failure in result.failures:
                print(f"  • {test}: {failure}")
        
        if result.errors:
            print("\n🔍 ERRORS:")
            for test, error in result.errors:
                print(f"  • {test}: {error}")
    
    print("=" * 60)
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)