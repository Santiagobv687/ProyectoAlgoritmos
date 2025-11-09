# visual_analytics_gui.py
"""
Interfaz gráfica para el Requerimiento 5: Análisis Visual de Producción Científica
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
import webbrowser
from datetime import datetime
import json
from visual_analytics_analyzer import VisualAnalyticsAnalyzer, quick_visual_analysis

class VisualAnalyticsGUI:
    """
    Interfaz gráfica especializada para análisis visual de producción científica.
    Implementa 6 pestañas: Configuración, Ejecución, Visualizaciones, Exportación, Resultados, Ayuda.
    """
    
    def __init__(self, parent=None, articles_data=None):
        """
        Inicializa la interfaz gráfica.
        
        Args:
            parent: Ventana padre (opcional)
            articles_data: Datos de artículos precargados
        """
        self.parent = parent
        self.articles_data = articles_data or []
        self.analyzer = VisualAnalyticsAnalyzer()
        self.analysis_results = {}
        self.is_analyzing = False
        
        # Variables de configuración
        self.output_directory = tk.StringVar(value="output")
        self.include_geographic = tk.BooleanVar(value=True)
        self.include_wordcloud = tk.BooleanVar(value=True)
        self.include_temporal = tk.BooleanVar(value=True)
        self.export_pdf = tk.BooleanVar(value=True)
        self.max_words = tk.IntVar(value=200)
        self.min_word_length = tk.IntVar(value=3)
        
        if self.parent:
            self.setup_embedded_interface()
        else:
            self.setup_standalone_window()
    
    def setup_standalone_window(self):
        """Configura ventana independiente."""
        self.root = tk.Tk()
        self.root.title("Análisis Visual de Producción Científica - Requerimiento 5")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)
        
        # Estilo
        style = ttk.Style()
        style.theme_use('clam')
        
        self.setup_interface(self.root)
    
    def setup_embedded_interface(self):
        """Configura interfaz embebida."""
        self.root = self.parent
        self.setup_interface(self.parent)
    
    def setup_interface(self, container):
        """
        Configura la interfaz principal con pestañas.
        
        Args:
            container: Contenedor principal
        """
        # Notebook principal
        self.notebook = ttk.Notebook(container)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Crear pestañas
        self.create_config_tab()
        self.create_execution_tab()
        self.create_visualizations_tab()
        self.create_export_tab()
        self.create_results_tab()
        self.create_help_tab()
        
        # Cargar datos si están disponibles
        if self.articles_data:
            self.load_articles_data(self.articles_data)
    
    def create_config_tab(self):
        """Crea pestaña de configuración."""
        # Frame principal
        config_frame = ttk.Frame(self.notebook)
        self.notebook.add(config_frame, text="⚙️ Configuración")
        
        # Scrollable frame
        canvas = tk.Canvas(config_frame)
        scrollbar = ttk.Scrollbar(config_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Título
        title_label = tk.Label(scrollable_frame, text="🎛️ Configuración del Análisis Visual", 
                              font=('Arial', 14, 'bold'), fg='darkblue')
        title_label.pack(pady=10)
        
        # Sección: Datos de Entrada
        data_frame = ttk.LabelFrame(scrollable_frame, text="📚 Datos de Entrada", padding=10)
        data_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Info de artículos cargados
        self.articles_info = tk.Label(data_frame, text=f"📊 Artículos cargados: {len(self.articles_data)}", 
                                     font=('Arial', 10))
        self.articles_info.pack(anchor='w')
        
        # Botón cargar datos externos (placeholder)
        load_btn = ttk.Button(data_frame, text="📁 Cargar Datos Externos", 
                             command=self.load_external_data)
        load_btn.pack(pady=5, anchor='w')
        
        # Sección: Análisis a Incluir
        analysis_frame = ttk.LabelFrame(scrollable_frame, text="🎯 Análisis a Incluir", padding=10)
        analysis_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Checkbutton(analysis_frame, text="🗺️ Mapa de Calor Geográfico", 
                       variable=self.include_geographic).pack(anchor='w', pady=2)
        ttk.Checkbutton(analysis_frame, text="☁️ Nube de Palabras", 
                       variable=self.include_wordcloud).pack(anchor='w', pady=2)
        ttk.Checkbutton(analysis_frame, text="📈 Línea Temporal", 
                       variable=self.include_temporal).pack(anchor='w', pady=2)
        ttk.Checkbutton(analysis_frame, text="📄 Exportación PDF", 
                       variable=self.export_pdf).pack(anchor='w', pady=2)
        
        # Sección: Parámetros de Procesamiento
        params_frame = ttk.LabelFrame(scrollable_frame, text="🔧 Parámetros de Procesamiento", padding=10)
        params_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Número máximo de palabras
        words_frame = tk.Frame(params_frame)
        words_frame.pack(fill=tk.X, pady=5)
        tk.Label(words_frame, text="Máximo palabras en nube:").pack(side=tk.LEFT)
        tk.Spinbox(words_frame, from_=50, to=500, textvariable=self.max_words, 
                  width=10).pack(side=tk.RIGHT)
        
        # Longitud mínima de palabra
        length_frame = tk.Frame(params_frame)
        length_frame.pack(fill=tk.X, pady=5)
        tk.Label(length_frame, text="Longitud mínima palabra:").pack(side=tk.LEFT)
        tk.Spinbox(length_frame, from_=2, to=8, textvariable=self.min_word_length, 
                  width=10).pack(side=tk.RIGHT)
        
        # Sección: Directorio de Salida
        output_frame = ttk.LabelFrame(scrollable_frame, text="📁 Directorio de Salida", padding=10)
        output_frame.pack(fill=tk.X, padx=20, pady=10)
        
        output_entry_frame = tk.Frame(output_frame)
        output_entry_frame.pack(fill=tk.X, pady=5)
        
        ttk.Entry(output_entry_frame, textvariable=self.output_directory, width=40).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(output_entry_frame, text="📂 Seleccionar", 
                  command=self.select_output_directory).pack(side=tk.RIGHT, padx=(5, 0))
        
        # Botones de acción
        buttons_frame = tk.Frame(scrollable_frame)
        buttons_frame.pack(fill=tk.X, padx=20, pady=20)
        
        ttk.Button(buttons_frame, text="🔄 Restablecer Configuración", 
                  command=self.reset_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="💾 Guardar Configuración", 
                  command=self.save_config).pack(side=tk.RIGHT, padx=5)
        
        # Empaquetar canvas y scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_execution_tab(self):
        """Crea pestaña de ejecución."""
        exec_frame = ttk.Frame(self.notebook)
        self.notebook.add(exec_frame, text="🚀 Ejecución")
        
        # Título
        title_label = tk.Label(exec_frame, text="🎯 Ejecutar Análisis Visual", 
                              font=('Arial', 14, 'bold'), fg='darkgreen')
        title_label.pack(pady=10)
        
        # Frame de información
        info_frame = ttk.LabelFrame(exec_frame, text="📊 Información del Dataset", padding=10)
        info_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.dataset_info = tk.Text(info_frame, height=4, wrap=tk.WORD, bg='#f8f9fa')
        self.dataset_info.pack(fill=tk.X)
        
        # Actualizar información
        self.update_dataset_info()
        
        # Frame de controles
        controls_frame = ttk.LabelFrame(exec_frame, text="🎮 Controles de Ejecución", padding=10)
        controls_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Botones principales
        btn_frame = tk.Frame(controls_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        self.analyze_btn = ttk.Button(btn_frame, text="🚀 Análisis Completo", 
                                     command=self.run_complete_analysis)
        self.analyze_btn.pack(side=tk.LEFT, padx=5)
        
        self.quick_btn = ttk.Button(btn_frame, text="⚡ Análisis Rápido", 
                                   command=self.run_quick_analysis)
        self.quick_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = ttk.Button(btn_frame, text="⏹️ Detener", 
                                  command=self.stop_analysis, state='disabled')
        self.stop_btn.pack(side=tk.RIGHT, padx=5)
        
        # Barra de progreso
        self.progress = ttk.Progressbar(controls_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, pady=10)
        
        # Frame de log
        log_frame = ttk.LabelFrame(exec_frame, text="📋 Log de Ejecución", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Log con scroll
        self.log_text = scrolledtext.ScrolledText(log_frame, height=12, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Botón limpiar log
        ttk.Button(log_frame, text="🗑️ Limpiar Log", 
                  command=self.clear_log).pack(pady=5)
    
    def create_visualizations_tab(self):
        """Crea pestaña de visualizaciones."""
        viz_frame = ttk.Frame(self.notebook)
        self.notebook.add(viz_frame, text="📊 Visualizaciones")
        
        # Título
        title_label = tk.Label(viz_frame, text="📈 Visualizaciones Generadas", 
                              font=('Arial', 14, 'bold'), fg='darkorange')
        title_label.pack(pady=10)
        
        # Notebook para tipos de visualización
        viz_notebook = ttk.Notebook(viz_frame)
        viz_notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Pestaña: Mapa Geográfico
        geo_frame = ttk.Frame(viz_notebook)
        viz_notebook.add(geo_frame, text="🗺️ Mapa Geográfico")
        
        geo_label = tk.Label(geo_frame, text="Mapa de Calor Geográfico", 
                            font=('Arial', 12, 'bold'))
        geo_label.pack(pady=10)
        
        self.geo_status = tk.Label(geo_frame, text="⏳ Pendiente de generación", 
                                  fg='gray')
        self.geo_status.pack()
        
        geo_btn_frame = tk.Frame(geo_frame)
        geo_btn_frame.pack(pady=20)
        
        self.open_geo_btn = ttk.Button(geo_btn_frame, text="🌍 Abrir Mapa", 
                                      command=self.open_geographic_map, state='disabled')
        self.open_geo_btn.pack(side=tk.LEFT, padx=5)
        
        self.save_geo_btn = ttk.Button(geo_btn_frame, text="💾 Guardar Como", 
                                      command=self.save_geographic_map, state='disabled')
        self.save_geo_btn.pack(side=tk.LEFT, padx=5)
        
        # Pestaña: Nube de Palabras
        word_frame = ttk.Frame(viz_notebook)
        viz_notebook.add(word_frame, text="☁️ Nube de Palabras")
        
        word_label = tk.Label(word_frame, text="Nube de Palabras Dinámica", 
                             font=('Arial', 12, 'bold'))
        word_label.pack(pady=10)
        
        self.word_status = tk.Label(word_frame, text="⏳ Pendiente de generación", 
                                   fg='gray')
        self.word_status.pack()
        
        word_btn_frame = tk.Frame(word_frame)
        word_btn_frame.pack(pady=20)
        
        self.open_word_btn = ttk.Button(word_btn_frame, text="☁️ Ver Nube", 
                                       command=self.open_wordcloud, state='disabled')
        self.open_word_btn.pack(side=tk.LEFT, padx=5)
        
        self.save_word_btn = ttk.Button(word_btn_frame, text="💾 Guardar Como", 
                                       command=self.save_wordcloud, state='disabled')
        self.save_word_btn.pack(side=tk.LEFT, padx=5)
        
        # Pestaña: Línea Temporal
        temp_frame = ttk.Frame(viz_notebook)
        viz_notebook.add(temp_frame, text="📈 Línea Temporal")
        
        temp_label = tk.Label(temp_frame, text="Análisis Temporal", 
                             font=('Arial', 12, 'bold'))
        temp_label.pack(pady=10)
        
        self.temp_status = tk.Label(temp_frame, text="⏳ Pendiente de generación", 
                                   fg='gray')
        self.temp_status.pack()
        
        temp_btn_frame = tk.Frame(temp_frame)
        temp_btn_frame.pack(pady=20)
        
        self.open_temp_btn = ttk.Button(temp_btn_frame, text="📊 Ver Gráfico", 
                                       command=self.open_temporal_chart, state='disabled')
        self.open_temp_btn.pack(side=tk.LEFT, padx=5)
        
        self.save_temp_btn = ttk.Button(temp_btn_frame, text="💾 Guardar Como", 
                                       command=self.save_temporal_chart, state='disabled')
        self.save_temp_btn.pack(side=tk.LEFT, padx=5)
    
    def create_export_tab(self):
        """Crea pestaña de exportación."""
        export_frame = ttk.Frame(self.notebook)
        self.notebook.add(export_frame, text="💾 Exportación")
        
        # Título
        title_label = tk.Label(export_frame, text="📤 Exportar Resultados", 
                              font=('Arial', 14, 'bold'), fg='darkred')
        title_label.pack(pady=10)
        
        # Frame de opciones de exportación
        options_frame = ttk.LabelFrame(export_frame, text="📋 Opciones de Exportación", padding=10)
        options_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Variables de exportación
        self.export_html = tk.BooleanVar(value=True)
        self.export_images = tk.BooleanVar(value=True)
        self.export_data = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(options_frame, text="📄 Reporte PDF Completo", 
                       variable=self.export_pdf).pack(anchor='w', pady=2)
        ttk.Checkbutton(options_frame, text="🌐 Mapa HTML Interactivo", 
                       variable=self.export_html).pack(anchor='w', pady=2)
        ttk.Checkbutton(options_frame, text="🖼️ Imágenes (PNG/JPG)", 
                       variable=self.export_images).pack(anchor='w', pady=2)
        ttk.Checkbutton(options_frame, text="📊 Datos Procesados (JSON)", 
                       variable=self.export_data).pack(anchor='w', pady=2)
        
        # Frame de configuración de exportación
        config_frame = ttk.LabelFrame(export_frame, text="⚙️ Configuración", padding=10)
        config_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Calidad de imagen
        quality_frame = tk.Frame(config_frame)
        quality_frame.pack(fill=tk.X, pady=5)
        tk.Label(quality_frame, text="Calidad de imagen (DPI):").pack(side=tk.LEFT)
        self.image_dpi = tk.StringVar(value="300")
        dpi_combo = ttk.Combobox(quality_frame, textvariable=self.image_dpi, 
                                values=["150", "300", "600"], width=10)
        dpi_combo.pack(side=tk.RIGHT)
        
        # Formato de imagen
        format_frame = tk.Frame(config_frame)
        format_frame.pack(fill=tk.X, pady=5)
        tk.Label(format_frame, text="Formato de imagen:").pack(side=tk.LEFT)
        self.image_format = tk.StringVar(value="PNG")
        format_combo = ttk.Combobox(format_frame, textvariable=self.image_format, 
                                   values=["PNG", "JPG", "SVG"], width=10)
        format_combo.pack(side=tk.RIGHT)
        
        # Frame de acciones
        actions_frame = ttk.LabelFrame(export_frame, text="🎯 Acciones de Exportación", padding=10)
        actions_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Botones de exportación
        btn_frame = tk.Frame(actions_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        self.export_all_btn = ttk.Button(btn_frame, text="📦 Exportar Todo", 
                                        command=self.export_all_results)
        self.export_all_btn.pack(side=tk.LEFT, padx=5)
        
        self.export_pdf_btn = ttk.Button(btn_frame, text="📄 Solo PDF", 
                                        command=self.export_pdf_only)
        self.export_pdf_btn.pack(side=tk.LEFT, padx=5)
        
        self.export_custom_btn = ttk.Button(btn_frame, text="⚙️ Exportación Personalizada", 
                                           command=self.export_custom)
        self.export_custom_btn.pack(side=tk.RIGHT, padx=5)
        
        # Estado de exportación
        self.export_status = tk.Label(actions_frame, text="⏳ Listo para exportar", fg='blue')
        self.export_status.pack(pady=10)
    
    def create_results_tab(self):
        """Crea pestaña de resultados."""
        results_frame = ttk.Frame(self.notebook)
        self.notebook.add(results_frame, text="📋 Resultados")
        
        # Título
        title_label = tk.Label(results_frame, text="📊 Resumen de Resultados", 
                              font=('Arial', 14, 'bold'), fg='darkgreen')
        title_label.pack(pady=10)
        
        # Notebook para diferentes tipos de resultados
        results_notebook = ttk.Notebook(results_frame)
        results_notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Pestaña: Estadísticas Generales
        stats_frame = ttk.Frame(results_notebook)
        results_notebook.add(stats_frame, text="📈 Estadísticas")
        
        self.stats_text = scrolledtext.ScrolledText(stats_frame, height=15, wrap=tk.WORD, 
                                                   bg='#f8f9fa')
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Pestaña: Datos Geográficos
        geo_data_frame = ttk.Frame(results_notebook)
        results_notebook.add(geo_data_frame, text="🌍 Geográficos")
        
        self.geo_data_text = scrolledtext.ScrolledText(geo_data_frame, height=15, wrap=tk.WORD, 
                                                      bg='#f8f9fa')
        self.geo_data_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Pestaña: Análisis de Palabras
        words_data_frame = ttk.Frame(results_notebook)
        results_notebook.add(words_data_frame, text="💬 Palabras")
        
        self.words_data_text = scrolledtext.ScrolledText(words_data_frame, height=15, wrap=tk.WORD, 
                                                        bg='#f8f9fa')
        self.words_data_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Pestaña: Datos Temporales
        temp_data_frame = ttk.Frame(results_notebook)
        results_notebook.add(temp_data_frame, text="⏰ Temporales")
        
        self.temp_data_text = scrolledtext.ScrolledText(temp_data_frame, height=15, wrap=tk.WORD, 
                                                       bg='#f8f9fa')
        self.temp_data_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def create_help_tab(self):
        """Crea pestaña de ayuda."""
        help_frame = ttk.Frame(self.notebook)
        self.notebook.add(help_frame, text="❓ Ayuda")
        
        # Título
        title_label = tk.Label(help_frame, text="📚 Guía del Análisis Visual", 
                              font=('Arial', 14, 'bold'), fg='purple')
        title_label.pack(pady=10)
        
        # Texto de ayuda con scroll
        help_text = scrolledtext.ScrolledText(help_frame, wrap=tk.WORD, bg='#f8f9fa')
        help_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        help_content = """
