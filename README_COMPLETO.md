# 🎓 Proyecto Algoritmos - Sistema Académico de Análisis Bibliográfico

## 📋 Descripción del Proyecto

Sistema integral para análisis bibliográfico académico con interfaz gráfica completa. Permite descargar, procesar, unificar y analizar artículos científicos desde múltiples fuentes, implementando algoritmos avanzados de similitud y análisis categorial.

## 🎯 Requerimientos Académicos Implementados

### ✅ Requerimiento 1: Descarga y Unificación
- **Descarga automática** desde Sage y ScienceDirect
- **Unificación inteligente** de metadatos bibliográficos
- **Detección de duplicados** con múltiples criterios
- **Formato BibTeX estandarizado**

### ✅ Requerimiento 2: Análisis de Similitud
- **Algoritmos clásicos**: TF-IDF, Coseno, Jaccard, Levenshtein
- **Algoritmos de IA**: Embeddings semánticos con transformers
- **Análisis comparativo** entre métodos
- **Visualizaciones interactivas** con matplotlib

### ✅ Requerimiento 3: Análisis Categorial ⭐ **NUEVO**
- **Análisis de frecuencia** de 15 palabras semilla en "Conceptos de IA Generativa en Educación"
- **Descubrimiento automático** de hasta 15 palabras relacionadas usando TF-IDF
- **Evaluación de precisión** con similitud semántica
- **Análisis de co-ocurrencia** y patrones textuales

## 🖥️ Interfaz Gráfica Completa

### 📑 Sistema de 6 Pestañas:

1. **⚙️ Configuración**: Parámetros de búsqueda y configuración
2. **📥 Descarga Automática**: Descarga desde fuentes académicas
3. **🔗 Unificación**: Procesamiento y limpieza de datos
4. **📊 Análisis de Similitud**: Comparación de algoritmos
5. **🧠 Análisis Categorial**: Análisis de frecuencia y descubrimiento ⭐
6. **📈 Resultados**: Exportación y reportes

### 🎛️ Características de la Interfaz:
- **Operaciones no bloqueantes** con threading
- **Barras de progreso** en tiempo real  
- **Visualizaciones integradas** con matplotlib
- **Exportación múltiple**: JSON, PDF, gráficos
- **Manejo robusto de errores**

## 📦 Instalación y Configuración

### 1. Clonar y Preparar Entorno:
```bash
git clone <tu-repositorio>
cd ProyectoAlgoritmos
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### 2. Instalar Dependencias:
```bash
pip install -r requirements.txt
```

### 3. Configurar NLTK (requerido para Análisis Categorial):
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')  
nltk.download('averaged_perceptron_tagger')
```

### 4. Configurar Selenium (para descarga automática):
- Instala Chrome/Firefox
- El WebDriver se descarga automáticamente

## 🚀 Instrucciones de Uso

### Modo Interfaz Gráfica (Recomendado):
```bash
python src/main.py
```

### Modo Línea de Comandos:
```bash
python src/main_gui.py  # Interfaz completa
python src/similarity_gui.py  # Solo análisis de similitud
```

### Flujo de Trabajo Típico:

1. **Configura búsqueda** (pestaña Configuración)
2. **Descarga artículos** (pestaña Descarga Automática)  
3. **Unifica datos** (pestaña Unificación)
4. **Analiza similitud** (pestaña Análisis de Similitud)
5. **Ejecuta análisis categorial** (pestaña Análisis Categorial) ⭐
6. **Exporta resultados** (pestaña Resultados)

## 🧠 Análisis Categorial - Requerimiento 3

### Palabras Semilla Implementadas:
- Machine learning, Generative models, AI literacy
- Personalization, Ethics, Transparency, Algorithmic bias
- Privacy, AI-human interaction, Fine-tuning
- Training data, Multimodality, Prompting
- Co-creation, Explainability

### Funcionalidades:

#### 📊 Análisis de Frecuencia:
- Cuenta ocurrencias de cada palabra semilla
- Analiza títulos y abstracts
- Genera estadísticas detalladas

#### 🔍 Descubrimiento de Palabras:
- Identifica automáticamente palabras relacionadas
- Usa TF-IDF para scoring de relevancia
- Máximo 15 palabras descubiertas

#### 📈 Evaluación de Precisión:
- Calcula similitud semántica usando embeddings
- Evalúa relevancia de palabras descubiertas
- Genera métricas de precisión

#### 📊 Visualizaciones:
- Gráficos de frecuencia por palabra
- Distribución de palabras descubiertas
- Métricas de precisión interactivas

## 📁 Estructura del Proyecto

```
ProyectoAlgoritmos/
├── src/                          # Código fuente principal
│   ├── main.py                   # Punto de entrada CLI
│   ├── main_gui.py              # Interfaz principal (6 pestañas)
│   ├── similarity_gui.py         # Interfaz de similitud mejorada
│   ├── categorical_analyzer.py   # ⭐ Analizador categorial (Req. 3)
│   ├── categorical_gui.py        # ⭐ Interfaz categorial (Req. 3)
│   ├── similarity/              # Algoritmos de similitud
│   │   ├── similarity_analyzer.py
│   │   ├── classical_similarity.py
│   │   └── ai_similarity.py
│   ├── models/                  # Modelos de datos
│   │   └── article.py
│   ├── utils/                   # Utilidades
│   │   ├── bibtex_parser.py
│   │   └── text_processor.py
│   └── data_acquisition/        # Descarga automática
│       ├── download_sage.py
│       └── download_science.py
├── downloads/                   # Datos descargados
├── output/                     # Resultados exportados
├── requirements.txt            # Dependencias Python
├── test_requirement3.py       # ⭐ Pruebas Requerimiento 3
└── README.md                  # Este archivo
```

