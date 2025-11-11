# hierarchical_gui.py - Interfaz Gráfica para Clustering Jerárquico (Requerimiento 4)
"""
Interfaz gráfica especializada para análisis de clustering jerárquico.

Esta interfaz permite:
1. Configurar parámetros de clustering jerárquico
2. Filtrar artículos relacionados con automatización
3. Ejecutar tres algoritmos de clustering (Ward, Complete, Average)
4. Visualizar dendrogramas interactivos
5. Comparar coherencia entre algoritmos
6. Exportar resultados y visualizaciones

Autores: Proyecto Algoritmos - Universidad 2024
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import matplotlib.patches as patches
from matplotlib.figure import Figure
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional
import threading
from datetime import datetime
import os
import json

# Scipy para dendrogramas
from scipy.cluster.hierarchy import dendrogram

# Importar el analizador principal
try:
    from hierarchical_clustering_analyzer import HierarchicalClusteringAnalyzer, quick_hierarchical_analysis
except ImportError:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from hierarchical_clustering_analyzer import HierarchicalClusteringAnalyzer, quick_hierarchical_analysis

class HierarchicalClusteringGUI:
    """
    Interfaz gráfica completa para análisis de clustering jerárquico.
    
    Proporciona una interfaz de 6 pestañas para configuración, ejecución,
    visualización y comparación de algoritmos de clustering jerárquico.
    """
    
    def __init__(self, master=None, articles_data=None):
        """
        Inicializa la interfaz gráfica.
        
        Args:
            master: Ventana padre (opcional)
            articles_data: Datos de artículos precargados (opcional)
        """
        
        # Configurar ventana principal
        if master is None:
            self.root = tk.Tk()
            self.root.title("🌳 Análisis de Clustering Jerárquico - Requerimiento 4")
            self.root.geometry("1400x900")
            self.is_standalone = True
        else:
            self.root = master
            self.is_standalone = False
        
        # Datos y estado
        self.articles_data = articles_data or []
        self.analyzer = HierarchicalClusteringAnalyzer()
        self.analysis_results = {}
        self.dendrogram_figures = {}
        self.current_analysis_thread = None
        
        # Variables de configuración
        self.setup_variables()
        
        # Crear interfaz
        self.create_gui()
        
        # Configurar colores y estilo
        self.setup_styling()
        
        print("🖥️ Interfaz de Clustering Jerárquico inicializada")
        
    def setup_variables(self):
        """Configura las variables de tkinter para la interfaz."""
        
        # Variables de configuración
        self.distance_metric_var = tk.StringVar(value="cosine")
        self.min_clusters_var = tk.IntVar(value=2)
        self.max_clusters_var = tk.IntVar(value=8)
        self.max_features_var = tk.IntVar(value=1000)
        self.min_df_var = tk.IntVar(value=2)
        self.use_stemming_var = tk.BooleanVar(value=True)
        self.use_lemmatization_var = tk.BooleanVar(value=False)
        self.min_keyword_matches_var = tk.IntVar(value=1)
        
        # Variables de estado
        self.analysis_running_var = tk.BooleanVar(value=False)
        self.results_available_var = tk.BooleanVar(value=False)
        
        # Variables de texto para keywords personalizadas
        self.custom_keywords_var = tk.StringVar()
        
    def create_gui(self):
        """Crea la interfaz gráfica principal con sistema de pestañas."""
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nsew")
        
        # Configurar grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Título principal
        title_label = ttk.Label(
            main_frame, 
            text="🌳 Análisis de Clustering Jerárquico - Requerimiento 4",
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, pady=(0, 10), sticky="ew")
        
        # Sistema de pestañas
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=1, column=0, sticky="nsew")
        
        # Crear pestañas
        self.create_config_tab()
        self.create_execution_tab()
        self.create_dendrograms_tab()
        self.create_comparison_tab()
        # self.create_export_tab()
        self.create_help_tab()
        
    def create_config_tab(self):
        """Crea la pestaña de configuración de parámetros."""
        
        # Frame de la pestaña
        config_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(config_frame, text="⚙️ Configuración")
        
        # Configurar grid
        config_frame.columnconfigure(1, weight=1)
        
        row = 0
        
        # Sección: Filtrado de Artículos
        filtering_label = ttk.Label(config_frame, text="🔍 Filtrado de Artículos", font=("Arial", 12, "bold"))
        filtering_label.grid(row=row, column=0, columnspan=2, sticky="w", pady=(0, 10))
        row += 1
        
        # Palabras clave mínimas
        ttk.Label(config_frame, text="Coincidencias mínimas de keywords:").grid(row=row, column=0, sticky="w", pady=2)
        keyword_frame = ttk.Frame(config_frame)
        keyword_frame.grid(row=row, column=1, sticky="ew", pady=2)
        
        ttk.Spinbox(keyword_frame, from_=1, to=5, width=10, textvariable=self.min_keyword_matches_var).pack(side="left")
        ttk.Label(keyword_frame, text="(número mínimo de palabras clave de automatización por artículo)").pack(side="left", padx=(10, 0))
        row += 1
        
        # Keywords personalizadas
        ttk.Label(config_frame, text="Keywords personalizadas:").grid(row=row, column=0, sticky="nw", pady=5)
        keywords_frame = ttk.Frame(config_frame)
        keywords_frame.grid(row=row, column=1, sticky="ew", pady=5)
        keywords_frame.columnconfigure(0, weight=1)
        
        self.keywords_text = tk.Text(keywords_frame, height=4, width=60)
        keywords_scrollbar = ttk.Scrollbar(keywords_frame, orient="vertical", command=self.keywords_text.yview)
        self.keywords_text.configure(yscrollcommand=keywords_scrollbar.set)
        
        self.keywords_text.grid(row=0, column=0, sticky="ew")
        keywords_scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Texto de ayuda para keywords
        ttk.Label(keywords_frame, text="(separadas por comas, dejar vacío para usar palabras por defecto)", 
                 font=("Arial", 9)).grid(row=1, column=0, sticky="w")
        row += 1
        
        # Separador
        ttk.Separator(config_frame, orient="horizontal").grid(row=row, column=0, columnspan=2, sticky="ew", pady=20)
        row += 1
        
        # Sección: Preprocesamiento de Texto
        # preprocess_label = ttk.Label(config_frame, text="🔧 Preprocesamiento de Texto", font=("Arial", 12, "bold"))
        #preprocess_label.grid(row=row, column=0, columnspan=2, sticky="w", pady=(0, 10))
        # row += 1
        
        # Opciones de preprocesamiento
        # ttk.Checkbutton(config_frame, text="Aplicar stemming", variable=self.use_stemming_var).grid(row=row, column=0, columnspan=2, sticky="w", pady=2)
        # row += 1
        # ttk.Checkbutton(config_frame, text="Aplicar lemmatización", variable=self.use_lemmatization_var).grid(row=row, column=0, columnspan=2, sticky="w", pady=2)
        # row += 1
        
        # Separador
        # ttk.Separator(config_frame, orient="horizontal").grid(row=row, column=0, columnspan=2, sticky="ew", pady=20)
        # row += 1
        
        # Sección: Configuración TF-IDF
        tfidf_label = ttk.Label(config_frame, text="📊 Configuración TF-IDF", font=("Arial", 12, "bold"))
        tfidf_label.grid(row=row, column=0, columnspan=2, sticky="w", pady=(0, 10))
        row += 1
        
        # Máximo de características
        ttk.Label(config_frame, text="Máximo de características:").grid(row=row, column=0, sticky="w", pady=2)
        ttk.Spinbox(config_frame, from_=100, to=5000, width=15, textvariable=self.max_features_var).grid(row=row, column=1, sticky="w", pady=2)
        row += 1
        
        # Frecuencia mínima de documento
        ttk.Label(config_frame, text="Frecuencia mínima (min_df):").grid(row=row, column=0, sticky="w", pady=2)
        ttk.Spinbox(config_frame, from_=1, to=10, width=15, textvariable=self.min_df_var).grid(row=row, column=1, sticky="w", pady=2)
        row += 1
        
        # Separador
        ttk.Separator(config_frame, orient="horizontal").grid(row=row, column=0, columnspan=2, sticky="ew", pady=20)
        row += 1
        
        # Sección: Configuración de Clustering
        clustering_label = ttk.Label(config_frame, text="🌳 Configuración de Clustering", font=("Arial", 12, "bold"))
        clustering_label.grid(row=row, column=0, columnspan=2, sticky="w", pady=(0, 10))
        row += 1
        
        # Métrica de distancia
        ttk.Label(config_frame, text="Métrica de distancia:").grid(row=row, column=0, sticky="w", pady=2)
        distance_combo = ttk.Combobox(config_frame, textvariable=self.distance_metric_var, 
                                    values=["cosine", "euclidean", "manhattan"], state="readonly", width=15)
        distance_combo.grid(row=row, column=1, sticky="w", pady=2)
        row += 1
        
        # Rango de clusters
        ttk.Label(config_frame, text="Rango de clusters:").grid(row=row, column=0, sticky="w", pady=2)
        clusters_frame = ttk.Frame(config_frame)
        clusters_frame.grid(row=row, column=1, sticky="w", pady=2)
        
        ttk.Label(clusters_frame, text="Mín:").pack(side="left")
        ttk.Spinbox(clusters_frame, from_=2, to=20, width=8, textvariable=self.min_clusters_var).pack(side="left", padx=(5, 10))
        ttk.Label(clusters_frame, text="Máx:").pack(side="left")
        ttk.Spinbox(clusters_frame, from_=2, to=20, width=8, textvariable=self.max_clusters_var).pack(side="left", padx=5)
        row += 1
        
        # Botón de resetear configuración
        ttk.Button(config_frame, text="🔄 Resetear a valores por defecto", 
                  command=self.reset_configuration).grid(row=row+2, column=0, columnspan=2, pady=20)
        
    def create_execution_tab(self):
        """Crea la pestaña de ejecución del análisis."""
        
        exec_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(exec_frame, text="🚀 Ejecución")
        
        # Configurar grid
        exec_frame.columnconfigure(0, weight=1)
        exec_frame.rowconfigure(2, weight=1)
        
        # Información del dataset
        info_frame = ttk.LabelFrame(exec_frame, text="📊 Información del Dataset", padding="10")
        info_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        info_frame.columnconfigure(1, weight=1)
        
        # Labels de información
        self.total_articles_label = ttk.Label(info_frame, text="Total de artículos: No cargados")
        self.total_articles_label.grid(row=0, column=0, sticky="w", pady=2)
        
        self.filtered_articles_label = ttk.Label(info_frame, text="Artículos filtrados: --")
        self.filtered_articles_label.grid(row=1, column=0, sticky="w", pady=2)
        
        # Botón para cargar artículos (si no hay datos)
        if not self.articles_data:
            ttk.Button(info_frame, text="📂 Cargar Artículos", 
                      command=self.load_articles_placeholder).grid(row=0, column=1, sticky="e", padx=10)
        
        # Controles de ejecución
        controls_frame = ttk.LabelFrame(exec_frame, text="🎛️ Controles de Ejecución", padding="10")
        controls_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        
        # Botones principales
        buttons_frame = ttk.Frame(controls_frame)
        buttons_frame.pack(fill="x", pady=5)
        
        self.execute_button = ttk.Button(buttons_frame, text="🚀 Ejecutar Análisis Completo", 
                                       command=self.start_full_analysis, state="normal")
        self.execute_button.pack(side="left", padx=(0, 10))
        
        # .quick_button = ttk.Button(buttons_frame, text="⚡ Análisis Rápido", 
        #                             command=self.start_quick_analysis, state="normal")
        # self.quick_button.pack(side="left", padx=(0, 10))
        
        self.stop_button = ttk.Button(buttons_frame, text="⏹️ Detener", 
                                    command=self.stop_analysis, state="disabled")
        self.stop_button.pack(side="left")
        
        # Barra de progreso
        self.progress = ttk.Progressbar(controls_frame, mode='indeterminate')
        self.progress.pack(fill="x", pady=(10, 5))
        
        # Estado del análisis
        self.status_label = ttk.Label(controls_frame, text="⏳ Listo para ejecutar análisis")
        self.status_label.pack(anchor="w")
        
        # Log de ejecución
        log_frame = ttk.LabelFrame(exec_frame, text="📋 Log de Ejecución", padding="10")
        log_frame.grid(row=2, column=0, sticky="nsew", pady=(0, 10))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # Text widget para log
        self.log_text = tk.Text(log_frame, height=15, wrap="word", font=("Consolas", 9))
        log_scrollbar = ttk.Scrollbar(log_frame, orient="vertical", command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
        self.log_text.grid(row=0, column=0, sticky="nsew")
        log_scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Botón para limpiar log
        ttk.Button(log_frame, text="🗑️ Limpiar Log", 
                  command=self.clear_log).grid(row=1, column=0, sticky="w", pady=5)
        
    def create_dendrograms_tab(self):
        """Crea la pestaña de visualización de dendrogramas."""
        
        dendro_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(dendro_frame, text="🌲 Dendrogramas")
        
        # Configurar grid
        dendro_frame.columnconfigure(0, weight=1)
        dendro_frame.rowconfigure(1, weight=1)
        
        # Controles superiores
        controls_frame = ttk.Frame(dendro_frame)
        controls_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        # Selector de algoritmo
        ttk.Label(controls_frame, text="Algoritmo:").pack(side="left", padx=(0, 5))
        self.algorithm_combo = ttk.Combobox(controls_frame, 
                                          values=["ward", "complete", "average"], 
                                          state="readonly", width=15)
        self.algorithm_combo.pack(side="left", padx=(0, 15))
        self.algorithm_combo.bind('<<ComboboxSelected>>', self.on_algorithm_change)
        
        # Botones de control del dendrograma
        ttk.Button(controls_frame, text="🔄 Actualizar", 
                  command=self.update_dendrogram).pack(side="left", padx=(0, 10))
        # ttk.Button(controls_frame, text="💾 Guardar Dendrograma", 
        #          command=self.save_dendrogram).pack(side="left", padx=(0, 10))
        
        # Frame para el dendrograma
        self.dendrogram_frame = ttk.Frame(dendro_frame)
        self.dendrogram_frame.grid(row=1, column=0, sticky="nsew")
        self.dendrogram_frame.columnconfigure(0, weight=1)
        self.dendrogram_frame.rowconfigure(0, weight=1)
        
        # Placeholder inicial
        self.dendrogram_placeholder = ttk.Label(self.dendrogram_frame, 
                                              text="🌲 Los dendrogramas aparecerán aquí después del análisis",
                                              font=("Arial", 12))
        self.dendrogram_placeholder.grid(row=0, column=0)
        
    def create_comparison_tab(self):
        """Crea la pestaña de comparación de algoritmos."""
        
        comp_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(comp_frame, text="📊 Comparación")
        
        # Configurar grid
        comp_frame.columnconfigure(0, weight=1)
        comp_frame.rowconfigure(1, weight=1)
        
        # Título
        ttk.Label(comp_frame, text="📈 Comparación de Coherencia entre Algoritmos", 
                 font=("Arial", 14, "bold")).grid(row=0, column=0, pady=(0, 15))
        
        # Notebook interno para diferentes vistas de comparación
        self.comparison_notebook = ttk.Notebook(comp_frame)
        self.comparison_notebook.grid(row=1, column=0, sticky="nsew")
        
        # Pestaña de resumen
        self.create_comparison_summary_tab()
        
        # Pestaña de métricas detalladas
        # self.create_detailed_metrics_tab()
        
        # Pestaña de visualización comparativa
        # self.create_comparative_visualization_tab()
        
    def create_comparison_summary_tab(self):
        """Crea la sub-pestaña de resumen comparativo."""
        
        summary_frame = ttk.Frame(self.comparison_notebook, padding="15")
        self.comparison_notebook.add(summary_frame, text="📋 Resumen")
        
        # Frame para rankings
        rankings_frame = ttk.LabelFrame(summary_frame, text="🏆 Ranking de Algoritmos", padding="15")
        rankings_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        # Treeview para mostrar rankings
        columns = ("Posición", "Algoritmo", "Score Combinado", "Mejor N° Clusters", "Silhouette", "Calinski-Harabasz", "Davies-Bouldin")
        self.rankings_tree = ttk.Treeview(rankings_frame, columns=columns, show="headings", height=6)
        
        # Configurar columnas
        for col in columns:
            self.rankings_tree.heading(col, text=col)
            self.rankings_tree.column(col, width=120, anchor="center")
        
        # Scrollbar para treeview
        rankings_scroll = ttk.Scrollbar(rankings_frame, orient="vertical", command=self.rankings_tree.yview)
        self.rankings_tree.configure(yscrollcommand=rankings_scroll.set)
        
        self.rankings_tree.pack(side="left", fill="both", expand=True)
        rankings_scroll.pack(side="right", fill="y")
        
        # Frame para recomendación
        recommendation_frame = ttk.LabelFrame(summary_frame, text="💡 Recomendación", padding="15")
        recommendation_frame.pack(fill="x")
        
        self.recommendation_text = tk.Text(recommendation_frame, height=5, wrap="word", font=("Arial", 10))
        self.recommendation_text.pack(fill="x")
        
    def create_detailed_metrics_tab(self):
        """Crea la sub-pestaña de métricas detalladas."""
        
        metrics_frame = ttk.Frame(self.comparison_notebook, padding="15")
        self.comparison_notebook.add(metrics_frame, text="📊 Métricas Detalladas")
        
        # Frame para métricas por algoritmo
        self.metrics_details_frame = ttk.Frame(metrics_frame)
        self.metrics_details_frame.pack(fill="both", expand=True)
        
        # Placeholder inicial
        self.metrics_placeholder = ttk.Label(self.metrics_details_frame,
                                           text="📊 Las métricas detalladas aparecerán después del análisis",
                                           font=("Arial", 12))
        self.metrics_placeholder.pack(expand=True)
        
    def create_comparative_visualization_tab(self):
        """Crea la sub-pestaña de visualización comparativa."""
        
        viz_frame = ttk.Frame(self.comparison_notebook, padding="15")
        self.comparison_notebook.add(viz_frame, text="📈 Visualización")
        
        # Frame para gráficos comparativos
        self.comparison_viz_frame = ttk.Frame(viz_frame)
        self.comparison_viz_frame.pack(fill="both", expand=True)
        
        # Placeholder inicial
        self.viz_placeholder = ttk.Label(self.comparison_viz_frame,
                                       text="📈 Los gráficos comparativos aparecerán después del análisis",
                                       font=("Arial", 12))
        self.viz_placeholder.pack(expand=True)
        
    def create_export_tab(self):
        """Crea la pestaña de exportación de resultados."""
        
        export_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(export_frame, text="💾 Exportación")
        
        # Título
        ttk.Label(export_frame, text="💾 Exportación de Resultados", 
                 font=("Arial", 14, "bold")).grid(row=0, column=0, pady=(0, 20))
        
        # Sección de exportación de datos
        data_export_frame = ttk.LabelFrame(export_frame, text="📄 Exportación de Datos", padding="15")
        data_export_frame.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        
        # Botones de exportación de datos
        ttk.Button(data_export_frame, text="📄 Exportar Resultados (JSON)", 
                  command=self.export_results_json).pack(pady=5, fill="x")
        ttk.Button(data_export_frame, text="📊 Exportar Métricas (CSV)", 
                  command=self.export_metrics_csv).pack(pady=5, fill="x")
        ttk.Button(data_export_frame, text="📋 Generar Reporte (PDF)", 
                  command=self.generate_pdf_report).pack(pady=5, fill="x")
        
        # Sección de exportación de visualizaciones
        viz_export_frame = ttk.LabelFrame(export_frame, text="🖼️ Exportación de Visualizaciones", padding="15")
        viz_export_frame.grid(row=2, column=0, sticky="ew", pady=(0, 15))
        
        # Botones de exportación de visualizaciones
        ttk.Button(viz_export_frame, text="🌲 Guardar Todos los Dendrogramas", 
                  command=self.save_all_dendrograms).pack(pady=5, fill="x")
        ttk.Button(viz_export_frame, text="📈 Guardar Gráficos Comparativos", 
                  command=self.save_comparison_charts).pack(pady=5, fill="x")
        
        # Sección de configuración de exportación
        config_export_frame = ttk.LabelFrame(export_frame, text="⚙️ Configuración de Exportación", padding="15")
        config_export_frame.grid(row=3, column=0, sticky="ew")
        
        # Formato de imagen
        ttk.Label(config_export_frame, text="Formato de imagen:").pack(anchor="w")
        self.image_format_var = tk.StringVar(value="png")
        format_frame = ttk.Frame(config_export_frame)
        format_frame.pack(fill="x", pady=5)
        
        for fmt in ["png", "jpg", "svg", "pdf"]:
            ttk.Radiobutton(format_frame, text=fmt.upper(), variable=self.image_format_var, 
                           value=fmt).pack(side="left", padx=10)
        
        # DPI para imágenes
        dpi_frame = ttk.Frame(config_export_frame)
        dpi_frame.pack(fill="x", pady=5)
        ttk.Label(dpi_frame, text="DPI:").pack(side="left")
        self.dpi_var = tk.IntVar(value=300)
        ttk.Spinbox(dpi_frame, from_=72, to=600, width=10, textvariable=self.dpi_var).pack(side="left", padx=(5, 0))
        
    def create_help_tab(self):
        """Crea la pestaña de ayuda e información."""
        
        help_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(help_frame, text="❓ Ayuda")
        
        # Frame con scroll para el contenido de ayuda
        help_canvas = tk.Canvas(help_frame)
        help_scrollbar = ttk.Scrollbar(help_frame, orient="vertical", command=help_canvas.yview)
        help_scrollable = ttk.Frame(help_canvas)
        
        help_scrollable.bind(
            "<Configure>",
            lambda e: help_canvas.configure(scrollregion=help_canvas.bbox("all"))
        )
        
        help_canvas.create_window((0, 0), window=help_scrollable, anchor="nw")
        help_canvas.configure(yscrollcommand=help_scrollbar.set)
        
        # Contenido de ayuda
        help_content = """
