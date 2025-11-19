import os
import time
import logging
import asyncio
import pandas as pd
import shutil
import tempfile  
from html_tamplete import generate_html_report
import html
import asyncio
import atexit

def _fix_pyppeteer_event_loop_close_bug():
    try:
        asyncio.get_event_loop()
    except RuntimeError:
        asyncio.set_event_loop(asyncio.new_event_loop())

atexit.register(_fix_pyppeteer_event_loop_close_bug)


from pyppeteer import launch
from config import config
import pyodbc
from datetime import datetime, timedelta

log_folder = config.LOGS_FOLDER
os.makedirs(log_folder, exist_ok=True)

data_time = time.strftime("%Y-%m-%d")
log_filename = rf"{log_folder}\{data_time}_log.txt"
logging.basicConfig(filename=log_filename, level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

csv_folder = config.CSV_FOLDER
os.makedirs(csv_folder, exist_ok=True)  

download_url = config.URL_DIARIO_ABERTO

async def download_csv(target_date):
    """Baixa o CSV da data fornecida."""
    logging.info(f"Iniciando o processo de download para a data: {target_date}")
    
    user_data_dir = tempfile.mkdtemp(prefix='chrome_profile_')
    browser = None
    
    try:
        browser = await launch(
            headless=False, 
            executablePath=config.BROWSER_CHROME,
            userDataDir=user_data_dir,
            args=[ 
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-gpu'
            ]
        )
        page = await browser.newPage()

        try:
            logging.info(f"Acessando a URL: {download_url}")
            await page.goto(download_url, {'waitUntil': 'networkidle2', 'timeout': 30000})
            logging.info("Aguardando o campo de data (#dateEdicao) carregar...")
            await page.waitForSelector('#dateEdicao', {'timeout': 30000})  
            logging.info("Campo de data (#dateEdicao) carregado.")

            data = target_date.strftime('%d/%m/%Y') 
            await page.click("#dateEdicao") 
            await page.evaluate(f"document.querySelector('#dateEdicao').value = '{data}'")
            await page.keyboard.press('Enter') 
            await asyncio.sleep(1) 
            await page.keyboard.press('Enter')
            logging.info(f"Buscando pela data: {data}")
            await asyncio.sleep(3)  

            client = await page.target.createCDPSession()
            await client.send("Page.setDownloadBehavior", {
                "behavior": "allow",
                "downloadPath": csv_folder
            })

            await page.click('a[data-format="csv"]')
            latest_csv = wait_for_download(csv_folder)
            logging.info(f"Download concluído: {latest_csv}")

            return latest_csv

        except asyncio.TimeoutError as e:
            logging.error(f"Erro de timeout ao tentar acessar ou baixar o CSV para a data {target_date}: {e}")
            return None
        except Exception as e:
            logging.error(f"Erro inesperado ao baixar o CSV para a data {target_date}: {e}")
            return None

    except Exception as e:
        logging.error(f"Erro ao inicializar o browser: {e}")
        return None
        
    finally:
        if browser:
            try:
                await asyncio.create_task(browser.close())
                await asyncio.sleep(1) 
            except Exception as e:
                logging.warning(f"Erro ao fechar browser (pode ser ignorado): {e}")
        
        try:
            if os.path.exists(user_data_dir):
                shutil.rmtree(user_data_dir, ignore_errors=True)
                logging.info("Diretório temporário removido com sucesso")
        except Exception as e:
            logging.warning(f"Erro ao remover diretório temporário: {e}")

def wait_for_download(download_folder, timeout=30):
    """Aguarda até que o arquivo CSV seja baixado completamente."""
    logging.info(f"Aguardando o término do download na pasta: {download_folder}")
    start_time = time.time()
    
    while True:
        files = [f for f in os.listdir(download_folder) if f.endswith('.csv')]
        if files:
            # Buscar o arquivo mais recente
            latest_file = max([os.path.join(download_folder, f) for f in files], key=os.path.getctime)
            logging.info(f"Arquivo CSV encontrado: {latest_file}")
            return latest_file
        if time.time() - start_time > timeout:
            logging.error("Tempo limite excedido para download do arquivo.")
            raise TimeoutError("Tempo limite excedido para download do arquivo.")
        time.sleep(1)

def count_publications_in_csv(file_path):
    """Conta o total de publicações no CSV e quantas são do veículo 'Negócios'."""
    try:
        try:
            df = pd.read_csv(file_path, encoding='utf-8', sep=None, engine='python', on_bad_lines='skip')
        except UnicodeDecodeError:
            df = pd.read_csv(file_path, encoding='ISO-8859-1', sep=None, engine='python', on_bad_lines='skip')

        df.dropna(how='all', inplace=True)

        total_publicacoes = len(df)

        col_veiculo = None
        if 'Veículo' in df.columns:
            col_veiculo = 'Veículo'
        elif 'Veiculo' in df.columns:
            col_veiculo = 'Veiculo'

        if not col_veiculo:
            logging.warning("Coluna 'Veículo' ou 'Veiculo' não encontrada no CSV.")
            negocios_count = 0
        else:
            df[col_veiculo] = df[col_veiculo].astype(str).str.strip().apply(html.unescape)
            negocios_count = len(df[df[col_veiculo] == 'Negócios'])

        logging.info(f"Total de publicações no CSV: {total_publicacoes}")
        logging.info(f"Total de publicações 'Negócios' no CSV: {negocios_count}")

        return total_publicacoes, negocios_count

    except Exception as e:
        logging.error(f"Erro ao processar o CSV: {e}")
        return 0, 0

def query_sql_server(today_date):
    """Conecta ao SQL Server e executa a consulta utilizando a data de hoje."""
    try:
        conn = pyodbc.connect(config.CONNECT_DATA_BASE)
        cursor = conn.cursor()

        
        query_date = today_date.strftime('%Y-%m-%d')
        query = config.get_query_doc_count(today_date.strftime('%Y-%m-%d'))
        cursor.execute(query)

        result = cursor.fetchone()
        count_publications = result[0] if result else 0

        logging.info(f"Quantidade de publicações encontradas no SQL Server para a data {query_date}: {count_publications}")

        cursor.close()
        conn.close()

        return count_publications

    except Exception as e:
        logging.error(f"Erro ao consultar o SQL Server: {e}")
        return 0

def delete_csv(file_path):
    """Exclui o arquivo CSV após o processamento."""
    try:
        os.remove(file_path)
        logging.info(f"Arquivo CSV excluído com sucesso: {file_path}")
    except Exception as e:
        logging.error(f"Erro ao excluir o arquivo CSV: {e}")
        
        
def get_numero_documento_sei_from_sql():
    """Retorna conjunto de NumeroDocumentoSEI existentes na base."""
    try:
        conn = pyodbc.connect(config.CONNECT_DATA_BASE)
        cursor = conn.cursor()

        query =config.QUERY_DOC

        cursor.execute(query)
        results = cursor.fetchall()

        documentos_sei = {str(row[0]).strip() for row in results if row[0] is not None}

        cursor.close()
        conn.close()

        logging.info(f"Documentos SEI recuperados: {len(documentos_sei)}")
        return documentos_sei

    except Exception as e:
        logging.error(f"Erro ao obter documentos SEI do SQL: {e}")
        return set()
    
def query_dados_abertos_count(target_date):
    """Consulta a quantidade de registros na tabela tDadosAbertosDO para a data especificada."""
    try:
        conn = pyodbc.connect(config.CONNECT_DATA_BASE)
        cursor = conn.cursor()

        query_date = target_date.strftime('%Y-%m-%d')
        
        cursor.execute(config.QUERY_DIARIO_ABERTO, query_date)
        
        result = cursor.fetchone()
        count = result[0] if result else 0

        logging.info(f"Quantidade de publicações na tDadosAbertosDO para {query_date}: {count}")

        cursor.close()
        conn.close()

        return count

    except Exception as e:
        logging.error(f"Erro ao consultar tDadosAbertosDO: {e}")
        return 0

def get_docs_and_links_from_csv(file_path, data_publicacao_csv):
    """Extrai documentos e links do CSV filtrando apenas 'Negócios'. Data de publicação será a data do CSV baixado."""
    try:
        try:
            df = pd.read_csv(file_path, encoding='utf-8-sig', sep=None, engine='python', on_bad_lines='skip', dtype=str)
        except UnicodeDecodeError:
            df = pd.read_csv(file_path, encoding='ISO-8859-1', sep=None, engine='python', on_bad_lines='skip', dtype=str)

        # Limpa e normaliza nomes das colunas: remove espaços e acentos
        df.columns = df.columns.str.strip().str.normalize('NFKD').str.encode('ascii', errors='ignore').str.decode('utf-8')
        logging.info(f"Colunas no CSV: {df.columns.tolist()}")

        if 'Veiculo' not in df.columns:
            logging.error("A coluna 'Veiculo' não foi encontrada no CSV.")
            return []

        df['Veiculo'] = df['Veiculo'].astype(str).str.strip().apply(html.unescape)
        df = df[df['Veiculo'] == 'Negócios']

        required_cols = ['Documento', 'Link']
        for col in required_cols:
            if col not in df.columns:
                logging.error(f"Coluna '{col}' não encontrada no CSV após filtro.")
                return []

        def clean_doc(doc):
            try:
                return str(int(float(str(doc).strip())))
            except (ValueError, TypeError):
                return str(doc).strip()

        documentos = []
        for _, row in df.dropna(subset=['Documento']).iterrows():
            documentos.append({
                'Documento': clean_doc(row['Documento']),
                'Link': row['Link'],
                'DataPublicacao': data_publicacao_csv
            })

        logging.info(f"Documentos extraídos do CSV filtrado: {len(documentos)}")
        return documentos

    except Exception as e:
        logging.error(f"Erro ao processar o CSV: {e}")
        return []

def compare_csv_com_sql(csv_docs, sql_docs):
    """Compara os documentos extraídos do CSV com os documentos do SQL, retornando os que não estão no SQL."""
    sql_set = set(str(d) for d in sql_docs)
    missing = [doc for doc in csv_docs if doc['Documento'] not in sql_set]
    logging.info(f"Documentos ausentes no SQL: {len(missing)}")
    return missing

def get_quantidade_processos_por_data(cursor, target_date):
    """Obtém a QuantidadeProcessos, InicioImportacao e TerminoImportacao para uma determinada data."""
    try:
        data_str = target_date.strftime('%Y-%m-%d')

        query = config.QUERY_DOC_API

        cursor.execute(query, (data_str,))
        row = cursor.fetchone()

        if row:
            result = {
                'QuantidadeProcessos': row.QuantidadeProcessos,
                'InicioImportacao': str(row.InicioImportacao),
                'TerminoImportacao': str(row.TerminoImportacao)
            }
            logging.info(f"Dados encontrados para {data_str}: {result}")
            return result
        else:
            logging.warning(f"Nenhum registro encontrado para DataPublicacao = {data_str}")
            return {
                'QuantidadeProcessos': 0,
                'InicioImportacao': None,
                'TerminoImportacao': None
            }

    except Exception as e:
        logging.error(f"Erro ao obter QuantidadeProcessos: {e}")
        return {
            'QuantidadeProcessos': 0,
            'InicioImportacao': None,
            'TerminoImportacao': None
        }

# Função para processar múltiplos dias
async def process_multiple_days():
    """Processa os CSVs dos últimos 15 dias."""
    today_date = datetime.today()
    
    conn = pyodbc.connect(config.CONNECT_DATA_BASE)
    cursor = conn.cursor()
    
    all_results = []
    missing_documents_total = []

    for days_back in range(5):
        target_date = today_date - timedelta(days=days_back)
        logging.info(f"Iniciando o processo para a data: {target_date.strftime('%d/%m/%Y')}")

        csv_file = await download_csv(target_date)

        if csv_file and os.path.exists(csv_file):
            logging.info(f"Arquivo CSV baixado com sucesso para a data {target_date.strftime('%d/%m/%Y')}: {csv_file}")

            csv_total_count, csv_negocios_count = count_publications_in_csv(csv_file)
            sql_count = query_sql_server(target_date)           
            data_publicacao_csv = target_date.strftime('%d/%m/%Y')
            csv_docs = get_docs_and_links_from_csv(csv_file, data_publicacao_csv)           
            sql_docs_sei = get_numero_documento_sei_from_sql()           
            qtd_processos = get_quantidade_processos_por_data(cursor, target_date)          
            missing_docs = compare_csv_com_sql(csv_docs, sql_docs_sei)
            missing_documents_total.extend(missing_docs)
            dados_abertos_count = query_dados_abertos_count(target_date)
            
            all_results.append({
                'Data': target_date.strftime('%Y-%m-%d'),
                'Publicações (CSV Total)': csv_total_count,
                'Publicações (CSV Negócios)': csv_negocios_count,
                'Publicações (SQL)': sql_count,
                'Publicações (Dados Abertos)': dados_abertos_count,
                'QuantidadeProcessos_API': qtd_processos['QuantidadeProcessos'],
                'InícioImportação_API': qtd_processos['InicioImportacao'],
                'TérminoImportação_API': qtd_processos['TerminoImportacao'],
            })

            delete_csv(csv_file)
        else:
            logging.error(f"Erro: O arquivo CSV não foi encontrado para a data {target_date.strftime('%d/%m/%Y')}.")
    
    cursor.close()
    conn.close()

    # Gerar o relatório HTML com os resultados e documentos ausentes
    generate_html_report(all_results, missing_documents_total)
    
    destino_html = os.path.join(config.DIR_H, 'CSV_vs_Radar.html')
    shutil.copy(config.DOC_HTML, destino_html)


if __name__ == "__main__":
    asyncio.run(process_multiple_days())
