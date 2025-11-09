# test_gui.py - Archivo de prueba para la interfaz gráfica
"""
Archivo de prueba para verificar que la interfaz gráfica funciona correctamente.
Ejecuta: python test_gui.py
"""

import os
import sys

def test_imports():
    """Verifica que todas las importaciones funcionen correctamente"""
    print("🔍 Verificando importaciones...")
    
    required_modules = [
        'tkinter',
        'matplotlib',
        'numpy',
        'json',
        'threading',
        'datetime'
    ]
    
    success = True
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}: OK")
        except ImportError as e:
            print(f"❌ {module}: ERROR - {e}")
            success = False
    
    return success

def test_project_structure():
    """Verifica la estructura del proyecto"""
    print("\n📁 Verificando estructura del proyecto...")
    
    required_files = [
        'src/main.py',
        'src/main_gui.py',
        'src/similarity_gui.py',
        'src/similarity_ui.py',
        'src/unifier.py'
    ]
    
    success = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}: OK")
        else:
            print(f"❌ {file_path}: NO ENCONTRADO")
            success = False
    
    return success

def test_gui_launch():
    """Prueba de lanzamiento de la GUI"""
    print("\n🚀 Probando lanzamiento de GUI...")
    
    try:
        # Importar y crear instancia sin ejecutar
        sys.path.append('src')
        from main_gui import ProyectoAlgoritmosGUI
        
        app = ProyectoAlgoritmosGUI()
        print("✅ Interfaz principal: Creada correctamente")
        
        # Probar interfaz de similitud
        from similarity_gui import SimilarityGUI
        similarity_app = SimilarityGUI(parent=app.root)
        print("✅ Interfaz de similitud: Creada correctamente")
        
        # Destruir ventanas de prueba
        similarity_app.root.destroy()
        app.root.destroy()
        
        return True
        
    except Exception as e:
        print(f"❌ Error creando GUI: {e}")
        return False

def main():
    """Función principal de prueba"""
    print("🎓 PRUEBA DE INTERFAZ GRÁFICA - PROYECTO ALGORITMOS")
    print("=" * 60)
    
    # Verificar importaciones
    imports_ok = test_imports()
    
    # Verificar estructura
    structure_ok = test_project_structure()
    
    # Probar GUI (solo si las otras pruebas pasaron)
    gui_ok = False
    if imports_ok and structure_ok:
        gui_ok = test_gui_launch()
    
    # Resumen
    print("\n" + "=" * 60)
    print("📊 RESUMEN DE PRUEBAS:")
    print(f"   Importaciones: {'✅ OK' if imports_ok else '❌ ERROR'}")
    print(f"   Estructura:    {'✅ OK' if structure_ok else '❌ ERROR'}")
    print(f"   GUI:           {'✅ OK' if gui_ok else '❌ ERROR'}")
    
    if imports_ok and structure_ok and gui_ok:
        print("\n🎉 ¡TODAS LAS PRUEBAS PASARON!")
        print("💡 Puedes ejecutar la interfaz con: python src/main.py")
        print("💡 O con argumentos específicos:")
        print("   - python src/main.py --gui      (Interfaz gráfica)")
        print("   - python src/main.py --text     (Modo texto)")
        print("   - python src/main.py --download (Solo descarga)")
        print("   - python src/main.py --unify    (Solo unificación)")
        print("   - python src/main.py --analysis (Solo análisis)")
    else:
        print("\n⚠️ ALGUNAS PRUEBAS FALLARON")
        print("🔧 Verifica las dependencias y la estructura del proyecto")

if __name__ == "__main__":
    main()