🌳 GUÍA DE ANÁLISIS DE CLUSTERING JERÁRQUICO

📋 DESCRIPCIÓN GENERAL:
Esta herramienta implementa el Requerimiento 4 del proyecto, realizando análisis 
de clustering jerárquico para identificar similitudes entre abstracts científicos 
relacionados con automatización.

🔍 ALGORITMOS IMPLEMENTADOS:

1. WARD LINKAGE:
   • Minimiza la varianza intra-cluster
   • Requiere distancia euclidiana
   • Produce clusters compactos y equilibrados
   • Recomendado para datos con estructura esférica

2. COMPLETE LINKAGE:
   • Usa la máxima distancia entre puntos de clusters diferentes
   • Produce clusters compactos
   • Sensible a outliers
   • Bueno para clusters de forma irregular

3. AVERAGE LINKAGE:
   • Usa la distancia promedio entre todos los pares de puntos
   • Balance entre single y complete linkage
   • Menos sensible a outliers que complete
   • Produce clusters de tamaño moderado

🛠️ PROCESO DE ANÁLISIS:

1. FILTRADO:
   • Se identifican artículos relacionados con automatización
   • Se usan palabras clave predefinidas o personalizadas
   • Configurable número mínimo de coincidencias

2. PREPROCESAMIENTO:
   • Tokenización y limpieza de texto
   • Eliminación de stopwords
   • Stemming o lemmatización opcional
   • Creación de matriz TF-IDF

