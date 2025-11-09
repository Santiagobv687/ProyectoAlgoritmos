# main_gui.py - Interfaz Gráfica Principal del Proyecto
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import threading
import os
from datetime import datetime
import json
from dotenv import load_dotenv, set_key

# Importar módulos del proyecto
from download_science import science_test_debug
from download_sage import scrape_sage
from unifier import unificar
from similarity_ui import SimilarityUI

# Cargar variables de entorno
load_dotenv()

class ProyectoAlgoritmosGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎓 Sistema de Análisis de Artículos Académicos")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Variables de estado
        self.downloading = False
        self.unifying = False
        
        # Configurar estilo
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Crear interfaz
        self.create_interface()
        
        # Verificar configuración inicial
        self.check_initial_setup()
    
    def create_interface(self):
        """Crea la interfaz principal con pestañas"""
        
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Título principal
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill='x', pady=(0, 10))
        
        title_label = tk.Label(
            title_frame,
            text="🎓 Sistema de Análisis de Artículos Académicos",
            font=('Arial', 18, 'bold'),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Automatización de Descarga y Análisis de Similitud Textual",
            font=('Arial', 12),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        subtitle_label.pack()
        
        # Crear notebook para pestañas
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True)
        
        # Crear pestañas
        self.create_config_tab()
        self.create_download_tab()
        self.create_unify_tab()
        self.create_analysis_tab()
        self.create_categorical_tab()
        self.create_hierarchical_tab()  # Nueva pestaña para Requerimiento 4
        self.create_visual_analytics_tab()  # Nueva pestaña para Requerimiento 5
        self.create_results_tab()
    
    def create_config_tab(self):
        """Pestaña de configuración"""
        self.config_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.config_frame, text="⚙️ Configuración")
        
        # Frame de credenciales
        cred_frame = ttk.LabelFrame(self.config_frame, text="Credenciales de Acceso", padding=10)
        cred_frame.pack(fill='x', padx=20, pady=10)
        
        # Campo Email
        ttk.Label(cred_frame, text="Email:").grid(row=0, column=0, sticky='w', pady=5)
        self.email_var = tk.StringVar(value=os.getenv('EMAIL', ''))
        self.email_entry = ttk.Entry(cred_frame, textvariable=self.email_var, width=40)
        self.email_entry.grid(row=0, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Campo Password
        ttk.Label(cred_frame, text="Password:").grid(row=1, column=0, sticky='w', pady=5)
        self.password_var = tk.StringVar(value=os.getenv('PASSWORD', ''))
        self.password_entry = ttk.Entry(cred_frame, textvariable=self.password_var, show='*', width=40)
        self.password_entry.grid(row=1, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Botón guardar credenciales
        save_cred_btn = ttk.Button(
            cred_frame,
            text="💾 Guardar Credenciales",
            command=self.save_credentials
        )
        save_cred_btn.grid(row=2, column=1, sticky='e', pady=10)
        
        cred_frame.columnconfigure(1, weight=1)
        
        # Frame de estado del sistema
        status_frame = ttk.LabelFrame(self.config_frame, text="Estado del Sistema", padding=10)
        status_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Área de estado
        self.status_text = scrolledtext.ScrolledText(
            status_frame,
            height=15,
            font=('Consolas', 10)
        )
        self.status_text.pack(fill='both', expand=True)
        
        # Botones de verificación
        verify_frame = ttk.Frame(status_frame)
        verify_frame.pack(fill='x', pady=(10, 0))
        
        ttk.Button(
            verify_frame,
            text="🔍 Verificar Dependencias",
            command=self.verify_dependencies
        ).pack(side='left', padx=(0, 5))
        
        ttk.Button(
            verify_frame,
            text="📁 Verificar Estructura",
            command=self.verify_structure
        ).pack(side='left', padx=5)
        
        ttk.Button(
            verify_frame,
            text="🧹 Limpiar Log",
            command=lambda: self.status_text.delete(1.0, tk.END)
        ).pack(side='right')
    
    def create_download_tab(self):
        """Pestaña de descarga automática"""
        self.download_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.download_frame, text="📥 Descarga Automática")
        
        # Frame de control
        control_frame = ttk.LabelFrame(self.download_frame, text="Control de Descarga", padding=10)
        control_frame.pack(fill='x', padx=20, pady=10)
        
        # Botones de descarga individual
        buttons_frame = ttk.Frame(control_frame)
        buttons_frame.pack(fill='x')
        
        self.science_btn = ttk.Button(
            buttons_frame,
            text="🔬 Descargar ScienceDirect",
            command=self.download_science_direct,
            state='normal'
        )
        self.science_btn.pack(side='left', padx=(0, 10))
        
        self.sage_btn = ttk.Button(
            buttons_frame,
            text="📚 Descargar SAGE Journals",
            command=self.download_sage,
            state='normal'
        )
        self.sage_btn.pack(side='left', padx=10)
        
        self.auto_btn = ttk.Button(
            buttons_frame,
            text="🚀 Descarga Automática Completa",
            command=self.download_all,
            state='normal'
        )
        self.auto_btn.pack(side='right')
        
        # Barra de progreso
        progress_frame = ttk.Frame(control_frame)
        progress_frame.pack(fill='x', pady=(10, 0))
        
        ttk.Label(progress_frame, text="Progreso:").pack(anchor='w')
        self.progress_var = tk.StringVar(value="Listo para iniciar")
        ttk.Label(progress_frame, textvariable=self.progress_var).pack(anchor='w')
        
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            mode='indeterminate'
        )
        self.progress_bar.pack(fill='x', pady=5)
        
        # Log de descarga
        log_frame = ttk.LabelFrame(self.download_frame, text="Log de Descarga", padding=10)
        log_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.download_log = scrolledtext.ScrolledText(
            log_frame,
            height=20,
            font=('Consolas', 10)
        )
        self.download_log.pack(fill='both', expand=True)
    
    def create_unify_tab(self):
        """Pestaña de unificación"""
        self.unify_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.unify_frame, text="🔗 Unificación")
        
        # Frame de archivos
        files_frame = ttk.LabelFrame(self.unify_frame, text="Archivos Disponibles", padding=10)
        files_frame.pack(fill='x', padx=20, pady=10)
        
        # Lista de archivos
        self.files_listbox = tk.Listbox(files_frame, height=6)
        self.files_listbox.pack(fill='x', pady=5)
        
        # Botones de control
        unify_control_frame = ttk.Frame(files_frame)
        unify_control_frame.pack(fill='x', pady=(10, 0))
        
        ttk.Button(
            unify_control_frame,
            text="🔄 Actualizar Lista",
            command=self.update_files_list
        ).pack(side='left')
        
        self.unify_btn = ttk.Button(
            unify_control_frame,
            text="🔗 Ejecutar Unificación",
            command=self.run_unification
        )
        self.unify_btn.pack(side='right')
        
        # Log de unificación
        unify_log_frame = ttk.LabelFrame(self.unify_frame, text="Log de Unificación", padding=10)
        unify_log_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.unify_log = scrolledtext.ScrolledText(
            unify_log_frame,
            height=15,
            font=('Consolas', 10)
        )
        self.unify_log.pack(fill='both', expand=True)
        
        # Estadísticas
        stats_frame = ttk.LabelFrame(self.unify_frame, text="Estadísticas", padding=10)
        stats_frame.pack(fill='x', padx=20, pady=(0, 10))
        
        self.stats_label = tk.Label(
            stats_frame,
            text="Ejecuta la unificación para ver estadísticas",
            font=('Arial', 10),
            bg='white',
            relief='sunken',
            padx=10,
            pady=10
        )
        self.stats_label.pack(fill='x')
    
    def create_analysis_tab(self):
        """Pestaña de análisis de similitud"""
        self.analysis_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.analysis_frame, text="📊 Análisis de Similitud")
        
        # Frame de configuración del análisis
        config_analysis_frame = ttk.LabelFrame(self.analysis_frame, text="Configuración del Análisis", padding=10)
        config_analysis_frame.pack(fill='x', padx=20, pady=10)
        
        # Selección de archivo
        file_select_frame = ttk.Frame(config_analysis_frame)
        file_select_frame.pack(fill='x', pady=5)
        
        ttk.Label(file_select_frame, text="Archivo BibTeX:").pack(side='left')
        self.bib_file_var = tk.StringVar(value="output/unified_cleaned.bib")
        ttk.Entry(file_select_frame, textvariable=self.bib_file_var, width=50).pack(side='left', padx=(10, 5))
        ttk.Button(
            file_select_frame,
            text="📁 Seleccionar",
            command=self.select_bib_file
        ).pack(side='left')
        
        # Botones de análisis
        analysis_buttons_frame = ttk.Frame(config_analysis_frame)
        analysis_buttons_frame.pack(fill='x', pady=(10, 0))
        
        ttk.Button(
            analysis_buttons_frame,
            text="📖 Cargar Artículos",
            command=self.load_articles
        ).pack(side='left', padx=(0, 10))
        
        ttk.Button(
            analysis_buttons_frame,
            text="📊 Análisis Completo (GUI)",
            command=self.run_similarity_gui
        ).pack(side='left', padx=10)
        
        ttk.Button(
            analysis_buttons_frame,
            text="🤖 Análisis Automático",
            command=self.run_similarity_auto
        ).pack(side='right')
        
        # Lista de artículos
        articles_frame = ttk.LabelFrame(self.analysis_frame, text="Artículos Cargados", padding=10)
        articles_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Treeview para artículos
        self.articles_tree = ttk.Treeview(
            articles_frame,
            columns=('Título', 'Autores', 'Año', 'Fuente'),
            show='tree headings',
            height=10
        )
        
        # Configurar columnas
        self.articles_tree.heading('#0', text='ID')
        self.articles_tree.heading('Título', text='Título')
        self.articles_tree.heading('Autores', text='Autores')
        self.articles_tree.heading('Año', text='Año')
        self.articles_tree.heading('Fuente', text='Fuente')
        
        self.articles_tree.column('#0', width=50)
        self.articles_tree.column('Título', width=300)
        self.articles_tree.column('Autores', width=200)
        self.articles_tree.column('Año', width=80)
        self.articles_tree.column('Fuente', width=150)
        
        # Scrollbar para treeview
        articles_scrollbar = ttk.Scrollbar(articles_frame, orient='vertical', command=self.articles_tree.yview)
        self.articles_tree.configure(yscrollcommand=articles_scrollbar.set)
        
        self.articles_tree.pack(side='left', fill='both', expand=True)
        articles_scrollbar.pack(side='right', fill='y')
    
    def create_categorical_tab(self):
        """Pestaña de análisis categorial (Requerimiento 3)"""
        self.categorical_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.categorical_frame, text="🧠 Análisis Categorial")
        
        # Frame de información del requerimiento
        req_info_frame = ttk.LabelFrame(self.categorical_frame, text="Requerimiento 3 - Análisis Categorial", padding=10)
        req_info_frame.pack(fill='x', padx=20, pady=10)
        
        req_description = """📋 DESCRIPCIÓN:
Análisis de frecuencia de palabras asociadas a la categoría "Concepts of Generative AI in Education" 
en los abstracts de artículos académicos. Incluye descubrimiento automático de nuevas palabras 
relacionadas y evaluación de precisión."""
        
        req_label = tk.Label(
            req_info_frame,
            text=req_description,
            font=('Arial', 10),
            justify='left',
            wraplength=800,
            bg='#e8f4fd',
            padx=10,
            pady=10
        )
        req_label.pack(fill='x')
        
        # Frame de palabras semilla
        seeds_frame = ttk.LabelFrame(self.categorical_frame, text="Palabras Semilla Configuradas", padding=10)
        seeds_frame.pack(fill='x', padx=20, pady=(0, 10))
        
        seed_words_text = """🌱 PALABRAS SEMILLA:
Generative models, Prompting, Machine learning, Multimodality, Fine-tuning, Training data, 
Algorithmic bias, Explainability, Transparency, Ethics, Privacy, Personalization, 
Human-AI interaction, AI literacy, Co-creation"""
        
        seeds_label = tk.Label(
            seeds_frame,
            text=seed_words_text,
            font=('Arial', 10),
            justify='left',
            wraplength=800,
            bg='#f0f9ff',
            padx=10,
            pady=10
        )
        seeds_label.pack(fill='x')
        
        # Frame de controles
        control_frame = ttk.LabelFrame(self.categorical_frame, text="Controles de Análisis", padding=10)
        control_frame.pack(fill='x', padx=20, pady=(0, 10))
        
        # Botones de control
        buttons_frame = ttk.Frame(control_frame)
        buttons_frame.pack(fill='x')
        
        ttk.Button(
            buttons_frame,
            text="🧠 Abrir Análisis Categorial Completo",
            command=self.open_categorical_analysis,
            width=35
        ).pack(side='left', padx=(0, 10))
        
        ttk.Button(
            buttons_frame,
            text="⚡ Análisis Rápido",
            command=self.run_quick_categorical,
            width=20
        ).pack(side='left', padx=10)
        
        # Información de estado
        self.categorical_status = tk.Label(
            control_frame,
            text="💡 Usa 'Análisis Rápido' para obtener resultados inmediatos o 'Análisis Completo' para interfaz detallada",
            font=('Arial', 9),
            fg='#7f8c8d',
            pady=10
        )
        self.categorical_status.pack()
        
        # Frame de resultados rápidos
        results_frame = ttk.LabelFrame(self.categorical_frame, text="Últimos Resultados", padding=10)
        results_frame.pack(fill='both', expand=True, padx=20, pady=(0, 10))
        
        self.categorical_results = scrolledtext.ScrolledText(
            results_frame,
            height=15,
            font=('Consolas', 9)
        )
        self.categorical_results.pack(fill='both', expand=True)
        
        # Mensaje inicial
        initial_message = """🧠 ANÁLISIS CATEGORIAL - REQUERIMIENTO 3

Este módulo implementa el análisis completo de frecuencia de palabras para la categoría:
"Concepts of Generative AI in Education"

FUNCIONALIDADES:
📊 Análisis de frecuencia de 15 palabras semilla predefinidas
🔍 Descubrimiento automático de máximo 15 palabras relacionadas  
📈 Evaluación de precisión de las nuevas palabras descubiertas
📋 Reportes detallados en JSON y PDF

ALGORITMOS UTILIZADOS:
• TF-IDF para relevancia de términos
• Análisis de co-ocurrencia para palabras relacionadas
• N-gramas para frases compuestas
• Similitud semántica para evaluación de precisión

Carga artículos primero, luego usa los botones de análisis.
"""
        
        self.categorical_results.insert(tk.END, initial_message)
    
    def create_hierarchical_tab(self):
        """Pestaña de clustering jerárquico (Requerimiento 4)"""
        self.hierarchical_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.hierarchical_frame, text="🌳 Clustering Jerárquico")
        
        # Frame de información del requerimiento
        req_info_frame = ttk.LabelFrame(self.hierarchical_frame, text="Requerimiento 4 - Clustering Jerárquico", padding=10)
        req_info_frame.pack(fill='x', padx=20, pady=10)
        
        req_description = """📋 DESCRIPCIÓN:
Implementación de tres algoritmos de agrupamiento jerárquico para construir dendrogramas 
que representen la similitud entre abstracts científicos relacionados con automatización.
Incluye preprocesamiento, cálculo de similitud y evaluación comparativa de coherencia."""
        
        req_label = tk.Label(
            req_info_frame,
            text=req_description,
            font=('Arial', 10),
            justify='left',
            wraplength=800,
            bg='#e8f9e8',
            padx=10,
            pady=10
        )
        req_label.pack(fill='x')
        
        # Frame de algoritmos implementados
        algorithms_frame = ttk.LabelFrame(self.hierarchical_frame, text="Algoritmos de Clustering Implementados", padding=10)
        algorithms_frame.pack(fill='x', padx=20, pady=(0, 10))
        
        algorithms_text = """🌳 ALGORITMOS:
• Ward Linkage: Minimiza la varianza intra-cluster (requiere distancia euclidiana)
• Complete Linkage: Usa la máxima distancia entre puntos de diferentes clusters  
• Average Linkage: Usa la distancia promedio entre todos los pares de puntos

🔍 FILTRADO: Artículos relacionados con automatización, robótica, AI, machine learning
📊 EVALUACIÓN: Silhouette Score, Calinski-Harabasz Index, Davies-Bouldin Index"""
        
        algorithms_label = tk.Label(
            algorithms_frame,
            text=algorithms_text,
            font=('Arial', 10),
            justify='left',
            wraplength=800,
            bg='#f0fff0',
            padx=10,
            pady=10
        )
        algorithms_label.pack(fill='x')
        
        # Frame de controles
        control_frame = ttk.LabelFrame(self.hierarchical_frame, text="Controles de Análisis", padding=10)
        control_frame.pack(fill='x', padx=20, pady=(0, 10))
        
        # Botones de control
        buttons_frame = ttk.Frame(control_frame)
        buttons_frame.pack(fill='x')
        
        ttk.Button(
            buttons_frame,
            text="🌳 Abrir Análisis de Clustering Completo",
            command=self.open_hierarchical_analysis,
            width=35
        ).pack(side='left', padx=(0, 10))
        
        ttk.Button(
            buttons_frame,
            text="⚡ Análisis Rápido",
            command=self.run_quick_hierarchical,
            width=20
        ).pack(side='left', padx=10)
        
        # Información de estado
        self.hierarchical_status = tk.Label(
            control_frame,
            text="💡 Usa 'Análisis Rápido' para dendrogramas básicos o 'Análisis Completo' para interfaz especializada",
            font=('Arial', 9),
            fg='#7f8c8d',
            pady=10
        )
        self.hierarchical_status.pack()
        
        # Frame de resultados rápidos
        results_frame = ttk.LabelFrame(self.hierarchical_frame, text="Resultados del Último Análisis", padding=10)
        results_frame.pack(fill='both', expand=True, padx=20, pady=(0, 10))
        
        # Texto de resultados con scroll
        self.hierarchical_results = tk.Text(
            results_frame,
            height=12,
            wrap='word',
            font=('Consolas', 9)
        )
        
        hierarchical_scrollbar = ttk.Scrollbar(results_frame, orient='vertical', command=self.hierarchical_results.yview)
        self.hierarchical_results.configure(yscrollcommand=hierarchical_scrollbar.set)
        
        self.hierarchical_results.pack(side='left', fill='both', expand=True)
        hierarchical_scrollbar.pack(side='right', fill='y')
        
        # Mensaje inicial
        initial_message = """🌳 CLUSTERING JERÁRQUICO - REQUERIMIENTO 4

📊 Estado: Listo para análisis
📚 Artículos cargados: Pendiente de cargar datos
🔍 Filtrado: Por palabras clave de automatización
🌲 Dendrogramas: Se generarán después del análisis

⚡ ANÁLISIS RÁPIDO:
- Filtrado automático de artículos relacionados con automatización
- Preprocesamiento de texto con TF-IDF  
- Ejecución de 3 algoritmos de clustering jerárquico
- Generación de dendrogramas básicos
- Comparación de métricas de coherencia

🌳 ANÁLISIS COMPLETO:
- Interfaz especializada con 6 pestañas
- Configuración avanzada de parámetros
- Visualización interactiva de dendrogramas
- Comparación detallada entre algoritmos
- Exportación de resultados y gráficos

💡 Para iniciar, asegúrate de tener artículos cargados desde 'Análisis de Similitud'.
"""
        
        self.hierarchical_results.insert(tk.END, initial_message)
    
    def create_visual_analytics_tab(self):
        """Pestaña de análisis visual (Requerimiento 5)"""
        self.visual_analytics_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.visual_analytics_frame, text="📊 Análisis Visual")
        
        # Frame de información del requerimiento
        req_info_frame = ttk.LabelFrame(self.visual_analytics_frame, text="Requerimiento 5 - Análisis Visual de Producción Científica", padding=10)
        req_info_frame.pack(fill='x', padx=20, pady=10)
        
        req_description = """📋 DESCRIPCIÓN:
Implementación de análisis visual completo para la producción científica incluyendo:
• Mapa de calor geográfico por primer autor
• Nube de palabras dinámica de abstracts y keywords  
• Línea temporal de publicaciones por año y revista
• Exportación completa a formato PDF"""
        
        req_label = tk.Label(
            req_info_frame,
            text=req_description,
            font=('Arial', 10),
            justify='left',
            wraplength=800,
            bg='#fff8dc',
            padx=10,
            pady=10
        )
        req_label.pack(fill='x')
        
        # Frame de componentes implementados
        components_frame = ttk.LabelFrame(self.visual_analytics_frame, text="Componentes de Análisis Visual", padding=10)
        components_frame.pack(fill='x', padx=20, pady=(0, 10))
        
        components_text = """📊 VISUALIZACIONES:
• 🗺️ Mapa de Calor Geográfico: Distribución mundial con coordenadas automáticas
• ☁️ Nube de Palabras: Análisis de frecuencia con filtrado científico inteligente
• 📈 Línea Temporal: Evolución por años, revistas, décadas y heatmaps combinados  
• 📄 Reporte PDF: Exportación profesional con estadísticas y conclusiones

🔧 TECNOLOGÍAS: Folium, WordCloud, Matplotlib, Seaborn, ReportLab, Plotly"""
        
        components_label = tk.Label(
            components_frame,
            text=components_text,
            font=('Arial', 10),
            justify='left',
            wraplength=800,
            bg='#f0ffff',
            padx=10,
            pady=10
        )
        components_label.pack(fill='x')
        
        # Frame de controles
        control_frame = ttk.LabelFrame(self.visual_analytics_frame, text="Controles de Análisis Visual", padding=10)
        control_frame.pack(fill='x', padx=20, pady=(0, 10))
        
        # Botones de control
        buttons_frame = ttk.Frame(control_frame)
        buttons_frame.pack(fill='x')
        
        ttk.Button(
            buttons_frame,
            text="📊 Abrir Análisis Visual Completo",
            command=self.open_visual_analytics,
            width=35
        ).pack(side='left', padx=(0, 10))
        
        ttk.Button(
            buttons_frame,
            text="⚡ Análisis Rápido",
            command=self.run_quick_visual_analytics,
            width=20
        ).pack(side='left', padx=10)
        
        # Información de estado
        self.visual_analytics_status = tk.Label(
            control_frame,
            text="💡 Usa 'Análisis Rápido' para generar todas las visualizaciones o 'Análisis Completo' para configuración avanzada",
            font=('Arial', 9),
            fg='#7f8c8d',
            pady=10
        )
        self.visual_analytics_status.pack()
        
        # Frame de resultados rápidos
        results_frame = ttk.LabelFrame(self.visual_analytics_frame, text="Resultados del Último Análisis Visual", padding=10)
        results_frame.pack(fill='both', expand=True, padx=20, pady=(0, 10))
        
        # Texto de resultados con scroll
        self.visual_analytics_results = tk.Text(
            results_frame,
            height=12,
            wrap='word',
            font=('Consolas', 9)
        )
        
        visual_scrollbar = ttk.Scrollbar(results_frame, orient='vertical', command=self.visual_analytics_results.yview)
        self.visual_analytics_results.configure(yscrollcommand=visual_scrollbar.set)
        
        self.visual_analytics_results.pack(side='left', fill='both', expand=True)
        visual_scrollbar.pack(side='right', fill='y')
        
        # Mensaje inicial
        initial_message = """📊 ANÁLISIS VISUAL DE PRODUCCIÓN CIENTÍFICA - REQUERIMIENTO 5

Este módulo implementa el análisis visual completo para la producción científica académica.

COMPONENTES PRINCIPALES:

🗺️ MAPA DE CALOR GEOGRÁFICO:
- Extracción automática de países desde afiliaciones de autores
- Mapas interactivos con información detallada por país
- Base de datos de 35+ países con coordenadas precisas
- Visualización en Folium con OpenStreetMap

☁️ NUBE DE PALABRAS DINÁMICA:
- Análisis separado de abstracts y keywords
- Filtrado de 40+ stopwords científicas especializadas
- Generación en múltiples formatos (PNG, JPG, SVG)
- Top 15 palabras más frecuentes con gráfico de barras

📈 LÍNEA TEMPORAL:
- Evolución de publicaciones año por año
- Distribución por décadas con gráfico de torta
- Top 10 revistas con mayor producción
- Heatmap año-revista para análisis cruzado

📄 EXPORTACIÓN PDF:
- Reporte profesional completo con todas las visualizaciones
- Estadísticas detalladas y conclusiones automáticas
- Formato A4 con imágenes de alta calidad
- Resumen ejecutivo de hallazgos principales

TECNOLOGÍAS UTILIZADAS:
• Folium: Mapas interactivos georreferenciados
• WordCloud: Nubes de palabras personalizables
• Matplotlib + Seaborn: Gráficos estadísticos avanzados
• ReportLab: Generación profesional de PDFs
• Plotly: Visualizaciones interactivas (futuras mejoras)

Para iniciar el análisis, asegúrate de tener artículos cargados desde 'Análisis de Similitud'.
"""
        
        self.visual_analytics_results.insert(tk.END, initial_message)
    
    def create_results_tab(self):
        """Pestaña de resultados"""
        self.results_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.results_frame, text="📈 Resultados")
        
        # Frame de control de resultados
        results_control_frame = ttk.LabelFrame(self.results_frame, text="Control de Resultados", padding=10)
        results_control_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Button(
            results_control_frame,
            text="🔄 Actualizar Resultados",
            command=self.load_latest_results
        ).pack(side='left')
        
        ttk.Button(
            results_control_frame,
            text="📁 Abrir Carpeta de Resultados",
            command=self.open_results_folder
        ).pack(side='left', padx=(10, 0))
        
        ttk.Button(
            results_control_frame,
            text="📊 Exportar Reporte",
            command=self.export_report
        ).pack(side='right')
        
        # Área de resultados
        self.results_text = scrolledtext.ScrolledText(
            self.results_frame,
            height=25,
            font=('Consolas', 10)
        )
        self.results_text.pack(fill='both', expand=True, padx=20, pady=10)
    
    # ===================== MÉTODOS DE FUNCIONALIDAD =====================
    
    def log_message(self, message, target='status'):
        """Registra un mensaje en el log especificado"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        
        if target == 'status':
            self.status_text.insert(tk.END, formatted_message)
            self.status_text.see(tk.END)
        elif target == 'download':
            self.download_log.insert(tk.END, formatted_message)
            self.download_log.see(tk.END)
        elif target == 'unify':
            self.unify_log.insert(tk.END, formatted_message)
            self.unify_log.see(tk.END)
        
        self.root.update_idletasks()
    
    def save_credentials(self):
        """Guarda las credenciales en el archivo .env"""
        try:
            env_path = '.env'
            set_key(env_path, 'EMAIL', self.email_var.get())
            set_key(env_path, 'PASSWORD', self.password_var.get())
            
            self.log_message("✅ Credenciales guardadas correctamente")
            messagebox.showinfo("Éxito", "Credenciales guardadas correctamente")
        except Exception as e:
            self.log_message(f"❌ Error al guardar credenciales: {e}")
            messagebox.showerror("Error", f"Error al guardar credenciales: {e}")
    
    def verify_dependencies(self):
        """Verifica las dependencias del proyecto"""
        self.log_message("🔍 Verificando dependencias...")
        
        dependencies = [
            'selenium', 'beautifulsoup4', 'requests', 'pandas', 
            'numpy', 'scikit-learn', 'matplotlib', 'python-dotenv'
        ]
        
        missing = []
        for dep in dependencies:
            try:
                __import__(dep)
                self.log_message(f"✅ {dep}: OK")
            except ImportError:
                self.log_message(f"❌ {dep}: FALTA")
                missing.append(dep)
        
        if missing:
            self.log_message(f"⚠️ Dependencias faltantes: {', '.join(missing)}")
        else:
            self.log_message("✅ Todas las dependencias están instaladas")
    
    def verify_structure(self):
        """Verifica la estructura de carpetas"""
        self.log_message("📁 Verificando estructura de carpetas...")
        
        folders = [
            'downloads/science_direct',
            'downloads/sage',
            'output',
            'src'
        ]
        
        for folder in folders:
            if os.path.exists(folder):
                self.log_message(f"✅ {folder}: OK")
            else:
                os.makedirs(folder, exist_ok=True)
                self.log_message(f"📁 {folder}: CREADA")
    
    def check_initial_setup(self):
        """Verifica la configuración inicial"""
        self.log_message("🚀 Iniciando Sistema de Análisis de Artículos Académicos")
        self.log_message("="*50)
        
        # Verificar credenciales
        if not self.email_var.get() or not self.password_var.get():
            self.log_message("⚠️ Credenciales no configuradas. Ve a la pestaña Configuración.")
        else:
            self.log_message("✅ Credenciales cargadas desde .env")
        
        # Actualizar lista de archivos
        self.update_files_list()
    
    def download_science_direct(self):
        """Ejecuta descarga de ScienceDirect en hilo separado"""
        if self.downloading:
            messagebox.showwarning("Advertencia", "Ya hay una descarga en progreso")
            return
        
        if not self._validate_credentials():
            return
        
        def download_thread():
            try:
                self.downloading = True
                self._set_download_buttons_state('disabled')
                self.progress_bar.start(10)
                self.progress_var.set("Descargando de ScienceDirect...")
                
                self.log_message("🔬 Iniciando descarga de ScienceDirect...", 'download')
                
                # Ejecutar descarga (comentada en el main actual)
                # science_test_debug()
                
                self.log_message("⚠️ Descarga de ScienceDirect está comentada en el código", 'download')
                self.log_message("✅ Simulating ScienceDirect download completed", 'download')
                
            except Exception as e:
                self.log_message(f"❌ Error en descarga ScienceDirect: {e}", 'download')
                messagebox.showerror("Error", f"Error en descarga: {e}")
            finally:
                self.downloading = False
                self._set_download_buttons_state('normal')
                self.progress_bar.stop()
                self.progress_var.set("Listo")
                self.update_files_list()
        
        threading.Thread(target=download_thread, daemon=True).start()
    
    def download_sage(self):
        """Ejecuta descarga de SAGE Journals"""
        if self.downloading:
            messagebox.showwarning("Advertencia", "Ya hay una descarga en progreso")
            return
        
        if not self._validate_credentials():
            return
        
        def download_thread():
            try:
                self.downloading = True
                self._set_download_buttons_state('disabled')
                self.progress_bar.start(10)
                self.progress_var.set("Descargando de SAGE Journals...")
                
                self.log_message("📚 Iniciando descarga de SAGE Journals...", 'download')
                
                # Ejecutar descarga
                scrape_sage()
                
                self.log_message("✅ Descarga de SAGE Journals completada", 'download')
                
            except Exception as e:
                self.log_message(f"❌ Error en descarga SAGE: {e}", 'download')
                messagebox.showerror("Error", f"Error en descarga: {e}")
            finally:
                self.downloading = False
                self._set_download_buttons_state('normal')
                self.progress_bar.stop()
                self.progress_var.set("Listo")
                self.update_files_list()
        
        threading.Thread(target=download_thread, daemon=True).start()
    
    def download_all(self):
        """Ejecuta descarga automática completa"""
        if self.downloading:
            messagebox.showwarning("Advertencia", "Ya hay una descarga en progreso")
            return
        
        if not self._validate_credentials():
            return
        
        def download_thread():
            try:
                self.downloading = True
                self._set_download_buttons_state('disabled')
                self.progress_bar.start(10)
                self.progress_var.set("Ejecutando descarga automática completa...")
                
                self.log_message("🚀 Iniciando descarga automática completa...", 'download')
                
                # ScienceDirect (comentada)
                self.log_message("🔬 ScienceDirect (comentada en código)...", 'download')
                
                # SAGE
                self.log_message("📚 Ejecutando SAGE Journals...", 'download')
                scrape_sage()
                
                self.log_message("🎉 Descarga automática completada!", 'download')
                
            except Exception as e:
                self.log_message(f"❌ Error en descarga automática: {e}", 'download')
                messagebox.showerror("Error", f"Error en descarga automática: {e}")
            finally:
                self.downloading = False
                self._set_download_buttons_state('normal')
                self.progress_bar.stop()
                self.progress_var.set("Listo")
                self.update_files_list()
        
        threading.Thread(target=download_thread, daemon=True).start()
    
    def run_unification(self):
        """Ejecuta el proceso de unificación"""
        if self.unifying:
            messagebox.showwarning("Advertencia", "Ya hay una unificación en progreso")
            return
        
        def unify_thread():
            try:
                self.unifying = True
                self.unify_btn.configure(state='disabled')
                
                self.log_message("🔗 Iniciando proceso de unificación...", 'unify')
                
                # Ejecutar unificación
                unificar()
                
                self.log_message("✅ Unificación completada correctamente", 'unify')
                
                # Actualizar estadísticas
                self._update_unification_stats()
                
            except Exception as e:
                self.log_message(f"❌ Error en unificación: {e}", 'unify')
                messagebox.showerror("Error", f"Error en unificación: {e}")
            finally:
                self.unifying = False
                self.unify_btn.configure(state='normal')
                self.update_files_list()
        
        threading.Thread(target=unify_thread, daemon=True).start()
    
    def load_articles(self):
        """Carga los artículos desde el archivo BibTeX"""
        try:
            bib_file = self.bib_file_var.get()
            if not os.path.exists(bib_file):
                messagebox.showerror("Error", f"Archivo no encontrado: {bib_file}")
                return
            
            self.log_message(f"📖 Cargando artículos desde {bib_file}")
            
            # Crear instancia de SimilarityUI para cargar artículos
            self.similarity_ui = SimilarityUI()
            success = self.similarity_ui.load_articles_from_bib(bib_file)
            
            if success and self.similarity_ui.articles:
                # Limpiar treeview
                for item in self.articles_tree.get_children():
                    self.articles_tree.delete(item)
                
                # Cargar artículos en treeview
                for i, article in enumerate(self.similarity_ui.articles):
                    self.articles_tree.insert(
                        '',
                        'end',
                        text=str(i),
                        values=(
                            article.title[:50] + "..." if len(article.title) > 50 else article.title,
                            ", ".join(article.authors[:2]) + ("..." if len(article.authors) > 2 else ""),
                            article.year or "N/A",
                            article.source
                        )
                    )
                
                self.log_message(f"✅ Cargados {len(self.similarity_ui.articles)} artículos")
                messagebox.showinfo("Éxito", f"Cargados {len(self.similarity_ui.articles)} artículos correctamente")
            else:
                self.log_message("❌ No se pudieron cargar los artículos")
                messagebox.showerror("Error", "No se pudieron cargar los artículos del archivo")
                
        except Exception as e:
            self.log_message(f"❌ Error cargando artículos: {e}")
            messagebox.showerror("Error", f"Error cargando artículos: {e}")
    
    def run_similarity_gui(self):
        """Ejecuta el análisis de similitud con interfaz gráfica existente"""
        try:
            if not hasattr(self, 'similarity_ui') or not self.similarity_ui.articles:
                messagebox.showwarning("Advertencia", "Primero debes cargar los artículos")
                return
            
            self.log_message("📊 Abriendo interfaz de análisis de similitud...")
            
            # Ejecutar análisis con interfaz interactiva
            self.similarity_ui.run_analysis()
            
        except Exception as e:
            self.log_message(f"❌ Error en análisis de similitud: {e}")
            messagebox.showerror("Error", f"Error en análisis: {e}")
    
    def run_similarity_auto(self):
        """Ejecuta análisis automático de todos los artículos"""
        try:
            if not hasattr(self, 'similarity_ui') or not self.similarity_ui.articles:
                messagebox.showwarning("Advertencia", "Primero debes cargar los artículos")
                return
            
            if len(self.similarity_ui.articles) < 2:
                messagebox.showwarning("Advertencia", "Se necesitan al menos 2 artículos para el análisis")
                return
            
            # Seleccionar automáticamente los primeros artículos
            selected_indices = list(range(min(5, len(self.similarity_ui.articles))))  # Máximo 5 artículos
            
            self.log_message(f"🤖 Ejecutando análisis automático de {len(selected_indices)} artículos...")
            
            def analysis_thread():
                try:
                    results = self.similarity_ui.analyzer.analyze_articles(
                        self.similarity_ui.articles, 
                        selected_indices
                    )
                    
                    # Mostrar resultados en la pestaña de resultados
                    self._display_results_in_tab(results)
                    
                    # Cambiar a pestaña de resultados
                    self.notebook.select(4)  # Índice de la pestaña de resultados
                    
                    self.log_message("✅ Análisis automático completado")
                    
                except Exception as e:
                    self.log_message(f"❌ Error en análisis automático: {e}")
                    messagebox.showerror("Error", f"Error en análisis: {e}")
            
            threading.Thread(target=analysis_thread, daemon=True).start()
            
        except Exception as e:
            self.log_message(f"❌ Error preparando análisis automático: {e}")
            messagebox.showerror("Error", f"Error: {e}")
    
    # ===================== MÉTODOS AUXILIARES =====================
    
    def _validate_credentials(self):
        """Valida que las credenciales estén configuradas"""
        if not self.email_var.get() or not self.password_var.get():
            messagebox.showerror("Error", "Debes configurar las credenciales primero")
            self.notebook.select(0)  # Cambiar a pestaña de configuración
            return False
        return True
    
    def _set_download_buttons_state(self, state):
        """Cambia el estado de los botones de descarga"""
        self.science_btn.configure(state=state)
        self.sage_btn.configure(state=state)
        self.auto_btn.configure(state=state)
    
    def update_files_list(self):
        """Actualiza la lista de archivos disponibles"""
        self.files_listbox.delete(0, tk.END)
        
        # Buscar archivos .bib en las carpetas de descarga
        folders = ['downloads/science_direct', 'downloads/sage', 'output']
        
        for folder in folders:
            if os.path.exists(folder):
                for file in os.listdir(folder):
                    if file.endswith('.bib'):
                        self.files_listbox.insert(tk.END, f"{folder}/{file}")
    
    def _update_unification_stats(self):
        """Actualiza las estadísticas de unificación"""
        try:
            # Contar archivos de salida
            output_files = []
            duplicates_count = 0
            unified_count = 0
            
            if os.path.exists('output/unified_cleaned.bib'):
                with open('output/unified_cleaned.bib', 'r', encoding='utf-8') as f:
                    content = f.read()
                    unified_count = content.count('@')
                output_files.append('unified_cleaned.bib')
            
            if os.path.exists('output/duplicates.bib'):
                with open('output/duplicates.bib', 'r', encoding='utf-8') as f:
                    content = f.read()
                    duplicates_count = content.count('@')
                output_files.append('duplicates.bib')
            
            stats_text = f"""