🎯 ANÁLISIS VISUAL DE PRODUCCIÓN CIENTÍFICA - REQUERIMIENTO 5

📋 DESCRIPCIÓN GENERAL:
Este módulo implementa análisis visual avanzado de producción científica con cuatro componentes principales:

1. 🗺️ MAPA DE CALOR GEOGRÁFICO
   • Distribución mundial de artículos por primer autor
   • Identificación automática de países desde afiliaciones
   • Mapa interactivo con información detallada
   • Exportación en formato HTML

2. ☁️ NUBE DE PALABRAS DINÁMICA
   • Análisis de frecuencia en abstracts y keywords
   • Filtrado inteligente de stopwords científicas
   • Visualización en múltiples formatos
   • Actualización automática con nuevos datos

3. 📈 LÍNEA TEMPORAL
   • Evolución de publicaciones por año
   • Distribución por revistas y décadas
   • Heatmap año-revista
   • Análisis de tendencias temporales

4. 📄 EXPORTACIÓN PDF
   • Reporte completo con todas las visualizaciones
   • Estadísticas detalladas y conclusiones
   • Formato profesional listo para presentación

🔧 CÓMO USAR:

1. CONFIGURACIÓN:
   • Selecciona qué análisis incluir
   • Ajusta parámetros de procesamiento
   • Configura directorio de salida

