#!/usr/bin/env python3
# test_improved_sources.py

import sys
sys.path.append('src')

def test_improved_sources():
    """Prueba las fuentes mejoradas"""
    print("🧪 PROBANDO FUENTES MEJORADAS")
    print("="*40)
    
    try:
        from utils.bibtex_parser import BibtexParser
        
        parser = BibtexParser()
        
        # Probar archivo original
        print("📁 ARCHIVO ORIGINAL:")
        articles_old = parser.parse_bibtex_file("output/unified_cleaned.bib")
        sources_old = {}
        for article in articles_old:
            sources_old[article.source] = sources_old.get(article.source, 0) + 1
        
        total_old = len(articles_old)
        for source, count in sources_old.items():
            percentage = (count / total_old) * 100
            print(f"   - {source}: {count} ({percentage:.1f}%)")
        
        # Probar archivo mejorado
        print("\n📁 ARCHIVO MEJORADO:")
        articles_new = parser.parse_bibtex_file("output/unified_cleaned_improved.bib")
        sources_new = {}
        for article in articles_new:
            sources_new[article.source] = sources_new.get(article.source, 0) + 1
            
        total_new = len(articles_new)
        for source, count in sources_new.items():
            percentage = (count / total_new) * 100
            print(f"   - {source}: {count} ({percentage:.1f}%)")
        
        # Comparación
        print(f"\n📊 COMPARACIÓN:")
        unknown_old = sources_old.get('Unknown', 0)
        unknown_new = sources_new.get('Unknown', 0) 
        
        print(f"   Artículos 'Unknown' reducidos: {unknown_old} → {unknown_new}")
        print(f"   Mejora: {unknown_old - unknown_new} artículos ahora tienen fuente conocida")
        
        if unknown_new < unknown_old:
            print("✅ ¡MEJORA EXITOSA!")
        else:
            print("⚠️ No hubo mejora significativa")
            
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_improved_sources()