📊 ESTADÍSTICAS DE UNIFICACIÓN:
• Artículos únicos: {unified_count}
• Duplicados eliminados: {duplicates_count}
• Archivos generados: {', '.join(output_files)}
• Última actualización: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
            
            self.stats_label.config(text=stats_text.strip())
            
        except Exception as e:
            self.stats_label.config(text=f"Error calculando estadísticas: {e}")
    
    def select_bib_file(self):
        """Permite seleccionar archivo BibTeX"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar archivo BibTeX",
            filetypes=[("BibTeX files", "*.bib"), ("All files", "*.*")]
        )
        if file_path:
            self.bib_file_var.set(file_path)
    
    def _display_results_in_tab(self, results):
        """Muestra los resultados en la pestaña de resultados"""
        self.results_text.delete(1.0, tk.END)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.results_text.insert(tk.END, f"📊 RESULTADOS DE ANÁLISIS DE SIMILITUD\n")
        self.results_text.insert(tk.END, f"Fecha: {timestamp}\n")
        self.results_text.insert(tk.END, "="*80 + "\n\n")
        
        for pair_key, comparison in results.items():
            if pair_key == "error":
                self.results_text.insert(tk.END, f"❌ {comparison}\n")
                continue
            
            self.results_text.insert(tk.END, f"🔗 COMPARACIÓN: {pair_key}\n")
            self.results_text.insert(tk.END, "-" * 80 + "\n")
            
            # Mostrar algoritmos clásicos
            self.results_text.insert(tk.END, "\n🎯 ALGORITMOS CLÁSICOS:\n")
            classical_results = {k: v for k, v in comparison['algorithms'].items() if v['type'] == 'classical'}
            
            for algo_name, algo_result in classical_results.items():
                sim = algo_result['similarity']
                emoji = "🔴" if sim < 0.3 else "🟡" if sim < 0.7 else "🟢"
                self.results_text.insert(tk.END, f"   {emoji} {algo_name:15} : {sim:.4f}\n")
            
            # Mostrar algoritmos de IA
            self.results_text.insert(tk.END, "\n🤖 ALGORITMOS DE IA:\n")
            ai_results = {k: v for k, v in comparison['algorithms'].items() if v['type'] == 'ai'}
            
            for algo_name, algo_result in ai_results.items():
                sim = algo_result['similarity']
                emoji = "🔴" if sim < 0.3 else "🟡" if sim < 0.7 else "🟢"
                self.results_text.insert(tk.END, f"   {emoji} {algo_name:15} : {sim:.4f}\n")
            
            self.results_text.insert(tk.END, "\n" + "="*80 + "\n\n")
    
    def load_latest_results(self):
        """Carga los últimos resultados guardados"""
        try:
            # Buscar archivo de resultados más reciente
            result_files = [f for f in os.listdir('.') if f.startswith('similarity_analysis_') and f.endswith('.json')]
            
            if not result_files:
                messagebox.showinfo("Info", "No se encontraron archivos de resultados")
                return
            
            latest_file = max(result_files, key=os.path.getctime)
            
            with open(latest_file, 'r', encoding='utf-8') as f:
                results = json.load(f)
            
            self._display_results_in_tab(results)
            self.log_message(f"📊 Cargados resultados desde {latest_file}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando resultados: {e}")
    
    def open_results_folder(self):
        """Abre la carpeta de resultados"""
        try:
            os.startfile(os.path.abspath('.'))
        except Exception as e:
            messagebox.showerror("Error", f"Error abriendo carpeta: {e}")
    
    def export_report(self):
        """Exporta un reporte completo con opción de formato"""
        try:
            report_content = self.results_text.get(1.0, tk.END)
            if not report_content.strip():
                messagebox.showwarning("Advertencia", "No hay resultados para exportar")
                return
            
            # Ventana de selección de formato
            format_window = tk.Toplevel(self.root)
            format_window.title("Seleccionar Formato de Exportación")
            format_window.geometry("400x200")
            format_window.resizable(False, False)
            
            # Centrar ventana
            format_window.transient(self.root)
            format_window.grab_set()
            
            # Frame principal
            main_frame = ttk.Frame(format_window, padding=20)
            main_frame.pack(fill='both', expand=True)
            
            # Título
            title_label = tk.Label(
                main_frame,
                text="📄 Selecciona el formato de exportación:",
                font=('Arial', 12, 'bold')
            )
            title_label.pack(pady=(0, 20))
            
            # Botones de formato
            buttons_frame = ttk.Frame(main_frame)
            buttons_frame.pack()
            
            def export_txt():
                format_window.destroy()
                self._export_txt_report(report_content)
            
            def export_pdf():
                format_window.destroy()
                self._export_pdf_report(report_content)
            
            ttk.Button(
                buttons_frame,
                text="📝 Archivo de Texto (.txt)",
                command=export_txt,
                width=25
            ).pack(pady=5)
            
            ttk.Button(
                buttons_frame,
                text="📄 Documento PDF (.pdf)",
                command=export_pdf,
                width=25
            ).pack(pady=5)
            
            ttk.Button(
                buttons_frame,
                text="❌ Cancelar",
                command=format_window.destroy,
                width=25
            ).pack(pady=(10, 0))
            
        except Exception as e:
            messagebox.showerror("Error", f"Error preparando exportación: {e}")
    
    def _export_txt_report(self, content):
        """Exportar reporte en formato texto"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"reporte_similitud_{timestamp}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            
            messagebox.showinfo("Éxito", f"Reporte exportado como {filename}")
            self.log_message(f"📄 Reporte TXT exportado: {filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error exportando TXT: {e}")
    
    def _export_pdf_report(self, content):
        """Exportar reporte en formato PDF"""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"reporte_similitud_{timestamp}.pdf"
            
            # Crear documento PDF
            doc = SimpleDocTemplate(filename, pagesize=A4, 
                                  rightMargin=72, leftMargin=72,
                                  topMargin=72, bottomMargin=18)
            
            story = []
            styles = getSampleStyleSheet()
            
            # Estilo personalizado para título
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                spaceAfter=30,
                alignment=1,  # Centrado
                textColor=colors.darkblue
            )
            
            # Título del documento
            title = Paragraph("📊 REPORTE DE ANÁLISIS DE SIMILITUD TEXTUAL", title_style)
            story.append(title)
            
            # Información del sistema
            info_style = ParagraphStyle(
                'Info',
                parent=styles['Normal'],
                fontSize=10,
                spaceAfter=20
            )
            
            info_text = f"""
            <b>Fecha de generación:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br/>
            <b>Sistema:</b> Proyecto de Algoritmos - Análisis de Similitud Textual<br/>
            <b>Versión:</b> 2.0 - Interfaz Gráfica Completa
            """
            story.append(Paragraph(info_text, info_style))
            story.append(Spacer(1, 20))
            
            # Contenido principal
            content_style = ParagraphStyle(
                'Content',
                parent=styles['Normal'],
                fontSize=9,
                fontName='Courier'
            )
            
            # Dividir contenido en párrafos y procesar
            lines = content.split('\n')
            current_paragraph = []
            
            for line in lines:
                line = line.strip()
                if not line:
                    if current_paragraph:
                        paragraph_text = '<br/>'.join(current_paragraph)
                        story.append(Paragraph(paragraph_text, content_style))
                        story.append(Spacer(1, 12))
                        current_paragraph = []
                else:
                    # Escapar caracteres especiales para ReportLab
                    line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                    current_paragraph.append(line)
            
            # Agregar último párrafo si existe
            if current_paragraph:
                paragraph_text = '<br/>'.join(current_paragraph)
                story.append(Paragraph(paragraph_text, content_style))
            
            # Generar PDF
            doc.build(story)
            
            messagebox.showinfo("Éxito", 
                f"Reporte PDF generado exitosamente: {filename}")
            self.log_message(f"📄 Reporte PDF exportado: {filename}")
            
        except ImportError:
            messagebox.showerror("Error", 
                "ReportLab no está instalado.\n"
                "Instala con: pip install reportlab")
            self.log_message("❌ Error: ReportLab no disponible para exportación PDF")
        except Exception as e:
            messagebox.showerror("Error", f"Error generando PDF: {e}")
            self.log_message(f"❌ Error exportando PDF: {e}")
    
    def open_categorical_analysis(self):
        """Abrir interfaz completa de análisis categorial"""
        try:
            self.log_message("🧠 Abriendo interfaz de análisis categorial...")
            
            from categorical_gui import CategoricalGUI
            categorical_app = CategoricalGUI(parent=self.root)
            
            # Si tenemos artículos cargados, pasarlos a la interfaz categorial
            if hasattr(self, 'similarity_ui') and self.similarity_ui.articles:
                categorical_app.articles = self.similarity_ui.articles
                categorical_app.info_label.config(
                    text=f"✅ Artículos heredados: {len(categorical_app.articles)}",
                    fg='#27ae60'
                )
                # Habilitar botones
                categorical_app.analyze_frequency_btn.config(state='normal')
                categorical_app.complete_analysis_btn.config(state='normal')
            
            self.log_message("✅ Interfaz categorial abierta correctamente")
            
        except ImportError as e:
            self.log_message(f"❌ Error importando análisis categorial: {e}")
            messagebox.showerror("Error", f"Error cargando módulo categorial: {e}")
        except Exception as e:
            self.log_message(f"❌ Error abriendo análisis categorial: {e}")
            messagebox.showerror("Error", f"Error: {e}")
    
    def run_quick_categorical(self):
        """Ejecutar análisis categorial rápido"""
        try:
            # Verificar si tenemos artículos cargados
            if not hasattr(self, 'similarity_ui') or not self.similarity_ui.articles:
                messagebox.showwarning(
                    "Advertencia", 
                    "Primero carga artículos en la pestaña 'Análisis de Similitud'"
                )
                self.notebook.select(3)  # Cambiar a pestaña de análisis
                return
            
            articles = self.similarity_ui.articles
            
            response = messagebox.askyesno(
                "Confirmar Análisis Categorial",
                f"¿Ejecutar análisis categorial rápido para {len(articles)} artículos?\n\n"
                "Esto incluye:\n"
                "• Análisis de frecuencias de palabras semilla\n"
                "• Descubrimiento de palabras relacionadas\n" 
                "• Evaluación de precisión\n\n"
                "El proceso puede tomar algunos minutos."
            )
            
            if not response:
                return
            
            def categorical_thread():
                try:
                    # Cambiar a pestaña categorial
                    self.notebook.select(4)
                    
                    # Limpiar resultados anteriores
                    self.categorical_results.delete(1.0, tk.END)
                    
                    # Importar y crear analizador
                    from categorical_analyzer import CategoricalAnalyzer
                    analyzer = CategoricalAnalyzer()
                    
                    self.categorical_results.insert(tk.END, "🚀 INICIANDO ANÁLISIS CATEGORIAL RÁPIDO\n")
                    self.categorical_results.insert(tk.END, "="*60 + "\n")
                    self.categorical_results.insert(tk.END, f"Categoría: {analyzer.category}\n")
                    self.categorical_results.insert(tk.END, f"Artículos a analizar: {len(articles)}\n")
                    self.categorical_results.insert(tk.END, "="*60 + "\n\n")
                    self.categorical_results.see(tk.END)
                    self.root.update()
                    
                    # Ejecutar análisis completo
                    self.categorical_results.insert(tk.END, "📊 Fase 1: Analizando frecuencias...\n")
                    self.categorical_results.see(tk.END)
                    self.root.update()
                    
                    report = analyzer.run_complete_analysis(articles)
                    
                    # Mostrar resultados resumidos
                    self.categorical_results.insert(tk.END, "\n🎉 ANÁLISIS COMPLETADO!\n")
                    self.categorical_results.insert(tk.END, "="*60 + "\n")
                    
                    summary = report['summary']
                    self.categorical_results.insert(tk.END, f"📊 RESUMEN EJECUTIVO:\n")
                    self.categorical_results.insert(tk.END, f"• Total ocurrencias: {summary['total_seed_word_occurrences']}\n")
                    self.categorical_results.insert(tk.END, f"• Palabra más frecuente: {summary['most_frequent_seed_word']} ({summary['most_frequent_count']} veces)\n")
                    self.categorical_results.insert(tk.END, f"• Nuevas palabras descubiertas: {summary['discovered_words_count']}\n")
                    self.categorical_results.insert(tk.END, f"• Precisión promedio: {summary['average_precision']:.3f}\n")
                    self.categorical_results.insert(tk.END, f"• Palabras de alta precisión: {summary['high_precision_words_count']}\n\n")
                    
                    # Top 5 palabras más frecuentes
                    self.categorical_results.insert(tk.END, "🔝 TOP 5 PALABRAS SEMILLA MÁS FRECUENTES:\n")
                    sorted_freq = sorted(report['frequency_analysis'].items(), 
                                       key=lambda x: x[1]['count'], reverse=True)
                    
                    for i, (word, data) in enumerate(sorted_freq[:5]):
                        if data['count'] > 0:
                            self.categorical_results.insert(tk.END, f"{i+1}. {word}: {data['count']} ocurrencias\n")
                    
                    # Top 5 palabras descubiertas
                    self.categorical_results.insert(tk.END, "\n🔍 TOP 5 PALABRAS DESCUBIERTAS:\n")
                    for i, word_data in enumerate(report['discovered_words'][:5]):
                        word = word_data['word']
                        score = word_data['score']
                        freq = word_data['frequency']
                        precision = report['precision_evaluation'].get(word, {}).get('precision_score', 0)
                        
                        self.categorical_results.insert(tk.END, 
                            f"{i+1}. {word} (Score: {score:.3f}, Freq: {freq}, Precisión: {precision:.3f})\n")
                    
                    # Guardar resultados automáticamente
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    json_filename = f"categorical_analysis_quick_{timestamp}.json"
                    
                    with open(json_filename, 'w', encoding='utf-8') as f:
                        json.dump(report, f, indent=2, ensure_ascii=False, default=str)
                    
                    self.categorical_results.insert(tk.END, f"\n💾 Resultados guardados en: {json_filename}\n")
                    self.categorical_results.insert(tk.END, "\n💡 Para análisis detallado usa 'Análisis Categorial Completo'\n")
                    
                    self.categorical_results.see(tk.END)
                    self.categorical_status.config(
                        text=f"✅ Análisis completado: {summary['discovered_words_count']} palabras descubiertas, precisión promedio {summary['average_precision']:.3f}",
                        fg='#27ae60'
                    )
                    
                    self.log_message("✅ Análisis categorial rápido completado")
                    messagebox.showinfo("Éxito", "¡Análisis categorial completado! Ve a la pestaña correspondiente para ver resultados.")
                    
                except Exception as e:
                    self.categorical_results.insert(tk.END, f"\n❌ ERROR: {e}\n")
                    self.categorical_results.see(tk.END)
                    self.categorical_status.config(text=f"❌ Error en análisis: {str(e)[:50]}...", fg='#e74c3c')
                    self.log_message(f"❌ Error en análisis categorial: {e}")
                    messagebox.showerror("Error", f"Error en análisis categorial: {e}")
            
            # Ejecutar en hilo separado
            threading.Thread(target=categorical_thread, daemon=True).start()
            
        except Exception as e:
            self.log_message(f"❌ Error preparando análisis categorial: {e}")
            messagebox.showerror("Error", f"Error: {e}")
    
    def open_hierarchical_analysis(self):
        """Abrir interfaz completa de clustering jerárquico"""
        try:
            # Verificar si tenemos artículos cargados
            if not hasattr(self, 'similarity_ui') or not self.similarity_ui.articles:
                messagebox.showwarning(
                    "Advertencia", 
                    "Primero carga artículos en la pestaña 'Análisis de Similitud'"
                )
                self.notebook.select(3)  # Cambiar a pestaña de análisis
                return
            
            # Importar interfaz de clustering jerárquico
            from hierarchical_gui import HierarchicalClusteringGUI
            
            # Crear nueva ventana para el análisis
            hierarchical_window = tk.Toplevel(self.root)
            hierarchical_window.title("🌳 Análisis de Clustering Jerárquico - Requerimiento 4")
            hierarchical_window.geometry("1400x900")
            
            # Crear aplicación de clustering jerárquico con datos cargados
            articles = self.similarity_ui.articles
            hierarchical_app = HierarchicalClusteringGUI(
                master=hierarchical_window, 
                articles_data=articles
            )
            
            # Actualizar información de artículos en la interfaz
            if hierarchical_app:
                hierarchical_app.articles_data = articles
                hierarchical_app.update_article_info()
                
                # Mensaje de éxito en el status
                hierarchical_app.update_status("✅ Artículos cargados correctamente")
                hierarchical_app.log_message(f"📚 {len(articles)} artículos cargados desde análisis de similitud")
                
                # Actualizar status en interfaz principal
                self.hierarchical_status.config(
                    text=f"✅ Interfaz de clustering abierta con {len(articles)} artículos",
                    fg='#27ae60'
                )
                
                # Habilitar controles si es necesario (todos ya están habilitados por defecto)
            
            self.log_message("✅ Interfaz de clustering jerárquico abierta correctamente")
            
        except ImportError as e:
            self.log_message(f"❌ Error importando clustering jerárquico: {e}")
            messagebox.showerror("Error", f"Error cargando módulo de clustering: {e}")
        except Exception as e:
            self.log_message(f"❌ Error abriendo clustering jerárquico: {e}")
            messagebox.showerror("Error", f"Error: {e}")
    
    def run_quick_hierarchical(self):
        """Ejecutar análisis de clustering jerárquico rápido"""
        try:
            # Verificar si tenemos artículos cargados
            if not hasattr(self, 'similarity_ui') or not self.similarity_ui.articles:
                messagebox.showwarning(
                    "Advertencia", 
                    "Primero carga artículos en la pestaña 'Análisis de Similitud'"
                )
                self.notebook.select(3)  # Cambiar a pestaña de análisis
                return
            
            articles = self.similarity_ui.articles
            
            response = messagebox.askyesno(
                "Confirmar Clustering Jerárquico",
                f"¿Ejecutar análisis rápido de clustering jerárquico?\n\n"
                f"📊 Artículos a procesar: {len(articles)}\n"
                f"🔍 Se filtrarán por palabras clave de automatización\n"
                f"🌳 Se aplicarán 3 algoritmos de clustering\n"
                f"⏱️ Tiempo estimado: 30-60 segundos\n\n"
                f"¿Continuar?"
            )
            
            if response:
                # Actualizar estado
                self.hierarchical_status.config(text="⏳ Ejecutando análisis rápido de clustering...", fg='#e67e22')
                self.hierarchical_results.insert(tk.END, "\n" + "="*50 + "\n")
                self.hierarchical_results.insert(tk.END, f"🚀 ANÁLISIS RÁPIDO DE CLUSTERING JERÁRQUICO - {datetime.now().strftime('%H:%M:%S')}\n")
                self.hierarchical_results.insert(tk.END, "="*50 + "\n")
                self.hierarchical_results.see(tk.END)
                
                def hierarchical_thread():
                    try:
                        from hierarchical_clustering_analyzer import quick_hierarchical_analysis
                        
                        self.hierarchical_results.insert(tk.END, f"📚 Procesando {len(articles)} artículos...\n")
                        self.hierarchical_results.see(tk.END)
                        
                        # Ejecutar análisis rápido
                        results = quick_hierarchical_analysis(
                            articles,
                            custom_keywords=None,  # Usar palabras por defecto
                            distance_metric='cosine',
                            max_features=500  # Análisis rápido
                        )
                        
                        if 'error' in results:
                            self.hierarchical_results.insert(tk.END, f"❌ ERROR: {results['error']}\n")
                            self.hierarchical_results.insert(tk.END, f"   Artículos filtrados: {results.get('filtered_count', 0)}\n")
                            self.hierarchical_results.insert(tk.END, f"   Mínimo requerido: {results.get('minimum_required', 3)}\n")
                            self.hierarchical_results.see(tk.END)
                            
                            self.hierarchical_status.config(
                                text=f"❌ Error: Insuficientes artículos de automatización",
                                fg='#e74c3c'
                            )
                            return
                        
                        # Procesar resultados
                        metadata = results.get('analysis_metadata', {})
                        evaluation = results.get('evaluation_metrics', {})
                        
                        # Mostrar resumen de filtrado
                        filtered_count = metadata.get('total_articles_analyzed', 0)
                        self.hierarchical_results.insert(tk.END, f"🔍 Artículos filtrados por automatización: {filtered_count}\n")
                        
                        # Mostrar configuración TF-IDF
                        features_count = metadata.get('tfidf_features', 0)
                        self.hierarchical_results.insert(tk.END, f"📊 Características TF-IDF generadas: {features_count}\n\n")
                        
                        # Mostrar ranking de algoritmos
                        self.hierarchical_results.insert(tk.END, "🏆 RANKING DE ALGORITMOS:\n")
                        rankings = evaluation.get('algorithm_rankings', [])
                        
                        for i, algo in enumerate(rankings):
                            rank_icon = "🥇" if i == 0 else "🥈" if i == 1 else "🥉"
                            self.hierarchical_results.insert(tk.END, f"   {rank_icon} {i+1}. {algo['name']}: {algo['score']:.3f}\n")
                        
                        # Mostrar detalles del mejor algoritmo
                        if rankings:
                            best_algo = rankings[0]
                            best_key = best_algo['method_key']
                            best_details = evaluation.get('detailed_comparison', {}).get(best_key, {})
                            
                            self.hierarchical_results.insert(tk.END, f"\n🎯 MEJOR ALGORITMO: {best_algo['name']}\n")
                            self.hierarchical_results.insert(tk.END, f"   📊 Score combinado: {best_algo['score']:.3f}\n")
                            self.hierarchical_results.insert(tk.END, f"   🔢 Número óptimo de clusters: {best_details.get('best_n_clusters', 'N/A')}\n")
                            self.hierarchical_results.insert(tk.END, f"   📈 Silhouette Score: {best_details.get('silhouette_score', 0):.3f}\n")
                            self.hierarchical_results.insert(tk.END, f"   📊 Calinski-Harabasz: {best_details.get('calinski_harabasz_score', 0):.1f}\n")
                            self.hierarchical_results.insert(tk.END, f"   📉 Davies-Bouldin: {best_details.get('davies_bouldin_score', 0):.3f}\n")
                            
                            # Interpretación del algoritmo
                            interpretations = {
                                'ward': "Produce clusters compactos y balanceados, minimiza varianza intra-cluster",
                                'complete': "Crea clusters bien separados, usa máxima distancia entre puntos",
                                'average': "Balance entre compacidad y robustez, usa distancia promedio"
                            }
                            
                            interpretation = interpretations.get(best_key, "Algoritmo de clustering jerárquico")
                            self.hierarchical_results.insert(tk.END, f"   💡 Interpretación: {interpretation}\n")
                        
                        # Resumen final
                        algorithms_count = len(rankings)
                        summary = {
                            'filtered_articles_count': filtered_count,
                            'algorithms_compared': algorithms_count,
                            'best_algorithm': rankings[0]['name'] if rankings else 'N/A',
                            'best_score': rankings[0]['score'] if rankings else 0
                        }
                        
                        self.hierarchical_results.insert(tk.END, f"\n📋 RESUMEN:\n")
                        self.hierarchical_results.insert(tk.END, f"   🔍 Artículos procesados: {summary['filtered_articles_count']}\n")
                        self.hierarchical_results.insert(tk.END, f"   🌳 Algoritmos comparados: {summary['algorithms_compared']}\n")
                        self.hierarchical_results.insert(tk.END, f"   🏆 Mejor algoritmo: {summary['best_algorithm']}\n")
                        self.hierarchical_results.insert(tk.END, f"\n💡 Para dendrogramas detallados, usa 'Análisis Completo'\n")
                        
                        self.hierarchical_results.see(tk.END)
                        self.hierarchical_status.config(
                            text=f"✅ Análisis completado: Mejor algoritmo {summary['best_algorithm']} (score: {summary['best_score']:.3f})",
                            fg='#27ae60'
                        )
                        
                        self.log_message("✅ Análisis de clustering jerárquico rápido completado")
                        messagebox.showinfo("Éxito", "¡Análisis de clustering completado! Ve a la pestaña correspondiente para ver resultados.")
                        
                    except Exception as e:
                        self.hierarchical_results.insert(tk.END, f"\n❌ ERROR: {e}\n")
                        self.hierarchical_results.see(tk.END)
                        self.hierarchical_status.config(text=f"❌ Error en análisis: {str(e)[:50]}...", fg='#e74c3c')
                        self.log_message(f"❌ Error en análisis de clustering: {e}")
                        messagebox.showerror("Error", f"Error en análisis de clustering: {e}")
                
                # Ejecutar en hilo separado
                threading.Thread(target=hierarchical_thread, daemon=True).start()
                
        except Exception as e:
            self.log_message(f"❌ Error preparando análisis de clustering jerárquico: {e}")
            messagebox.showerror("Error", f"Error: {e}")
    
    def open_visual_analytics(self):
        """Abrir interfaz completa de análisis visual"""
        try:
            # Verificar si tenemos artículos cargados
            if not hasattr(self, 'similarity_ui') or not self.similarity_ui.articles:
                messagebox.showwarning(
                    "Advertencia", 
                    "Primero carga artículos en la pestaña 'Análisis de Similitud'"
                )
                self.notebook.select(3)  # Cambiar a pestaña de análisis
                return
            
            # Importar interfaz de análisis visual
            from visual_analytics_gui import VisualAnalyticsGUI
            
            # Crear nueva ventana para el análisis
            visual_window = tk.Toplevel(self.root)
            visual_window.title("📊 Análisis Visual de Producción Científica - Requerimiento 5")
            visual_window.geometry("1200x800")
            
            # Crear aplicación de análisis visual con datos cargados
            articles = self.similarity_ui.articles
            visual_app = VisualAnalyticsGUI(
                parent=visual_window, 
                articles_data=articles
            )
            
            # Actualizar status en interfaz principal
            self.visual_analytics_status.config(
                text=f"✅ Interfaz de análisis visual abierta con {len(articles)} artículos",
                fg='#27ae60'
            )
            
            self.log_message(f"✅ Interfaz de análisis visual abierta con {len(articles)} artículos")
            
        except ImportError as e:
            self.log_message(f"❌ Error importando análisis visual: {e}")
            messagebox.showerror("Error", f"Error cargando módulo de análisis visual: {e}")
        except Exception as e:
            self.log_message(f"❌ Error abriendo análisis visual: {e}")
            messagebox.showerror("Error", f"Error: {e}")
    
    def run_quick_visual_analytics(self):
        """Ejecutar análisis visual rápido"""
        try:
            # Verificar si tenemos artículos cargados
            if not hasattr(self, 'similarity_ui') or not self.similarity_ui.articles:
                messagebox.showwarning(
                    "Advertencia", 
                    "Primero carga artículos en la pestaña 'Análisis de Similitud'"
                )
                self.notebook.select(3)  # Cambiar a pestaña de análisis
                return
            
            articles = self.similarity_ui.articles
            
            response = messagebox.askyesno(
                "Confirmar Análisis Visual",
                f"¿Ejecutar análisis visual completo?\n\n"
                f"📊 Artículos a procesar: {len(articles)}\n"
                f"🗺️ Se generará mapa de calor geográfico\n"
                f"☁️ Se creará nube de palabras dinámica\n"
                f"📈 Se construirá línea temporal\n"
                f"📄 Se exportará reporte PDF\n"
                f"⏱️ Tiempo estimado: 1-3 minutos\n\n"
                f"¿Continuar?"
            )
            
            if response:
                # Actualizar estado
                self.visual_analytics_status.config(text="⏳ Ejecutando análisis visual completo...", fg='#e67e22')
                self.visual_analytics_results.insert(tk.END, "\n" + "="*60 + "\n")
                self.visual_analytics_results.insert(tk.END, f"🚀 ANÁLISIS VISUAL RÁPIDO - {datetime.now().strftime('%H:%M:%S')}\n")
                self.visual_analytics_results.insert(tk.END, "="*60 + "\n")
                self.visual_analytics_results.see(tk.END)
                
                def visual_thread():
                    try:
                        from visual_analytics_analyzer import quick_visual_analysis
                        
                        self.visual_analytics_results.insert(tk.END, f"📚 Procesando {len(articles)} artículos para análisis visual...\n")
                        self.visual_analytics_results.see(tk.END)
                        
                        # Ejecutar análisis visual rápido
                        results = quick_visual_analysis(
                            articles,
                            save_directory="output"
                        )
                        
                        if results['status'] == 'success':
                            # Mostrar resultados exitosos
                            self.visual_analytics_results.insert(tk.END, f"✅ ANÁLISIS VISUAL COMPLETADO EXITOSAMENTE!\n\n")
                            
                            # Mostrar archivos generados
                            self.visual_analytics_results.insert(tk.END, f"📁 ARCHIVOS GENERADOS ({len(results['files_generated'])}):\n")
                            for i, file_path in enumerate(results['files_generated'], 1):
                                filename = os.path.basename(file_path)
                                self.visual_analytics_results.insert(tk.END, f"  {i}. {filename}\n")
                            
                            self.visual_analytics_results.insert(tk.END, f"\n📊 COMPONENTES GENERADOS:\n")
                            
                            # Verificar qué componentes se generaron
                            has_geo = any('geographic' in f for f in results['files_generated'])
                            has_word = any('wordcloud' in f for f in results['files_generated'])  
                            has_temp = any('temporal' in f for f in results['files_generated'])
                            has_pdf = any('.pdf' in f for f in results['files_generated'])
                            
                            if has_geo:
                                self.visual_analytics_results.insert(tk.END, f"  🗺️ Mapa de calor geográfico: ✅\n")
                            if has_word:
                                self.visual_analytics_results.insert(tk.END, f"  ☁️ Nube de palabras: ✅\n")
                            if has_temp:
                                self.visual_analytics_results.insert(tk.END, f"  📈 Línea temporal: ✅\n")
                            if has_pdf:
                                self.visual_analytics_results.insert(tk.END, f"  📄 Reporte PDF: ✅\n")
                            
                            # Estadísticas si están disponibles
                            self.visual_analytics_results.insert(tk.END, f"\n📋 RESUMEN:\n")
                            self.visual_analytics_results.insert(tk.END, f"  • Total artículos procesados: {len(articles)}\n")
                            self.visual_analytics_results.insert(tk.END, f"  • Archivos generados: {len(results['files_generated'])}\n")
                            self.visual_analytics_results.insert(tk.END, f"  • Estado: {results['status'].upper()}\n")
                            
                            # Errores si los hay
                            if results.get('errors'):
                                self.visual_analytics_results.insert(tk.END, f"\n⚠️ ADVERTENCIAS ({len(results['errors'])}):\n")
                                for i, error in enumerate(results['errors'], 1):
                                    self.visual_analytics_results.insert(tk.END, f"  {i}. {error}\n")
                            
                            self.visual_analytics_results.insert(tk.END, f"\n💡 Los archivos están guardados en la carpeta 'output'\n")
                            
                            # Actualizar estado final
                            self.visual_analytics_status.config(
                                text=f"✅ Análisis visual completado - {len(results['files_generated'])} archivos generados",
                                fg='#27ae60'
                            )
                            
                        elif results['status'] == 'partial':
                            self.visual_analytics_results.insert(tk.END, f"⚠️ ANÁLISIS COMPLETADO CON ADVERTENCIAS\n\n")
                            self.visual_analytics_results.insert(tk.END, f"✅ Archivos generados: {len(results['files_generated'])}\n")
                            self.visual_analytics_results.insert(tk.END, f"❌ Errores encontrados: {len(results['errors'])}\n\n")
                            
                            for error in results['errors']:
                                self.visual_analytics_results.insert(tk.END, f"  • {error}\n")
                            
                            self.visual_analytics_status.config(
                                text=f"⚠️ Análisis completado con advertencias - {len(results.get('errors', []))} errores",
                                fg='#f39c12'
                            )
                            
                        else:
                            # Error en análisis
                            self.visual_analytics_results.insert(tk.END, f"❌ ERROR EN EL ANÁLISIS VISUAL\n\n")
                            for error in results.get('errors', ['Error desconocido']):
                                self.visual_analytics_results.insert(tk.END, f"  • {error}\n")
                            
                            self.visual_analytics_status.config(
                                text="❌ Error en análisis visual - Ver detalles arriba",
                                fg='#e74c3c'
                            )
                        
                        self.visual_analytics_results.see(tk.END)
                        
                    except Exception as e:
                        self.visual_analytics_results.insert(tk.END, f"❌ ERROR CRÍTICO: {str(e)}\n")
                        self.visual_analytics_results.see(tk.END)
                        self.visual_analytics_status.config(
                            text=f"❌ Error crítico en análisis visual",
                            fg='#e74c3c'
                        )
                        self.log_message(f"❌ Error en análisis visual: {e}")
                        messagebox.showerror("Error", f"Error en análisis visual: {e}")
                
                # Ejecutar en hilo separado
                threading.Thread(target=visual_thread, daemon=True).start()
                
        except Exception as e:
            self.log_message(f"❌ Error preparando análisis visual: {e}")
            messagebox.showerror("Error", f"Error: {e}")
    
    def run(self):
        """Ejecuta la aplicación"""
        self.log_message("✅ Sistema listo para usar")
        self.root.mainloop()


if __name__ == "__main__":
    app = ProyectoAlgoritmosGUI()
    app.run()