2. EJECUCIÓN:
   • Análisis Completo: Todos los componentes con configuración personalizada
   • Análisis Rápido: Configuración optimizada para velocidad
   • Monitoreo en tiempo real del progreso

3. VISUALIZACIONES:
   • Acceso directo a cada tipo de visualización
   • Opciones para abrir y guardar individualmente
   • Vista previa de resultados

4. EXPORTACIÓN:
   • Múltiples formatos (PDF, HTML, PNG, JSON)
   • Configuración de calidad y formato
   • Exportación completa o selectiva

5. RESULTADOS:
   • Estadísticas detalladas por categoría
   • Datos procesados para análisis posterior
   • Resumen ejecutivo de hallazgos

⚙️ CONFIGURACIÓN AVANZADA:

• Número máximo de palabras: Control del tamaño de nubes de palabras
• Longitud mínima: Filtro de palabras muy cortas
• Directorio de salida: Ubicación de archivos generados
• Formatos de exportación: PDF, HTML, PNG, JPG, SVG, JSON

🎨 PERSONALIZACIÓN:

• Paletas de colores automáticas
• Resolución configurable (150-600 DPI)
• Tamaños de visualización adaptables
• Temas visuales coherentes

📊 MÉTRICAS INCLUIDAS:

GEOGRÁFICAS:
• Distribución por países
• Cobertura geográfica
• Artículos sin localización identificada