3. CLUSTERING:
   • Aplicación de los tres algoritmos
   • Evaluación con múltiples números de clusters
   • Cálculo de métricas de coherencia

4. EVALUACIÓN:
   • Silhouette Score: Cohesión interna vs separación
   • Calinski-Harabasz: Varianza entre/dentro clusters
   • Davies-Bouldin: Compacidad y separación

📊 INTERPRETACIÓN DE MÉTRICAS:

• SILHOUETTE SCORE (0 a 1):
  - Cercano a 1: Clusters bien separados
  - Cercano a 0: Clusters superpuestos
  - Negativo: Asignación incorrecta

• CALINSKI-HARABASZ:
  - Valores más altos indican mejor separación
  - No tiene límite superior definido

• DAVIES-BOULDIN:
  - Valores más bajos son mejores
  - 0 sería la separación perfecta

🌲 DENDROGRAMAS:
Los dendrogramas muestran la jerarquía de agrupamiento:
• Altura: Distancia en la que se unen clusters
• Ramificación: Estructura de similitud
• Cortes horizontales: Diferentes números de clusters

💡 CONSEJOS DE USO:

1. CONFIGURACIÓN:
   • Usa más keywords para filtrado más estricto
   • Ajusta max_features según tamaño del dataset
   • Considera stemming para textos técnicos