## 🔧 Dependencias Principales

### Análisis y ML:
- `scikit-learn`: Algoritmos TF-IDF y clustering
- `nltk`: Procesamiento de lenguaje natural
- `sentence-transformers`: Embeddings semánticos
- `transformers`: Modelos de IA avanzados

### Interfaz y Visualización:
- `tkinter`: Interfaz gráfica nativa
- `matplotlib`: Gráficos y visualizaciones
- `seaborn`: Visualizaciones estadísticas

### Procesamiento de Datos:
- `pandas`: Manipulación de datos
- `bibtexparser`: Parseo de archivos BibTeX
- `python-dotenv`: Variables de entorno

### Web Scraping y Automatización:
- `selenium`: Descarga automática
- `beautifulsoup4`: Parseo HTML
- `requests`: Peticiones HTTP

### Exportación:
- `reportlab`: Generación de PDFs
- `fpdf2`: PDFs alternativos
- `json`: Exportación estructurada

## 🧪 Testing y Validación

### Ejecutar Pruebas del Requerimiento 3:
```bash
python test_requirement3.py
```

### Pruebas Incluidas:
- ✅ Importación de módulos categóricos
- ✅ Análisis con datos simulados  
- ✅ Integración con interfaz principal
- ✅ Exportación JSON mejorada
- ✅ Generación de PDFs

### Pruebas de Interfaz:
```bash
python test_gui.py
```

## 📊 Características Avanzadas

### Exportación Mejorada:
- **JSON con encoding UTF-8** para caracteres especiales
- **PDFs profesionales** con ReportLab
- **Gráficos de alta calidad** en PNG/SVG
- **Manejo robusto de errores** de exportación

### Análisis Avanzado:
- **Threading no bloqueante** para operaciones largas
- **Caching inteligente** de resultados
- **Validación automática** de datos de entrada
- **Logging detallado** para debugging

### Integración de Algoritmos:
- **Comparación automática** entre métodos clásicos y IA
- **Métricas unificadas** para evaluación
- **Configuración flexible** de parámetros
- **Escalabilidad** para grandes datasets

## 🎯 Casos de Uso Académicos

### Para Investigadores:
1. **Revisión sistemática** de literatura
2. **Análisis de tendencias** en campos específicos  
3. **Identificación de gaps** de investigación
4. **Evaluación de similitudes** entre trabajos

### Para Estudiantes:
1. **Búsqueda bibliográfica** automatizada
2. **Análisis de trabajos relacionados**
3. **Identificación de conceptos clave**
4. **Preparación de estado del arte**

### Para Instituciones:
1. **Monitoreo de producción científica**
2. **Análisis de colaboraciones**
3. **Evaluación de impacto**  
4. **Detección de plagios**

## 📈 Métricas y Evaluación

### Algoritmos de Similitud:
- **Precisión**: Relevancia de resultados similares
- **Recall**: Cobertura de artículos relacionados  
- **F1-Score**: Balance entre precisión y recall
- **Tiempo de ejecución**: Eficiencia computacional

### Análisis Categorial:
- **Frecuencia absoluta**: Conteo directo de términos
- **Frecuencia relativa**: Normalizada por documento
- **Precisión semántica**: Relevancia de palabras descubiertas
- **Cobertura categórica**: Exhaustividad del análisis

## 🔮 Desarrollo Futuro

### Próximas Características:
- **Análisis multiidioma** avanzado
- **Integración con más fuentes** académicas
- **Dashboard web** con Flask/Django
- **API REST** para integración externa
- **Análisis de redes** de coautoría
- **ML Pipeline** automatizado

### Optimizaciones Planificadas:
- **Procesamiento distribuido** con Dask
- **Cache distribuido** con Redis
- **Base de datos** integrada (PostgreSQL)
- **Containerización** con Docker
- **CI/CD Pipeline** automatizado

## 🤝 Contribución

### Para Contribuir:
1. Fork del repositorio
2. Crear rama de feature (`git checkout -b feature/NuevaFuncionalidad`)
3. Commit cambios (`git commit -m 'Agregar NuevaFuncionalidad'`)
4. Push a la rama (`git push origin feature/NuevaFuncionalidad`)
5. Crear Pull Request

### Estándares de Código:
- **PEP 8** para estilo Python
- **Docstrings** detallados
- **Type hints** cuando sea posible
- **Testing exhaustivo** para nuevas características

## 📄 Licencia

Proyecto académico - Universidad [Nombre de la Universidad]  
Desarrollado para curso de Algoritmos

## 👥 Autores

- **Estudiante**: [Tu Nombre]
- **Curso**: Algoritmos
- **Período**: 2024
- **Institución**: [Universidad]

## 📞 Soporte

### Para Problemas Técnicos:
1. Revisa el archivo `test_requirement3.py` para diagnósticos
2. Verifica que todas las dependencias estén instaladas
3. Consulta los logs en la interfaz gráfica
4. Crea un issue en el repositorio con detalles del error

### Para Preguntas Académicas:
- Consulta la documentación en código
- Revisa los comentarios detallados
- Analiza los resultados de pruebas automáticas

---

**⭐ PROYECTO COMPLETAMENTE FUNCIONAL ⭐**

**Todos los 3 requerimientos académicos implementados y probados ✅**

🚀 **¡Listo para usar!** Ejecuta `python src/main.py` y explora todas las funcionalidades.