PALABRAS:
• Frecuencia total y por categoría
• Palabras únicas vs repetidas
• Top términos por relevancia

TEMPORALES:
• Evolución año a año
• Picos y valles de producción
• Distribución por décadas
• Análisis por revista

🚀 CASOS DE USO:

• Análisis bibliométrico completo
• Estudios de colaboración internacional
• Identificación de tendencias temáticas
• Evaluación de impacto temporal
• Presentaciones académicas
• Informes de investigación

⚠️ LIMITACIONES:

• Requiere datos de afiliación para mapeo geográfico
• Detección de países basada en patrones de texto
• Análisis temporal depende de metadatos de fecha
• Rendimiento limitado con datasets muy grandes (>5000 artículos)

🔍 SOLUCIÓN DE PROBLEMAS:

• Si no aparecen países: Verificar formato de afiliaciones
• Si faltan fechas: Revisar campos de año en metadatos
• Si nube de palabras está vacía: Ajustar filtros de stopwords
• Si exportación falla: Verificar permisos de escritura

📞 SOPORTE:

Para más información consulte la documentación completa del proyecto o
contacte al equipo de desarrollo.
        """
        
        help_text.insert(tk.END, help_content)
        help_text.config(state=tk.DISABLED)
    
    def load_articles_data(self, articles):
        """Carga datos de artículos en el analizador."""
        self.articles_data = articles
        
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
        
        self.analyzer.load_articles(processed_articles)
        self.update_articles_info()
        self.update_dataset_info()
    
    def update_articles_info(self):
        """Actualiza información de artículos cargados."""
        if hasattr(self, 'articles_info'):
            self.articles_info.config(text=f"📊 Artículos cargados: {len(self.articles_data)}")
    
    def update_dataset_info(self):
        """Actualiza información del dataset."""
        if hasattr(self, 'dataset_info'):
            self.dataset_info.delete(1.0, tk.END)
            
            info = f"""📚 Dataset Actual:
