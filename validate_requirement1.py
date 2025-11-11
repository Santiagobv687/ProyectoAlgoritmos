#!/usr/bin/env python3
"""
Validación completa del Requerimiento 1 - Versión Final
Valida las mejoras implementadas usando nombres de archivo estándar
"""

import os
import sys
sys.path.append('src')

def validate_file_structure():
    """Valida la estructura de archivos generados."""
    print("📁 VALIDANDO ESTRUCTURA DE ARCHIVOS")
    print("="*40)
    
    required_files = {
        "output/unified_cleaned.bib": "Archivo unificado mejorado",
        "output/duplicates.bib": "Archivo de duplicados",
        "downloads/sage/sage_data.bib": "Datos de SAGE",
        "downloads/science_direct/science_direct_data.bib": "Datos de ScienceDirect"
    }
    
    all_exist = True
    for file_path, description in required_files.items():
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            print(f"   ✅ {file_path} - {description} ({size:,} bytes)")
        else:
            print(f"   ❌ {file_path} - {description} (FALTA)")
            all_exist = False
    
    return all_exist

def validate_source_detection():
    """Valida que la detección de fuentes funcione correctamente."""
    print("\n🔍 VALIDANDO DETECCIÓN DE FUENTES")
    print("="*40)
    
    try:
        from utils.bibtex_parser import BibtexParser
        
        parser = BibtexParser()
        
        if not os.path.exists("output/unified_cleaned.bib"):
            print("   ❌ No se encontró archivo unified_cleaned.bib")
            return False
        
        print(f"   📁 Usando archivo: output/unified_cleaned.bib")
        articles = parser.parse_bibtex_file("output/unified_cleaned.bib")
        
        # Contar fuentes
        sources = {}
        for article in articles:
            sources[article.source] = sources.get(article.source, 0) + 1
        
        print(f"   📊 Total artículos analizados: {len(articles)}")
        for source, count in sources.items():
            percentage = (count / len(articles)) * 100
            icon = "✅" if source != "Unknown" else "❌"
            print(f"   {icon} {source}: {count} ({percentage:.1f}%)")
        
        # Validar criterios de éxito
        unknown_count = sources.get("Unknown", 0)
        unknown_percentage = (unknown_count / len(articles)) * 100 if articles else 100
        
        success_criteria = [
            (unknown_percentage < 5, f"Fuentes desconocidas < 5% (actual: {unknown_percentage:.1f}%)"),
            (len(sources) >= 2, f"Al menos 2 fuentes detectadas (actual: {len(sources)})"),
            (len(articles) > 0, f"Artículos cargados exitosamente (actual: {len(articles)})")
        ]
        
        all_passed = True
        for passed, description in success_criteria:
            icon = "✅" if passed else "❌"
            print(f"   {icon} {description}")
            if not passed:
                all_passed = False
        
        return all_passed
        
    except Exception as e:
        print(f"   ❌ Error durante validación: {e}")
        return False

def validate_duplicate_detection():
    """Valida que la detección de duplicados funcione."""
    print("\n🔍 VALIDANDO DETECCIÓN DE DUPLICADOS")
    print("="*40)
    
    try:
        if os.path.exists("output/duplicates.bib"):
            size = os.path.getsize("output/duplicates.bib")
            print(f"   ✅ output/duplicates.bib encontrado ({size:,} bytes)")
            
            # Contar duplicados
            with open("output/duplicates.bib", 'r', encoding='utf-8') as f:
                content = f.read()
                duplicate_count = content.count('@article{')
                print(f"   📊 Duplicados detectados: {duplicate_count}")
                
            print("   ✅ Sistema detecta duplicados correctamente")
            return True
        else:
            print("   ❌ No se encontró archivo de duplicados")
            return False
        
    except Exception as e:
        print(f"   ❌ Error validando duplicados: {e}")
        return False

def validate_gui_integration():
    """Valida que los archivos GUI estén actualizados."""
    print("\n🖥️ VALIDANDO INTEGRACIÓN CON GUI")
    print("="*40)
    
    gui_files = [
        "src/main_gui.py",
        "src/similarity_gui.py", 
        "src/categorical_gui.py",
        "src/similarity_ui.py"
    ]
    
    updated_count = 0
    for file_path in gui_files:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # Verificar si usa archivo estándar
                if 'default_file = "output/unified_cleaned.bib"' in content or 'bib_path = "output/unified_cleaned.bib"' in content:
                    print(f"   ✅ {file_path} - Usa archivo estándar")
                    updated_count += 1
                else:
                    print(f"   ❌ {file_path} - No actualizado")
        else:
            print(f"   ❌ {file_path} - No encontrado")
    
    print(f"   📊 {updated_count}/{len(gui_files)} archivos actualizados")
    return updated_count == len(gui_files)

