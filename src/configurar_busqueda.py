# configurar_busqueda.py
import os
import re

def actualizar_busqueda(nueva_busqueda):
    """Actualiza todos los scrapers con nueva búsqueda"""
    
    # Codificar para URLs
    busqueda_codificada = nueva_busqueda.replace(' ', '%20')
    busqueda_codificada_plus = nueva_busqueda.replace(' ', '+')
    
    # Archivos a actualizar
    archivos_config = {
        'src/download_science.py': [
            (r'LOGIN_URL = "https://www-sciencedirect-com\.crai\.referencistas\.com/search\?qs=[^"]+"', 
             f'LOGIN_URL = "https://www-sciencedirect-com.crai.referencistas.com/search?qs={busqueda_codificada}"')
        ],
        'src/download_sage.py': [
            (r'LOGIN_URL = "https://journals-sagepub-com\.crai\.referencistas\.com/action/doSearch\?AllField=[^&]+&', 
             f'LOGIN_URL = "https://journals-sagepub-com.crai.referencistas.com/action/doSearch?AllField={busqueda_codificada_plus}&')
        ]
    }
    
    for archivo, cambios in archivos_config.items():
        if os.path.exists(archivo):
            with open(archivo, 'r', encoding='utf-8') as f:
                contenido = f.read()
            
            for patron, reemplazo in cambios:
                contenido = re.sub(patron, reemplazo, contenido)
            
            with open(archivo, 'w', encoding='utf-8') as f:
                f.write(contenido)
            
            print(f"✅ Actualizado: {archivo} -> Búsqueda: '{nueva_busqueda}'")
        else:
            print(f"⚠️ Archivo no encontrado: {archivo}")

if __name__ == "__main__":
    # Cambiar por cualquier término de búsqueda
    nueva_busqueda = "generative artificial intelligence"
    actualizar_busqueda(nueva_busqueda)
    print(f"🎯 Todos los scrapers configurados para buscar: '{nueva_busqueda}'")