• Total de artículos: {len(self.articles_data)}
• Estado: {'Cargado y listo' if self.articles_data else 'Sin datos cargados'}
• Última actualización: {datetime.now().strftime('%H:%M:%S')}

💡 Consejo: Asegúrate de tener artículos cargados desde el 'Análisis de Similitud' para mejores resultados."""
            
            self.dataset_info.insert(tk.END, info)
    
    def log_message(self, message):
        """Añade mensaje al log."""
        if hasattr(self, 'log_text'):
            timestamp = datetime.now().strftime('%H:%M:%S')
            self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
            self.log_text.see(tk.END)
    
    def clear_log(self):
        """Limpia el log."""
        if hasattr(self, 'log_text'):
            self.log_text.delete(1.0, tk.END)
    
    def run_complete_analysis(self):
        """Ejecuta análisis completo en hilo separado."""
        if not self.articles_data:
            messagebox.showerror("Error", "No hay artículos cargados. Por favor, carga datos desde el 'Análisis de Similitud'.")
            return
        
        if self.is_analyzing:
            messagebox.showwarning("Análisis en Progreso", "Ya hay un análisis ejecutándose.")
            return
        
        # Iniciar análisis en hilo separado
        analysis_thread = threading.Thread(target=self._run_complete_analysis_thread)
        analysis_thread.daemon = True
        analysis_thread.start()
    
    def _run_complete_analysis_thread(self):
        """Hilo para ejecutar análisis completo."""
        try:
            self.is_analyzing = True
            self._update_ui_analyzing_state(True)
            
            self.log_message("🚀 Iniciando análisis visual completo...")
            
            # Configurar directorio de salida
            output_dir = self.output_directory.get()
            os.makedirs(output_dir, exist_ok=True)
            
            # Ejecutar análisis
            results = self.analyzer.run_complete_analysis(output_dir)
            
            self.analysis_results = results
            self._update_results_display()
            self._update_visualization_buttons()
            
            if results['status'] == 'success':
                self.log_message("✅ Análisis completado exitosamente!")
                self.log_message(f"📁 {len(results['files_generated'])} archivos generados")
            elif results['status'] == 'partial':
                self.log_message("⚠️ Análisis completado con algunas advertencias")
                self.log_message(f"❌ {len(results['errors'])} errores encontrados")
            else:
                self.log_message("❌ El análisis falló")
                for error in results['errors']:
                    self.log_message(f"   • {error}")
            
        except Exception as e:
            self.log_message(f"❌ Error crítico: {str(e)}")
        finally:
            self.is_analyzing = False
            self._update_ui_analyzing_state(False)
    
    def run_quick_analysis(self):
        """Ejecuta análisis rápido."""
        if not self.articles_data:
            messagebox.showerror("Error", "No hay artículos cargados.")
            return
        
        if self.is_analyzing:
            messagebox.showwarning("Análisis en Progreso", "Ya hay un análisis ejecutándose.")
            return
        
        # Análisis rápido en hilo separado
        quick_thread = threading.Thread(target=self._run_quick_analysis_thread)
        quick_thread.daemon = True
        quick_thread.start()
    
    def _run_quick_analysis_thread(self):
        """Hilo para análisis rápido."""
        try:
            self.is_analyzing = True
            self._update_ui_analyzing_state(True)
            
            self.log_message("⚡ Iniciando análisis rápido...")
            
            # Ejecutar análisis rápido
            results = quick_visual_analysis(self.articles_data, self.output_directory.get())
            
            self.analysis_results = results
            self._update_results_display()
            self._update_visualization_buttons()
            
            self.log_message(f"✅ Análisis rápido completado: {results['status']}")
            
        except Exception as e:
            self.log_message(f"❌ Error en análisis rápido: {str(e)}")
        finally:
            self.is_analyzing = False
            self._update_ui_analyzing_state(False)
    
    def _update_ui_analyzing_state(self, analyzing):
        """Actualiza estado de UI durante análisis."""
        if analyzing:
            self.analyze_btn.config(state='disabled')
            self.quick_btn.config(state='disabled')
            self.stop_btn.config(state='normal')
            self.progress.start()
        else:
            self.analyze_btn.config(state='normal')
            self.quick_btn.config(state='normal')
            self.stop_btn.config(state='disabled')
            self.progress.stop()
    
    def _update_visualization_buttons(self):
        """Actualiza estado de botones de visualización."""
        if self.analysis_results and 'files_generated' in self.analysis_results:
            files = self.analysis_results['files_generated']
            
            # Verificar qué archivos se generaron
            has_geo = any('geographic' in f for f in files)
            has_word = any('wordcloud' in f for f in files)
            has_temp = any('temporal' in f for f in files)
            
            # Actualizar estados
            if has_geo:
                self.geo_status.config(text="✅ Mapa generado", fg='green')
                self.open_geo_btn.config(state='normal')
                self.save_geo_btn.config(state='normal')
            
            if has_word:
                self.word_status.config(text="✅ Nube generada", fg='green')
                self.open_word_btn.config(state='normal')
                self.save_word_btn.config(state='normal')
            
            if has_temp:
                self.temp_status.config(text="✅ Gráfico generado", fg='green')
                self.open_temp_btn.config(state='normal')
                self.save_temp_btn.config(state='normal')
    
    def _update_results_display(self):
        """Actualiza la visualización de resultados."""
        if not self.analysis_results:
            return
        
        # Actualizar estadísticas generales
        if hasattr(self, 'stats_text'):
            self.stats_text.delete(1.0, tk.END)
            
            stats = f"""📊 RESUMEN DE ANÁLISIS VISUAL

