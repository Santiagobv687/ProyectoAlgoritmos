# simple_improved_unifier.py
"""
Versión simplificada del unificador mejorado que funciona sin bibtexparser.
"""

import re
import os
import json
from collections import defaultdict

def detect_source_from_path(file_path):
    """Detecta la fuente basado en la ruta del archivo."""
    path_lower = file_path.lower()
    if 'science_direct' in path_lower or 'sciencedirect' in path_lower:
        return 'ScienceDirect'
    elif 'sage' in path_lower:
        return 'SAGE'
    else:
        return 'Unknown'

def parse_simple_bibtex_with_source(file_path):
    """Parsea archivo BibTeX simple y agrega información de fuente."""
    source = detect_source_from_path(file_path)
    entries = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"❌ Error leyendo {file_path}: {e}")
        return entries
    
    # Regex simple para encontrar entradas
    entry_pattern = re.compile(r'@\w+\{[^@]*(?=@|\Z)', re.DOTALL)
    matches = entry_pattern.findall(content)
    
    for match in matches:
        # Agregar campo source_database a cada entrada
        if 'source_database' not in match:
            # Insertar el campo después de la primera línea
            lines = match.strip().split('\n')
            if len(lines) > 1:
                # Insertar después del @article{...
                new_entry = lines[0] + '\n source_database = {' + source + '},'
                if len(lines) > 1:
                    new_entry += '\n' + '\n'.join(lines[1:])
                entries.append(new_entry)
            else:
                entries.append(match)
        else:
            entries.append(match)
    
    print(f"📁 {os.path.basename(file_path)} ({source}): {len(entries)} entradas")
    return entries, source

def regenerate_unified_with_sources():
    """Regenera el archivo unificado agregando información de fuentes."""
    print("🔄 REGENERANDO ARCHIVO UNIFICADO CON FUENTES")
    print("="*50)
    
    # Buscar archivos originales
    source_folders = [
        ("downloads/science_direct", "ScienceDirect"),
        ("downloads/sage", "SAGE")
    ]
    
    all_entries = []
    source_stats = defaultdict(int)
    
    for folder, source_name in source_folders:
        if not os.path.exists(folder):
            print(f"⚠️ Carpeta {folder} no existe")
            continue
            
        print(f"\n📂 Procesando: {folder} -> {source_name}")
        
        for file_name in os.listdir(folder):
            if file_name.endswith('.bib'):
                file_path = os.path.join(folder, file_name)
                entries, detected_source = parse_simple_bibtex_with_source(file_path)
                all_entries.extend(entries)
                source_stats[detected_source] += len(entries)
    
    if not all_entries:
        print("❌ No se encontraron entradas para procesar")
        return False
    
    # Crear archivo unificado mejorado
    output_path = "output/unified_cleaned_improved.bib"
    
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            for entry in all_entries:
                f.write(entry + '\n\n')
        
        print(f"\n✅ Archivo mejorado creado: {output_path}")
        print(f"📊 Total entradas: {len(all_entries)}")
        print(f"📊 Por fuente:")
        for source, count in source_stats.items():
            print(f"   - {source}: {count}")
            
        return True
        
    except Exception as e:
        print(f"❌ Error creando archivo: {e}")
        return False

def analyze_current_file():
    """Analiza el archivo actual para ver distribución de fuentes."""
    print("\n🔍 ANALIZANDO ARCHIVO ACTUAL")
    print("="*30)
    
    try:
        # Importar parser local
        import sys
        sys.path.append('src')
        from utils.bibtex_parser import BibtexParser
        
        parser = BibtexParser()
        articles = parser.parse_bibtex_file("output/unified_cleaned.bib")
        
        source_count = defaultdict(int)
        for article in articles:
            source_count[article.source] += 1
        
        print(f"📊 DISTRIBUCIÓN ACTUAL DE FUENTES:")
        total = len(articles)
        for source, count in source_count.items():
            percentage = (count / total) * 100
            print(f"   - {source}: {count} ({percentage:.1f}%)")
            
        return source_count
        
    except Exception as e:
        print(f"❌ Error analizando: {e}")
        return {}

if __name__ == "__main__":
    # Analizar situación actual
    current_sources = analyze_current_file()
    
    # Regenerar con fuentes mejoradas
    success = regenerate_unified_with_sources()
    
    if success:
        print("\n🎉 ¡REGENERACIÓN COMPLETADA!")
        print("💡 Usa 'unified_cleaned_improved.bib' para mejor detección de fuentes")
    else:
        print("\n❌ Regeneración falló")