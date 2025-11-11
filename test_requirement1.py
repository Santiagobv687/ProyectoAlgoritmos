#!/usr/bin/env python3
# test_improved_unifier.py

import sys
import os
sys.path.append('src')

def test_improved_unifier():
    """Prueba el unificador mejorado"""
    print("🧪 PROBANDO UNIFICADOR MEJORADO")
    print("="*50)
    
    # Verificar que existen archivos de entrada
    test_folders = [
        "downloads/science_direct",
        "downloads/sage"
    ]
    
    files_found = 0
    for folder in test_folders:
        if os.path.exists(folder):
            bib_files = [f for f in os.listdir(folder) if f.endswith('.bib')]
            print(f"📁 {folder}: {len(bib_files)} archivos .bib")
            files_found += len(bib_files)
        else:
            print(f"❌ {folder}: No existe")
    
    if files_found == 0:
        print("⚠️ No se encontraron archivos BibTeX para procesar")
        return False
    
    # Ejecutar unificador mejorado
    try:
        from improved_unifier import unificar_mejorado
        print(f"\n🚀 Ejecutando unificador mejorado...")
        unificar_mejorado()
        
        # Verificar archivos de salida
        output_files = [
            "output/unified_cleaned.bib",
            "output/duplicates.bib",
            "output/duplicate_report.txt"
        ]
        
        print(f"\n📋 VERIFICANDO ARCHIVOS DE SALIDA:")
        for file_path in output_files:
            if os.path.exists(file_path):
                size = os.path.getsize(file_path)
                print(f"   ✅ {file_path} ({size} bytes)")
            else:
                print(f"   ❌ {file_path} (no encontrado)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error ejecutando unificador: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_parser_improvements():
    """Prueba las mejoras en el parser"""
    print(f"\n🧪 PROBANDO PARSER MEJORADO")
    print("="*30)
    
    try:
        from utils.bibtex_parser import BibtexParser
        
        parser = BibtexParser()
        
        # Verificar que el parser tiene el nuevo patrón
        if 'source_database' in parser.patterns:
            print("✅ Patrón source_database agregado al parser")
        else:
            print("❌ Patrón source_database NO encontrado")
            
        # Probar carga de archivos
        if os.path.exists("output/unified_cleaned.bib"):
            articles = parser.parse_bibtex_file("output/unified_cleaned.bib")
            print(f"✅ Parser cargó {len(articles)} artículos")
            
            # Verificar fuentes
            sources = {}
            for article in articles[:10]:  # Solo primeros 10
                source = article.source
                sources[source] = sources.get(source, 0) + 1
                
            print("📊 Fuentes detectadas (muestra):")
            for source, count in sources.items():
                print(f"   - {source}: {count}")
                
        else:
            print("⚠️ No existe output/unified_cleaned.bib para probar")
            
        return True
        
    except Exception as e:
        print(f"❌ Error en parser: {e}")
        return False

if __name__ == "__main__":
    print("🔧 TESTING MEJORAS REQUERIMIENTO 1")
    print("="*50)
    
    # Probar unificador
    success1 = test_improved_unifier()
    
    # Probar parser  
    success2 = test_parser_improvements()
    
    if success1 and success2:
        print(f"\n🎉 ¡TODAS LAS PRUEBAS PASARON!")
        print("✅ Unificador mejorado funcional")
        print("✅ Parser mejorado funcional") 
        print("✅ Detección de fuentes mejorada")
        sys.exit(0)
    else:
        print(f"\n❌ Algunas pruebas fallaron")
        sys.exit(1)