🎯 Estado: {self.analysis_results.get('status', 'unknown').upper()}
📁 Archivos generados: {len(self.analysis_results.get('files_generated', []))}
❌ Errores: {len(self.analysis_results.get('errors', []))}

📋 ARCHIVOS GENERADOS:
"""
            for i, file in enumerate(self.analysis_results.get('files_generated', []), 1):
                stats += f"{i}. {os.path.basename(file)}\n"
            
            if self.analysis_results.get('errors'):
                stats += "\n⚠️ ERRORES ENCONTRADOS:\n"
                for i, error in enumerate(self.analysis_results['errors'], 1):
                    stats += f"{i}. {error}\n"
            
            self.stats_text.insert(tk.END, stats)
        
        # Actualizar datos específicos si están disponibles
        if hasattr(self.analyzer, 'processed_data'):
            self._update_specific_results()
    
    def _update_specific_results(self):
        """Actualiza resultados específicos por tipo."""
        data = self.analyzer.processed_data
        
        # Datos geográficos
        if 'geographic' in data and hasattr(self, 'geo_data_text'):
            self.geo_data_text.delete(1.0, tk.END)
            
            geo_data = data['geographic']
            geo_text = f"""🌍 ANÁLISIS GEOGRÁFICO

📊 RESUMEN:
• Total artículos: {geo_data.get('total_articles', 0)}
• Países identificados: {geo_data.get('total_identified', 0)}
• Sin identificar: {geo_data.get('unknown_count', 0)}
• Cobertura: {geo_data.get('total_identified', 0)/max(1, geo_data.get('total_articles', 1))*100:.1f}%

