#!/usr/bin/env python3
"""
Unificador mejorado - Solución completa para problemas de fuente y conteo
Genera archivos con nombres estándar: unified_cleaned.bib y duplicates.bib
"""

import os
import re
from difflib import SequenceMatcher
from utils.bibtex_parser import BibtexParser
from models.article import Article

class ImprovedUnifierV2:
    def __init__(self):
        self.parser = BibtexParser()
    
    def load_bibtex_files_with_source(self):
        """Carga archivos BibTeX preservando información de fuente"""
        all_articles = []
        stats = {
            'science_direct': 0,
            'sage': 0,
            'total_entries': 0
        }
        
        # Archivos específicos con sus fuentes
        source_files = [
            ("downloads/science_direct/science_direct_data.bib", "ScienceDirect"),
            ("downloads/sage/sage_data.bib", "SAGE")
        ]
        
        for file_path, source_name in source_files:
            if not os.path.exists(file_path):
                print(f"⚠️ Archivo no encontrado: {file_path}")
                continue
                
            print(f"🔄 Procesando {file_path} como fuente: {source_name}")
            
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                
                # Contar entradas totales en el archivo
                entries_in_file = len(re.findall(r'@article\{', content))
                stats['total_entries'] += entries_in_file
                print(f"📊 Entradas detectadas en archivo: {entries_in_file}")
                
                # Dividir en entradas individuales
                entries = self._split_entries_improved(content)
                print(f"📊 Entradas procesadas: {len(entries)}")
                
                for entry in entries:
                    article = self._parse_entry_with_source(entry, source_name)
                    if article:
                        all_articles.append(article)
                        if source_name == "ScienceDirect":
                            stats['science_direct'] += 1
                        elif source_name == "SAGE":
                            stats['sage'] += 1
                            
            except Exception as e:
                print(f"❌ Error procesando {file_path}: {e}")
        
        print(f"\n📊 ESTADÍSTICAS DE CARGA:")
        print(f"   📁 Total artículos cargados: {len(all_articles)}")
        print(f"   🔬 ScienceDirect: {stats['science_direct']}")
        print(f"   📚 SAGE: {stats['sage']}")
        print(f"   📄 Total entradas en archivos: {stats['total_entries']}")
        
        return all_articles
    
    def _split_entries_improved(self, content):
        """División mejorada de entradas BibTeX"""
        # Patrón mejorado que captura toda la entrada
        pattern = r'@article\{[^@]*?(?=@article\{|\Z)'
        entries = re.findall(pattern, content, re.DOTALL | re.IGNORECASE)
        return entries
    
    def _parse_entry_with_source(self, entry_text, source_name):
        """Parsea una entrada individual asegurando la fuente correcta"""
        try:
            # Extraer campos básicos
            citation_key = self._extract_citation_key(entry_text)
            title = self._extract_field_improved(entry_text, 'title')
            authors = self._extract_field_improved(entry_text, 'author')
            journal = self._extract_field_improved(entry_text, 'journal')
            year = self._extract_field_improved(entry_text, 'year')
            abstract = self._extract_field_improved(entry_text, 'abstract')
            doi = self._extract_field_improved(entry_text, 'doi')
            keywords = self._extract_field_improved(entry_text, 'keywords')
            
            # Validar campos mínimos requeridos
            if not title or not citation_key:
                return None
            
            # Limpiar datos
            authors_clean = self._clean_authors(authors)
            keywords_clean = self._clean_keywords(keywords)
            
            # Crear artículo con fuente garantizada
            article = Article(
                title=title,
                authors=authors_clean,
                abstract=abstract,
                keywords=keywords_clean,
                year=year,
                doi=doi,
                source=source_name,  # Fuente garantizada
                citation_key=citation_key
            )
            
            return article
            
        except Exception as e:
            print(f"⚠️ Error parsing entrada: {e}")
            return None
    
    def _extract_citation_key(self, entry):
        """Extrae la clave de citación"""
        match = re.search(r'@article\{([^,\s]+)', entry, re.IGNORECASE)
        return match.group(1).strip() if match else ""
    
    def _extract_field_improved(self, entry, field_name):
        """Extracción mejorada de campos con soporte para múltiples formatos"""
        patterns = [
            rf'{field_name}\s*=\s*\{{([^}}]*(?:\{{[^}}]*\}}[^}}]*)*)\}}',  # Llaves balanceadas
            rf'{field_name}\s*=\s*"([^"]*)"',  # Comillas dobles
            rf'{field_name}\s*=\s*\'([^\']*)\'',  # Comillas simples
        ]
        
        for pattern in patterns:
            match = re.search(pattern, entry, re.IGNORECASE | re.DOTALL)
            if match:
                value = match.group(1).strip()
                # Limpiar valor
                value = re.sub(r'\s+', ' ', value)  # Normalizar espacios
                value = value.replace('\n', ' ')    # Eliminar saltos de línea
                return value
        
        return ""
    
    def _clean_authors(self, authors_str):
        """Limpia la lista de autores"""
        if not authors_str:
            return []
        
        # Dividir por "and" 
        authors = re.split(r'\s+and\s+', authors_str, flags=re.IGNORECASE)
        
        # Limpiar cada autor
        cleaned_authors = []
        for author in authors:
            author = author.strip()
            if author:
                # Remover llaves extra
                author = re.sub(r'[{}]', '', author)
                cleaned_authors.append(author)
        
        return cleaned_authors
    
    def _clean_keywords(self, keywords_str):
        """Limpia la lista de keywords"""
        if not keywords_str:
            return []
        
        # Dividir por comas o puntos y coma
        keywords = re.split(r'[;,]\s*', keywords_str)
        
        cleaned_keywords = []
        for keyword in keywords:
            keyword = keyword.strip()
            if keyword:
                # Remover llaves extra
                keyword = re.sub(r'[{}]', '', keyword)
                cleaned_keywords.append(keyword)
        
        return cleaned_keywords
    
    def detect_duplicates_improved(self, articles):
        """Detección mejorada de duplicados usando múltiples criterios"""
        seen_dois = {}
        seen_titles = {}
        unique_articles = []
        duplicates = []
        
        for article in articles:
            is_duplicate = False
            
            # Verificar DOI exacto
            if article.doi and article.doi.strip():
                doi_clean = self._clean_doi(article.doi)
                if doi_clean in seen_dois:
                    is_duplicate = True
                    duplicates.append(article)
                else:
                    seen_dois[doi_clean] = article
            
            # Verificar similitud de título si no hay DOI o no es duplicado por DOI
            if not is_duplicate and article.title:
                title_clean = self._clean_title(article.title)
                
                # Buscar títulos similares
                for existing_title, existing_article in seen_titles.items():
                    similarity = self.similarity_ratio(title_clean, existing_title)
                    if similarity > 0.85:  # 85% de similitud
                        is_duplicate = True
                        duplicates.append(article)
                        break
                
                if not is_duplicate:
                    seen_titles[title_clean] = article
            
            # Si no es duplicado, agregarlo a únicos
            if not is_duplicate:
                unique_articles.append(article)
        
        return unique_articles, duplicates
    
    def _clean_doi(self, doi):
        """Limpia y normaliza DOI para comparación"""
        if not doi:
            return ""
        
        # Extraer solo la parte del DOI
        doi = doi.lower().strip()
        # Remover prefijos comunes
        doi = re.sub(r'^(https?://)?.*?doi\.org/', '', doi)
        doi = re.sub(r'^doi:', '', doi)
        doi = re.sub(r'^https?://[^/]+/', '', doi)
        
        return doi
    
    def _clean_title(self, title):
        """Limpia título para comparación"""
        if not title:
            return ""
        
        # Convertir a minúsculas y remover caracteres especiales
        title = title.lower()
        title = re.sub(r'[^\w\s]', '', title)
        title = re.sub(r'\s+', ' ', title).strip()
        
        return title
    
    def similarity_ratio(self, str1, str2):
        """Calcula ratio de similitud entre dos strings"""
        return SequenceMatcher(None, str1, str2).ratio()
    
    def save_articles_to_bibtex(self, articles, output_path):
        """Guarda artículos en formato BibTeX con información de fuente"""
        try:
            with open(output_path, 'w', encoding='utf-8') as file:
                for article in articles:
                    # Escribir entrada BibTeX
                    file.write(f'@article{{{article.citation_key},\n')
                    
                    # Campos obligatorios
                    if article.title:
                        file.write(f' title = {{{article.title}}},\n')
                    if article.authors:
                        authors_str = ' and '.join(article.authors)
                        file.write(f' author = {{{authors_str}}},\n')
                    if article.year:
                        file.write(f' year = {{{article.year}}},\n')
                    if article.doi:
                        file.write(f' doi = {{{article.doi}}},\n')
                    if article.abstract:
                        file.write(f' abstract = {{{article.abstract}}},\n')
                    if article.keywords:
                        keywords_str = ', '.join(article.keywords)
                        file.write(f' keywords = {{{keywords_str}}},\n')
                    
                    # Campo de fuente SIEMPRE presente
                    file.write(f' source_database = {{{article.source}}}\n')
                    file.write('}\n\n')
            
            print(f"✅ Archivo BibTeX guardado: {output_path}")
            return True
            
        except Exception as e:
            print(f"❌ Error guardando archivo BibTeX: {e}")
            return False
    
    def process_complete_unification(self):
        """Proceso completo de unificación mejorada"""
        print("🚀 INICIANDO UNIFICACIÓN MEJORADA V2")
        print("=" * 50)
        
        # 1. Cargar artículos con fuente preservada
        articles = self.load_bibtex_files_with_source()
        
        if not articles:
            print("❌ No se encontraron artículos para procesar")
            return
        
        # 2. Detectar y remover duplicados
        print("\n🔍 Detectando duplicados...")
        unique_articles, duplicates = self.detect_duplicates_improved(articles)
        
        print(f"📊 Artículos únicos: {len(unique_articles)}")
        print(f"🔄 Duplicados encontrados: {len(duplicates)}")
        
        # 3. Estadísticas por fuente
        stats_by_source = {}
        for article in unique_articles:
            source = article.source
            stats_by_source[source] = stats_by_source.get(source, 0) + 1
        
        print(f"\n📊 ESTADÍSTICAS FINALES:")
        print(f"   📁 Total artículos únicos: {len(unique_articles)}")
        for source, count in stats_by_source.items():
            percentage = (count / len(unique_articles)) * 100
            print(f"   📚 {source}: {count} ({percentage:.1f}%)")
        
        # 4. Guardar archivos
        os.makedirs("output", exist_ok=True)
        
        # Archivo principal con nombre estándar
        output_file = "output/unified_cleaned.bib"
        self.save_articles_to_bibtex(unique_articles, output_file)
        
        # Archivo de duplicados con nombre estándar
        if duplicates:
            duplicates_file = "output/duplicates.bib"
            self.save_articles_to_bibtex(duplicates, duplicates_file)
            print(f"✅ Duplicados guardados: {duplicates_file}")
        
        print("\n🎉 UNIFICACIÓN V2 COMPLETADA EXITOSAMENTE")
        return unique_articles

def main():
    """Función principal"""
    unifier = ImprovedUnifierV2()
    unifier.process_complete_unification()

if __name__ == "__main__":
    main()