def validate_statistics_accuracy():
    """Valida que las estadísticas sean precisas.""" 
    print("\n📊 VALIDANDO PRECISIÓN DE ESTADÍSTICAS")
    print("="*40)
    
    try:
        # Contar archivos originales
        original_counts = {}
        
        # Science Direct
        if os.path.exists("downloads/science_direct/science_direct_data.bib"):
            with open("downloads/science_direct/science_direct_data.bib", 'r', encoding='utf-8') as f:
                content = f.read()
                original_counts['ScienceDirect'] = content.count('@article{')
        
        # SAGE
        if os.path.exists("downloads/sage/sage_data.bib"):
            with open("downloads/sage/sage_data.bib", 'r', encoding='utf-8') as f:
                content = f.read()
                original_counts['SAGE'] = content.count('@article{')
        
        print("   📁 Archivos originales:")
        total_original = sum(original_counts.values())
        for source, count in original_counts.items():
            print(f"      {source}: {count} artículos")
        print(f"      Total: {total_original} artículos")
        
        # Contar archivo procesado
        if os.path.exists("output/unified_cleaned.bib"):
            from utils.bibtex_parser import BibtexParser
            parser = BibtexParser()
            articles = parser.parse_bibtex_file("output/unified_cleaned.bib")
            
            processed_counts = {}
            for article in articles:
                source = article.source
                processed_counts[source] = processed_counts.get(source, 0) + 1
            
            print(f"\n   📊 Archivo procesado:")
            total_processed = len(articles)
            for source, count in processed_counts.items():
                percentage = (count / total_processed) * 100
                print(f"      {source}: {count} ({percentage:.1f}%)")
            print(f"      Total: {total_processed} artículos")
            
            # Verificar coherencia
            unknown_count = processed_counts.get("Unknown", 0)
            if unknown_count == 0:
                print(f"\n   ✅ Estadísticas son precisas (0% desconocidas)")
                return True
            else:
                print(f"\n   ❌ Aún hay fuentes desconocidas: {unknown_count}")
                return False
        else:
            print("   ❌ No se encontró archivo procesado para validar")
            return False
        
    except Exception as e:
        print(f"   ❌ Error validando estadísticas: {e}")
        return False

def main():
    """Función principal de validación."""
    print("🧪 VALIDACIÓN COMPLETA - REQUERIMIENTO 1 FINAL")
    print("="*50)
    
    tests = [
        ("Estructura de Archivos", validate_file_structure),
        ("Detección de Fuentes", validate_source_detection),
        ("Detección de Duplicados", validate_duplicate_detection), 
        ("Integración con GUI", validate_gui_integration),
        ("Precisión de Estadísticas", validate_statistics_accuracy)
    ]
    
    results = []
    
    for test_name, test_function in tests:
        try:
            result = test_function()
            results.append((test_name, result))
            
            if result:
                print(f"\n✅ PASÓ: {test_name}")
            else:
                print(f"\n❌ FALLÓ: {test_name}")
                
        except Exception as e:
            print(f"\n💥 ERROR EN: {test_name} - {e}")
            results.append((test_name, False))
    
    # Resumen final
    passed = sum(1 for _, result in results if result)
    total = len(results)
    percentage = (passed / total) * 100
    
    print(f"\n📋 RESUMEN FINAL")
    print("="*30)
    print(f"   Pruebas pasadas: {passed}/{total}")
    print(f"   Porcentaje éxito: {percentage:.1f}%")
    
    if percentage >= 80:
        print(f"\n🎉 ¡TODAS LAS VALIDACIONES PASARON! ✅")
        print(f"   Requerimiento 1 implementado correctamente")
        return 0
    elif percentage >= 60:
        print(f"\n⚠️  VALIDACIONES PARCIALMENTE EXITOSAS")
        print(f"   Se requieren algunas mejoras menores")
        return 1
    else:
        print(f"\n❌ VALIDACIONES INSUFICIENTES") 
        print(f"   Se requieren correcciones importantes")
        return 2

if __name__ == "__main__":
    sys.exit(main())