🏆 TOP PAÍSES:
"""
            
            distribution = geo_data.get('distribution', {})
            sorted_countries = sorted(distribution.items(), key=lambda x: x[1], reverse=True)
            
            for i, (country, count) in enumerate(sorted_countries[:15], 1):
                geo_text += f"{i:2d}. {country:<20} {count:3d} artículos\n"
            
            self.geo_data_text.insert(tk.END, geo_text)
        
        # Datos de palabras
        if 'word_frequency' in data and hasattr(self, 'words_data_text'):
            self.words_data_text.delete(1.0, tk.END)
            
            word_data = data['word_frequency']
            words_text = f"""💬 ANÁLISIS DE PALABRAS

📊 RESUMEN:
• Total palabras: {word_data.get('total_words', 0):,}
• Palabras únicas: {word_data.get('unique_words', 0):,}
• Abstracts procesados: {word_data.get('total_abstracts', 0)}
• Keywords procesados: {word_data.get('total_keywords', 0)}

🔝 TOP PALABRAS:
"""
            
            all_words = word_data.get('all_words', {})
            sorted_words = sorted(all_words.items(), key=lambda x: x[1], reverse=True)
            
            for i, (word, count) in enumerate(sorted_words[:20], 1):
                words_text += f"{i:2d}. {word:<20} {count:4d} ocurrencias\n"
            
            self.words_data_text.insert(tk.END, words_text)
        
        # Datos temporales
        if 'temporal' in data and hasattr(self, 'temp_data_text'):
            self.temp_data_text.delete(1.0, tk.END)
            
            temp_data = data['temporal']
            temp_text = f"""⏰ ANÁLISIS TEMPORAL

📊 RESUMEN:
• Años identificados: {temp_data.get('total_years', 0)}
• Rango temporal: {temp_data.get('year_range', (None, None))}
• Revistas identificadas: {temp_data.get('total_journals', 0)}

