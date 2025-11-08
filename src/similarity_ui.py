# src/similarity_ui.py
import json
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
    
    def run_analysis(self):
        """Ejecuta el análisis de similitud completo"""
        print("\n" + "="*60)
        print("🔍 ANÁLISIS DE SIMILITUD TEXTUAL - REQUERIMIENTO 2")
        print("="*60)
        
        # Cargar artículos automáticamente desde el archivo unificado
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
        """Ofrece opción de guardar resultados"""
        try:
            save = input("\n💾 ¿Guardar resultados en archivo? (s/n): ").strip().lower()
            if save == 's':
                filename = f"similarity_analysis_{len(self.articles)}_articles.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(results, f, indent=2, ensure_ascii=False)
                print(f"✅ Resultados guardados en: {filename}")
        except:
            print("⚠️ No se pudieron guardar los resultados")