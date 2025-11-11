# categorical_gui.py - Interfaz Gráfica para Análisis Categorial (Requerimiento 3)
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import threading
import json
import os
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
from collections import Counter

from categorical_analyzer import CategoricalAnalyzer
from utils.bibtex_parser import BibtexParser

class CategoricalGUI:
    def __init__(self, parent=None):
        if parent is None:
            self.root = tk.Tk()
            self.root.title("🧠 Análisis Categorial - Requerimiento 3")
            self.root.geometry("1400x900")
        else:
            self.root = tk.Toplevel(parent)
            self.root.title("🧠 Análisis Categorial - Requerimiento 3")
            self.root.geometry("1400x900")
        
        self.analyzer = CategoricalAnalyzer()
        self.parser = BibtexParser()
        self.articles = []
        self.current_results = {}
        self.analysis_running = False
        
        self.create_interface()
    
    def create_interface(self):
        """Crea la interfaz completa para el análisis categorial"""
        
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Título y descripción
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill='x', pady=(0, 10))
        
        title_label = tk.Label(
            title_frame,
            text="🧠 Análisis Categorial de Frecuencia - Requerimiento 3",
            font=('Arial', 16, 'bold'),
            fg='#2c3e50'
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text=f"Categoría: {self.analyzer.category}",
            font=('Arial', 12),
            fg='#7f8c8d'
        )
        subtitle_label.pack()
        
        # Panel superior - Control y configuración
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill='x', pady=(0, 10))
        
        self.create_control_panel(top_frame)
        
        # Panel medio - Notebook con resultados
        middle_frame = ttk.Frame(main_frame)
        middle_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        # Crear notebook para diferentes vistas
        self.notebook = ttk.Notebook(middle_frame)
        self.notebook.pack(fill='both', expand=True)
        
        self.create_seed_words_tab()
        self.create_frequency_tab()
        self.create_discovered_tab() 
        self.create_precision_tab()
        self.create_visualization_tab()
    
    def create_control_panel(self, parent):
        """Panel de control principal"""
        control_frame = ttk.LabelFrame(parent, text="Control del Análisis", padding=10)
        control_frame.pack(fill='x')
        
        # Fila 1: Cargar archivo
        load_frame = ttk.Frame(control_frame)
        load_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(load_frame, text="Archivo BibTeX:").pack(side='left')
        # Usar archivo mejorado si existe
        default_file = "output/unified_cleaned.bib"
        self.file_var = tk.StringVar(value=default_file)
        ttk.Entry(load_frame, textvariable=self.file_var, width=50).pack(side='left', padx=(5, 5))
        ttk.Button(load_frame, text="📁", command=self.select_file).pack(side='left')
        ttk.Button(load_frame, text="📖 Cargar Artículos", command=self.load_articles).pack(side='left', padx=(5, 0))
        
        # Fila 2: Información y controles
        info_frame = ttk.Frame(control_frame)
        info_frame.pack(fill='x', pady=(0, 10))
        
        self.info_label = tk.Label(
            info_frame,
            text="Carga artículos para comenzar el análisis categorial",
            font=('Arial', 10),
            fg='#7f8c8d'
        )
        self.info_label.pack(side='left')
        
        # Fila 3: Botones de análisis
        buttons_frame = ttk.Frame(control_frame)
        buttons_frame.pack(fill='x')
        
        self.analyze_frequency_btn = ttk.Button(
            buttons_frame,
            text="📊 Analizar Frecuencias",
            command=self.analyze_frequencies,
            state='disabled'
        )
        self.analyze_frequency_btn.pack(side='left', padx=(0, 5))
        
        self.discover_words_btn = ttk.Button(
            buttons_frame,
            text="🔍 Descubrir Palabras",
            command=self.discover_words,
            state='disabled'
        )
        self.discover_words_btn.pack(side='left', padx=5)
        
        self.evaluate_precision_btn = ttk.Button(
            buttons_frame,
            text="📈 Evaluar Precisión",
            command=self.evaluate_precision,
            state='disabled'
        )
        self.evaluate_precision_btn.pack(side='left', padx=5)
        
        self.complete_analysis_btn = ttk.Button(
            buttons_frame,
            text="🚀 Análisis Completo",
            command=self.run_complete_analysis,
            state='disabled'
        )
        self.complete_analysis_btn.pack(side='left', padx=5)
        
        # Botones de exportación
        ttk.Button(
            buttons_frame,
            text="💾 Exportar JSON",
            command=self.export_json
        ).pack(side='right', padx=(5, 0))
        
        ttk.Button(
            buttons_frame,
            text="📄 Exportar PDF",
            command=self.export_pdf
        ).pack(side='right')
        
        # Barra de progreso
        self.progress_var = tk.StringVar(value="Listo para comenzar")
        ttk.Label(control_frame, textvariable=self.progress_var).pack(pady=(10, 5))
        
        self.progress_bar = ttk.Progressbar(control_frame, mode='indeterminate')
        self.progress_bar.pack(fill='x')
    
    def create_seed_words_tab(self):
        """Pestaña con información de palabras semilla"""
        self.seed_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.seed_tab, text="🌱 Palabras Semilla")
        
        # Frame de información
        info_frame = ttk.LabelFrame(self.seed_tab, text="Configuración del Análisis", padding=10)
        info_frame.pack(fill='x', padx=10, pady=10)
        
        # Mostrar categoría
        category_label = tk.Label(
            info_frame,
            text=f"📚 Categoría: {self.analyzer.category}",
            font=('Arial', 12, 'bold'),
            fg='#2980b9'
        )
        category_label.pack(anchor='w', pady=(0, 10))
        
        # Lista de palabras semilla
        seeds_frame = ttk.LabelFrame(self.seed_tab, text="Palabras Semilla Definidas", padding=10)
        seeds_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Crear treeview para palabras semilla
        self.seeds_tree = ttk.Treeview(
            seeds_frame,
            columns=('Variaciones',),
            show='tree headings',
            height=12
        )
        
        self.seeds_tree.heading('#0', text='Palabra/Frase Semilla')
        self.seeds_tree.heading('Variaciones', text='Variaciones de Búsqueda')
        
        self.seeds_tree.column('#0', width=300)
        self.seeds_tree.column('Variaciones', width=500)
        
        # Cargar palabras semilla
        for word_phrase in self.analyzer.seed_words:
            variations = ", ".join(self.analyzer.word_variations[word_phrase][:5])  # Mostrar solo primeras 5
            if len(self.analyzer.word_variations[word_phrase]) > 5:
                variations += f" ... (+{len(self.analyzer.word_variations[word_phrase]) - 5} más)"
            
            self.seeds_tree.insert(
                '',
                'end',
                text=word_phrase,
                values=(variations,)
            )
        
        seeds_scrollbar = ttk.Scrollbar(seeds_frame, orient='vertical', command=self.seeds_tree.yview)
        self.seeds_tree.configure(yscrollcommand=seeds_scrollbar.set)
        
        self.seeds_tree.pack(side='left', fill='both', expand=True)
        seeds_scrollbar.pack(side='right', fill='y')
    
    def create_frequency_tab(self):
        """Pestaña de resultados de frecuencia"""
        self.frequency_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.frequency_tab, text="📊 Frecuencias")
        
        # Resumen de frecuencias
        summary_frame = ttk.LabelFrame(self.frequency_tab, text="Resumen de Frecuencias", padding=10)
        summary_frame.pack(fill='x', padx=10, pady=10)
        
        self.frequency_summary = tk.Label(
            summary_frame,
            text="Ejecuta el análisis de frecuencias para ver resultados",
            font=('Arial', 10),
            bg='#ecf0f1',
            relief='sunken',
            padx=10,
            pady=10
        )
        self.frequency_summary.pack(fill='x')
        
        # Tabla detallada de frecuencias
        details_frame = ttk.LabelFrame(self.frequency_tab, text="Detalles por Palabra", padding=10)
        details_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        self.frequency_tree = ttk.Treeview(
            details_frame,
            columns=('Frecuencia', 'Artículos', 'Porcentaje'),
            show='tree headings'
        )
        
        self.frequency_tree.heading('#0', text='Palabra/Frase')
        self.frequency_tree.heading('Frecuencia', text='Frecuencia Total')
        self.frequency_tree.heading('Artículos', text='Artículos con Palabra')
        self.frequency_tree.heading('Porcentaje', text='% de Artículos')
        
        self.frequency_tree.column('#0', width=250)
        self.frequency_tree.column('Frecuencia', width=100)
        self.frequency_tree.column('Artículos', width=120)
        self.frequency_tree.column('Porcentaje', width=100)
        
        freq_scrollbar = ttk.Scrollbar(details_frame, orient='vertical', command=self.frequency_tree.yview)
        self.frequency_tree.configure(yscrollcommand=freq_scrollbar.set)
        
        self.frequency_tree.pack(side='left', fill='both', expand=True)
        freq_scrollbar.pack(side='right', fill='y')
    
    def create_discovered_tab(self):
        """Pestaña de palabras descubiertas"""
        self.discovered_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.discovered_tab, text="🔍 Palabras Descubiertas")
        
        # Configuración de descubrimiento
        config_frame = ttk.LabelFrame(self.discovered_tab, text="Configuración de Descubrimiento", padding=10)
        config_frame.pack(fill='x', padx=10, pady=10)
        
        config_inner = ttk.Frame(config_frame)
        config_inner.pack(fill='x')
        
        ttk.Label(config_inner, text="Máximo palabras:").pack(side='left')
        self.max_words_var = tk.IntVar(value=15)
        ttk.Spinbox(config_inner, from_=5, to=30, textvariable=self.max_words_var, width=5).pack(side='left', padx=(5, 15))
        
        ttk.Label(config_inner, text="Frecuencia mínima:").pack(side='left')
        self.min_freq_var = tk.IntVar(value=2)
        ttk.Spinbox(config_inner, from_=1, to=10, textvariable=self.min_freq_var, width=5).pack(side='left', padx=(5, 0))
        
        # Tabla de palabras descubiertas
        discovered_frame = ttk.LabelFrame(self.discovered_tab, text="Nuevas Palabras Asociadas", padding=10)
        discovered_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        self.discovered_tree = ttk.Treeview(
            discovered_frame,
            columns=('Puntuación', 'Frecuencia', 'Tipo'),
            show='tree headings'
        )
        
        self.discovered_tree.heading('#0', text='Palabra/Frase Descubierta')
        self.discovered_tree.heading('Puntuación', text='Puntuación')
        self.discovered_tree.heading('Frecuencia', text='Frecuencia')
        self.discovered_tree.heading('Tipo', text='Tipo')
        
        self.discovered_tree.column('#0', width=300)
        self.discovered_tree.column('Puntuación', width=100)
        self.discovered_tree.column('Frecuencia', width=100)
        self.discovered_tree.column('Tipo', width=100)
        
        disc_scrollbar = ttk.Scrollbar(discovered_frame, orient='vertical', command=self.discovered_tree.yview)
        self.discovered_tree.configure(yscrollcommand=disc_scrollbar.set)
        
        self.discovered_tree.pack(side='left', fill='both', expand=True)
        disc_scrollbar.pack(side='right', fill='y')
    
    def create_precision_tab(self):
        """Pestaña de evaluación de precisión"""
        self.precision_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.precision_tab, text="📈 Evaluación de Precisión")
        
        # Resumen de precisión
        precision_summary_frame = ttk.LabelFrame(self.precision_tab, text="Resumen de Precisión", padding=10)
        precision_summary_frame.pack(fill='x', padx=10, pady=10)
        
        self.precision_summary = tk.Label(
            precision_summary_frame,
            text="Ejecuta la evaluación de precisión para ver resultados",
            font=('Arial', 10),
            bg='#ecf0f1',
            relief='sunken',
            padx=10,
            pady=10
        )
        self.precision_summary.pack(fill='x')
        
        # Tabla detallada de precisión
        precision_details_frame = ttk.LabelFrame(self.precision_tab, text="Precisión por Palabra", padding=10)
        precision_details_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        self.precision_tree = ttk.Treeview(
            precision_details_frame,
            columns=('Precisión', 'Similitud Máx', 'Similitud Prom', 'Más Similar', 'Categoría'),
            show='tree headings'
        )
        
        headers = ['Palabra', 'Precisión', 'Sim. Máx', 'Sim. Prom', 'Más Similar A', 'Categoría']
        for i, (col, header) in enumerate(zip(['#0'] + list(self.precision_tree['columns']), headers)):
            self.precision_tree.heading(col, text=header)
            if i == 0:
                self.precision_tree.column(col, width=200)
            elif i == 4:  # Más Similar A
                self.precision_tree.column(col, width=150)
            else:
                self.precision_tree.column(col, width=80)
        
        precision_scrollbar = ttk.Scrollbar(precision_details_frame, orient='vertical', command=self.precision_tree.yview)
        self.precision_tree.configure(yscrollcommand=precision_scrollbar.set)
        
        self.precision_tree.pack(side='left', fill='both', expand=True)
        precision_scrollbar.pack(side='right', fill='y')
    
    def create_visualization_tab(self):
        """Pestaña de visualizaciones"""
        self.viz_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.viz_tab, text="📊 Visualizaciones")
        
        # Frame de controles
        viz_controls = ttk.LabelFrame(self.viz_tab, text="Controles de Visualización", padding=10)
        viz_controls.pack(fill='x', padx=10, pady=10)
        
        ttk.Button(viz_controls, text="📊 Gráfico Frecuencias", command=self.plot_frequency_chart).pack(side='left')
        ttk.Button(viz_controls, text="🔍 Top Palabras Descubiertas", command=self.plot_discovered_words).pack(side='left', padx=(5, 0))
        ttk.Button(viz_controls, text="📈 Distribución Precisión", command=self.plot_precision_distribution).pack(side='left', padx=(5, 0))
        ttk.Button(viz_controls, text="🎯 Mapa de Precisión", command=self.plot_precision_map).pack(side='left', padx=(5, 0))
        
        # Frame para matplotlib
        viz_frame = ttk.Frame(self.viz_tab)
        viz_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Crear figura matplotlib
        self.fig, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(12, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, viz_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
    
    # ===================== MÉTODOS DE FUNCIONALIDAD =====================
    
    def select_file(self):
        """Seleccionar archivo BibTeX"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar archivo BibTeX",
            filetypes=[("BibTeX files", "*.bib"), ("All files", "*.*")]
        )
        if file_path:
            self.file_var.set(file_path)
    
    def load_articles(self):
        """Cargar artículos desde archivo BibTeX"""
        try:
            file_path = self.file_var.get()
            if not file_path:
                messagebox.showerror("Error", "Selecciona un archivo BibTeX")
                return
            
            # Cargar artículos
            self.articles = self.parser.parse_bibtex_file(file_path)
            
            if not self.articles:
                messagebox.showerror("Error", "No se pudieron cargar artículos del archivo")
                return
            
            # Contar artículos con abstract
            articles_with_abstract = sum(1 for article in self.articles if hasattr(article, 'abstract') and article.abstract)
            
            # Actualizar información
            self.info_label.config(
                text=f"✅ Cargados {len(self.articles)} artículos ({articles_with_abstract} con abstract)",
                fg='#27ae60'
            )
            
            # Habilitar botones
            self.analyze_frequency_btn.config(state='normal')
            self.complete_analysis_btn.config(state='normal')
            
            messagebox.showinfo("Éxito", f"Cargados {len(self.articles)} artículos correctamente")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando artículos: {e}")
    
    def analyze_frequencies(self):
        """Analizar frecuencias de palabras semilla"""
        if not self.articles:
            messagebox.showerror("Error", "Primero carga los artículos")
            return
        
        def analysis_thread():
            try:
                self.analysis_running = True
                self._set_buttons_state('disabled')
                self.progress_bar.start(10)
                self.progress_var.set("Analizando frecuencias...")
                
                # Ejecutar análisis
                results = self.analyzer.analyze_frequency(self.articles)
                
                # Actualizar interfaz
                self._update_frequency_results(results)
                
                # Habilitar siguiente paso
                self.discover_words_btn.config(state='normal')
                
                messagebox.showinfo("Éxito", "Análisis de frecuencias completado")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error en análisis de frecuencias: {e}")
            finally:
                self.analysis_running = False
                self._set_buttons_state('normal')
                self.progress_bar.stop()
                self.progress_var.set("Listo")
        
        threading.Thread(target=analysis_thread, daemon=True).start()
    
    def discover_words(self):
        """Descubrir nuevas palabras relacionadas"""
        if not self.analyzer.frequency_results:
            messagebox.showerror("Error", "Primero ejecuta el análisis de frecuencias")
            return
        
        def discovery_thread():
            try:
                self.analysis_running = True
                self._set_buttons_state('disabled')
                self.progress_bar.start(10)
                self.progress_var.set("Descubriendo palabras relacionadas...")
                
                # Ejecutar descubrimiento
                max_words = self.max_words_var.get()
                min_freq = self.min_freq_var.get()
                
                results = self.analyzer.discover_related_words(max_words, min_freq)
                
                # Actualizar interfaz
                self._update_discovered_results(results)
                
                # Habilitar siguiente paso
                self.evaluate_precision_btn.config(state='normal')
                
                messagebox.showinfo("Éxito", f"Descubiertas {len(results)} palabras relacionadas")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error descubriendo palabras: {e}")
            finally:
                self.analysis_running = False
                self._set_buttons_state('normal')
                self.progress_bar.stop()
                self.progress_var.set("Listo")
        
        threading.Thread(target=discovery_thread, daemon=True).start()
    
    def evaluate_precision(self):
        """Evaluar precisión de palabras descubiertas"""
        if not self.analyzer.discovered_words:
            messagebox.showerror("Error", "Primero descubre palabras relacionadas")
            return
        
        def evaluation_thread():
            try:
                self.analysis_running = True
                self._set_buttons_state('disabled')
                self.progress_bar.start(10)
                self.progress_var.set("Evaluando precisión...")
                
                # Ejecutar evaluación
                results = self.analyzer.evaluate_precision()
                
                # Actualizar interfaz
                self._update_precision_results(results)
                
                messagebox.showinfo("Éxito", f"Precisión evaluada para {len(results)} palabras")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error evaluando precisión: {e}")
            finally:
                self.analysis_running = False
                self._set_buttons_state('normal')
                self.progress_bar.stop()
                self.progress_var.set("Listo")
        
        threading.Thread(target=evaluation_thread, daemon=True).start()
    
    def run_complete_analysis(self):
        """Ejecutar análisis completo del Requerimiento 3"""
        if not self.articles:
            messagebox.showerror("Error", "Primero carga los artículos")
            return
        
        response = messagebox.askyesno(
            "Confirmar Análisis Completo",
            f"¿Ejecutar análisis categorial completo para {len(self.articles)} artículos?\n\n"
            "Esto incluye:\n"
            "• Análisis de frecuencias\n"
            "• Descubrimiento de palabras\n" 
            "• Evaluación de precisión\n\n"
            "El proceso puede tomar varios minutos."
        )
        
        if not response:
            return
        
        def complete_analysis_thread():
            try:
                self.analysis_running = True
                self._set_buttons_state('disabled')
                self.progress_bar.start(10)
                self.progress_var.set("Ejecutando análisis completo...")
                
                # Configurar parámetros
                max_words = self.max_words_var.get()
                min_freq = self.min_freq_var.get()
                
                # Actualizar analyzer con parámetros personalizados
                original_discover = self.analyzer.discover_related_words
                
                def custom_discover():
                    return original_discover(max_words, min_freq)
                
                self.analyzer.discover_related_words_custom = custom_discover
                
                # Ejecutar análisis completo
                self.current_results = self.analyzer.run_complete_analysis(self.articles)
                
                # Actualizar todas las interfaces
                self._update_frequency_results(self.analyzer.frequency_results)
                self._update_discovered_results(self.analyzer.discovered_words)
                self._update_precision_results(self.analyzer.precision_scores)
                
                # Generar visualizaciones
                self.plot_frequency_chart()
                
                # Habilitar todos los botones
                self.discover_words_btn.config(state='normal')
                self.evaluate_precision_btn.config(state='normal')
                
                # Cambiar a pestaña de frecuencias
                self.notebook.select(1)
                
                messagebox.showinfo("Éxito", "¡Análisis categorial completo terminado!")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error en análisis completo: {e}")
            finally:
                self.analysis_running = False
                self._set_buttons_state('normal')
                self.progress_bar.stop()
                self.progress_var.set("Listo")
        
        threading.Thread(target=complete_analysis_thread, daemon=True).start()
    
    # ===================== MÉTODOS DE ACTUALIZACIÓN DE INTERFAZ =====================
    
    def _update_frequency_results(self, results):
        """Actualizar pestaña de frecuencias con resultados"""
        # Limpiar tabla
        for item in self.frequency_tree.get_children():
            self.frequency_tree.delete(item)
        
        # Calcular estadísticas
        total_occurrences = sum(data['count'] for data in results.values())
        total_articles = len(self.analyzer.abstracts_analyzed)
        
        # Actualizar resumen
        summary_text = f"""📊 RESUMEN DE FRECUENCIAS:
• Total de ocurrencias: {total_occurrences}
• Artículos analizados: {total_articles}
• Palabras con al menos 1 ocurrencia: {sum(1 for data in results.values() if data['count'] > 0)}
• Promedio de ocurrencias por artículo: {total_occurrences / total_articles:.2f}"""
        
        self.frequency_summary.config(text=summary_text, bg='#d5dbdb' if total_occurrences > 0 else '#ecf0f1')
        
        # Cargar datos en tabla (ordenados por frecuencia)
        sorted_results = sorted(results.items(), key=lambda x: x[1]['count'], reverse=True)
        
        for word_phrase, data in sorted_results:
            articles_count = len(data['articles'])
            percentage = data.get('frequency_percent', 0)
            
            # Color coding basado en frecuencia
            tags = []
            if data['count'] == 0:
                tags = ['low']
            elif data['count'] < 5:
                tags = ['medium']  
            else:
                tags = ['high']
            
            item_id = self.frequency_tree.insert(
                '',
                'end',
                text=word_phrase,
                values=(data['count'], articles_count, f"{percentage:.1f}%"),
                tags=tags
            )
        
        # Configurar colores para tags
        self.frequency_tree.tag_configure('high', background='#d5f4e6')
        self.frequency_tree.tag_configure('medium', background='#fef9e7') 
        self.frequency_tree.tag_configure('low', background='#fadbd8')
    
    def _update_discovered_results(self, results):
        """Actualizar pestaña de palabras descubiertas"""
        # Limpiar tabla
        for item in self.discovered_tree.get_children():
            self.discovered_tree.delete(item)
        
        # Cargar nuevas palabras
        for word_data in results:
            word = word_data['word']
            score = word_data['score']
            frequency = word_data['frequency']
            word_type = word_data['type']
            
            # Determinar color basado en puntuación
            tags = []
            if score >= 0.7:
                tags = ['high_score']
            elif score >= 0.4:
                tags = ['medium_score']
            else:
                tags = ['low_score']
            
            self.discovered_tree.insert(
                '',
                'end', 
                text=word,
                values=(f"{score:.3f}", frequency, word_type.title()),
                tags=tags
            )
        
        # Configurar colores
        self.discovered_tree.tag_configure('high_score', background='#d5f4e6')
        self.discovered_tree.tag_configure('medium_score', background='#fef9e7')
        self.discovered_tree.tag_configure('low_score', background='#fadbd8')
    
    def _update_precision_results(self, results):
        """Actualizar pestaña de precisión"""
        # Limpiar tabla
        for item in self.precision_tree.get_children():
            self.precision_tree.delete(item)
        
        if not results:
            return
        
        # Calcular estadísticas de resumen
        precisions = [data['precision_score'] for data in results.values()]
        avg_precision = sum(precisions) / len(precisions)
        high_precision_count = sum(1 for p in precisions if p >= 0.6)
        
        # Actualizar resumen
        summary_text = f"""📈 RESUMEN DE PRECISIÓN:
• Palabras evaluadas: {len(results)}
• Precisión promedio: {avg_precision:.3f}
• Palabras de alta precisión (≥0.6): {high_precision_count}
• Precisión máxima: {max(precisions):.3f}
• Precisión mínima: {min(precisions):.3f}"""
        
        self.precision_summary.config(text=summary_text, bg='#d5dbdb')
        
        # Cargar datos en tabla (ordenados por precisión)
        sorted_results = sorted(results.items(), key=lambda x: x[1]['precision_score'], reverse=True)
        
        for word, data in sorted_results:
            precision = data['precision_score']
            max_sim = data['max_similarity']
            avg_sim = data['avg_similarity'] 
            most_similar = data['most_similar_seed']
            category = data['precision_category']
            
            # Color coding basado en precisión
            tags = []
            if precision >= 0.8:
                tags = ['very_high']
            elif precision >= 0.6:
                tags = ['high']
            elif precision >= 0.4:
                tags = ['medium']
            else:
                tags = ['low']
            
            self.precision_tree.insert(
                '',
                'end',
                text=word,
                values=(
                    f"{precision:.3f}",
                    f"{max_sim:.3f}",
                    f"{avg_sim:.3f}",
                    most_similar[:20] + "..." if len(most_similar) > 20 else most_similar,
                    category
                ),
                tags=tags
            )
        
        # Configurar colores
        self.precision_tree.tag_configure('very_high', background='#d4edda')
        self.precision_tree.tag_configure('high', background='#d5f4e6')
        self.precision_tree.tag_configure('medium', background='#fef9e7')
        self.precision_tree.tag_configure('low', background='#f8d7da')
    
    # ===================== MÉTODOS DE VISUALIZACIÓN =====================
    
    def plot_frequency_chart(self):
        """Generar gráfico de frecuencias"""
        if not self.analyzer.frequency_results:
            return
        
        self.ax1.clear()
        
        # Preparar datos
        words = []
        frequencies = []
        
        for word, data in self.analyzer.frequency_results.items():
            if data['count'] > 0:  # Solo mostrar palabras con ocurrencias
                words.append(word[:15] + "..." if len(word) > 15 else word)
                frequencies.append(data['count'])
        
        if not words:
            self.ax1.text(0.5, 0.5, 'No hay datos de frecuencia', ha='center', va='center', transform=self.ax1.transAxes)
            self.canvas.draw()
            return
        
        # Crear gráfico de barras
        bars = self.ax1.bar(words, frequencies, color='#3498db', alpha=0.7)
        
        # Personalizar
        self.ax1.set_title('Frecuencia de Palabras Semilla', fontweight='bold')
        self.ax1.set_ylabel('Frecuencia')
        self.ax1.tick_params(axis='x', rotation=45)
        
        # Añadir valores en las barras
        for bar, freq in zip(bars, frequencies):
            height = bar.get_height()
            self.ax1.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                         str(freq), ha='center', va='bottom')
        
        self.ax1.grid(axis='y', alpha=0.3)
        self.fig.tight_layout()
        self.canvas.draw()
    
    def plot_discovered_words(self):
        """Generar gráfico de palabras descubiertas"""
        if not self.analyzer.discovered_words:
            return
        
        self.ax2.clear()
        
        # Preparar datos (top 10)
        top_words = self.analyzer.discovered_words[:10]
        words = [item['word'][:12] + "..." if len(item['word']) > 12 else item['word'] for item in top_words]
        scores = [item['score'] for item in top_words]
        
        # Crear gráfico horizontal
        bars = self.ax2.barh(words, scores, color='#e74c3c', alpha=0.7)
        
        # Personalizar
        self.ax2.set_title('Top 10 Palabras Descubiertas', fontweight='bold')
        self.ax2.set_xlabel('Puntuación')
        
        # Añadir valores
        for bar, score in zip(bars, scores):
            width = bar.get_width()
            self.ax2.text(width + 0.01, bar.get_y() + bar.get_height()/2.,
                         f'{score:.3f}', ha='left', va='center')
        
        self.ax2.grid(axis='x', alpha=0.3)
        self.fig.tight_layout()
        self.canvas.draw()
    
    def plot_precision_distribution(self):
        """Generar distribución de precisión"""
        if not self.analyzer.precision_scores:
            return
        
        self.ax1.clear()
        
        precisions = [data['precision_score'] for data in self.analyzer.precision_scores.values()]
        
        # Histograma
        self.ax1.hist(precisions, bins=10, alpha=0.7, color='#9b59b6', edgecolor='black')
        
        # Línea de promedio
        mean_precision = np.mean(precisions)
        self.ax1.axvline(mean_precision, color='red', linestyle='--', 
                        label=f'Promedio: {mean_precision:.3f}')
        
        self.ax1.set_title('Distribución de Precisión', fontweight='bold')
        self.ax1.set_xlabel('Precisión')
        self.ax1.set_ylabel('Frecuencia')
        self.ax1.legend()
        self.ax1.grid(alpha=0.3)
        
        self.fig.tight_layout()
        self.canvas.draw()
    
    def plot_precision_map(self):
        """Generar mapa de precisión por categoría"""
        if not self.analyzer.precision_scores:
            return
        
        self.ax2.clear()
        
        # Agrupar por categoría de precisión
        categories = {}
        for word, data in self.analyzer.precision_scores.items():
            category = data['precision_category']
            if category not in categories:
                categories[category] = 0
            categories[category] += 1
        
        # Crear gráfico de pie
        if categories:
            colors = {'Muy Alta': '#2ecc71', 'Alta': '#f39c12', 'Media': '#e67e22', 
                     'Baja': '#e74c3c', 'Muy Baja': '#95a5a6'}
            
            wedges, texts, autotexts = self.ax2.pie(
                categories.values(),
                labels=categories.keys(),
                autopct='%1.1f%%',
                colors=[colors.get(cat, '#bdc3c7') for cat in categories.keys()],
                startangle=90
            )
            
            self.ax2.set_title('Distribución por Categoría de Precisión', fontweight='bold')
        
        self.fig.tight_layout()
        self.canvas.draw()
    
    # ===================== MÉTODOS DE EXPORTACIÓN =====================
    
    def export_json(self):
        """Exportar resultados a JSON"""
        try:
            if not self.analyzer.frequency_results:
                messagebox.showwarning("Advertencia", "No hay resultados para exportar")
                return
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"categorical_analysis_{timestamp}.json"
            
            report = self.analyzer.generate_report()
            
            # Guardar con mejor manejo de encoding
            with open(filename, 'w', encoding='utf-8', errors='ignore') as f:
                json.dump(report, f, indent=2, ensure_ascii=False, default=str)
            
            messagebox.showinfo("Éxito", f"Resultados exportados a: {filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error exportando JSON: {e}")
    
    def export_pdf(self):
        """Exportar resultados a PDF"""
        try:
            if not self.analyzer.frequency_results:
                messagebox.showwarning("Advertencia", "No hay resultados para exportar")
                return
            
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"categorical_analysis_report_{timestamp}.pdf"
            
            # Crear documento
            doc = SimpleDocTemplate(filename, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            
            # Título
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                textColor=colors.darkblue,
                spaceAfter=30,
                alignment=1  # Center
            )
            
            story.append(Paragraph("🧠 Análisis Categorial - Requerimiento 3", title_style))
            story.append(Paragraph(f"Categoría: {self.analyzer.category}", styles['Heading2']))
            story.append(Spacer(1, 20))
            
            # Resumen ejecutivo
            if hasattr(self.analyzer, 'current_results') and self.analyzer.current_results:
                summary = self.analyzer.current_results.get('summary', {})
                
                summary_text = f"""
                <b>Resumen Ejecutivo:</b><br/>
                • Total de artículos analizados: {len(self.analyzer.abstracts_analyzed)}<br/>
                • Total de ocurrencias: {summary.get('total_seed_word_occurrences', 0)}<br/>
                • Palabra más frecuente: {summary.get('most_frequent_seed_word', 'N/A')}<br/>
                • Nuevas palabras descubiertas: {summary.get('discovered_words_count', 0)}<br/>
                • Precisión promedio: {summary.get('average_precision', 0):.3f}<br/>
                • Palabras de alta precisión: {summary.get('high_precision_words_count', 0)}
                """
                
                story.append(Paragraph(summary_text, styles['Normal']))
                story.append(Spacer(1, 20))
            
            # Tabla de frecuencias
            story.append(Paragraph("📊 Frecuencias de Palabras Semilla", styles['Heading2']))
            
            freq_data = [['Palabra/Frase', 'Frecuencia', 'Artículos', 'Porcentaje']]
            
            for word, data in sorted(self.analyzer.frequency_results.items(), 
                                   key=lambda x: x[1]['count'], reverse=True):
                articles_count = len(data['articles'])
                percentage = data.get('frequency_percent', 0)
                freq_data.append([
                    word[:30] + "..." if len(word) > 30 else word,
                    str(data['count']),
                    str(articles_count),
                    f"{percentage:.1f}%"
                ])
            
            freq_table = Table(freq_data, colWidths=[3*inch, 1*inch, 1*inch, 1*inch])
            freq_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(freq_table)
            story.append(Spacer(1, 20))
            
            # Palabras descubiertas
            if self.analyzer.discovered_words:
                story.append(Paragraph("🔍 Palabras Descubiertas", styles['Heading2']))
                
                disc_data = [['Palabra/Frase', 'Puntuación', 'Frecuencia', 'Tipo']]
                
                for word_data in self.analyzer.discovered_words[:15]:  # Top 15
                    disc_data.append([
                        word_data['word'][:35] + "..." if len(word_data['word']) > 35 else word_data['word'],
                        f"{word_data['score']:.3f}",
                        str(word_data['frequency']),
                        word_data['type'].title()
                    ])
                
                disc_table = Table(disc_data, colWidths=[3*inch, 1*inch, 1*inch, 1*inch])
                disc_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                story.append(disc_table)
                story.append(Spacer(1, 20))
            
            # Evaluación de precisión
            if self.analyzer.precision_scores:
                story.append(Paragraph("📈 Evaluación de Precisión", styles['Heading2']))
                
                prec_data = [['Palabra', 'Precisión', 'Categoría', 'Más Similar A']]
                
                sorted_precision = sorted(self.analyzer.precision_scores.items(), 
                                        key=lambda x: x[1]['precision_score'], reverse=True)
                
                for word, data in sorted_precision[:10]:  # Top 10
                    prec_data.append([
                        word[:25] + "..." if len(word) > 25 else word,
                        f"{data['precision_score']:.3f}",
                        data['precision_category'],
                        data['most_similar_seed'][:20] + "..." if len(data['most_similar_seed']) > 20 else data['most_similar_seed']
                    ])
                
                prec_table = Table(prec_data, colWidths=[2*inch, 1*inch, 1.5*inch, 1.5*inch])
                prec_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                story.append(prec_table)
            
            # Generar PDF
            doc.build(story)
            
            messagebox.showinfo("Éxito", f"Reporte PDF generado: {filename}")
            
        except ImportError:
            messagebox.showerror("Error", "ReportLab no está instalado. Instala con: pip install reportlab")
        except Exception as e:
            messagebox.showerror("Error", f"Error exportando PDF: {e}")
    
    # ===================== MÉTODOS AUXILIARES =====================
    
    def _set_buttons_state(self, state):
        """Cambiar estado de todos los botones de análisis"""
        buttons = [
            self.analyze_frequency_btn,
            self.discover_words_btn,
            self.evaluate_precision_btn,
            self.complete_analysis_btn
        ]
        
        for btn in buttons:
            if state == 'normal' and btn == self.analyze_frequency_btn:
                btn.config(state='normal' if self.articles else 'disabled')
            else:
                btn.config(state=state)
    
    def run(self):
        """Ejecutar la aplicación"""
        if hasattr(self, 'root'):
            self.root.mainloop()


if __name__ == "__main__":
    app = CategoricalGUI()
    app.run()