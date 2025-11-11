# utils/file_helper.py
"""
Helper para manejar archivos BibTeX con fallback inteligente.
"""

import os

def get_best_bibtex_file():
    """
    Retorna el mejor archivo BibTeX disponible.
    Prioriza el mejorado, sino usa el original.
    """
    files_priority = [
        "output/unified_cleaned_improved.bib",  # Mejorado con fuentes
        "output/unified_cleaned.bib"            # Original fallback
    ]
    
    for file_path in files_priority:
        if os.path.exists(file_path):
            return file_path
    
    # Si ninguno existe, retornar el mejorado para creación futura
    return "output/unified_cleaned_improved.bib"

def get_file_info(file_path):
    """
    Retorna información básica del archivo.
    """
    if not os.path.exists(file_path):
        return {
            "exists": False,
            "size": 0,
            "description": "Archivo no encontrado"
        }
    
    size = os.path.getsize(file_path)
    
    # Detectar si es mejorado
    is_improved = "improved" in file_path
    
    return {
        "exists": True,
        "size": size,
        "description": f"{'Mejorado' if is_improved else 'Original'} ({size:,} bytes)"
    }