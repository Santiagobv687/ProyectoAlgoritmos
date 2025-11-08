import os
import requests
import pandas as pd

class Downloader:
    """
    Clase para manejar la descarga de artículos desde la API de Springer.
    """
    def __init__(self, output_dir="data", api_key=None):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.api_key = api_key

    def descargar_springer(self, query="generative artificial intelligence", max_results=200):
        """
        Descarga artículos desde la API Open Access de Springer y los guarda como CSV.
        """
        if not self.api_key:
            raise ValueError("Debe proporcionar una API Key de Springer para continuar.")

        print(f"🔎 Buscando artículos en Springer para la consulta: '{query}'")

        base_url = "https://api.springernature.com/metadata/json"
        resultados = []
        por_pagina = 100
        total = 0

        for start in range(1, max_results + 1, por_pagina):
            params = {
                "q": query,
                "p": por_pagina,
                "s": start,
                "api_key": self.api_key
            }

            response = requests.get(base_url, params=params)
            if response.status_code != 200:
                print(f"⚠️ Error {response.status_code} al obtener datos desde Springer.")
                break

            data = response.json()

            records = data.get("records", [])
            if not records:
                print("⚠️ No se encontraron más resultados.")
                break

            for r in records:
                resultados.append({
                    "title": r.get("title"),
                    "authors": "; ".join([a.get("creator", "") for a in r.get("creators", [])]),
                    "publicationName": r.get("publicationName"),
                    "doi": r.get("doi"),
                    "url": r.get("url", [{}])[0].get("value", ""),
                    "abstract": r.get("abstract", "").replace("\n", " "),
                    "keywords": "; ".join(r.get("keyword", [])) if r.get("keyword") else "",
                    "publicationDate": r.get("publicationDate")
                })

            total += len(records)
            print(f"📄 Descargados {total} artículos hasta ahora...")
            
            # Detener si ya alcanzamos el máximo deseado
            if total >= max_results:
                break

        df = pd.DataFrame(resultados)
        output_path = os.path.join(self.output_dir, "base_springer.csv")
        df.to_csv(output_path, index=False, encoding="utf-8-sig")

        print(f"✅ Archivo guardado: {output_path} ({len(df)} registros)")
        return output_path
