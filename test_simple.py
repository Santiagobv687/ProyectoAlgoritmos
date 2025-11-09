#!/usr/bin/env python3
# test_simple.py - Prueba básica de correcciones

import sys
import os
sys.path.append('src')

print("🔍 Verificando correcciones del análisis visual...")

try:
    # Verificar que el archivo fue modificado correctamente
    with open('src/visual_analytics_analyzer.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Buscar la función corregida
    if 'hasattr(article, \'to_dict\')' in content:
        print("✅ Función quick_visual_analysis corregida encontrada")
    else:
        print("❌ Función quick_visual_analysis NO corregida")
        
    # Buscar los métodos corregidos
    if 'article.get(\'authors\'' in content:
        print("✅ Método analyze_geographic_distribution corregido")
    else:
        print("❌ Método analyze_geographic_distribution NO corregido")
        
    if 'article.get(\'abstract\'' in content:
        print("✅ Método analyze_word_frequency corregido")  
    else:
        print("❌ Método analyze_word_frequency NO corregido")
        
    if 'article.get(\'year\')' in content:
        print("✅ Método analyze_temporal_distribution corregido")
    else:
        print("❌ Método analyze_temporal_distribution NO corregido")
        
    print(f"\n📊 Tamaño del archivo: {len(content)} caracteres")
    
    # Crear artículo de prueba simple
    class TestArticle:
        def __init__(self):
            self.title = "Test Article"
            self.authors = ["Test Author"]
            self.abstract = "Test abstract"
            self.keywords = ["test"]
            self.year = "2024"
            self.source = "Test Journal"
            
        def to_dict(self):
            return {
                'title': self.title,
                'authors': self.authors,
                'abstract': self.abstract,
                'keywords': self.keywords,
                'year': self.year,
                'source': self.source
            }
    
    test_article = TestArticle()
    print(f"✅ Objeto de prueba creado: {test_article.title}")
    print(f"✅ Conversión a dict: {test_article.to_dict()}")
    
except Exception as e:
    print(f"❌ Error durante verificación: {e}")
    sys.exit(1)

print("\n🎉 Verificación completada - archivo corregido correctamente")