2. INTERPRETACIÓN:
   • Compara múltiples algoritmos
   • Considera el contexto del dominio
   • Valida resultados manualmente

3. EXPORTACIÓN:
   • Guarda resultados para análisis posterior
   • Usa alta resolución para presentaciones
   • Incluye metadatos en exportaciones

⚠️ LIMITACIONES:

• Requiere mínimo 3 artículos para clustering
• Dependiente de calidad del filtrado inicial
• Métricas pueden ser sensibles a outliers
• Interpretación requiere conocimiento del dominio

🔧 SOLUCIÓN DE PROBLEMAS:

• Si pocos artículos filtrados: Reduce keywords o criterios
• Si clustering pobre: Ajusta preprocesamiento o TF-IDF
• Si dendrogramas confusos: Prueba diferentes métricas de distancia
• Si métricas inconsistentes: Valida calidad de datos de entrada
        """
        
        # Agregar contenido al frame scrolleable
        help_label = tk.Label(help_scrollable, text=help_content, font=("Consolas", 9), 
                             justify="left", anchor="nw", wraplength=700)
        help_label.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Posicionar elementos
        help_canvas.pack(side="left", fill="both", expand=True)
        help_scrollbar.pack(side="right", fill="y")
        
        # Configurar scroll del mouse
        def _on_mousewheel(event):
            help_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        help_canvas.bind("<MouseWheel>", _on_mousewheel)
        
    def setup_styling(self):
        """Configura estilos y colores de la interfaz."""
        
        style = ttk.Style()
        
        # Configurar algunos estilos personalizados si están disponibles
        try:
            style.theme_use('clam')  # Tema moderno
        except:
            pass  # Usar tema por defecto si no está disponible
    
    def log_message(self, message: str):
        """
        Añade un mensaje al log de ejecución.
        
        Args:
            message: Mensaje a añadir al log
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def clear_log(self):
        """Limpia el contenido del log."""
        self.log_text.delete(1.0, tk.END)
    
    def update_status(self, status: str):
        """
        Actualiza el estado mostrado en la interfaz.
        
        Args:
            status: Nuevo estado a mostrar
        """
        self.status_label.config(text=status)
        self.root.update_idletasks()
    
    def update_article_info(self):
        """Actualiza la información de artículos mostrada."""
        total = len(self.articles_data) if self.articles_data else 0
        self.total_articles_label.config(text=f"Total de artículos: {total}")
        
        if hasattr(self.analyzer, 'filtered_articles'):
            filtered = len(self.analyzer.filtered_articles)
            self.filtered_articles_label.config(text=f"Artículos filtrados: {filtered}")
    
    def reset_configuration(self):
        """Resetea la configuración a valores por defecto."""
        self.distance_metric_var.set("cosine")
        self.min_clusters_var.set(2)
        self.max_clusters_var.set(8)
        self.max_features_var.set(1000)
        self.min_df_var.set(2)
        self.use_stemming_var.set(True)
        self.use_lemmatization_var.set(False)
        self.min_keyword_matches_var.set(1)
        self.custom_keywords_var.set("")
        self.keywords_text.delete(1.0, tk.END)
        
        self.log_message("🔄 Configuración reseteada a valores por defecto")
    
    def load_articles_placeholder(self):
        """Placeholder para cargar artículos (implementar según necesidades)."""
        messagebox.showinfo("Información", 
                           "Esta función debe implementarse para cargar artículos desde archivo.\n\n"
                           "Por el momento, usa la integración con la interfaz principal.")
    
    def get_custom_keywords(self) -> Optional[List[str]]:
        """
        Obtiene las palabras clave personalizadas del texto.
        
        Returns:
            Lista de palabras clave personalizadas o None si está vacío
        """
        keywords_text = self.keywords_text.get(1.0, tk.END).strip()
        if not keywords_text:
            return None
        
        # Dividir por comas y limpiar
        keywords = [kw.strip().lower() for kw in keywords_text.split(',')]
        keywords = [kw for kw in keywords if kw]  # Eliminar vacíos
        
        return keywords if keywords else None
    
    def start_full_analysis(self):
        """Inicia el análisis completo en un hilo separado."""
        if not self.articles_data:
            messagebox.showwarning("Advertencia", "No hay artículos cargados para analizar.")
            return
        
        if self.analysis_running_var.get():
            messagebox.showwarning("Advertencia", "Ya hay un análisis en ejecución.")
            return
        
        # Configurar UI para análisis
        self.analysis_running_var.set(True)
        self.execute_button.config(state="disabled")
        #self.quick_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.progress.start()
        
        # Iniciar hilo de análisis
        self.current_analysis_thread = threading.Thread(target=self.run_full_analysis, daemon=True)
        self.current_analysis_thread.start()
    
    def start_quick_analysis(self):
        """Inicia el análisis rápido en un hilo separado."""
        if not self.articles_data:
            messagebox.showwarning("Advertencia", "No hay artículos cargados para analizar.")
            return
        
        if self.analysis_running_var.get():
            messagebox.showwarning("Advertencia", "Ya hay un análisis en ejecución.")
            return
        
        # Configurar UI para análisis
        self.analysis_running_var.set(True)
        self.execute_button.config(state="disabled")
        #self.quick_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.progress.start()
        
        # Iniciar hilo de análisis rápido
        self.current_analysis_thread = threading.Thread(target=self.run_quick_analysis, daemon=True)
        self.current_analysis_thread.start()
    
    def stop_analysis(self):
        """Detiene el análisis actual."""
        self.analysis_running_var.set(False)
        self.log_message("⏹️ Deteniendo análisis...")
        
        # Restaurar UI
        self.execute_button.config(state="normal")
        # self.quick_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.progress.stop()
        self.update_status("⏹️ Análisis detenido por el usuario")
    
    def run_full_analysis(self):
        """Ejecuta el análisis completo (función del hilo)."""
        try:
            self.update_status("🚀 Iniciando análisis completo...")
            self.log_message("🚀 Iniciando análisis de clustering jerárquico completo")
            
            # Obtener configuración
            custom_keywords = self.get_custom_keywords()
            
            # Configurar analizador
            self.analyzer.tfidf_config['max_features'] = self.max_features_var.get()
            self.analyzer.tfidf_config['min_df'] = self.min_df_var.get()
            
            # Paso 1: Filtrar artículos
            if not self.analysis_running_var.get():
                return
                
            self.update_status("🔍 Filtrando artículos relacionados con automatización...")
            self.log_message("🔍 Filtrando artículos por palabras clave de automatización...")
            
            filtered_articles = self.analyzer.filter_automation_articles(
                self.articles_data, 
                custom_keywords, 
                self.min_keyword_matches_var.get()
            )
            
            if len(filtered_articles) < 3:
                self.log_message(f"❌ Error: Solo {len(filtered_articles)} artículos filtrados. Mínimo requerido: 3")
                messagebox.showerror("Error", "Insuficientes artículos filtrados para análisis de clustering.\n"
                                            "Intenta reducir el número mínimo de coincidencias o ampliar las palabras clave.")
                return
            
            self.root.after(0, self.update_article_info)
            
            # Paso 2: Preprocesar textos
            if not self.analysis_running_var.get():
                return
                
            self.update_status("🔧 Preprocesando textos...")
            self.log_message("🔧 Preprocesando abstracts para análisis...")
            
            preprocessed_texts = self.analyzer.preprocess_texts(
                filtered_articles,
                use_stemming=self.use_stemming_var.get(),
                use_lemmatization=self.use_lemmatization_var.get()
            )
            
            # Paso 3: Crear matriz TF-IDF
            if not self.analysis_running_var.get():
                return
                
            self.update_status("📊 Creando matriz TF-IDF...")
            self.log_message("📊 Generando representación TF-IDF de documentos...")
            
            tfidf_matrix = self.analyzer.create_tfidf_matrix(preprocessed_texts)
            
            # Paso 4: Ejecutar clustering
            if not self.analysis_running_var.get():
                return
                
            self.update_status("🌳 Ejecutando clustering jerárquico...")
            self.log_message("🌳 Aplicando algoritmos de clustering jerárquico...")
            
            clustering_results = self.analyzer.perform_hierarchical_clustering(
                tfidf_matrix,
                distance_metric=self.distance_metric_var.get(),
                n_clusters_range=(self.min_clusters_var.get(), self.max_clusters_var.get())
            )
            
            # Paso 5: Evaluar coherencia
            if not self.analysis_running_var.get():
                return
                
            self.update_status("📊 Evaluando coherencia de algoritmos...")
            self.log_message("📊 Evaluando y comparando coherencia de algoritmos...")
            
            evaluation_results = self.analyzer.evaluate_clustering_coherence()
            
            # Obtener resumen completo
            self.analysis_results = self.analyzer.get_cluster_analysis_summary()
            
            # Actualizar interfaz con resultados
            self.root.after(0, self.update_results_display)
            
            self.log_message("✅ Análisis completo finalizado exitosamente")
            self.update_status("✅ Análisis completo finalizado")
            
        except Exception as e:
            error_msg = f"❌ Error en análisis: {str(e)}"
            self.log_message(error_msg)
            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
            
        finally:
            # Restaurar UI
            self.root.after(0, self.finish_analysis)
    
    def run_quick_analysis(self):
        """Ejecuta el análisis rápido (función del hilo)."""
        try:
            self.update_status("⚡ Iniciando análisis rápido...")
            self.log_message("⚡ Iniciando análisis rápido de clustering jerárquico")
            
            # Obtener configuración
            custom_keywords = self.get_custom_keywords()
            
            # Ejecutar análisis rápido
            results = quick_hierarchical_analysis(
                self.articles_data,
                custom_keywords=custom_keywords,
                distance_metric=self.distance_metric_var.get(),
                max_features=min(500, self.max_features_var.get())  # Reducir para análisis rápido
            )
            
            if 'error' in results:
                error_msg = f"❌ Error: {results['error']}"
                self.log_message(error_msg)
                self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
                return
            
            # Almacenar resultados
            self.analysis_results = results
            
            # Actualizar interfaz
            self.root.after(0, self.update_results_display)
            
            self.log_message("✅ Análisis rápido finalizado exitosamente")
            self.update_status("✅ Análisis rápido finalizado")
            
        except Exception as e:
            error_msg = f"❌ Error en análisis rápido: {str(e)}"
            self.log_message(error_msg)
            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
            
        finally:
            # Restaurar UI
            self.root.after(0, self.finish_analysis)
    
    def finish_analysis(self):
        """Restaura la UI después del análisis."""
        self.analysis_running_var.set(False)
        self.execute_button.config(state="normal")
        # self.quick_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.progress.stop()
        self.results_available_var.set(bool(self.analysis_results))
    
    def update_results_display(self):
        """Actualiza la visualización de resultados en todas las pestañas."""
        if not self.analysis_results:
            return
        
        # Actualizar selector de algoritmos
        algorithms = list(self.analysis_results.get('clustering_results', {}).keys())
        if algorithms:
            self.algorithm_combo['values'] = algorithms
            self.algorithm_combo.current(0)
        
        # Actualizar comparación
        self.update_comparison_display()
        
        # Actualizar dendrogramas
        self.update_dendrogram()
    
    def update_comparison_display(self):
        """Actualiza la display de comparación de algoritmos."""
        if not self.analysis_results or 'evaluation_metrics' not in self.analysis_results:
            return
        
        eval_metrics = self.analysis_results['evaluation_metrics']
        
        # Limpiar tabla de rankings
        for item in self.rankings_tree.get_children():
            self.rankings_tree.delete(item)
        
        # Llenar tabla de rankings
        rankings = eval_metrics.get('algorithm_rankings', [])
        for i, algo in enumerate(rankings):
            position = i + 1
            pos_icon = "🥇" if i == 0 else "🥈" if i == 1 else "🥉" if i == 2 else str(position)
            
            # Obtener métricas detalladas
            method_key = algo['method_key']
            detailed = eval_metrics.get('detailed_comparison', {}).get(method_key, {})
            
            values = (
                pos_icon,
                algo['name'],
                f"{algo['score']:.3f}",
                detailed.get('best_n_clusters', 'N/A'),
                f"{detailed.get('silhouette_score', 0):.3f}",
                f"{detailed.get('calinski_harabasz_score', 0):.1f}",
                f"{detailed.get('davies_bouldin_score', 0):.3f}"
            )
            
            self.rankings_tree.insert('', 'end', values=values)
        
        # Actualizar recomendación
        self.update_recommendation_text(eval_metrics)
    
    def update_recommendation_text(self, eval_metrics: Dict[str, Any]):
        """
        Actualiza el texto de recomendación basado en los resultados.
        
        Args:
            eval_metrics: Métricas de evaluación
        """
        self.recommendation_text.delete(1.0, tk.END)
        
        if not eval_metrics.get('algorithm_rankings'):
            self.recommendation_text.insert(tk.END, "No hay suficientes datos para generar recomendaciones.")
            return
        
        best_algo = eval_metrics['algorithm_rankings'][0]
        best_key = best_algo['method_key']
        best_details = eval_metrics['detailed_comparison'][best_key]
        
        recommendation = f"""🏆 ALGORITMO RECOMENDADO: {best_algo['name']}

📊 Rendimiento:
• Score combinado: {best_algo['score']:.3f}
• Número óptimo de clusters: {best_details['best_n_clusters']}
• Silhouette Score: {best_details['silhouette_score']:.3f}

💡 Interpretación:
"""
        
        # Añadir interpretación específica por algoritmo
        if best_key == 'ward':
            recommendation += """• Ward Linkage produce clusters compactos y bien balanceados
• Ideal para datos con estructura esférica o gaussiana
• Minimiza la varianza intra-cluster efectivamente"""
        elif best_key == 'complete':
            recommendation += """• Complete Linkage crea clusters compactos y bien separados
• Bueno para identificar grupos claramente diferenciados
• Puede ser sensible a outliers"""
        elif best_key == 'average':
            recommendation += """• Average Linkage ofrece un balance entre compacidad y robustez
• Menos sensible a outliers que Complete Linkage
• Produce clusters de tamaño moderado"""
        
        self.recommendation_text.insert(tk.END, recommendation)
    
    def on_algorithm_change(self, event=None):
        """Maneja el cambio de algoritmo seleccionado."""
        self.update_dendrogram()
    
    def update_dendrogram(self):
        """Actualiza el dendrograma mostrado."""
        if not self.analysis_results or not self.algorithm_combo.get():
            return
        
        algorithm = self.algorithm_combo.get()
        dendrogram_data = self.analysis_results.get('dendrogram_data', {})
        
        if algorithm not in dendrogram_data:
            return
        
        # Limpiar frame anterior
        for widget in self.dendrogram_frame.winfo_children():
            widget.destroy()
        
        # Crear nueva figura
        fig = Figure(figsize=(12, 8))
        ax = fig.add_subplot(111)
        
        try:
            # Obtener datos del dendrograma
            linkage_matrix = dendrogram_data[algorithm]['linkage_matrix']
            
            # Crear dendrograma
            dendro = dendrogram(
                linkage_matrix,
                ax=ax,
                leaf_rotation=90,
                leaf_font_size=8,
                distance_sort='descending',
                show_leaf_counts=True
            )
            
            # Configurar título y etiquetas
            method_name = dendrogram_data[algorithm]['method_name']
            ax.set_title(f'Dendrograma - {method_name}', fontsize=14, fontweight='bold')
            ax.set_xlabel('Artículos', fontsize=12)
            ax.set_ylabel('Distancia', fontsize=12)
            ax.grid(True, alpha=0.3)
            
            # Ajustar layout
            fig.tight_layout()
            
            # Agregar a interfaz
            canvas = FigureCanvasTkAgg(fig, self.dendrogram_frame)
            canvas.draw()
            canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")
            
            # Agregar toolbar de navegación
            toolbar = NavigationToolbar2Tk(canvas, self.dendrogram_frame)
            toolbar.update()
            toolbar.grid(row=1, column=0, sticky="ew")
            
            # Almacenar figura para exportación
            self.dendrogram_figures[algorithm] = fig
            
        except Exception as e:
            # Mostrar error en caso de fallo
            error_label = ttk.Label(self.dendrogram_frame, 
                                   text=f"❌ Error generando dendrograma: {str(e)}")
            error_label.grid(row=0, column=0)
    
    def save_dendrogram(self):
        """Guarda el dendrograma actual."""
        if not self.algorithm_combo.get() or self.algorithm_combo.get() not in self.dendrogram_figures:
            messagebox.showwarning("Advertencia", "No hay dendrograma disponible para guardar.")
            return
        
        algorithm = self.algorithm_combo.get()
        
        # Diálogo para guardar archivo
        filename = filedialog.asksaveasfilename(
            title="Guardar Dendrograma",
            defaultextension=f".{self.image_format_var.get()}",
            filetypes=[
                (f"{self.image_format_var.get().upper()} files", f"*.{self.image_format_var.get()}"),
                ("All files", "*.*")
            ]
        )
        
        if filename:
            try:
                fig = self.dendrogram_figures[algorithm]
                fig.savefig(filename, dpi=self.dpi_var.get(), bbox_inches='tight')
                self.log_message(f"💾 Dendrograma guardado: {filename}")
                messagebox.showinfo("Éxito", f"Dendrograma guardado exitosamente:\n{filename}")
            except Exception as e:
                error_msg = f"Error guardando dendrograma: {str(e)}"
                self.log_message(f"❌ {error_msg}")
                messagebox.showerror("Error", error_msg)
    
    def save_all_dendrograms(self):
        """Guarda todos los dendrogramas disponibles."""
        if not self.dendrogram_figures:
            messagebox.showwarning("Advertencia", "No hay dendrogramas disponibles para guardar.")
            return
        
        # Seleccionar directorio
        directory = filedialog.askdirectory(title="Seleccionar directorio para guardar dendrogramas")
        
        if directory:
            try:
                saved_count = 0
                for algorithm, fig in self.dendrogram_figures.items():
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = os.path.join(directory, f"dendrograma_{algorithm}_{timestamp}.{self.image_format_var.get()}")
                    fig.savefig(filename, dpi=self.dpi_var.get(), bbox_inches='tight')
                    saved_count += 1
                    self.log_message(f"💾 Dendrograma {algorithm} guardado: {filename}")
                
                messagebox.showinfo("Éxito", f"Se guardaron {saved_count} dendrogramas en:\n{directory}")
                
            except Exception as e:
                error_msg = f"Error guardando dendrogramas: {str(e)}"
                self.log_message(f"❌ {error_msg}")
                messagebox.showerror("Error", error_msg)
    
    def export_results_json(self):
        """Exporta los resultados del análisis a JSON."""
        if not self.analysis_results:
            messagebox.showwarning("Advertencia", "No hay resultados disponibles para exportar.")
            return
        
        # Diálogo para guardar archivo
        filename = filedialog.asksaveasfilename(
            title="Exportar Resultados JSON",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                # Usar el método del analizador si está disponible
                if hasattr(self.analyzer, 'export_results_to_json'):
                    saved_file = self.analyzer.export_results_to_json(filename)
                else:
                    # Exportación manual
                    import json
                    clean_results = self.analyzer._clean_for_json_export(self.analysis_results)
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(clean_results, f, indent=2, ensure_ascii=False, default=str)
                
                self.log_message(f"💾 Resultados exportados a JSON: {filename}")
                messagebox.showinfo("Éxito", f"Resultados exportados exitosamente:\n{filename}")
                
            except Exception as e:
                error_msg = f"Error exportando a JSON: {str(e)}"
                self.log_message(f"❌ {error_msg}")
                messagebox.showerror("Error", error_msg)
    
    def export_metrics_csv(self):
        """Exporta las métricas de evaluación a CSV."""
        messagebox.showinfo("Información", "Funcionalidad de exportación CSV en desarrollo.")
    
    def generate_pdf_report(self):
        """Genera un reporte completo en PDF."""
        messagebox.showinfo("Información", "Funcionalidad de reporte PDF en desarrollo.")
    
    def save_comparison_charts(self):
        """Guarda los gráficos comparativos."""
        messagebox.showinfo("Información", "Funcionalidad de gráficos comparativos en desarrollo.")
    
    def run_standalone(self):
        """Ejecuta la interfaz como aplicación independiente."""
        if self.is_standalone:
            self.root.mainloop()

# Función principal para uso independiente
def main():
    """Función principal para ejecutar la interfaz independientemente."""
    
    # Datos de prueba para demostración
    class MockArticle:
        def __init__(self, title, abstract):
            self.title = title
            self.abstract = abstract
    
    test_articles = [
        MockArticle(
            "Automated Manufacturing Systems in Industry 4.0",
            "This paper presents automated manufacturing systems using robotic automation and machine learning. "
            "Industrial automation and AI algorithms improve efficiency in smart production lines."
        ),
        MockArticle(
            "AI-Powered Educational Technology",
            "Artificial intelligence and automated tutoring systems enhance personalized learning experiences. "
            "Intelligent agents and natural language processing enable adaptive educational automation."
        ),
        MockArticle(
            "Autonomous Vehicle Navigation Systems", 
            "Self-driving cars use computer vision and deep learning for autonomous navigation and control. "
            "Robotic control systems and algorithmic decision making ensure safe automated driving."
        ),
        MockArticle(
            "Smart Home Automation Technologies",
            "Internet of things and intelligent systems enable comprehensive home automation solutions. "
            "Automated lighting, climate control, and security using machine learning optimization algorithms."
        ),
        MockArticle(
            "Healthcare Process Automation",
            "Workflow automation and expert systems improve healthcare delivery and patient outcomes. "
            "Automated diagnosis systems and intelligent decision support assist medical professionals efficiently."
        )
    ]
    
    # Crear y ejecutar interfaz
    app = HierarchicalClusteringGUI(articles_data=test_articles)
    print("🚀 Iniciando interfaz de Clustering Jerárquico...")
    print("📊 Datos de prueba cargados para demostración")
    app.run_standalone()

if __name__ == "__main__":
    main()