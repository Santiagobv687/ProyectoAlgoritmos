# main_auto.py
import os
import time
from dotenv import load_dotenv
from download_science import science_test_debug
from download_sage import scrape_sage
from unifier import unificar 
from similarity_ui import SimilarityUI

# Cargar variables de entorno
load_dotenv()

def descarga_automatica():
    """Ejecuta ambas descargas automáticamente"""
    print("🚀 INICIANDO DESCARGA AUTOMÁTICA DE AMBAS BASES")
    print("="*60)
    
    # Verificar credenciales
    EMAIL = os.getenv("EMAIL")
    PASSWORD = os.getenv("PASSWORD")
    
    if not EMAIL or not PASSWORD:
        print("❌ Error: Variables de entorno no configuradas")
        return
    
    # Crear carpetas si no existen
    os.makedirs("downloads/science_direct", exist_ok=True)
    os.makedirs("downloads/sage", exist_ok=True)
    
    # Ejecutar ScienceDirect
    print("\n🔬 EJECUTANDO SCIENCE DIRECT...")
    #science_test_debug()
    
    # Pequeña pausa entre descargas
    time.sleep(5)
    
    # Ejecutar SAGE
    print("\n📚 EJECUTANDO SAGE JOURNALS...")
    scrape_sage()
    
    print("\n🎉 DESCARGA AUTOMÁTICA COMPLETADA!")

def run_similarity_analysis():
    ui = SimilarityUI()
    ui.load_articles_from_bib("output/unified_articles.bib")
    ui.run_analysis()

def main_gui():
    """Ejecuta la interfaz gráfica principal"""
    try:
        from main_gui import ProyectoAlgoritmosGUI
        app = ProyectoAlgoritmosGUI()
        app.run()
    except ImportError as e:
        print(f"❌ Error importando interfaz gráfica: {e}")
        print("🔄 Ejecutando en modo texto...")
        run_similarity_analysis()
    except Exception as e:
        print(f"❌ Error en interfaz gráfica: {e}")
        print("🔄 Ejecutando en modo texto...")
        run_similarity_analysis()

if __name__ == "__main__":
    import sys
    
    # Verificar argumentos de línea de comandos
    if len(sys.argv) > 1:
        if sys.argv[1] == "--gui":
            main_gui()
        elif sys.argv[1] == "--text":
            #descarga_automatica()
            #unificar()
            run_similarity_analysis()
        elif sys.argv[1] == "--download":
            descarga_automatica()
        elif sys.argv[1] == "--unify":
            unificar()
        elif sys.argv[1] == "--analysis":
            run_similarity_analysis()
        else:
            print("Opciones disponibles:")
            print("  --gui      : Interfaz gráfica completa")
            print("  --text     : Modo texto original")
            print("  --download : Solo descarga automática")
            print("  --unify    : Solo unificación")
            print("  --analysis : Solo análisis de similitud")
    else:
        # Por defecto, usar interfaz gráfica
        main_gui()