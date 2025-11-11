# src/utils/bibtex_parser.py
import re
from models.article import Article

class BibtexParser:
    def __init__(self):
        self.patterns = {
            'entry_type': r'@(\w+)\{',
            'citation_key': r'@\w+\{([^,]+),',
            'title': r'title\s*=\s*\{([^}]*)\}',
            'author': r'author\s*=\s*\{([^}]*)\}',
            'journal': r'journal\s*=\s*\{([^}]*)\}',
            'year': r'year\s*=\s*\{([^}]*)\}',
            'abstract': r'abstract\s*=\s*\{([^}]*)\}',
            'doi': r'doi\s*=\s*\{([^}]*)\}',
            'keywords': r'keywords\s*=\s*\{([^}]*)\}',
            'source_database': r'source_database\s*=\s*\{([^}]*)\}'
        }
    
    def parse_bibtex_file(self, file_path):
        """
        Parsea un archivo BibTeX y retorna lista de Articles
        """
        articles = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Dividir en entradas individuales
            entries = self._split_entries(content)
            
            for entry in entries:
                article = self._parse_single_entry(entry)
                if article:
                    articles.append(article)
            
            print(f"✅ Se cargaron {len(articles)} artículos desde {file_path}")
            return articles
            
        except Exception as e:
            print(f"❌ Error parsing BibTeX file: {e}")
            return []
    
    def _split_entries(self, content):
        """Divide el contenido en entradas individuales"""
        # Buscar todas las entradas @article{...}
        entries = re.findall(r'@article\{[^@]*', content, re.DOTALL)
        return entries
    
    def _parse_single_entry(self, entry):
        """Parsea una sola entrada BibTeX"""
        try:
            # Extraer campos usando regex
            citation_key = self._extract_field(entry, 'citation_key')
            title = self._extract_field(entry, 'title')
            authors = self._extract_field(entry, 'author')
            journal = self._extract_field(entry, 'journal')
            year = self._extract_field(entry, 'year')
            abstract = self._extract_field(entry, 'abstract')
            doi = self._extract_field(entry, 'doi')
            keywords = self._extract_field(entry, 'keywords')
            
            # Limpiar y formatear datos
            authors_clean = self._clean_authors(authors)
            keywords_clean = self._clean_keywords(keywords)
            
            # Determinar fuente: usar source_database si existe, sino usar patrones
            source_database = self._extract_field(entry, 'source_database')
            if source_database and source_database != "":
                source = source_database
            else:
                source = self._determine_source(doi, journal)
            
            # Crear objeto Article
            article = Article(
                title=title,
                authors=authors_clean,
                abstract=abstract,
                keywords=keywords_clean,
                year=year,
                doi=doi,
                source=source,
                citation_key=citation_key
            )
            
            return article
            
        except Exception as e:
            print(f"⚠️ Error parsing entry: {e}")
            return None
    
    def _extract_field(self, entry, field_name):
        """Extrae un campo específico usando regex"""
        pattern = self.patterns.get(field_name)
        if not pattern:
            return ""
        
        match = re.search(pattern, entry, re.IGNORECASE)
        if match:
            # Remover comillas y espacios extra
            return match.group(1).strip().replace('"', '').replace("'", "")
        return ""
    
    def _clean_authors(self, authors_str):
        """Limpia y formatea la lista de autores"""
        if not authors_str:
            return []
        
        # Dividir por "and" o "&"
        authors = re.split(r'\s+and\s+|\s*&\s*', authors_str)
        
        # Limpiar cada autor
        cleaned_authors = []
        for author in authors:
            author = author.strip()
            if author:
                cleaned_authors.append(author)
        
        return cleaned_authors
    
    def _clean_keywords(self, keywords_str):
        """Limpia y formatea las palabras clave"""
        if not keywords_str:
            return []
        
        # Dividir por comas o puntos y coma
        keywords = re.split(r'[;,]\s*', keywords_str)
        
        # Limpiar cada keyword
        cleaned_keywords = []
        for keyword in keywords:
            keyword = keyword.strip()
            if keyword:
                cleaned_keywords.append(keyword)
        
        return cleaned_keywords
    
    def _determine_source(self, doi, journal):
        """Determina la fuente basado en patrones mejorados"""
        # Patrones de DOI más específicos
        if doi:
            doi_lower = doi.lower()
            
            # ScienceDirect - patrones más amplios
            if any(pattern in doi_lower for pattern in [
                'sciencedirect.com',
                'elsevier',
                '10.1016',  # Prefijo DOI de Elsevier
                'doi.org/10.1016'
            ]):
                return "ScienceDirect"
            
            # SAGE - patrones más amplios
            elif any(pattern in doi_lower for pattern in [
                'sage',
                '10.1177',  # Prefijo DOI de SAGE
                'doi.org/10.1177',
                'sagepub'
            ]):
                return "SAGE"
            
            # ACM
            elif any(pattern in doi_lower for pattern in [
                'acm.org',
                '10.1145'  # Prefijo DOI de ACM
            ]):
                return "ACM"
        
        # Patrones de journal mejorados
        if journal:
            journal_lower = journal.lower()
            
            # SAGE journals
            sage_journals = [
                'sage', 'sagepub', 'management teaching review',
                'journal of educational computing research',
                'strategic organization', 'science, technology, & human values'
            ]
            if any(pattern in journal_lower for pattern in sage_journals):
                return "SAGE"
            
            # ScienceDirect journals
            sciencedirect_journals = [
                'elsevier', 'information & management', 'journal of innovation & knowledge',
                'telematics and informatics reports', 'european journal of medicinal chemistry',
                'computers and education: artificial intelligence'
            ]
            if any(pattern in journal_lower for pattern in sciencedirect_journals):
                return "ScienceDirect"
            
            # ACM journals
            if 'acm' in journal_lower:
                return "ACM"
        
        return "Unknown"