# 🎓 Sistema de Análisis de Artículos Académicos

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![GUI](https://img.shields.io/badge/GUI-Tkinter-green.svg)
![License](https://img.shields.io/badge/License-Academic-yellow.svg)

## 📋 Descripción

Sistema completo de **descarga automática y análisis de similitud textual** de artículos académicos que cumple con los requerimientos de automatización de procesos y análisis algorítmico avanzado.

### ✨ Características Principales

- 🔄 **Descarga Automática** desde ScienceDirect y SAGE Journals
- 🔗 **Unificación Inteligente** con eliminación de duplicados
- 📊 **6 Algoritmos de Similitud** (4 clásicos + 2 con IA)
- 🖥️ **Interfaz Gráfica Completa** con visualizaciones
- 📈 **Análisis Estadístico** detallado y exportable

## 🏗️ Arquitectura del Sistema

```
ProyectoAlgoritmos/
├── src/
│   ├── main.py                 # 🚀 Punto de entrada principal
│   ├── main_gui.py            # 🖥️ Interfaz gráfica principal
│   ├── similarity_gui.py      # 📊 Interfaz especializada de análisis
│   ├── similarity_ui.py       # 🔍 Motor de análisis (GUI + texto)
│   ├── download_science.py    # 🔬 Descarga ScienceDirect
│   ├── download_sage.py       # 📚 Descarga SAGE Journals
│   ├── unifier.py            # 🔗 Unificación y deduplicación
│   ├── similarity/
│   │   ├── similarity_analyzer.py    # 🤖 Analizador principal
│   │   ├── classical_similarity.py  # 🎯 Algoritmos clásicos
│   │   └── ai_similarity.py         # 🧠 Algoritmos con IA
│   ├── models/
│   │   └── article.py        # 📄 Modelo de artículo
│   └── utils/
│       ├── bibtex_parser.py  # 📖 Parser de BibTeX
│       └── text_processor.py # 📝 Procesamiento de texto
├── downloads/                 # 📥 Descargas por fuente
├── output/                   # 📤 Archivos procesados
├── test_gui.py              # 🧪 Pruebas de interfaz
└── requirements.txt         # 📦 Dependencias
```

## 🚀 Instalación y Configuración

### 1. **Configurar Entorno Virtual**

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno (Windows)
venv\Scripts\Activate.ps1

# Instalar dependencias
pip install -r requirements.txt
```

### 2. **Dependencias Adicionales**

```bash
# Instalar dependencias para GUI
pip install matplotlib numpy python-dotenv

# Dependencias para análisis de texto
pip install sentence-transformers spacy nltk scikit-learn

# Dependencias para web scraping
pip install selenium beautifulsoup4 requests
```

### 3. **Configurar Variables de Entorno**

Crear archivo `.env` en la raíz del proyecto:

```env
EMAIL=tu_email@ejemplo.com
PASSWORD=tu_contraseña_segura
```

## 🖥️ Interfaces Disponibles

### 🎯 **Interfaz Gráfica Principal** (Recomendada)

```bash
python src/main.py
# o explícitamente:
python src/main.py --gui
```

**Características:**

- ⚙️ **Pestaña Configuración**: Gestión de credenciales y verificación de sistema
- 📥 **Pestaña Descarga**: Control de descargas automáticas con progreso en tiempo real
- 🔗 **Pestaña Unificación**: Proceso de unificación con estadísticas detalladas
- 📊 **Pestaña Análisis**: Selección de artículos y ejecución de algoritmos
- 📈 **Pestaña Resultados**: Visualización de resultados con gráficos interactivos

### 📊 **Interfaz Especializada de Similitud**

Accesible desde la pestaña de análisis o ejecutando directamente la clase `SimilarityGUI`.

**Funcionalidades:**

- 🎯 Selección múltiple de artículos con interfaz intuitiva
- 📊 Visualización en tiempo real de 6 algoritmos de similitud
- 📈 Gráficos interactivos: barras, mapas de calor, distribuciones
- 💾 Exportación de resultados en múltiples formatos

### 📝 **Interfaz de Texto** (Clásica)

```bash
python src/main.py --text
```

Mantiene la funcionalidad original con menús interactivos en consola.

## 📊 Algoritmos Implementados

### 🎯 **Algoritmos Clásicos (4)**

1. **📐 Distancia de Jaccard**
   - Basado en intersección de conjuntos de tokens
   - Ideal para textos cortos y palabras clave

2. **📏 Similitud de Coseno**
   - Vectorización TF-IDF con análisis vectorial
   - Excelente para documentos de diferente longitud

3. **✏️ Distancia de Edición (Levenshtein)**
   - Programación dinámica para calcular operaciones mínimas
   - Perfecto para detectar variaciones textuales

4. **🎲 Coeficiente de Dice**
   - Análisis de n-gramas y bigramas
   - Robusto contra variaciones de formato

### 🤖 **Algoritmos con IA (2)**

5. **🧠 Embeddings Semánticos**
   - Sentence Transformers con modelos pre-entrenados
   - Captura significado contextual profundo

6. **🔍 Análisis con spaCy**
   - Procesamiento de lenguaje natural avanzado
   - Análisis sintáctico y semántico completo

## 🎮 Guía de Uso Paso a Paso

### **Paso 1: Configuración Inicial**

1. Ejecutar `python test_gui.py` para verificar instalación
2. Abrir interfaz gráfica: `python src/main.py`
3. Ir a pestaña **"⚙️ Configuración"**
4. Ingresar credenciales y hacer clic en **"💾 Guardar Credenciales"**
5. Hacer clic en **"🔍 Verificar Dependencias"**

### **Paso 2: Descarga Automática**

1. Cambiar a pestaña **"📥 Descarga Automática"**
2. Opciones disponibles:
   - **🔬 Descargar ScienceDirect**: Solo ScienceDirect
   - **📚 Descargar SAGE Journals**: Solo SAGE
   - **🚀 Descarga Automática Completa**: Ambas fuentes
3. Monitorear progreso en tiempo real
4. Revisar logs detallados

### **Paso 3: Unificación de Datos**

1. Ir a pestaña **"🔗 Unificación"**
2. Hacer clic en **"🔄 Actualizar Lista"** para ver archivos disponibles
3. Ejecutar **"🔗 Ejecutar Unificación"**
4. Revisar estadísticas de duplicados eliminados

### **Paso 4: Análisis de Similitud**

1. Cambiar a pestaña **"📊 Análisis de Similitud"**
2. Hacer clic en **"📖 Cargar Artículos"**
3. Seleccionar artículos en la tabla (mínimo 2)
4. Opciones de análisis:
   - **📊 Análisis Completo (GUI)**: Interfaz especializada con visualizaciones
   - **🤖 Análisis Automático**: Procesamiento rápido de primeros 5 artículos

### **Paso 5: Visualización de Resultados**

1. En la pestaña **"📈 Resultados"** o interfaz especializada
2. Revisar diferentes vistas:
   - **📊 Resumen**: Estadísticas generales
   - **🔍 Detalles**: Análisis paso a paso de algoritmos
   - **🔗 Comparaciones**: Tabla de similitudes
3. Generar visualizaciones:
   - **📊 Gráfico de Barras**: Promedios por algoritmo
   - **🎯 Mapa de Calor**: Matriz de similitudes
   - **📈 Distribución**: Histograma de frecuencias

## 📝 Comandos de Ejecución

```bash
# Interfaz gráfica completa (por defecto)
python src/main.py

# Modos específicos
python src/main.py --gui        # Interfaz gráfica
python src/main.py --text       # Modo texto
python src/main.py --download   # Solo descarga
python src/main.py --unify      # Solo unificación  
python src/main.py --analysis   # Solo análisis

# Pruebas
python test_gui.py              # Verificar instalación
```

## 📊 Cumplimiento de Requerimientos

### ✅ **Requerimiento 1: Automatización de Descarga**

- ✅ Descarga automática de **2 bases de datos** (ScienceDirect + SAGE)
- ✅ **Unificación automática** con eliminación de duplicados por título
- ✅ **Preservación completa** de metadatos (autores, título, palabras clave, resumen)
- ✅ **Archivo de duplicados** con registro de productos eliminados
- ✅ **Proceso completamente automático** de búsqueda a generación

### ✅ **Requerimiento 2: Algoritmos de Similitud**

- ✅ **4 algoritmos clásicos**: Jaccard, Coseno, Levenshtein, Dice
- ✅ **2 algoritmos con IA**: Embeddings + spaCy semántico
- ✅ **Explicación matemática detallada** paso a paso
- ✅ **Selección múltiple** de artículos para comparación
- ✅ **Extracción automática** de abstracts para análisis

## 🔧 Resolución de Problemas

### **Error: "No module named 'dotenv'"**

```bash
pip install python-dotenv
```

### **Error de Interfaz Gráfica**

```bash
# Usar modo texto como alternativa
python src/main.py --text
```

### **Problemas con ChromeDriver**

```bash
pip install webdriver-manager
```

### **Error de Credenciales**

1. Verificar archivo `.env` en la raíz del proyecto
2. Configurar desde la interfaz gráfica
3. Usar pestaña "⚙️ Configuración"

## 🎯 Características Avanzadas

### **🔄 Multithreading**
- Descargas no bloquean la interfaz
- Análisis en background
- Actualizaciones en tiempo real

### **📊 Visualizaciones Interactivas**
- Matplotlib integrado
- Gráficos personalizables
- Exportación de imágenes

### **💾 Persistencia de Datos**
- Guardado automático de resultados
- Configuración persistente
- Logs detallados

### **🎨 Interfaz Moderna**
- Diseño intuitivo con pestañas
- Iconos descriptivos
- Feedback visual constante

## 📞 Soporte

Para problemas técnicos:

1. Ejecutar `python test_gui.py` para diagnóstico
2. Revisar logs en las pestañas correspondientes  
3. Verificar dependencias con "🔍 Verificar Dependencias"

---

**🎓 Proyecto Desarrollado para Cumplimiento Académico de Requerimientos de Automatización y Análisis Algorítmico**

*Versión 2.0 - Interfaz Gráfica Completa*