# similarity_gui.py - Interfaz Gráfica Especializada para Análisis de Similitud
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
from datetime import datetime
import threading
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

from similarity.similarity_analyzer import SimilarityAnalyzer
from utils.bibtex_parser import BibtexParser

class SimilarityGUI:
    def __init__(self, parent=None):
        if parent is None:
            self.root = tk.Tk()
            self.root.title("📊 Análisis de Similitud Textual")
            self.root.geometry("1400x900")
        else:
            self.root = tk.Toplevel(parent)
            self.root.title("📊 Análisis de Similitud Textual")
            self.root.geometry("1400x900")
        
        self.analyzer = SimilarityAnalyzer()
        self.parser = BibtexParser()
        self.articles = []
        self.current_results = {}
        
        self.create_interface()
    
    def create_interface(self):
        """Crea la interfaz completa para análisis de similitud"""
        
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Título
        title_label = tk.Label(
            main_frame,
            text="📊 Análisis de Similitud Textual - Requerimiento 2",
            font=('Arial', 16, 'bold'),
            fg='#2c3e50'
        )
        title_label.pack(pady=(0, 10))
        
        # Panel izquierdo - Control y selección
        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        self.create_control_panel(left_frame)
        self.create_articles_panel(left_frame)
        
        # Panel derecho - Resultados y visualización
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side='right', fill='both', expand=True, padx=(5, 0))
        
        self.create_results_panel(right_frame)
        self.create_visualization_panel(right_frame)
    
    def create_control_panel(self, parent):
        """Panel de control principal"""
        control_frame = ttk.LabelFrame(parent, text="Control de Análisis", padding=10)
        control_frame.pack(fill='x', pady=(0, 10))
        
        # Cargar archivo
        load_frame = ttk.Frame(control_frame)
        load_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(load_frame, text="Archivo BibTeX:").pack(side='left')
        self.file_var = tk.StringVar(value="output/unified_cleaned.bib")
        ttk.Entry(load_frame, textvariable=self.file_var, width=40).pack(side='left', padx=(5, 5))
        ttk.Button(load_frame, text="📁", command=self.select_file).pack(side='left')
        ttk.Button(load_frame, text="📖 Cargar", command=self.load_articles).pack(side='left', padx=(5, 0))
        
        # Botones de análisis
        analysis_frame = ttk.Frame(control_frame)
        analysis_frame.pack(fill='x')
        
        ttk.Button(
            analysis_frame,
            text="🎯 Seleccionar Artículos",
            command=self.select_articles_for_analysis
        ).pack(side='left', padx=(0, 5))
        
        self.analyze_btn = ttk.Button(
            analysis_frame,
            text="📊 Ejecutar Análisis",
            command=self.run_analysis,
            state='disabled'
        )
        self.analyze_btn.pack(side='left', padx=5)
        
        # Botones de exportación
        export_frame = ttk.Frame(analysis_frame)
        export_frame.pack(side='right')
        
        ttk.Button(
            export_frame,
            text="💾 Guardar JSON",
            command=self.save_results
        ).pack(side='left', padx=(0, 5))
        
        ttk.Button(
            export_frame,
            text="📄 Exportar PDF",
            command=self.export_pdf_report
        ).pack(side='left')
    
    def create_articles_panel(self, parent):
        """Panel para mostrar y seleccionar artículos"""
        articles_frame = ttk.LabelFrame(parent, text="Artículos Disponibles", padding=10)
        articles_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        # Información de carga
        self.info_label = tk.Label(
            articles_frame,
            text="Carga un archivo BibTeX para comenzar",
            font=('Arial', 10),
            fg='#7f8c8d'
        )
        self.info_label.pack(anchor='w', pady=(0, 5))
        
        # Treeview para artículos
        tree_frame = ttk.Frame(articles_frame)
        tree_frame.pack(fill='both', expand=True)
        
        # Configurar treeview
        self.articles_tree = ttk.Treeview(
            tree_frame,
            columns=('Título', 'Autores', 'Año', 'Fuente'),
            show='tree headings',
            selectmode='extended'
        )
        
        # Configurar columnas
        self.articles_tree.heading('#0', text='ID')
        self.articles_tree.heading('Título', text='Título')
        self.articles_tree.heading('Autores', text='Autores')
        self.articles_tree.heading('Año', text='Año')
        self.articles_tree.heading('Fuente', text='Fuente')
        
        self.articles_tree.column('#0', width=50)
        self.articles_tree.column('Título', width=250)
        self.articles_tree.column('Autores', width=150)
        self.articles_tree.column('Año', width=60)
        self.articles_tree.column('Fuente', width=100)
        
        # Scrollbars
        y_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.articles_tree.yview)
        x_scrollbar = ttk.Scrollbar(tree_frame, orient='horizontal', command=self.articles_tree.xview)
        
        self.articles_tree.configure(yscrollcommand=y_scrollbar.set, xscrollcommand=x_scrollbar.set)
        
        # Pack elementos
        self.articles_tree.pack(side='left', fill='both', expand=True)
        y_scrollbar.pack(side='right', fill='y')
        x_scrollbar.pack(side='bottom', fill='x')
        
        # Botones de selección
        selection_frame = ttk.Frame(articles_frame)
        selection_frame.pack(fill='x', pady=(10, 0))
        
        ttk.Button(selection_frame, text="✅ Seleccionar Todo", command=self.select_all).pack(side='left')
        ttk.Button(selection_frame, text="❌ Limpiar Selección", command=self.clear_selection).pack(side='left', padx=(5, 0))
        
        # Label de selección actual
        self.selection_label = tk.Label(
            selection_frame,
            text="Artículos seleccionados: 0",
            font=('Arial', 9),
            fg='#3498db'
        )
        self.selection_label.pack(side='right')
        
        # Bind eventos
        self.articles_tree.bind('<<TreeviewSelect>>', self.on_selection_change)
    
    def create_results_panel(self, parent):
        """Panel para mostrar resultados detallados"""
        results_frame = ttk.LabelFrame(parent, text="Resultados de Análisis", padding=10)
        results_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        # Notebook para diferentes vistas de resultados
        self.results_notebook = ttk.Notebook(results_frame)
        self.results_notebook.pack(fill='both', expand=True)
        
        # Pestaña de resumen
        self.summary_frame = ttk.Frame(self.results_notebook)
        self.results_notebook.add(self.summary_frame, text="📊 Resumen")
        
        self.summary_text = scrolledtext.ScrolledText(
            self.summary_frame,
            height=15,
            font=('Consolas', 10)
        )
        self.summary_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Pestaña de detalles
        self.details_frame = ttk.Frame(self.results_notebook)
        self.results_notebook.add(self.details_frame, text="🔍 Detalles")
        
        self.details_text = scrolledtext.ScrolledText(
            self.details_frame,
            height=15,
            font=('Consolas', 9)
        )
        self.details_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Pestaña de comparaciones
        self.comparisons_frame = ttk.Frame(self.results_notebook)
        self.results_notebook.add(self.comparisons_frame, text="🔗 Comparaciones")
        
        # Treeview para comparaciones
        self.comparisons_tree = ttk.Treeview(
            self.comparisons_frame,
            columns=('Par', 'Jaccard', 'Coseno', 'Levenshtein', 'Dice', 'AI_1', 'AI_2'),
            show='headings',
            height=12
        )
        
        # Configurar columnas de comparaciones
        headers = ['Par de Artículos', 'Jaccard', 'Coseno', 'Levenshtein', 'Dice', 'Embeddings', 'Semántico']
        for i, (col, header) in enumerate(zip(self.comparisons_tree['columns'], headers)):
            self.comparisons_tree.heading(col, text=header)
            width = 200 if i == 0 else 90
            self.comparisons_tree.column(col, width=width)
        
        comp_scrollbar = ttk.Scrollbar(self.comparisons_frame, orient='vertical', command=self.comparisons_tree.yview)
        self.comparisons_tree.configure(yscrollcommand=comp_scrollbar.set)
        
        self.comparisons_tree.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        comp_scrollbar.pack(side='right', fill='y')
    
    def create_visualization_panel(self, parent):
        """Panel para visualizaciones gráficas"""
        viz_frame = ttk.LabelFrame(parent, text="Visualización", padding=10)
        viz_frame.pack(fill='both', expand=True)
        
        # Crear figura matplotlib
        self.fig, self.ax = plt.subplots(figsize=(6, 4))
        self.canvas = FigureCanvasTkAgg(self.fig, viz_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        
        # Botones de visualización
        viz_controls = ttk.Frame(viz_frame)
        viz_controls.pack(fill='x', pady=(5, 0))
        
        ttk.Button(viz_controls, text="📊 Gráfico de Barras", command=self.plot_bar_chart).pack(side='left')
        ttk.Button(viz_controls, text="🎯 Mapa de Calor", command=self.plot_heatmap).pack(side='left', padx=(5, 0))
        ttk.Button(viz_controls, text="📈 Distribución", command=self.plot_distribution).pack(side='left', padx=(5, 0))
    
    # ===================== MÉTODOS DE FUNCIONALIDAD =====================
    
    def select_file(self):
        """Seleccionar archivo BibTeX"""
        from tkinter import filedialog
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
            
            # Limpiar y cargar en treeview
            for item in self.articles_tree.get_children():
                self.articles_tree.delete(item)
            
            for i, article in enumerate(self.articles):
                source_icon = "🔬" if "Science" in article.source else "📚"
                title_short = article.title[:40] + "..." if len(article.title) > 40 else article.title
                authors_short = ", ".join(article.authors[:2]) + ("..." if len(article.authors) > 2 else "")
                
                self.articles_tree.insert(
                    '',
                    'end',
                    text=str(i),
                    values=(
                        title_short,
                        authors_short,
                        article.year or "N/A",
                        f"{source_icon} {article.source}"
                    )
                )
            
            # Actualizar información
            sources = {}
            for article in self.articles:
                sources[article.source] = sources.get(article.source, 0) + 1
            
            info_text = f"📖 Cargados {len(self.articles)} artículos. "
            info_text += " | ".join([f"{src}: {count}" for src, count in sources.items()])
            
            self.info_label.config(text=info_text, fg='#27ae60')
            messagebox.showinfo("Éxito", f"Cargados {len(self.articles)} artículos correctamente")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando artículos: {e}")
    
    def select_articles_for_analysis(self):
        """Abrir diálogo para selección específica de artículos"""
        if not self.articles:
            messagebox.showerror("Error", "Primero carga los artículos")
            return
        
        # Crear ventana de selección personalizada
        selection_window = tk.Toplevel(self.root)
        selection_window.title("🎯 Selección de Artículos para Análisis")
        selection_window.geometry("800x500")
        
        # Instrucciones
        instructions = tk.Label(
            selection_window,
            text="Selecciona los artículos que quieres analizar (mínimo 2):",
            font=('Arial', 12, 'bold')
        )
        instructions.pack(pady=10)
        
        # Listbox con checkboxes simulados
        listbox_frame = ttk.Frame(selection_window)
        listbox_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Crear Treeview con checkboxes
        selection_tree = ttk.Treeview(
            listbox_frame,
            columns=('Título', 'Autores'),
            show='tree headings',
            selectmode='extended'
        )
        
        selection_tree.heading('#0', text='☐')
        selection_tree.heading('Título', text='Título')
        selection_tree.heading('Autores', text='Autores')
        
        selection_tree.column('#0', width=30)
        selection_tree.column('Título', width=400)
        selection_tree.column('Autores', width=200)
        
        # Cargar artículos
        for i, article in enumerate(self.articles):
            title_display = f"{i+1}. {article.title[:60]}{'...' if len(article.title) > 60 else ''}"
            authors_display = ", ".join(article.authors[:3]) + ("..." if len(article.authors) > 3 else "")
            
            selection_tree.insert(
                '',
                'end',
                text='☐',
                values=(title_display, authors_display),
                tags=(str(i),)
            )
        
        selection_scrollbar = ttk.Scrollbar(listbox_frame, orient='vertical', command=selection_tree.yview)
        selection_tree.configure(yscrollcommand=selection_scrollbar.set)
        
        selection_tree.pack(side='left', fill='both', expand=True)
        selection_scrollbar.pack(side='right', fill='y')
        
        # Botones
        button_frame = ttk.Frame(selection_window)
        button_frame.pack(fill='x', padx=20, pady=10)
        
        def confirm_selection():
            selected = selection_tree.selection()
            if len(selected) < 2:
                messagebox.showerror("Error", "Selecciona al menos 2 artículos")
                return
            
            # Obtener índices seleccionados
            indices = []
            for item in selected:
                tag = selection_tree.item(item)['tags'][0]
                indices.append(int(tag))
            
            # Actualizar selección en treeview principal
            self.clear_selection()
            for idx in indices:
                item_id = self.articles_tree.get_children()[idx]
                self.articles_tree.selection_add(item_id)
            
            self.on_selection_change()
            selection_window.destroy()
        
        ttk.Button(button_frame, text="✅ Confirmar Selección", command=confirm_selection).pack(side='right')
        ttk.Button(button_frame, text="❌ Cancelar", command=selection_window.destroy).pack(side='right', padx=(0, 10))
    
    def select_all(self):
        """Seleccionar todos los artículos"""
        self.articles_tree.selection_set(self.articles_tree.get_children())
        self.on_selection_change()
    
    def clear_selection(self):
        """Limpiar selección"""
        self.articles_tree.selection_remove(self.articles_tree.selection())
        self.on_selection_change()
    
    def on_selection_change(self, event=None):
        """Manejar cambios en la selección"""
        selection = self.articles_tree.selection()
        count = len(selection)
        
        self.selection_label.config(text=f"Artículos seleccionados: {count}")
        
        # Habilitar/deshabilitar botón de análisis
        self.analyze_btn.config(state='normal' if count >= 2 else 'disabled')
    
    def run_analysis(self):
        """Ejecutar análisis de similitud"""
        selection = self.articles_tree.selection()
        if len(selection) < 2:
            messagebox.showerror("Error", "Selecciona al menos 2 artículos")
            return
        
        # Obtener índices seleccionados
        selected_indices = []
        for item in selection:
            idx = int(self.articles_tree.item(item, 'text'))
            selected_indices.append(idx)
        
        # Confirmar análisis
        response = messagebox.askyesno(
            "Confirmar Análisis",
            f"¿Ejecutar análisis de similitud para {len(selected_indices)} artículos?\n\n"
            f"Se realizarán {len(selected_indices) * (len(selected_indices) - 1) // 2} comparaciones."
        )
        
        if not response:
            return
        
        # Ejecutar análisis en hilo separado
        def analysis_thread():
            try:
                # Deshabilitar botón durante análisis
                self.analyze_btn.config(state='disabled', text='🔄 Analizando...')
                self.root.update_idletasks()
                
                # Ejecutar análisis
                results = self.analyzer.analyze_articles(self.articles, selected_indices)
                self.current_results = results
                
                # Mostrar resultados
                self.display_results(results)
                
                messagebox.showinfo("Éxito", "Análisis completado correctamente")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error en análisis: {e}")
            finally:
                self.analyze_btn.config(state='normal', text='📊 Ejecutar Análisis')
        
        threading.Thread(target=analysis_thread, daemon=True).start()
    
    def display_results(self, results):
        """Mostrar resultados en las diferentes pestañas"""
        
        # Limpiar pestañas
        self.summary_text.delete(1.0, tk.END)
        self.details_text.delete(1.0, tk.END)
        for item in self.comparisons_tree.get_children():
            self.comparisons_tree.delete(item)
        
        # Pestaña de resumen
        self.summary_text.insert(tk.END, "📊 RESUMEN DE ANÁLISIS DE SIMILITUD\n")
        self.summary_text.insert(tk.END, f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        self.summary_text.insert(tk.END, "="*60 + "\n\n")
        
        algorithm_averages = {}
        comparison_count = 0
        
        for pair_key, comparison in results.items():
            if pair_key == "error":
                self.summary_text.insert(tk.END, f"❌ Error: {comparison}\n")
                continue
            
            comparison_count += 1
            self.summary_text.insert(tk.END, f"🔗 {pair_key}\n")
            
            # Procesar algoritmos
            for algo_name, algo_result in comparison['algorithms'].items():
                if algo_name not in algorithm_averages:
                    algorithm_averages[algo_name] = []
                algorithm_averages[algo_name].append(algo_result['similarity'])
                
                sim = algo_result['similarity']
                emoji = "🔴" if sim < 0.3 else "🟡" if sim < 0.7 else "🟢"
                algo_type = "🤖" if algo_result['type'] == 'ai' else "🎯"
                self.summary_text.insert(tk.END, f"   {algo_type} {emoji} {algo_name}: {sim:.4f}\n")
            
            self.summary_text.insert(tk.END, "\n")
        
        # Estadísticas generales
        self.summary_text.insert(tk.END, f"\n📈 ESTADÍSTICAS GENERALES:\n")
        self.summary_text.insert(tk.END, f"Total de comparaciones: {comparison_count}\n")
        self.summary_text.insert(tk.END, f"Algoritmos utilizados: {len(algorithm_averages)}\n\n")
        
        self.summary_text.insert(tk.END, "📊 PROMEDIO POR ALGORITMO:\n")
        for algo_name, similarities in algorithm_averages.items():
            avg = sum(similarities) / len(similarities)
            emoji = "🔴" if avg < 0.3 else "🟡" if avg < 0.7 else "🟢"
            self.summary_text.insert(tk.END, f"   {emoji} {algo_name}: {avg:.4f}\n")
        
        # Pestaña de detalles
        self.details_text.insert(tk.END, "🔍 ANÁLISIS DETALLADO\n")
        self.details_text.insert(tk.END, "="*80 + "\n\n")
        
        for pair_key, comparison in results.items():
            if pair_key == "error":
                continue
            
            self.details_text.insert(tk.END, f"🔗 COMPARACIÓN: {pair_key}\n")
            self.details_text.insert(tk.END, "-" * 80 + "\n")
            
            # Mostrar explicaciones detalladas
            for algo_name, algo_result in comparison['algorithms'].items():
                self.details_text.insert(tk.END, f"\n📋 {algo_name} ({algo_result['type'].upper()}):\n")
                self.details_text.insert(tk.END, f"   Similitud: {algo_result['similarity']:.4f}\n")
                if 'explanation' in algo_result:
                    self.details_text.insert(tk.END, f"   Explicación: {algo_result['explanation']}\n")
            
            self.details_text.insert(tk.END, "\n" + "="*80 + "\n\n")
        
        # Pestaña de comparaciones (tabla)
        for pair_key, comparison in results.items():
            if pair_key == "error":
                continue
            
            # Extraer valores de algoritmos en orden específico
            algorithms_order = ['Jaccard', 'Coseno', 'Levenshtein', 'Dice']
            ai_algorithms = [name for name in comparison['algorithms'].keys() 
                           if comparison['algorithms'][name]['type'] == 'ai']
            
            values = [pair_key]
            
            # Algoritmos clásicos
            for algo in algorithms_order:
                if algo in comparison['algorithms']:
                    values.append(f"{comparison['algorithms'][algo]['similarity']:.3f}")
                else:
                    values.append("N/A")
            
            # Algoritmos de IA (tomar los primeros 2)
            for i in range(2):
                if i < len(ai_algorithms):
                    algo_name = ai_algorithms[i]
                    values.append(f"{comparison['algorithms'][algo_name]['similarity']:.3f}")
                else:
                    values.append("N/A")
            
            self.comparisons_tree.insert('', 'end', values=values)
        
        # Cambiar a pestaña de resumen
        self.results_notebook.select(0)
        
        # Generar gráfico inicial
        self.plot_bar_chart()
    
    def plot_bar_chart(self):
        """Generar gráfico de barras de similitudes promedio"""
        if not self.current_results:
            return
        
        self.ax.clear()
        
        # Calcular promedios
        algorithm_averages = {}
        for pair_key, comparison in self.current_results.items():
            if pair_key == "error":
                continue
            
            for algo_name, algo_result in comparison['algorithms'].items():
                if algo_name not in algorithm_averages:
                    algorithm_averages[algo_name] = []
                algorithm_averages[algo_name].append(algo_result['similarity'])
        
        # Crear gráfico
        algorithms = list(algorithm_averages.keys())
        averages = [sum(sims) / len(sims) for sims in algorithm_averages.values()]
        
        colors = ['#3498db' if any('ai' in str(self.current_results[pair]['algorithms'][algo]['type']) 
                                 for pair in self.current_results if pair != 'error')
                 else '#e74c3c' for algo in algorithms]
        
        bars = self.ax.bar(algorithms, averages, color=colors, alpha=0.7)
        
        # Personalizar gráfico
        self.ax.set_title('Similitud Promedio por Algoritmo', fontsize=12, fontweight='bold')
        self.ax.set_ylabel('Similitud Promedio')
        self.ax.set_ylim(0, 1)
        
        # Rotar etiquetas si es necesario
        if len(max(algorithms, key=len)) > 8:
            plt.setp(self.ax.get_xticklabels(), rotation=45, ha='right')
        
        # Añadir valores en las barras
        for bar, avg in zip(bars, averages):
            height = bar.get_height()
            self.ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                        f'{avg:.3f}', ha='center', va='bottom', fontsize=9)
        
        self.ax.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        self.canvas.draw()
    
    def plot_heatmap(self):
        """Generar mapa de calor de similitudes"""
        if not self.current_results:
            return
        
        self.ax.clear()
        
        # Crear matriz de similitudes
        articles_in_analysis = set()
        for pair_key in self.current_results.keys():
            if pair_key != "error":
                parts = pair_key.replace(" vs ", "_vs_").split("_vs_")
                if len(parts) == 2:
                    articles_in_analysis.add(parts[0])
                    articles_in_analysis.add(parts[1])
        
        articles_list = sorted(list(articles_in_analysis))
        n_articles = len(articles_list)
        
        if n_articles < 2:
            self.ax.text(0.5, 0.5, 'Datos insuficientes\npara mapa de calor', 
                        ha='center', va='center', transform=self.ax.transAxes)
            self.canvas.draw()
            return
        
        # Crear matriz para el primer algoritmo
        similarity_matrix = np.ones((n_articles, n_articles))
        
        for pair_key, comparison in self.current_results.items():
            if pair_key == "error":
                continue
            
            parts = pair_key.replace(" vs ", "_vs_").split("_vs_")
            if len(parts) != 2:
                continue
            
            try:
                i = articles_list.index(parts[0])
                j = articles_list.index(parts[1])
                
                # Usar el primer algoritmo disponible
                first_algo = list(comparison['algorithms'].keys())[0]
                similarity = comparison['algorithms'][first_algo]['similarity']
                
                similarity_matrix[i, j] = similarity
                similarity_matrix[j, i] = similarity
            except (ValueError, IndexError):
                continue
        
        # Crear heatmap
        im = self.ax.imshow(similarity_matrix, cmap='RdYlGn', vmin=0, vmax=1)
        
        # Configurar etiquetas
        self.ax.set_xticks(range(n_articles))
        self.ax.set_yticks(range(n_articles))
        
        # Truncar nombres largos
        short_labels = [label[:15] + "..." if len(label) > 15 else label for label in articles_list]
        self.ax.set_xticklabels(short_labels, rotation=45, ha='right')
        self.ax.set_yticklabels(short_labels)
        
        self.ax.set_title('Mapa de Calor de Similitudes', fontsize=12, fontweight='bold')
        
        # Añadir barra de colores
        plt.colorbar(im, ax=self.ax, shrink=0.8)
        
        plt.tight_layout()
        self.canvas.draw()
    
    def plot_distribution(self):
        """Generar histograma de distribución de similitudes"""
        if not self.current_results:
            return
        
        self.ax.clear()
        
        # Recopilar todas las similitudes
        all_similarities = []
        for pair_key, comparison in self.current_results.items():
            if pair_key == "error":
                continue
            
            for algo_result in comparison['algorithms'].values():
                all_similarities.append(algo_result['similarity'])
        
        if not all_similarities:
            self.ax.text(0.5, 0.5, 'No hay datos para mostrar', 
                        ha='center', va='center', transform=self.ax.transAxes)
            self.canvas.draw()
            return
        
        # Crear histograma
        self.ax.hist(all_similarities, bins=20, alpha=0.7, color='#3498db', edgecolor='black')
        
        # Añadir líneas de referencia
        mean_sim = np.mean(all_similarities)
        self.ax.axvline(mean_sim, color='red', linestyle='--', label=f'Promedio: {mean_sim:.3f}')
        
        self.ax.set_title('Distribución de Similitudes', fontsize=12, fontweight='bold')
        self.ax.set_xlabel('Similitud')
        self.ax.set_ylabel('Frecuencia')
        self.ax.legend()
        self.ax.grid(alpha=0.3)
        
        plt.tight_layout()
        self.canvas.draw()
    
    def save_results(self):
        """Guardar resultados en archivo JSON con validación completa"""
        if not self.current_results:
            messagebox.showwarning("Advertencia", "No hay resultados para guardar")
            return
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"similarity_analysis_gui_{timestamp}.json"
            
            # Crear una copia limpia de los resultados para serialización
            clean_results = self._prepare_results_for_json(self.current_results)
            
            # Guardar con configuraciones robustas
            with open(filename, 'w', encoding='utf-8', buffering=1) as f:
                json.dump(
                    clean_results, 
                    f, 
                    indent=2, 
                    ensure_ascii=False,
                    separators=(',', ': '),
                    sort_keys=True
                )
                f.flush()  # Forzar escritura al disco
            
            # Verificar que el archivo se escribió completamente
            with open(filename, 'r', encoding='utf-8') as f:
                verification = json.load(f)
            
            if len(verification) == len(clean_results):
                messagebox.showinfo("Éxito", 
                    f"Resultados guardados correctamente en: {filename}\n"
                    f"Comparaciones guardadas: {len(clean_results)}")
            else:
                raise ValueError("El archivo JSON se guardó incompleto")
        
        except json.JSONEncodeError as e:
            messagebox.showerror("Error JSON", 
                f"Error en serialización JSON: {e}\n"
                "Los resultados contienen datos no serializables.")
        except Exception as e:
            messagebox.showerror("Error", f"Error guardando resultados: {e}")
    
    def _prepare_results_for_json(self, results):
        """Prepara los resultados para serialización JSON limpia"""
        clean_results = {}
        
        for pair_key, comparison in results.items():
            if pair_key == "error":
                clean_results[pair_key] = str(comparison)
                continue
            
            clean_comparison = {
                'articles': comparison.get('articles', {}),
                'algorithms': {},
                'metadata': {
                    'timestamp': datetime.now().isoformat(),
                    'pair_key': pair_key
                }
            }
            
            # Limpiar algoritmos
            for algo_name, algo_result in comparison.get('algorithms', {}).items():
                clean_algorithm = {
                    'similarity': float(algo_result.get('similarity', 0.0)),
                    'type': str(algo_result.get('type', 'unknown')),
                    'explanation': str(algo_result.get('explanation', 'No explanation available'))[:1000]  # Truncar explicaciones muy largas
                }
                
                # Agregar métricas adicionales si existen
                if 'metrics' in algo_result:
                    clean_algorithm['metrics'] = {
                        k: float(v) if isinstance(v, (int, float)) else str(v)
                        for k, v in algo_result['metrics'].items()
                    }
                
                clean_comparison['algorithms'][algo_name] = clean_algorithm
            
            clean_results[pair_key] = clean_comparison
        
        return clean_results
    
    def export_pdf_report(self):
        """Exportar resultados a PDF con formato profesional"""
        if not self.current_results:
            messagebox.showwarning("Advertencia", "No hay resultados para exportar")
            return
        
        try:
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            from reportlab.graphics.shapes import Drawing
            from reportlab.graphics.charts.barcharts import VerticalBarChart
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"reporte_similitud_{timestamp}.pdf"
            
            # Crear documento PDF
            doc = SimpleDocTemplate(filename, pagesize=A4)
            story = []
            styles = getSampleStyleSheet()
            
            # Estilo personalizado para título
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=1,  # Centrado
                textColor=colors.darkblue
            )
            
            # Título del reporte
            title = Paragraph("📊 REPORTE DE ANÁLISIS DE SIMILITUD TEXTUAL", title_style)
            story.append(title)
            
            # Información general
            info_style = styles['Normal']
            info_text = f"""
            <b>Fecha de generación:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br/>
            <b>Total de comparaciones:</b> {len([k for k in self.current_results.keys() if k != 'error'])}<br/>
            <b>Sistema:</b> Proyecto de Algoritmos - Análisis de Similitud Textual
            """
            story.append(Paragraph(info_text, info_style))
            story.append(Spacer(1, 20))
            
            # Resumen estadístico
            self._add_statistical_summary_to_pdf(story, styles)
            
            # Detalles por comparación
            self._add_detailed_comparisons_to_pdf(story, styles)
            
            # Generar PDF
            doc.build(story)
            
            messagebox.showinfo("Éxito", 
                f"Reporte PDF generado: {filename}\n"
                f"Comparaciones incluidas: {len(self.current_results)}")
        
        except ImportError:
            messagebox.showerror("Error", 
                "ReportLab no está instalado.\n"
                "Instala con: pip install reportlab")
        except Exception as e:
            messagebox.showerror("Error", f"Error generando PDF: {e}")
    
    def _add_statistical_summary_to_pdf(self, story, styles):
        """Agregar resumen estadístico al PDF"""
        # Calcular estadísticas
        algorithm_averages = {}
        comparison_count = 0
        
        for pair_key, comparison in self.current_results.items():
            if pair_key == "error":
                continue
            
            comparison_count += 1
            for algo_name, algo_result in comparison.get('algorithms', {}).items():
                if algo_name not in algorithm_averages:
                    algorithm_averages[algo_name] = []
                algorithm_averages[algo_name].append(algo_result.get('similarity', 0))
        
        # Título de sección
        section_title = Paragraph("📈 RESUMEN ESTADÍSTICO", styles['Heading2'])
        story.append(section_title)
        
        # Crear tabla de estadísticas
        data = [['Algoritmo', 'Promedio', 'Mínimo', 'Máximo', 'Desviación']]
        
        for algo_name, similarities in algorithm_averages.items():
            if similarities:
                avg = sum(similarities) / len(similarities)
                min_sim = min(similarities)
                max_sim = max(similarities)
                std_dev = (sum((x - avg) ** 2 for x in similarities) / len(similarities)) ** 0.5
                
                data.append([
                    algo_name,
                    f"{avg:.4f}",
                    f"{min_sim:.4f}",
                    f"{max_sim:.4f}",
                    f"{std_dev:.4f}"
                ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
        story.append(Spacer(1, 20))
    
    def _add_detailed_comparisons_to_pdf(self, story, styles):
        """Agregar comparaciones detalladas al PDF"""
        section_title = Paragraph("🔍 COMPARACIONES DETALLADAS", styles['Heading2'])
        story.append(section_title)
        
        comparison_count = 0
        for pair_key, comparison in self.current_results.items():
            if pair_key == "error":
                continue
            
            comparison_count += 1
            
            # Título de comparación
            comp_title = Paragraph(f"<b>Comparación {comparison_count}: {pair_key}</b>", styles['Heading3'])
            story.append(comp_title)
            
            # Crear tabla de resultados
            data = [['Algoritmo', 'Tipo', 'Similitud', 'Evaluación']]
            
            for algo_name, algo_result in comparison.get('algorithms', {}).items():
                similarity = algo_result.get('similarity', 0)
                algo_type = algo_result.get('type', 'unknown')
                
                # Evaluación cualitativa
                if similarity >= 0.7:
                    evaluation = "🟢 Alta"
                elif similarity >= 0.4:
                    evaluation = "🟡 Media"
                else:
                    evaluation = "🔴 Baja"
                
                data.append([
                    algo_name,
                    algo_type.title(),
                    f"{similarity:.4f}",
                    evaluation
                ])
            
            comp_table = Table(data)
            comp_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(comp_table)
            story.append(Spacer(1, 15))
    
    def run(self):
        """Ejecutar la aplicación"""
        if hasattr(self, 'root'):
            self.root.mainloop()


if __name__ == "__main__":
    app = SimilarityGUI()
    app.run()