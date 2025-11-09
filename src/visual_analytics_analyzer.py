# visual_analytics_analyzer.py
"""
Requerimiento 5: Análisis Visual de Producción Científica
Implementa visualizaciones avanzadas para análisis de artículos científicos.
"""

import os
import re
import json
from collections import Counter, defaultdict
from datetime import datetime
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from wordcloud import WordCloud
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.io as pio
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import folium
from folium.plugins import HeatMap
import tempfile
import warnings

# Suprimir advertencias
warnings.filterwarnings('ignore')

class VisualAnalyticsAnalyzer:
    """
    Analizador principal para visualizaciones de producción científica.
    
    Implementa:
    1. Mapa de calor geográfico por primer autor
    2. Nube de palabras dinámica de abstracts/keywords
    3. Línea temporal de publicaciones por año y revista
    4. Exportación completa a PDF
    """
    
    def __init__(self):
        """Inicializa el analizador con configuraciones por defecto."""
        self.articles = []
        self.processed_data = {}
        self.visualizations = {}
        
        # Configuración de matplotlib para mejor calidad
        plt.rcParams['figure.dpi'] = 150
        plt.rcParams['savefig.dpi'] = 300
        plt.rcParams['font.size'] = 10
        plt.rcParams['axes.titlesize'] = 12
        plt.rcParams['axes.labelsize'] = 10
        plt.rcParams['legend.fontsize'] = 9
        
        # Configuración de colores
        self.color_palette = sns.color_palette("husl", 20)
        
        # Base de datos simple de países y coordenadas
        self.country_coordinates = {
            'usa': {'name': 'United States', 'lat': 39.8283, 'lon': -98.5795, 'count': 0},
            'united states': {'name': 'United States', 'lat': 39.8283, 'lon': -98.5795, 'count': 0},
            'us': {'name': 'United States', 'lat': 39.8283, 'lon': -98.5795, 'count': 0},
            'china': {'name': 'China', 'lat': 35.8617, 'lon': 104.1954, 'count': 0},
            'uk': {'name': 'United Kingdom', 'lat': 55.3781, 'lon': -3.4360, 'count': 0},
            'united kingdom': {'name': 'United Kingdom', 'lat': 55.3781, 'lon': -3.4360, 'count': 0},
            'germany': {'name': 'Germany', 'lat': 51.1657, 'lon': 10.4515, 'count': 0},
            'france': {'name': 'France', 'lat': 46.2276, 'lon': 2.2137, 'count': 0},
            'japan': {'name': 'Japan', 'lat': 36.2048, 'lon': 138.2529, 'count': 0},
            'canada': {'name': 'Canada', 'lat': 56.1304, 'lon': -106.3468, 'count': 0},
            'australia': {'name': 'Australia', 'lat': -25.2744, 'lon': 133.7751, 'count': 0},
            'brazil': {'name': 'Brazil', 'lat': -14.2350, 'lon': -51.9253, 'count': 0},
            'india': {'name': 'India', 'lat': 20.5937, 'lon': 78.9629, 'count': 0},
            'italy': {'name': 'Italy', 'lat': 41.8719, 'lon': 12.5674, 'count': 0},
            'spain': {'name': 'Spain', 'lat': 40.4637, 'lon': -3.7492, 'count': 0},
            'netherlands': {'name': 'Netherlands', 'lat': 52.1326, 'lon': 5.2913, 'count': 0},
            'sweden': {'name': 'Sweden', 'lat': 60.1282, 'lon': 18.6435, 'count': 0},
            'switzerland': {'name': 'Switzerland', 'lat': 46.8182, 'lon': 8.2275, 'count': 0},
            'south korea': {'name': 'South Korea', 'lat': 35.9078, 'lon': 127.7669, 'count': 0},
            'korea': {'name': 'South Korea', 'lat': 35.9078, 'lon': 127.7669, 'count': 0},
            'taiwan': {'name': 'Taiwan', 'lat': 23.6978, 'lon': 120.9605, 'count': 0},
            'singapore': {'name': 'Singapore', 'lat': 1.3521, 'lon': 103.8198, 'count': 0},
            'colombia': {'name': 'Colombia', 'lat': 4.5709, 'lon': -74.2973, 'count': 0},
            'mexico': {'name': 'Mexico', 'lat': 23.6345, 'lon': -102.5528, 'count': 0},
            'argentina': {'name': 'Argentina', 'lat': -38.4161, 'lon': -63.6167, 'count': 0},
            'chile': {'name': 'Chile', 'lat': -35.6751, 'lon': -71.5430, 'count': 0},
            'russia': {'name': 'Russia', 'lat': 61.5240, 'lon': 105.3188, 'count': 0},
            'norway': {'name': 'Norway', 'lat': 60.4720, 'lon': 8.4689, 'count': 0},
            'denmark': {'name': 'Denmark', 'lat': 56.2639, 'lon': 9.5018, 'count': 0},
            'finland': {'name': 'Finland', 'lat': 61.9241, 'lon': 25.7482, 'count': 0},
            'austria': {'name': 'Austria', 'lat': 47.5162, 'lon': 14.5501, 'count': 0},
            'belgium': {'name': 'Belgium', 'lat': 50.5039, 'lon': 4.4699, 'count': 0},
            'poland': {'name': 'Poland', 'lat': 51.9194, 'lon': 19.1451, 'count': 0},
            'turkey': {'name': 'Turkey', 'lat': 38.9637, 'lon': 35.2433, 'count': 0},
            'israel': {'name': 'Israel', 'lat': 31.0461, 'lon': 34.8516, 'count': 0},
            'south africa': {'name': 'South Africa', 'lat': -30.5595, 'lon': 22.9375, 'count': 0}
        }
        
        # Stopwords específicas para análisis de texto científico
        self.scientific_stopwords = {
            'abstract', 'paper', 'study', 'research', 'analysis', 'method', 'approach',
            'results', 'conclusion', 'findings', 'data', 'information', 'system',
            'model', 'algorithm', 'technique', 'framework', 'based', 'using', 'used',
            'show', 'shows', 'showed', 'present', 'presents', 'presented', 'propose',
            'proposed', 'develop', 'developed', 'describe', 'described', 'discuss',
            'discussed', 'provide', 'provides', 'provided', 'demonstrate', 'demonstrates',
            'demonstrated', 'evaluate', 'evaluated', 'investigate', 'investigated',
            'examine', 'examined', 'compare', 'compared', 'consider', 'considered',
            'article', 'journal', 'conference', 'proceedings', 'publication',
            'work', 'works', 'new', 'novel', 'different', 'various', 'several',
            'many', 'much', 'most', 'also', 'however', 'therefore', 'thus',
            'furthermore', 'moreover', 'additionally', 'finally', 'first', 'second'
        }
    
    def load_articles(self, articles):
        """
        Carga artículos para análisis.
        
        Args:
            articles (list): Lista de diccionarios con datos de artículos
        """
        self.articles = articles
        print(f"📚 Cargados {len(articles)} artículos para análisis visual")
    
    def extract_country_from_affiliation(self, affiliation):
        """
        Extrae el país de la afiliación del autor.
        
        Args:
            affiliation (str): Texto de afiliación
            
        Returns:
            str: País identificado o 'Unknown' si no se puede determinar
        """
        if not affiliation:
            return 'Unknown'
        
        affiliation_lower = affiliation.lower()
        
        # Buscar países en la afiliación
        for country_key, country_data in self.country_coordinates.items():
            if country_key in affiliation_lower:
                return country_data['name']
        
        # Patrones específicos para universidades conocidas
        university_patterns = {
            'mit': 'United States',
            'stanford': 'United States',
            'harvard': 'United States',
            'berkeley': 'United States',
            'cambridge': 'United Kingdom',
            'oxford': 'United Kingdom',
            'eth zurich': 'Switzerland',
            'tsinghua': 'China',
            'peking': 'China',
            'tokyo': 'Japan',
            'kyoto': 'Japan',
            'sorbonne': 'France',
            'max planck': 'Germany',
            'kaist': 'South Korea',
            'nus': 'Singapore',
            'ntu': 'Singapore',
            'polytechnic': 'Singapore' if 'singapore' in affiliation_lower else 'Unknown'
        }
        
        for pattern, country in university_patterns.items():
            if pattern in affiliation_lower:
                return country
        
        return 'Unknown'
    
    def analyze_geographic_distribution(self):
        """
        Analiza la distribución geográfica de artículos por primer autor.
        
        Returns:
            dict: Datos de distribución geográfica
        """
        print("🗺️ Analizando distribución geográfica...")
        
        geographic_data = defaultdict(int)
        country_articles = defaultdict(list)
        
        # Resetear contadores
        for country_data in self.country_coordinates.values():
            country_data['count'] = 0
        
        unknown_count = 0
        
        for article in self.articles:
            # Intentar extraer país del primer autor
            country = 'Unknown'
            
            # Obtener información del primer autor
            affiliation_text = ''
            
            # Verificar si hay autores (artículo como diccionario)
            authors = article.get('authors', [])
            if authors:
                # Usar el primer autor como texto de afiliación
                if isinstance(authors, list) and len(authors) > 0:
                    affiliation_text = str(authors[0])
                elif isinstance(authors, str):
                    affiliation_text = authors
            
            # Si no hay información de autores, intentar usar otros campos
            if not affiliation_text:
                # Buscar en el título o fuente para patrones geográficos
                title = article.get('title', '')
                source = article.get('source', '')
                text_to_search = f"{title} {source}".lower()
                country = self.extract_country_from_affiliation(text_to_search)
            else:
                country = self.extract_country_from_affiliation(affiliation_text)
            
            # Contar distribución
            if country == 'Unknown':
                unknown_count += 1
            else:
                geographic_data[country] += 1
                country_articles[country].append(article.get('title', 'Sin título'))
                
                # Actualizar coordenadas
                for coord_data in self.country_coordinates.values():
                    if coord_data['name'] == country:
                        coord_data['count'] += 1
                        break
        
        self.processed_data['geographic'] = {
            'distribution': dict(geographic_data),
            'country_articles': dict(country_articles),
            'unknown_count': unknown_count,
            'coordinates': self.country_coordinates,
            'total_identified': sum(geographic_data.values()),
            'total_articles': len(self.articles)
        }
        
        print(f"   ✅ {sum(geographic_data.values())} países identificados")
        print(f"   ⚠️ {unknown_count} artículos sin país identificable")
        
        return self.processed_data['geographic']
    
    def analyze_word_frequency(self, custom_stopwords=None, max_words=200):
        """
        Analiza frecuencia de palabras en abstracts y keywords.
        
        Args:
            custom_stopwords (set): Stopwords adicionales
            max_words (int): Número máximo de palabras a incluir
            
        Returns:
            dict: Datos de frecuencia de palabras
        """
        print("☁️ Analizando frecuencia de palabras...")
        
        # Combinar stopwords
        all_stopwords = self.scientific_stopwords.copy()
        if custom_stopwords:
            all_stopwords.update(custom_stopwords)
        
        # Recopilar texto de abstracts y keywords
        all_text = []
        abstract_text = []
        keyword_text = []
        
        for article in self.articles:
            # Abstracts
            abstract = article.get('abstract', '') or ''
            if abstract:
                abstract_text.append(abstract)
                all_text.append(abstract)
            
            # Keywords
            keywords = article.get('keywords', []) or []
            if keywords:
                # Manejar diferentes formatos de keywords
                if isinstance(keywords, list):
                    keyword_str = ' '.join(str(k) for k in keywords)
                else:
                    keyword_str = str(keywords)
                keyword_text.append(keyword_str)
                all_text.append(keyword_str)
        
        # Procesar texto
        def clean_and_tokenize(text_list):
            """Limpia y tokeniza lista de textos"""
            all_words = []
            for text in text_list:
                # Limpiar texto
                text = re.sub(r'[^\w\s]', ' ', text.lower())
                # Tokenizar
                words = text.split()
                # Filtrar palabras
                words = [w for w in words if len(w) > 2 and w not in all_stopwords]
                all_words.extend(words)
            return all_words
        
        # Contar palabras
        all_words = clean_and_tokenize(all_text)
        abstract_words = clean_and_tokenize(abstract_text)
        keyword_words = clean_and_tokenize(keyword_text)
        
        # Crear contadores
        all_counter = Counter(all_words)
        abstract_counter = Counter(abstract_words)
        keyword_counter = Counter(keyword_words)
        
        # Seleccionar top palabras
        top_all = dict(all_counter.most_common(max_words))
        top_abstracts = dict(abstract_counter.most_common(max_words//2))
        top_keywords = dict(keyword_counter.most_common(max_words//2))
        
        self.processed_data['word_frequency'] = {
            'all_words': top_all,
            'abstract_words': top_abstracts,
            'keyword_words': top_keywords,
            'total_words': len(all_words),
            'unique_words': len(all_counter),
            'total_abstracts': len(abstract_text),
            'total_keywords': len(keyword_text)
        }
        
        print(f"   ✅ {len(all_words)} palabras procesadas")
        print(f"   📊 {len(all_counter)} palabras únicas")
        print(f"   🔝 Top {len(top_all)} palabras seleccionadas")
        
        return self.processed_data['word_frequency']
    
    def analyze_temporal_distribution(self):
        """
        Analiza distribución temporal de publicaciones por año y revista.
        
        Returns:
            dict: Datos de distribución temporal
        """
        print("📈 Analizando distribución temporal...")
        
        year_counter = Counter()
        journal_counter = Counter()
        year_journal_matrix = defaultdict(lambda: defaultdict(int))
        articles_by_year = defaultdict(list)
        
        current_year = datetime.now().year
        
        for article in self.articles:
            # Extraer año
            year = None
            
            # Obtener año del artículo (diccionario)
            year_value = article.get('year')
            
            if year_value and year_value != "Unknown":
                # Si es string, buscar año con regex
                if isinstance(year_value, str):
                    year_match = re.search(r'(\d{4})', year_value)
                    if year_match:
                        year = int(year_match.group(1))
                # Si es int, usar directamente
                elif isinstance(year_value, int):
                    year = year_value
            
            # Validar año
            if year and 1900 <= year <= current_year + 1:
                year_counter[year] += 1
                articles_by_year[year].append(article.get('title', 'Sin título'))
                
                # Extraer journal del source
                journal = article.get('source', 'Unknown Journal') or 'Unknown Journal'
                
                if journal and journal.strip():
                    journal = journal.strip()
                    journal_counter[journal] += 1
                    year_journal_matrix[year][journal] += 1
            else:
                # Año desconocido
                year_counter['Unknown'] += 1
                articles_by_year['Unknown'].append(article.get('title', 'Sin título'))
        
        # Crear series temporales
        if year_counter:
            min_year = min(y for y in year_counter.keys() if isinstance(y, int))
            max_year = max(y for y in year_counter.keys() if isinstance(y, int))
            
            # Rellenar años faltantes
            year_range = range(min_year, max_year + 1)
            complete_year_data = {year: year_counter.get(year, 0) for year in year_range}
        else:
            complete_year_data = {}
            min_year = max_year = None
        
        self.processed_data['temporal'] = {
            'year_distribution': dict(year_counter),
            'journal_distribution': dict(journal_counter.most_common(20)),
            'year_journal_matrix': dict(year_journal_matrix),
            'complete_year_data': complete_year_data,
            'articles_by_year': dict(articles_by_year),
            'year_range': (min_year, max_year) if min_year else (None, None),
            'total_years': len([y for y in year_counter.keys() if isinstance(y, int)]),
            'total_journals': len(journal_counter)
        }
        
        print(f"   ✅ {len(year_counter)} años identificados")
        print(f"   📚 {len(journal_counter)} revistas identificadas")
        if min_year and max_year:
            print(f"   📅 Rango: {min_year}-{max_year}")
        
        return self.processed_data['temporal']
    
    def generate_geographic_heatmap(self, save_path=None):
        """
        Genera mapa de calor geográfico con distribución de artículos.
        
        Args:
            save_path (str): Ruta para guardar el mapa
            
        Returns:
            str: Ruta del archivo HTML generado
        """
        print("🗺️ Generando mapa de calor geográfico...")
        
        if 'geographic' not in self.processed_data:
            self.analyze_geographic_distribution()
        
        geo_data = self.processed_data['geographic']
        
        # Crear mapa base centrado globalmente
        world_map = folium.Map(
            location=[20, 0],
            zoom_start=2,
            tiles='OpenStreetMap'
        )
        
        # Preparar datos para heatmap
        heat_data = []
        marker_data = []
        
        for country_key, coord_data in geo_data['coordinates'].items():
            count = coord_data['count']
            if count > 0:
                lat = coord_data['lat']
                lon = coord_data['lon']
                name = coord_data['name']
                
                # Datos para heatmap (repetir coordenadas según count para intensidad)
                for _ in range(count):
                    heat_data.append([lat, lon])
                
                # Datos para marcadores
                marker_data.append({
                    'lat': lat, 'lon': lon, 'name': name, 'count': count,
                    'articles': geo_data['country_articles'].get(name, [])
                })
        
        # Añadir heatmap
        if heat_data:
            HeatMap(heat_data, radius=15, max_zoom=10, blur=10).add_to(world_map)
        
        # Añadir marcadores con información
        for marker in marker_data:
            # Crear popup con información del país
            popup_html = f"""
            <div style="width: 200px;">
                <h4>{marker['name']}</h4>
                <p><strong>Artículos:</strong> {marker['count']}</p>
                <p><strong>Ejemplos:</strong></p>
                <ul>
            """
            
            # Mostrar hasta 3 ejemplos de artículos
            for article in marker['articles'][:3]:
                title = article[:50] + '...' if len(article) > 50 else article
                popup_html += f"<li>{title}</li>"
            
            if len(marker['articles']) > 3:
                popup_html += f"<li>... y {len(marker['articles']) - 3} más</li>"
            
            popup_html += "</ul></div>"
            
            folium.CircleMarker(
                location=[marker['lat'], marker['lon']],
                radius=max(5, min(20, marker['count'] * 2)),
                popup=folium.Popup(popup_html, max_width=250),
                color='red',
                fillColor='red',
                fillOpacity=0.6,
                weight=2
            ).add_to(world_map)
        
        # Añadir leyenda
        legend_html = f"""
        <div style="position: fixed; 
                    top: 10px; right: 10px; width: 200px; height: auto; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:12px; padding: 10px">
        <h4>Distribución Geográfica</h4>
        <p><strong>Total artículos:</strong> {geo_data['total_articles']}</p>
        <p><strong>Países identificados:</strong> {geo_data['total_identified']}</p>
        <p><strong>Sin identificar:</strong> {geo_data['unknown_count']}</p>
        <p><i>Tamaño del círculo = número de artículos</i></p>
        </div>
        """
        world_map.get_root().html.add_child(folium.Element(legend_html))
        
        # Guardar mapa
        if not save_path:
            save_path = "geographic_heatmap.html"
        
        world_map.save(save_path)
        
        self.visualizations['geographic_heatmap'] = save_path
        
        print(f"   ✅ Mapa guardado en: {save_path}")
        return save_path
    
    def generate_wordcloud(self, save_path=None, width=1200, height=600):
        """
        Genera nube de palabras dinámica.
        
        Args:
            save_path (str): Ruta para guardar la imagen
            width (int): Ancho de la imagen
            height (int): Alto de la imagen
            
        Returns:
            str: Ruta del archivo de imagen generado
        """
        print("☁️ Generando nube de palabras...")
        
        if 'word_frequency' not in self.processed_data:
            self.analyze_word_frequency()
        
        word_data = self.processed_data['word_frequency']
        
        # Crear figura con subplots
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Nube de Palabras - Análisis de Producción Científica', fontsize=16, fontweight='bold')
        
        # Configuración de wordcloud
        wordcloud_config = {
            'width': width//2,
            'height': height//2,
            'background_color': 'white',
            'max_words': 100,
            'colormap': 'viridis',
            'relative_scaling': 0.5,
            'min_font_size': 10
        }
        
        # 1. Nube general (todas las palabras)
        if word_data['all_words']:
            wc_all = WordCloud(**wordcloud_config).generate_from_frequencies(word_data['all_words'])
            axes[0,0].imshow(wc_all, interpolation='bilinear')
            axes[0,0].set_title(f'Todas las Palabras\n({len(word_data["all_words"])} términos)', fontsize=12, fontweight='bold')
            axes[0,0].axis('off')
        else:
            axes[0,0].text(0.5, 0.5, 'Sin datos\ndisponibles', ha='center', va='center', fontsize=14)
            axes[0,0].set_title('Todas las Palabras', fontsize=12)
            axes[0,0].axis('off')
        
        # 2. Nube de abstracts
        if word_data['abstract_words']:
            # Configuración específica para abstracts
            abstract_config = wordcloud_config.copy()
            abstract_config['colormap'] = 'plasma'
            wc_abstracts = WordCloud(**abstract_config).generate_from_frequencies(word_data['abstract_words'])
            axes[0,1].imshow(wc_abstracts, interpolation='bilinear')
            axes[0,1].set_title(f'Abstracts\n({len(word_data["abstract_words"])} términos)', fontsize=12, fontweight='bold')
            axes[0,1].axis('off')
        else:
            axes[0,1].text(0.5, 0.5, 'Sin abstracts\ndisponibles', ha='center', va='center', fontsize=14)
            axes[0,1].set_title('Abstracts', fontsize=12)
            axes[0,1].axis('off')
        
        # 3. Nube de keywords
        if word_data['keyword_words']:
            # Configuración específica para keywords
            keyword_config = wordcloud_config.copy()
            keyword_config['colormap'] = 'coolwarm'
            wc_keywords = WordCloud(**keyword_config).generate_from_frequencies(word_data['keyword_words'])
            axes[1,0].imshow(wc_keywords, interpolation='bilinear')
            axes[1,0].set_title(f'Keywords\n({len(word_data["keyword_words"])} términos)', fontsize=12, fontweight='bold')
            axes[1,0].axis('off')
        else:
            axes[1,0].text(0.5, 0.5, 'Sin keywords\ndisponibles', ha='center', va='center', fontsize=14)
            axes[1,0].set_title('Keywords', fontsize=12)
            axes[1,0].axis('off')
        
        # 4. Top palabras (gráfico de barras)
        if word_data['all_words']:
            top_words = list(word_data['all_words'].items())[:15]
            words, counts = zip(*top_words)
            
            bars = axes[1,1].barh(range(len(words)), counts, color=sns.color_palette("husl", len(words)))
            axes[1,1].set_yticks(range(len(words)))
            axes[1,1].set_yticklabels(words)
            axes[1,1].set_xlabel('Frecuencia')
            axes[1,1].set_title(f'Top {len(words)} Palabras más Frecuentes', fontsize=12, fontweight='bold')
            axes[1,1].grid(axis='x', alpha=0.3)
            
            # Añadir valores en las barras
            for i, (bar, count) in enumerate(zip(bars, counts)):
                axes[1,1].text(count + max(counts)*0.01, i, str(count), 
                             va='center', ha='left', fontsize=10)
        else:
            axes[1,1].text(0.5, 0.5, 'Sin datos\ndisponibles', ha='center', va='center', fontsize=14)
            axes[1,1].set_title('Top Palabras', fontsize=12)
        
        plt.tight_layout()
        
        # Guardar imagen
        if not save_path:
            save_path = "wordcloud_analysis.png"
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close()
        
        self.visualizations['wordcloud'] = save_path
        
        print(f"   ✅ Nube de palabras guardada en: {save_path}")
        return save_path
    
    def generate_temporal_timeline(self, save_path=None):
        """
        Genera línea temporal de publicaciones por año y revista.
        
        Args:
            save_path (str): Ruta para guardar la imagen
            
        Returns:
            str: Ruta del archivo de imagen generado
        """
        print("📈 Generando línea temporal...")
        
        if 'temporal' not in self.processed_data:
            self.analyze_temporal_distribution()
        
        temporal_data = self.processed_data['temporal']
        
        # Crear figura con múltiples subplots
        fig = plt.figure(figsize=(16, 12))
        gs = fig.add_gridspec(3, 2, height_ratios=[2, 1, 1], hspace=0.3, wspace=0.3)
        
        fig.suptitle('Análisis Temporal de Publicaciones Científicas', fontsize=16, fontweight='bold')
        
        # 1. Línea temporal principal (publicaciones por año)
        ax1 = fig.add_subplot(gs[0, :])
        
        if temporal_data['complete_year_data']:
            years = sorted(temporal_data['complete_year_data'].keys())
            counts = [temporal_data['complete_year_data'][year] for year in years]
            
            # Línea principal
            ax1.plot(years, counts, marker='o', linewidth=2, markersize=6, 
                    color='#2E86C1', label='Publicaciones por año')
            
            # Área bajo la curva
            ax1.fill_between(years, counts, alpha=0.3, color='#AED6F1')
            
            # Añadir valores en los puntos
            for year, count in zip(years, counts):
                if count > 0:
                    ax1.annotate(str(count), (year, count), 
                               textcoords="offset points", xytext=(0,10), ha='center',
                               fontsize=9, fontweight='bold')
            
            ax1.set_xlabel('Año', fontsize=12)
            ax1.set_ylabel('Número de Publicaciones', fontsize=12)
            ax1.set_title('Evolución Temporal de Publicaciones', fontsize=14, fontweight='bold')
            ax1.grid(True, alpha=0.3)
            ax1.legend()
            
            # Estadísticas básicas
            total_pubs = sum(counts)
            peak_year = years[counts.index(max(counts))] if counts else None
            ax1.text(0.02, 0.98, f'Total: {total_pubs} publicaciones\nPico: {peak_year} ({max(counts)} pubs)', 
                    transform=ax1.transAxes, verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='white', alpha=0.8),
                    fontsize=10)
        else:
            ax1.text(0.5, 0.5, 'Sin datos temporales disponibles', 
                    ha='center', va='center', fontsize=14, transform=ax1.transAxes)
            ax1.set_title('Evolución Temporal de Publicaciones', fontsize=14)
        
        # 2. Top revistas (gráfico de barras horizontal)
        ax2 = fig.add_subplot(gs[1, 0])
        
        if temporal_data['journal_distribution']:
            top_journals = list(temporal_data['journal_distribution'].items())[:10]
            journals, counts = zip(*top_journals)
            
            # Truncar nombres largos de revistas
            truncated_journals = [j[:30] + '...' if len(j) > 30 else j for j in journals]
            
            bars = ax2.barh(range(len(journals)), counts, 
                           color=sns.color_palette("Set2", len(journals)))
            
            ax2.set_yticks(range(len(journals)))
            ax2.set_yticklabels(truncated_journals, fontsize=9)
            ax2.set_xlabel('Número de Artículos')
            ax2.set_title(f'Top {len(journals)} Revistas', fontsize=12, fontweight='bold')
            ax2.grid(axis='x', alpha=0.3)
            
            # Valores en las barras
            for i, (bar, count) in enumerate(zip(bars, counts)):
                ax2.text(count + max(counts)*0.01, i, str(count), 
                        va='center', ha='left', fontsize=9)
        else:
            ax2.text(0.5, 0.5, 'Sin datos de\nrevistas', ha='center', va='center', 
                    fontsize=12, transform=ax2.transAxes)
            ax2.set_title('Top Revistas', fontsize=12)
        
        # 3. Distribución por década
        ax3 = fig.add_subplot(gs[1, 1])
        
        if temporal_data['year_distribution']:
            # Agrupar por décadas
            decade_counts = defaultdict(int)
            for year, count in temporal_data['year_distribution'].items():
                if isinstance(year, int):
                    decade = (year // 10) * 10
                    decade_counts[decade] += count
            
            if decade_counts:
                decades = sorted(decade_counts.keys())
                counts = [decade_counts[d] for d in decades]
                decade_labels = [f"{d}s" for d in decades]
                
                colors = sns.color_palette("viridis", len(decades))
                wedges, texts, autotexts = ax3.pie(counts, labels=decade_labels, autopct='%1.1f%%',
                                                  colors=colors, startangle=90)
                
                ax3.set_title('Distribución por Décadas', fontsize=12, fontweight='bold')
                
                # Mejorar formato de porcentajes
                for autotext in autotexts:
                    autotext.set_color('white')
                    autotext.set_fontweight('bold')
            else:
                ax3.text(0.5, 0.5, 'Sin datos\ntemporales', ha='center', va='center', fontsize=12)
                ax3.set_title('Distribución por Décadas', fontsize=12)
        else:
            ax3.text(0.5, 0.5, 'Sin datos\ntemporales', ha='center', va='center', fontsize=12)
            ax3.set_title('Distribución por Décadas', fontsize=12)
        
        # 4. Heatmap año-revista (top revistas por año)
        ax4 = fig.add_subplot(gs[2, :])
        
        if temporal_data['year_journal_matrix'] and temporal_data['journal_distribution']:
            # Seleccionar top 10 revistas
            top_10_journals = list(temporal_data['journal_distribution'].keys())[:10]
            
            # Crear matriz para heatmap
            years = sorted([y for y in temporal_data['year_distribution'].keys() if isinstance(y, int)])
            if years and len(years) > 1:
                matrix_data = []
                
                for journal in top_10_journals:
                    row = []
                    for year in years:
                        count = temporal_data['year_journal_matrix'].get(year, {}).get(journal, 0)
                        row.append(count)
                    matrix_data.append(row)
                
                # Crear heatmap
                im = ax4.imshow(matrix_data, aspect='auto', cmap='YlOrRd', interpolation='nearest')
                
                # Etiquetas
                ax4.set_xticks(range(len(years)))
                ax4.set_xticklabels(years, rotation=45)
                ax4.set_yticks(range(len(top_10_journals)))
                
                # Truncar nombres de revistas para el heatmap
                truncated_journals = [j[:20] + '...' if len(j) > 20 else j for j in top_10_journals]
                ax4.set_yticklabels(truncated_journals, fontsize=9)
                
                ax4.set_xlabel('Año')
                ax4.set_ylabel('Revista')
                ax4.set_title('Heatmap: Publicaciones por Revista y Año', fontsize=12, fontweight='bold')
                
                # Colorbar
                cbar = plt.colorbar(im, ax=ax4, shrink=0.8)
                cbar.set_label('Número de Publicaciones', rotation=270, labelpad=15)
                
                # Añadir valores en las celdas (solo si no hay demasiadas)
                if len(years) <= 15 and len(top_10_journals) <= 10:
                    for i in range(len(top_10_journals)):
                        for j in range(len(years)):
                            value = matrix_data[i][j]
                            if value > 0:
                                ax4.text(j, i, str(value), ha='center', va='center',
                                        color='white' if value > max(max(row) for row in matrix_data) * 0.7 else 'black',
                                        fontweight='bold', fontsize=8)
            else:
                ax4.text(0.5, 0.5, 'Insuficientes datos\npara heatmap', ha='center', va='center', 
                        fontsize=12, transform=ax4.transAxes)
                ax4.set_title('Heatmap: Publicaciones por Revista y Año', fontsize=12)
        else:
            ax4.text(0.5, 0.5, 'Sin datos suficientes\npara heatmap', ha='center', va='center', 
                    fontsize=12, transform=ax4.transAxes)
            ax4.set_title('Heatmap: Publicaciones por Revista y Año', fontsize=12)
        
        # Guardar imagen
        if not save_path:
            save_path = "temporal_timeline.png"
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close()
        
        self.visualizations['temporal_timeline'] = save_path
        
        print(f"   ✅ Línea temporal guardada en: {save_path}")
        return save_path
    
    def export_to_pdf(self, output_path=None):
        """
        Exporta todas las visualizaciones a un PDF completo.
        
        Args:
            output_path (str): Ruta del archivo PDF de salida
            
        Returns:
            str: Ruta del archivo PDF generado
        """
        print("📄 Exportando visualizaciones a PDF...")
        
        if not output_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"visual_analytics_report_{timestamp}.pdf"
        
        # Crear documento PDF
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Estilo personalizado para títulos
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            textColor=colors.darkblue,
            alignment=1  # Centrado
        )
        
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=20,
            textColor=colors.darkgreen
        )
        
        # Título principal
        story.append(Paragraph("Análisis Visual de Producción Científica", title_style))
        story.append(Paragraph("Requerimiento 5 - Proyecto de Algoritmos", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Fecha y resumen
        current_date = datetime.now().strftime("%d de %B de %Y")
        story.append(Paragraph(f"<b>Fecha:</b> {current_date}", styles['Normal']))
        story.append(Paragraph(f"<b>Total de Artículos Analizados:</b> {len(self.articles)}", styles['Normal']))
        story.append(Spacer(1, 30))
        
        # 1. DISTRIBUCIÓN GEOGRÁFICA
        story.append(Paragraph("1. Distribución Geográfica", subtitle_style))
        
        if 'geographic' in self.processed_data:
            geo_data = self.processed_data['geographic']
            
            geo_text = f"""
            <b>Resumen Geográfico:</b><br/>
            • Total de artículos: {geo_data['total_articles']}<br/>
            • Países identificados: {geo_data['total_identified']}<br/>
            • Sin identificar: {geo_data['unknown_count']}<br/>
            • Cobertura: {geo_data['total_identified']/geo_data['total_articles']*100:.1f}%<br/><br/>
            
            <b>Top 10 Países:</b><br/>
            """
            
            # Top países
            sorted_countries = sorted(geo_data['distribution'].items(), key=lambda x: x[1], reverse=True)
            for i, (country, count) in enumerate(sorted_countries[:10], 1):
                geo_text += f"{i}. {country}: {count} artículos<br/>"
            
            story.append(Paragraph(geo_text, styles['Normal']))
        else:
            story.append(Paragraph("No hay datos geográficos disponibles.", styles['Normal']))
        
        # Incluir mapa si existe
        if 'geographic_heatmap' in self.visualizations:
            story.append(Paragraph("<i>Nota: El mapa de calor interactivo está disponible en formato HTML.</i>", styles['Italic']))
        
        story.append(Spacer(1, 20))
        story.append(PageBreak())
        
        # 2. ANÁLISIS DE PALABRAS
        story.append(Paragraph("2. Análisis de Frecuencia de Palabras", subtitle_style))
        
        if 'word_frequency' in self.processed_data:
            word_data = self.processed_data['word_frequency']
            
            words_text = f"""
            <b>Resumen de Palabras:</b><br/>
            • Total de palabras procesadas: {word_data['total_words']:,}<br/>
            • Palabras únicas: {word_data['unique_words']:,}<br/>
            • Abstracts procesados: {word_data['total_abstracts']}<br/>
            • Keywords procesados: {word_data['total_keywords']}<br/><br/>
            
            <b>Top 15 Palabras más Frecuentes:</b><br/>
            """
            
            # Top palabras
            sorted_words = sorted(word_data['all_words'].items(), key=lambda x: x[1], reverse=True)
            for i, (word, count) in enumerate(sorted_words[:15], 1):
                words_text += f"{i}. {word}: {count} ocurrencias<br/>"
            
            story.append(Paragraph(words_text, styles['Normal']))
        else:
            story.append(Paragraph("No hay datos de frecuencia de palabras disponibles.", styles['Normal']))
        
        # Incluir nube de palabras si existe
        if 'wordcloud' in self.visualizations:
            try:
                story.append(Spacer(1, 20))
                story.append(Paragraph("<b>Nube de Palabras:</b>", styles['Normal']))
                story.append(Spacer(1, 10))
                
                img = Image(self.visualizations['wordcloud'], width=7*inch, height=5.25*inch)
                story.append(img)
            except Exception as e:
                story.append(Paragraph(f"<i>Error al incluir nube de palabras: {str(e)}</i>", styles['Italic']))
        
        story.append(PageBreak())
        
        # 3. ANÁLISIS TEMPORAL
        story.append(Paragraph("3. Análisis Temporal", subtitle_style))
        
        if 'temporal' in self.processed_data:
            temporal_data = self.processed_data['temporal']
            
            # Estadísticas temporales
            year_range = temporal_data['year_range']
            temporal_text = f"""
            <b>Resumen Temporal:</b><br/>
            • Años identificados: {temporal_data['total_years']}<br/>
            • Rango temporal: {year_range[0] if year_range[0] else 'N/A'} - {year_range[1] if year_range[1] else 'N/A'}<br/>
            • Revistas identificadas: {temporal_data['total_journals']}<br/><br/>
            
            <b>Distribución por Año:</b><br/>
            """
            
            # Años con más publicaciones
            year_dist = {k: v for k, v in temporal_data['year_distribution'].items() if isinstance(k, int)}
            sorted_years = sorted(year_dist.items(), key=lambda x: x[1], reverse=True)
            for i, (year, count) in enumerate(sorted_years[:10], 1):
                temporal_text += f"{i}. {year}: {count} publicaciones<br/>"
            
            temporal_text += "<br/><b>Top 10 Revistas:</b><br/>"
            
            # Top revistas
            for i, (journal, count) in enumerate(list(temporal_data['journal_distribution'].items())[:10], 1):
                journal_short = journal[:50] + '...' if len(journal) > 50 else journal
                temporal_text += f"{i}. {journal_short}: {count} artículos<br/>"
            
            story.append(Paragraph(temporal_text, styles['Normal']))
        else:
            story.append(Paragraph("No hay datos temporales disponibles.", styles['Normal']))
        
        # Incluir línea temporal si existe
        if 'temporal_timeline' in self.visualizations:
            try:
                story.append(Spacer(1, 20))
                story.append(Paragraph("<b>Análisis Temporal Completo:</b>", styles['Normal']))
                story.append(Spacer(1, 10))
                
                img = Image(self.visualizations['temporal_timeline'], width=7*inch, height=5.25*inch)
                story.append(img)
            except Exception as e:
                story.append(Paragraph(f"<i>Error al incluir línea temporal: {str(e)}</i>", styles['Italic']))
        
        story.append(PageBreak())
        
        # 4. CONCLUSIONES
        story.append(Paragraph("4. Conclusiones del Análisis", subtitle_style))
        
        conclusions_text = f"""
        <b>Resumen Ejecutivo del Análisis Visual:</b><br/><br/>
        
        Este reporte presenta un análisis visual completo de la producción científica basado en {len(self.articles)} artículos académicos.
        Las visualizaciones generadas incluyen:<br/><br/>
        
        • <b>Mapa de Calor Geográfico:</b> Distribución global de autores y sus afiliaciones institucionales<br/>
        • <b>Nube de Palabras Dinámica:</b> Términos más frecuentes en abstracts y keywords<br/>
        • <b>Análisis Temporal:</b> Evolución de publicaciones por año y revista<br/>
        • <b>Exportación PDF:</b> Documentación completa de todos los resultados<br/><br/>
        
        <b>Hallazgos Principales:</b><br/>
        """
        
        # Añadir conclusiones específicas basadas en los datos
        if 'geographic' in self.processed_data:
            geo_data = self.processed_data['geographic']
            if geo_data['distribution']:
                top_country = max(geo_data['distribution'].items(), key=lambda x: x[1])
                conclusions_text += f"• El país con mayor producción científica es <b>{top_country[0]}</b> con {top_country[1]} artículos<br/>"
        
        if 'word_frequency' in self.processed_data:
            word_data = self.processed_data['word_frequency']
            if word_data['all_words']:
                top_word = max(word_data['all_words'].items(), key=lambda x: x[1])
                conclusions_text += f"• El término más frecuente es '<b>{top_word[0]}</b>' con {top_word[1]} ocurrencias<br/>"
        
        if 'temporal' in self.processed_data:
            temporal_data = self.processed_data['temporal']
            if temporal_data['year_distribution']:
                year_counts = {k: v for k, v in temporal_data['year_distribution'].items() if isinstance(k, int)}
                if year_counts:
                    peak_year = max(year_counts.items(), key=lambda x: x[1])
                    conclusions_text += f"• El año con mayor producción fue <b>{peak_year[0]}</b> con {peak_year[1]} publicaciones<br/>"
        
        conclusions_text += f"""<br/>
        <b>Metodología:</b><br/>
        • Procesamiento de texto con NLTK y eliminación de stopwords<br/>
        • Visualización geográfica con Folium y OpenStreetMap<br/>
        • Generación de nubes de palabras con WordCloud<br/>
        • Análisis temporal con Matplotlib y Seaborn<br/>
        • Exportación automática a PDF con ReportLab<br/><br/>
        
        <i>Reporte generado automáticamente el {current_date}</i>
        """
        
        story.append(Paragraph(conclusions_text, styles['Normal']))
        
        # Construir PDF
        try:
            doc.build(story)
            print(f"   ✅ PDF exportado exitosamente: {output_path}")
        except Exception as e:
            print(f"   ❌ Error al generar PDF: {str(e)}")
            # Intentar con un nombre alternativo
            alternative_path = f"visual_analytics_report_simple_{datetime.now().strftime('%H%M%S')}.pdf"
            try:
                doc = SimpleDocTemplate(alternative_path, pagesize=A4)
                doc.build(story)
                output_path = alternative_path
                print(f"   ✅ PDF generado con nombre alternativo: {output_path}")
            except Exception as e2:
                print(f"   ❌ Error crítico al generar PDF: {str(e2)}")
                return None
        
        self.visualizations['pdf_report'] = output_path
        return output_path
    
    def run_complete_analysis(self, save_directory="output"):
        """
        Ejecuta análisis completo con todas las visualizaciones.
        
        Args:
            save_directory (str): Directorio para guardar archivos
            
        Returns:
            dict: Resumen de archivos generados
        """
        print("🚀 Iniciando análisis visual completo...")
        print("="*60)
        
        # Crear directorio si no existe
        os.makedirs(save_directory, exist_ok=True)
        
        results = {
            'status': 'success',
            'files_generated': [],
            'errors': []
        }
        
        try:
            # 1. Análisis geográfico
            print("\n1️⃣ Análisis Geográfico")
            geo_data = self.analyze_geographic_distribution()
            
            # 2. Análisis de palabras
            print("\n2️⃣ Análisis de Palabras")
            word_data = self.analyze_word_frequency()
            
            # 3. Análisis temporal
            print("\n3️⃣ Análisis Temporal")
            temporal_data = self.analyze_temporal_distribution()
            
            # 4. Generar visualizaciones
            print("\n4️⃣ Generando Visualizaciones")
            
            # Mapa geográfico
            try:
                geo_path = os.path.join(save_directory, "geographic_heatmap.html")
                self.generate_geographic_heatmap(geo_path)
                results['files_generated'].append(geo_path)
            except Exception as e:
                results['errors'].append(f"Mapa geográfico: {str(e)}")
            
            # Nube de palabras
            try:
                word_path = os.path.join(save_directory, "wordcloud_analysis.png")
                self.generate_wordcloud(word_path)
                results['files_generated'].append(word_path)
            except Exception as e:
                results['errors'].append(f"Nube de palabras: {str(e)}")
            
            # Línea temporal
            try:
                temporal_path = os.path.join(save_directory, "temporal_timeline.png")
                self.generate_temporal_timeline(temporal_path)
                results['files_generated'].append(temporal_path)
            except Exception as e:
                results['errors'].append(f"Línea temporal: {str(e)}")
            
            # 5. Exportar PDF
            print("\n5️⃣ Exportando PDF")
            try:
                pdf_path = os.path.join(save_directory, "visual_analytics_report.pdf")
                pdf_file = self.export_to_pdf(pdf_path)
                if pdf_file:
                    results['files_generated'].append(pdf_file)
            except Exception as e:
                results['errors'].append(f"Exportación PDF: {str(e)}")
            
            # 6. Guardar datos procesados
            print("\n6️⃣ Guardando Datos Procesados")
            try:
                data_path = os.path.join(save_directory, "processed_data.json")
                with open(data_path, 'w', encoding='utf-8') as f:
                    json.dump(self.processed_data, f, indent=2, ensure_ascii=False, default=str)
                results['files_generated'].append(data_path)
            except Exception as e:
                results['errors'].append(f"Datos procesados: {str(e)}")
            
            print("\n" + "="*60)
            print("✅ ANÁLISIS VISUAL COMPLETO TERMINADO")
            print(f"📁 Archivos generados: {len(results['files_generated'])}")
            
            if results['errors']:
                print(f"⚠️ Errores encontrados: {len(results['errors'])}")
                results['status'] = 'partial'
            
            return results
            
        except Exception as e:
            print(f"\n❌ Error crítico en análisis: {str(e)}")
            results['status'] = 'error'
            results['errors'].append(f"Error crítico: {str(e)}")
            return results


def quick_visual_analysis(articles, save_directory="output"):
    """
    Función de conveniencia para análisis rápido.
    
    Args:
        articles (list): Lista de artículos (objetos Article o diccionarios)
        save_directory (str): Directorio de salida
        
    Returns:
        dict: Resultados del análisis
    """
    analyzer = VisualAnalyticsAnalyzer()
    
    # Convertir objetos Article a diccionarios si es necesario
    processed_articles = []
    for article in articles:
        if hasattr(article, 'to_dict'):
            # Es un objeto Article, convertir a diccionario
            processed_articles.append(article.to_dict())
        elif isinstance(article, dict):
            # Ya es un diccionario
            processed_articles.append(article)
        else:
            # Intentar convertir manualmente
            processed_articles.append({
                'title': getattr(article, 'title', str(article)),
                'abstract': getattr(article, 'abstract', ''),
                'keywords': getattr(article, 'keywords', []),
                'authors': getattr(article, 'authors', []),
                'year': getattr(article, 'year', 'Unknown'),
                'source': getattr(article, 'source', 'Unknown')
            })
    
    analyzer.load_articles(processed_articles)
    return analyzer.run_complete_analysis(save_directory)


if __name__ == "__main__":
    # Ejemplo de uso
    sample_articles = [
        {
            'title': 'Machine Learning Applications in Healthcare',
            'abstract': 'This paper presents machine learning algorithms for healthcare automation.',
            'keywords': 'machine learning, healthcare, automation, artificial intelligence',
            'author': 'Smith, John - MIT, Cambridge, MA, USA',
            'year': 2023,
            'journal': 'Journal of Medical Informatics'
        },
        {
            'title': 'Robotic Process Automation in Finance',
            'abstract': 'Automated systems for financial process optimization using robotics.',
            'keywords': 'robotics, finance, automation, process optimization',
            'author': 'García, María - Universidad Complutense Madrid, Spain',
            'year': 2022,
            'journal': 'Financial Technology Review'
        }
    ]
    
    # Ejecutar análisis de ejemplo
    results = quick_visual_analysis(sample_articles)
    print(f"Análisis completado: {results['status']}")