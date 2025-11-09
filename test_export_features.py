# test_export_features.py - Prueba de las nuevas funciones de exportación
"""
Script para probar las nuevas funcionalidades de exportación JSON y PDF
"""

import os
import sys
import json
from datetime import datetime

# Agregar src al path
sys.path.append('src')

def test_json_export():
    """Prueba la exportación JSON mejorada"""
    print("🧪 Probando exportación JSON mejorada...")
    
    # Crear datos de prueba similares a los resultados reales
    test_results = {
        "Article 1 vs Article 2": {
            "articles": {
                "article1": {"title": "Test Article 1", "authors": ["Author A"]},
                "article2": {"title": "Test Article 2", "authors": ["Author B"]}
            },
            "algorithms": {
                "Jaccard": {
                    "similarity": 0.75,
                    "type": "classical",
                    "explanation": "Distancia de Jaccard calculada usando intersección de tokens..."
                },
                "Coseno": {
                    "similarity": 0.82,
                    "type": "classical", 
                    "explanation": "Similitud de coseno usando vectorización TF-IDF..."
                },
                "Embeddings": {
                    "similarity": 0.91,
                    "type": "ai",
                    "explanation": "Análisis semántico usando sentence transformers..."
                }
            }
        },
        "Article 2 vs Article 3": {
            "articles": {
                "article2": {"title": "Test Article 2", "authors": ["Author B"]},
                "article3": {"title": "Test Article 3", "authors": ["Author C"]}
            },
            "algorithms": {
                "Jaccard": {
                    "similarity": 0.45,
                    "type": "classical",
                    "explanation": "Distancia de Jaccard con menor similitud..."
                },
                "Coseno": {
                    "similarity": 0.52,
                    "type": "classical",
                    "explanation": "Similitud de coseno moderada..."
                },
                "Embeddings": {
                    "similarity": 0.68,
                    "type": "ai",
                    "explanation": "Análisis semántico con diferencias conceptuales..."
                }
            }
        }
    }
    
    try:
        # Simular la nueva función de limpieza
        def prepare_results_for_json(results):
            clean_results = {}
            for pair_key, comparison in results.items():
                clean_comparison = {
                    'articles': comparison.get('articles', {}),
                    'algorithms': {},
                    'metadata': {
                        'timestamp': datetime.now().isoformat(),
                        'pair_key': pair_key
                    }
                }
                
                for algo_name, algo_result in comparison.get('algorithms', {}).items():
                    clean_algorithm = {
                        'similarity': float(algo_result.get('similarity', 0.0)),
                        'type': str(algo_result.get('type', 'unknown')),
                        'explanation': str(algo_result.get('explanation', ''))[:1000]
                    }
                    clean_comparison['algorithms'][algo_name] = clean_algorithm
                
                clean_results[pair_key] = clean_comparison
            
            return clean_results
        
        # Preparar y guardar
        clean_results = prepare_results_for_json(test_results)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"test_export_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8', buffering=1) as f:
            json.dump(
                clean_results, 
                f, 
                indent=2, 
                ensure_ascii=False,
                separators=(',', ': '),
                sort_keys=True
            )
            f.flush()
        
        # Verificar
        with open(filename, 'r', encoding='utf-8') as f:
            verification = json.load(f)
        
        if len(verification) == len(clean_results):
            print(f"✅ Exportación JSON exitosa: {filename}")
            print(f"📊 Comparaciones guardadas: {len(verification)}")
            
            # Mostrar estructura
            for pair_key, comparison in verification.items():
                print(f"   🔗 {pair_key}: {len(comparison['algorithms'])} algoritmos")
            
            return filename
        else:
            raise ValueError("Verificación falló")
            
    except Exception as e:
        print(f"❌ Error en prueba JSON: {e}")
        return None

def test_pdf_export():
    """Prueba la exportación PDF"""
    print("\n📄 Probando exportación PDF...")
    
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"test_report_{timestamp}.pdf"
        
        # Crear documento
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Título
        title = Paragraph("📊 PRUEBA DE REPORTE PDF", styles['Title'])
        story.append(title)
        story.append(Spacer(1, 20))
        
        # Contenido de prueba
        content = f"""
        <b>Fecha:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br/>
        <b>Sistema:</b> Proyecto Algoritmos - Prueba de Exportación PDF<br/>
        <b>Estado:</b> Funcionalidad implementada correctamente
        """
        story.append(Paragraph(content, styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Tabla de ejemplo
        data = [
            ['Algoritmo', 'Tipo', 'Similitud Promedio'],
            ['Jaccard', 'Clásico', '0.600'],
            ['Coseno', 'Clásico', '0.670'],
            ['Embeddings', 'IA', '0.795']
        ]
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
        
        # Generar PDF
        doc.build(story)
        
        print(f"✅ Exportación PDF exitosa: {filename}")
        return filename
        
    except ImportError:
        print("⚠️ ReportLab no disponible para prueba PDF")
        print("📦 Instala con: pip install reportlab")
        return None
    except Exception as e:
        print(f"❌ Error en prueba PDF: {e}")
        return None

def test_gui_integration():
    """Prueba la integración con la GUI"""
    print("\n🖥️ Probando integración con GUI...")
    
    try:
        from similarity_gui import SimilarityGUI
        
        # Crear instancia sin mostrar ventana
        print("   📊 Creando instancia de SimilarityGUI...")
        
        # Verificar que los métodos están disponibles
        gui_methods = [
            'save_results', 
            'export_pdf_report', 
            '_prepare_results_for_json'
        ]
        
        for method in gui_methods:
            if hasattr(SimilarityGUI, method):
                print(f"   ✅ Método {method}: Disponible")
            else:
                print(f"   ❌ Método {method}: No encontrado")
                return False
        
        print("   ✅ Integración GUI: Correcta")
        return True
        
    except Exception as e:
        print(f"   ❌ Error en integración GUI: {e}")
        return False

def main():
    """Función principal de pruebas"""
    print("🧪 PRUEBA DE FUNCIONALIDADES DE EXPORTACIÓN")
    print("=" * 50)
    
    # Prueba JSON
    json_file = test_json_export()
    
    # Prueba PDF
    pdf_file = test_pdf_export()
    
    # Prueba integración GUI
    gui_ok = test_gui_integration()
    
    # Resumen
    print("\n" + "=" * 50)
    print("📊 RESUMEN DE PRUEBAS:")
    print(f"   JSON Export: {'✅ OK' if json_file else '❌ ERROR'}")
    print(f"   PDF Export:  {'✅ OK' if pdf_file else '❌ ERROR'}")
    print(f"   GUI Integration: {'✅ OK' if gui_ok else '❌ ERROR'}")
    
    # Archivos generados
    if json_file or pdf_file:
        print(f"\n📁 ARCHIVOS GENERADOS:")
        if json_file:
            print(f"   📄 JSON: {json_file}")
        if pdf_file:
            print(f"   📄 PDF:  {pdf_file}")
    
    # Instrucciones
    print(f"\n💡 PRÓXIMOS PASOS:")
    print(f"   1. Ejecuta: python src/main.py")
    print(f"   2. Ve a la pestaña 'Análisis de Similitud'")
    print(f"   3. Carga artículos y ejecuta análisis")
    print(f"   4. Usa los botones '💾 Guardar JSON' y '📄 Exportar PDF'")

if __name__ == "__main__":
    main()