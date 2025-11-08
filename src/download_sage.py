import os
import time
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC

# Cargar variables de entorno
load_dotenv()

# Configurar carpeta de descargas
DOWNLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "..", "downloads/sage")
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

# Configurar opciones de Chrome
chrome_options = Options()
chrome_options.add_experimental_option("prefs", {
    "download.default_directory": os.path.abspath(DOWNLOAD_FOLDER),
    "download.prompt_for_download": False,
    "download.directory_upgrade": True,
    "safebrowsing.enabled": True
})
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--no-sandbox")

# Variable global para acumular todo el contenido BibTeX
all_bib_content = ""

def save_final_bib_file():
    """Guarda todo el contenido BibTeX acumulado en un solo archivo"""
    global all_bib_content
    try:
        if not all_bib_content.strip():
            print("⚠️ No hay contenido BibTeX para guardar")
            return False
            
        filepath = os.path.join(DOWNLOAD_FOLDER, "sage_data.bib")
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(all_bib_content)
        
        print(f"✅ Archivo BibTeX final guardado: {filepath}")
        print(f"📊 Tamaño del archivo: {len(all_bib_content)} caracteres")
        return True
        
    except Exception as e:
        print(f"❌ Error guardando archivo BibTeX final: {e}")
        return False

def process_current_page(driver, page_number, total_articles_processed):
    """Procesa la página actual y acumula el contenido BibTeX"""
    global all_bib_content
    
    try:
        print(f"📄 Procesando página {page_number}")
        time.sleep(5)

        # Seleccionar todos los artículos
        try:
            checkbox = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.ID, "action-bar-select-all"))
            )
            driver.execute_script("arguments[0].scrollIntoView();", checkbox)
            driver.execute_script("arguments[0].click();", checkbox)
            print(f"✅ Página {page_number}: artículos seleccionados")
            time.sleep(3)
        except Exception as e:
            print(f"❌ Error al seleccionar resultados en página {page_number}: {e}")
            return total_articles_processed

        # Abrir menú de exportación
        try:
            export_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(@class, 'export-citation')]"))
            )
            driver.execute_script("arguments[0].scrollIntoView();", export_button)
            ActionChains(driver).move_to_element(export_button).click().perform()
            print("✅ Botón Export clickeado")
            time.sleep(10)
        except Exception as e:
            print(f"❌ Error en exportación: {e}")
            return total_articles_processed

        # Seleccionar formato BibTeX
        try:
            citation_dropdown = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "citation-format"))
            )
            select = Select(citation_dropdown)
            select.select_by_value("bibtex")
            print("✅ Formato BibTeX seleccionado")
            time.sleep(5)
        except Exception as e:
            print(f"❌ Error al seleccionar BibTeX: {e}")
            return total_articles_processed

        # Descargar citación
        try:
            WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Download citation')]"))
            ).click()
            print("✅ Descarga iniciada")
            time.sleep(8)
        except Exception as e:
            print(f"❌ Error al hacer clic en Download: {e}")
            return total_articles_processed

        # Leer y acumular el archivo descargado
        try:
            # Encontrar el archivo más reciente descargado
            files = os.listdir(DOWNLOAD_FOLDER)
            bib_files = [f for f in files if f.endswith('.bib') or 'bibtex' in f.lower() or 'citation' in f.lower()]
            
            if bib_files:
                # Encontrar el archivo más reciente
                latest_file = max([os.path.join(DOWNLOAD_FOLDER, f) for f in bib_files], 
                                key=os.path.getctime)
                
                # Leer el contenido
                with open(latest_file, 'r', encoding='utf-8') as f:
                    bib_content = f.read()
                
                # Acumular el contenido
                all_bib_content += bib_content + "\n\n"
                
                # Eliminar el archivo temporal
                os.remove(latest_file)
                
                # Estimar artículos procesados (normalmente ~100 por página)
                articles_this_page = min(100, 200 - total_articles_processed)
                total_articles_processed += articles_this_page
                
                print(f"✅ Contenido de página {page_number} acumulado")
                print(f"📊 Progreso: {total_articles_processed}/200 artículos")
                
            else:
                print("⚠️ No se encontró archivo BibTeX descargado")
                
        except Exception as e:
            print(f"❌ Error procesando archivo BibTeX: {e}")

        # Cerrar diálogo de exportación
        try:
            close_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(@alt, 'close')]"))
            )
            close_button.click()
            print("✅ Diálogo de exportación cerrado")
            time.sleep(2)
        except:
            print("⚠️ No se pudo cerrar el diálogo, continuando...")

        return total_articles_processed

    except Exception as e:
        print(f"❌ Error procesando página {page_number}: {e}")
        return total_articles_processed