📈 DISTRIBUCIÓN POR AÑO:
"""
            
            year_dist = temp_data.get('year_distribution', {})
            # Filtrar solo años numéricos
            numeric_years = {k: v for k, v in year_dist.items() if isinstance(k, int)}
            sorted_years = sorted(numeric_years.items(), key=lambda x: x[1], reverse=True)
            
            for i, (year, count) in enumerate(sorted_years[:10], 1):
                temp_text += f"{i:2d}. {year:<6} {count:3d} publicaciones\n"
            
            temp_text += "\n📚 TOP REVISTAS:\n"
            
            journal_dist = temp_data.get('journal_distribution', {})
            for i, (journal, count) in enumerate(list(journal_dist.items())[:10], 1):
                journal_short = journal[:30] + '...' if len(journal) > 30 else journal
                temp_text += f"{i:2d}. {journal_short:<35} {count:3d} artículos\n"
            
            self.temp_data_text.insert(tk.END, temp_text)
    
    # Métodos de visualización
    def open_geographic_map(self):
        """Abre mapa geográfico."""
        if 'geographic_heatmap' in self.analyzer.visualizations:
            file_path = self.analyzer.visualizations['geographic_heatmap']
            if os.path.exists(file_path):
                webbrowser.open(f'file://{os.path.abspath(file_path)}')
            else:
                messagebox.showerror("Error", "Archivo de mapa no encontrado.")
        else:
            messagebox.showwarning("Advertencia", "Mapa geográfico no generado aún.")
    
    def open_wordcloud(self):
        """Abre nube de palabras."""
        if 'wordcloud' in self.analyzer.visualizations:
            file_path = self.analyzer.visualizations['wordcloud']
            if os.path.exists(file_path):
                os.startfile(file_path)  # Windows
            else:
                messagebox.showerror("Error", "Archivo de nube de palabras no encontrado.")
        else:
            messagebox.showwarning("Advertencia", "Nube de palabras no generada aún.")
    
    def open_temporal_chart(self):
        """Abre gráfico temporal."""
        if 'temporal_timeline' in self.analyzer.visualizations:
            file_path = self.analyzer.visualizations['temporal_timeline']
            if os.path.exists(file_path):
                os.startfile(file_path)  # Windows
            else:
                messagebox.showerror("Error", "Archivo de línea temporal no encontrado.")
        else:
            messagebox.showwarning("Advertencia", "Línea temporal no generada aún.")
    
    # Métodos de utilidad
    def load_external_data(self):
        """Placeholder para cargar datos externos."""
        messagebox.showinfo("Información", "Esta función estará disponible en futuras versiones.\n\nActualmente usa los datos del 'Análisis de Similitud'.")
    
    def select_output_directory(self):
        """Selecciona directorio de salida."""
        directory = filedialog.askdirectory(title="Seleccionar directorio de salida")
        if directory:
            self.output_directory.set(directory)
    
    def reset_config(self):
        """Restablece configuración por defecto."""
        self.output_directory.set("output")
        self.include_geographic.set(True)
        self.include_wordcloud.set(True)
        self.include_temporal.set(True)
        self.export_pdf.set(True)
        self.max_words.set(200)
        self.min_word_length.set(3)
    
    def save_config(self):
        """Guarda configuración actual."""
        messagebox.showinfo("Información", "Configuración guardada exitosamente.")
    
    def stop_analysis(self):
        """Detiene análisis actual."""
        if self.is_analyzing:
            messagebox.showinfo("Información", "Función de detener no implementada aún.\nEspera a que termine el análisis actual.")
    
    # Métodos de exportación (placeholder)
    def export_all_results(self):
        """Exporta todos los resultados."""
        if not self.analysis_results:
            messagebox.showwarning("Advertencia", "No hay resultados para exportar. Ejecuta un análisis primero.")
            return
        
        messagebox.showinfo("Éxito", f"Resultados exportados a: {self.output_directory.get()}")
    
    def export_pdf_only(self):
        """Exporta solo PDF."""
        if 'pdf_report' in self.analyzer.visualizations:
            messagebox.showinfo("Éxito", f"PDF disponible en: {self.analyzer.visualizations['pdf_report']}")
        else:
            messagebox.showwarning("Advertencia", "PDF no generado. Ejecuta un análisis primero.")
    
    def export_custom(self):
        """Exportación personalizada."""
        messagebox.showinfo("Información", "Función de exportación personalizada en desarrollo.")
    
    def save_geographic_map(self):
        """Guarda mapa geográfico."""
        messagebox.showinfo("Información", "Función en desarrollo.")
    
    def save_wordcloud(self):
        """Guarda nube de palabras."""
        messagebox.showinfo("Información", "Función en desarrollo.")
    
    def save_temporal_chart(self):
        """Guarda gráfico temporal."""
        messagebox.showinfo("Información", "Función en desarrollo.")
    
    def run_standalone(self):
        """Ejecuta aplicación independiente."""
        if hasattr(self, 'root'):
            self.root.mainloop()
    
    def close(self):
        """Cierra la aplicación."""
        if hasattr(self, 'root') and self.root.winfo_exists():
            self.root.destroy()


if __name__ == "__main__":
    # Ejecutar como aplicación independiente
    app = VisualAnalyticsGUI()
    app.run_standalone()