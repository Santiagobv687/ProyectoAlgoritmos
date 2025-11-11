# src/similarity_ui.py
import json
from datetime import datetime
from similarity.similarity_analyzer import SimilarityAnalyzer
from utils.bibtex_parser import BibtexParser

class SimilarityUI:
    def __init__(self):
        self.analyzer = SimilarityAnalyzer()
        self.parser = BibtexParser()
        self.articles = []
    
    def load_articles_from_bib(self, bib_file_path):
        """Carga artículos desde archivo BibTeX unificado"""
        print(f"📖 Cargando artículos desde: {bib_file_path}")
        self.articles = self.parser.parse_bibtex_file(bib_file_path)
        
        if not self.articles:
            print("❌ No se pudieron cargar artículos del archivo BibTeX")
            return False
        
        # Mostrar estadísticas
        self._show_loading_stats()
        return True
    
    def _show_loading_stats(self):
        """Muestra estadísticas de los artículos cargados"""
        sources = {}
        years = {}
        
        for article in self.articles:
            # Conteo por fuente
            source = article.source
            sources[source] = sources.get(source, 0) + 1
            
            # Conteo por año
            year = article.year
            years[year] = years.get(year, 0) + 1
        
        print(f"\n📊 ESTADÍSTICAS DE ARTÍCULOS CARGADOS:")
        print(f"   Total artículos: {len(self.articles)}")
        print(f"   Por fuente:")
        for source, count in sources.items():
            print(f"     - {source}: {count}")
        print(f"   Por año:")
        for year, count in sorted(years.items()):
            if year and year != "Unknown":
                print(f"     - {year}: {count}")
    
    def display_articles(self):
        """Muestra lista de artículos disponibles"""
        print(f"\n📚 ARTÍCULOS DISPONIBLES ({len(self.articles)}):")
        print("-" * 80)
        
        for i, article in enumerate(self.articles):
            source_icon = "🔬" if "Science" in article.source else "📚"
            print(f"{i:2d}. {source_icon} {article.get_short_info()}")
    
    def select_articles_interactive(self):
        """Interfaz interactiva para seleccionar artículos"""
        if not self.articles:
            print("❌ No hay artículos cargados")
            return []
        
        self.display_articles()
        
        while True:
            try:
                print("\n🎯 SELECCIÓN DE ARTÍCULOS PARA ANÁLISIS")
                print("   (Ingresa los números separados por comas, ej: 0,2,5)")
                print("   o 'all' para seleccionar todos)")
                
                selection = input("\n👉 Tu selección: ").strip()
                
                if selection.lower() == 'all':
                    indices = list(range(len(self.articles)))
                    break
                
                indices = [int(x.strip()) for x in selection.split(',')]
                
                # Validar índices
                valid = all(0 <= idx < len(self.articles) for idx in indices)
                if valid and len(indices) >= 2:
                    break
                else:
                    print("❌ Selección inválida. Usa números entre 0 y", len(self.articles)-1)
                    
            except ValueError:
                print("❌ Formato inválido. Usa números separados por comas.")
            except KeyboardInterrupt:
                print("\n⏹️  Operación cancelada")
                return []
        
        # Mostrar selección
        print(f"\n✅ Artículos seleccionados ({len(indices)}):")
        for idx in indices:
            article = self.articles[idx]
            print(f"   {idx}. {article.title[:70]}...")
        
        return indices
    
    def run_analysis(self, use_gui=True):
        """Ejecuta el análisis de similitud completo"""
        print("\n" + "="*60)
        print("🔍 ANÁLISIS DE SIMILITUD TEXTUAL - REQUERIMIENTO 2")
        print("="*60)
        
        if use_gui:
            # Usar interfaz gráfica moderna
            try:
                from similarity_gui import SimilarityGUI
                gui_app = SimilarityGUI()
                
                # Si tenemos artículos cargados, pasarlos a la GUI
                if self.articles:
                    gui_app.articles = self.articles
                    # Cargar artículos en la interfaz
                    for item in gui_app.articles_tree.get_children():
                        gui_app.articles_tree.delete(item)
                    
                    for i, article in enumerate(self.articles):
                        source_icon = "🔬" if "Science" in article.source else "📚"
                        title_short = article.title[:40] + "..." if len(article.title) > 40 else article.title
                        authors_short = ", ".join(article.authors[:2]) + ("..." if len(article.authors) > 2 else "")
                        
                        gui_app.articles_tree.insert(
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
                    gui_app.info_label.config(text=info_text, fg='#27ae60')
                
                gui_app.run()
                return
                
            except ImportError:
                print("⚠️ Interfaz gráfica no disponible, usando modo texto...")
            except Exception as e:
                print(f"⚠️ Error en interfaz gráfica: {e}, usando modo texto...")
        
        # Modo texto (original)
        # Cargar artículos automáticamente desde el archivo unificado mejorado
        import os
        bib_path = "output/unified_cleaned.bib"
        if not self.load_articles_from_bib(bib_path):
            return
        
        # Seleccionar artículos
        selected_indices = self.select_articles_interactive()
        if not selected_indices:
            return
        
        # Ejecutar análisis
        print(f"\n🔄 Analizando similitud entre {len(selected_indices)} artículos...")
        results = self.analyzer.analyze_articles(self.articles, selected_indices)
        
        # Mostrar resultados
        self.display_results(results)
        
        # Opción de guardar resultados
        self._save_results_option(results)
    
    def run_analysis_text(self):
        """Ejecuta el análisis en modo texto (método original)"""
        self.run_analysis(use_gui=False)
    
    def display_results(self, results):
        """Muestra resultados del análisis de forma organizada"""
        print("\n" + "="*80)
        print("📊 RESULTADOS DE ANÁLISIS DE SIMILITUD")
        print("="*80)
        
        for pair_key, comparison in results.items():
            if pair_key == "error":
                print(f"❌ {comparison}")
                continue
            
            print(f"\n🔗 COMPARACIÓN: {pair_key}")
            print("-" * 80)
            
            # Mostrar algoritmos clásicos
            print("\n🎯 ALGORITMOS CLÁSICOS:")
            classical_results = {k: v for k, v in comparison['algorithms'].items() if v['type'] == 'classical'}
            
            for algo_name, algo_result in classical_results.items():
                sim = algo_result['similarity']
                # Emoji basado en similitud
                emoji = "🔴" if sim < 0.3 else "🟡" if sim < 0.7 else "🟢"
                print(f"   {emoji} {algo_name:15} : {sim:.4f}")
            
            # Mostrar algoritmos de IA
            print("\n🤖 ALGORITMOS DE IA:")
            ai_results = {k: v for k, v in comparison['algorithms'].items() if v['type'] == 'ai'}
            
            for algo_name, algo_result in ai_results.items():
                sim = algo_result['similarity']
                emoji = "🔴" if sim < 0.3 else "🟡" if sim < 0.7 else "🟢"
                print(f"   {emoji} {algo_name:15} : {sim:.4f}")
            
            # Explicación detallada del algoritmo con mayor similitud
            self._show_detailed_explanation(comparison['algorithms'])
    
    def _show_detailed_explanation(self, algorithms):
        """Muestra explicación detallada del algoritmo con mayor similitud"""
        if not algorithms:
            return
        
        # Encontrar algoritmo con mayor similitud
        max_algo = max(algorithms.items(), key=lambda x: x[1]['similarity'])
        algo_name, algo_result = max_algo
        
        print(f"\n📖 EXPLICACIÓN DETALLADA ({algo_name} - Mayor similitud: {algo_result['similarity']:.4f}):")
        print(algo_result['explanation'])
    
    def _save_results_option(self, results):
        """Ofrece opción de guardar resultados con mejoras de robustez"""
        try:
            save = input("\n💾 ¿Guardar resultados en archivo? (s/n): ").strip().lower()
            if save == 's':
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"similarity_analysis_{len(self.articles)}_articles_{timestamp}.json"
                
                # Preparar resultados para JSON limpio
                clean_results = self._prepare_results_for_json(results)
                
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
                
                # Verificar integridad del archivo
                with open(filename, 'r', encoding='utf-8') as f:
                    verification = json.load(f)
                
                if len(verification) == len(clean_results):
                    print(f"✅ Resultados guardados correctamente en: {filename}")
                    print(f"📊 Comparaciones guardadas: {len(clean_results)}")
                else:
                    raise ValueError("El archivo JSON se guardó incompleto")
                
        except json.JSONEncodeError as e:
            print(f"❌ Error en serialización JSON: {e}")
            print("Los resultados contienen datos no serializables.")
        except Exception as e:
            print(f"⚠️ Error guardando resultados: {e}")
    
    def _prepare_results_for_json(self, results):
        """Prepara los resultados para serialización JSON limpia"""
        from datetime import datetime
        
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
                    'pair_key': pair_key,
                    'total_articles': len(self.articles)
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