def scrape_sage():
    """Extrae artículos de SAGE, descarga citas en formato BibTeX y recorre varias páginas."""

    EMAIL = os.getenv("EMAIL")
    PASSWORD = os.getenv("PASSWORD")

    if not EMAIL or not PASSWORD:
        print("❌ Error: Variables de entorno EMAIL y PASSWORD no están configuradas.")
        return

    LOGIN_URL = "https://journals-sagepub-com.crai.referencistas.com/action/doSearch?AllField=generative+artificial+intelligence&startPage=1&target=default&content=articlesChapters&pageSize=100"

    driver = webdriver.Chrome(options=chrome_options)

    try:
        driver.get(LOGIN_URL)
        time.sleep(3)

        # ------------------ LOGIN ------------------
        try:
            google_login_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, "btn-google"))
            )
            google_login_button.click()
            time.sleep(3)

            main_window = driver.current_window_handle
            for handle in driver.window_handles:
                if handle != main_window:
                    driver.switch_to.window(handle)
                    break

            email_input = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "identifierId"))
            )
            email_input.send_keys(EMAIL)
            email_input.send_keys(Keys.RETURN)
            time.sleep(2)

            password_input = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.NAME, "Passwd"))
            )
            password_input.send_keys(PASSWORD)
            password_input.send_keys(Keys.RETURN)
            time.sleep(5)

            if len(driver.window_handles) > 1:
                driver.switch_to.window(main_window)

            time.sleep(10)
            print("✅ Login exitoso")
        except Exception as e:
            print(f"❌ Error durante el inicio de sesión: {e}")
            driver.quit()
            return

        # ------------------ ACEPTAR COOKIES ------------------
        try:
            aceptCookies = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Accept Non-Essential Cookies')]"))
            )
            aceptCookies.click()
            print("✅ Cookies aceptadas")
            time.sleep(2)
        except:
            print("⚠️ Botón de cookies no encontrado o ya aceptado.")

        # ------------------ ITERAR PÁGINAS CON LÍMITE DE 200 ARTÍCULOS ------------------
        total_articles_processed = 0
        max_pages = 33  # Máximo de páginas a procesar
        
        for page in range(1, max_pages + 1):
            # Procesar la página actual
            total_articles_processed = process_current_page(driver, page, total_articles_processed)
            
            # Verificar si hemos alcanzado el límite de 200 artículos
            if total_articles_processed >= 200:
                print(f"🏁 Límite de 200 artículos alcanzado en página {page}")
                break
            
            # Intentar navegar a la siguiente página
            try:
                next_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//li[contains(@class, 'page-item__arrow--next')]/a"))
                )
                ActionChains(driver).move_to_element(next_button).click().perform()
                print(f"✅ Navegando a la página {page + 1}")
                time.sleep(5)
            except:
                print("🚩 No hay más páginas disponibles.")
                break

        # Guardar el archivo BibTeX final
        save_final_bib_file()
        
        print(f"\n🎉 PROCESO COMPLETADO")
        print(f"📊 Total de páginas procesadas: {page}")
        print(f"📊 Total de artículos procesados: {total_articles_processed}")

    except Exception as e:
        print(f"❌ Error general: {e}")
    finally:
        print("🔄 Finalizando extractor SAGE...")
        driver.quit()


if __name__ == "__main__":
    scrape_sage()