import os
import logging
from config import config
from datetime import datetime

def generate_html_report(all_results, missing_documents):
    ultima_atualizacao = datetime.now().strftime("%d-%m-%Y %H:%M")
    
    # Calcular totais e estatísticas para o dashboard
    total_dias = len(all_results)
    dias_com_discrepancia = sum(1 for result in all_results if result['Publicações (CSV Negócios)'] != result['Publicações (SQL)'])
    total_documentos_faltantes = len(missing_documents)

    html_content = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Monitoria UIE - Relatório Comparação CSV vs Radar</title>
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
        <style>
            :root {{
                --primary: #2c5aa0;
                --primary-dark: #1e3d72;
                --secondary: #00b4d8;
                --success: #28a745;
                --warning: #ffc107;
                --danger: #dc3545;
                --light: #f8f9fa;
                --dark: #343a40;
                --gray: #6c757d;
                --gray-light: #e9ecef;
                --border-radius: 12px;
                --box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
                --transition: all 0.3s ease;
            }}

            * {{
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }}

            body {{
                font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
                background: linear-gradient(135deg, #f5f7fa 0%, #e4edf5 100%);
                color: #2c3e50;
                line-height: 1.6;
                padding: 20px;
                min-height: 100vh;
            }}

            .container {{
                max-width: 1400px;
                margin: 0 auto;
            }}

            header {{
                background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
                color: white;
                padding: 25px 30px;
                border-radius: var(--border-radius);
                margin-bottom: 25px;
                box-shadow: var(--box-shadow);
                position: relative;
                overflow: hidden;
            }}

            header::before {{
                content: "";
                position: absolute;
                top: 0;
                right: 0;
                width: 150px;
                height: 150px;
                background: rgba(255, 255, 255, 0.1);
                border-radius: 50%;
                transform: translate(40%, -40%);
            }}

            .header-content {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                flex-wrap: wrap;
            }}

            .logo-title {{
                display: flex;
                align-items: center;
                gap: 15px;
            }}

            .logo {{
                font-size: 2.5rem;
                color: var(--secondary);
            }}

            h1 {{
                font-size: 2.2rem;
                font-weight: 700;
                margin: 0;
            }}

            .subtitle {{
                font-size: 1.1rem;
                opacity: 0.9;
                margin-top: 5px;
            }}

            .atualizacao {{
                background: rgba(255, 255, 255, 0.15);
                padding: 10px 15px;
                border-radius: 8px;
                font-size: 0.9rem;
                backdrop-filter: blur(10px);
            }}

            .dashboard {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 20px;
                margin-bottom: 30px;
            }}

            .card {{
                background: white;
                border-radius: var(--border-radius);
                padding: 20px;
                box-shadow: var(--box-shadow);
                transition: var(--transition);
                border-left: 5px solid var(--primary);
            }}

            .card:hover {{
                transform: translateY(-5px);
                box-shadow: 0 8px 25px rgba(0, 0, 0, 0.12);
            }}

            .card-danger {{
                border-left-color: var(--danger);
            }}

            .card-warning {{
                border-left-color: var(--warning);
            }}

            .card-success {{
                border-left-color: var(--success);
            }}

            .card-icon {{
                font-size: 2rem;
                margin-bottom: 15px;
                color: var(--primary);
            }}

            .card-danger .card-icon {{
                color: var(--danger);
            }}

            .card-warning .card-icon {{
                color: var(--warning);
            }}

            .card-success .card-icon {{
                color: var(--success);
            }}

            .card-title {{
                font-size: 0.9rem;
                text-transform: uppercase;
                color: var(--gray);
                font-weight: 600;
                margin-bottom: 5px;
            }}

            .card-value {{
                font-size: 2rem;
                font-weight: 700;
                color: var(--dark);
            }}

            h2 {{
                font-size: 1.6rem;
                color: var(--primary-dark);
                margin: 40px 0 20px;
                padding-bottom: 10px;
                border-bottom: 2px solid var(--gray-light);
                display: flex;
                align-items: center;
                gap: 10px;
            }}

            h2 i {{
                color: var(--secondary);
            }}

            .table-container {{
                background: white;
                border-radius: var(--border-radius);
                overflow: hidden;
                box-shadow: var(--box-shadow);
                margin-bottom: 30px;
                overflow-x: auto;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                font-size: 0.95rem;
            }}

            thead {{
                background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
                color: white;
            }}

            thead th {{
                padding: 18px 15px;
                text-align: left;
                font-weight: 600;
                position: sticky;
                top: 0;
                user-select: none;
                white-space: nowrap;
            }}

            tbody tr {{
                transition: var(--transition);
                border-bottom: 1px solid var(--gray-light);
            }}

            tbody tr:last-child {{
                border-bottom: none;
            }}

            tbody tr:nth-child(even) {{
                background-color: #f9fbfd;
            }}

            tbody tr:hover {{
                background-color: #e8f4ff;
            }}

            tbody td {{
                padding: 15px;
                border-bottom: 1px solid var(--gray-light);
            }}

            .discrepancia {{
                background-color: #ffeaea !important;
                position: relative;
            }}

            .discrepancia td {{
                color: var(--danger) !important;
                font-weight: 600;
            }}

            .discrepancia::before {{
                position: absolute;
                left: 5px;
                top: 50%;
                transform: translateY(-50%);
                color: var(--danger);
                font-weight: bold;
            }}

            .status-badge {{
                display: inline-block;
                padding: 5px 12px;
                border-radius: 20px;
                font-size: 0.8rem;
                font-weight: 600;
                text-transform: uppercase;
            }}

            .status-ok {{
                background-color: #e8f5e9;
                color: var(--success);
            }}

            .status-error {{
                background-color: #ffebee;
                color: var(--danger);
            }}

            a {{
                color: var(--primary);
                text-decoration: none;
                font-weight: 600;
                transition: var(--transition);
                display: inline-flex;
                align-items: center;
                gap: 5px;
            }}

            a:hover {{
                color: var(--secondary);
                text-decoration: underline;
            }}

            footer {{
                text-align: center;
                margin-top: 40px;
                padding: 20px;
                color: var(--gray);
                font-size: 0.9rem;
                border-top: 1px solid var(--gray-light);
            }}

            .empty-state {{
                text-align: center;
                padding: 40px 20px;
                color: var(--gray);
            }}

            .empty-state i {{
                font-size: 3rem;
                margin-bottom: 15px;
                opacity: 0.5;
            }}

            /* Responsividade */
            @media (max-width: 992px) {{
                .header-content {{
                    flex-direction: column;
                    align-items: flex-start;
                    gap: 15px;
                }}

                .atualizacao {{
                    align-self: flex-end;
                }}
            }}

            @media (max-width: 768px) {{
                body {{
                    padding: 15px;
                }}

                h1 {{
                    font-size: 1.8rem;
                }}

                h2 {{
                    font-size: 1.4rem;
                }}

                .dashboard {{
                    grid-template-columns: 1fr;
                }}

                .table-container {{
                    border-radius: 8px;
                }}

                table, thead, tbody, th, td, tr {{
                    display: block;
                }}

                thead {{
                    position: absolute;
                    top: -9999px;
                    left: -9999px;
                }}

                tbody tr {{
                    margin-bottom: 15px;
                    border-radius: 8px;
                    box-shadow: 0 3px 10px rgba(0,0,0,0.08);
                    background: white;
                    padding: 15px;
                    display: block;
                }}

                tbody td {{
                    border: none;
                    position: relative;
                    padding-left: 50%;
                    text-align: right;
                    display: block;
                    border-bottom: 1px solid #eee;
                }}

                tbody td:last-child {{
                    border-bottom: none;
                }}

                tbody td::before {{
                    content: attr(data-label);
                    position: absolute;
                    left: 15px;
                    width: 45%;
                    padding-right: 10px;
                    font-weight: 700;
                    text-align: left;
                    color: var(--primary);
                }}

                .discrepancia::before {{
                    position: static;
                    transform: none;
                    margin-right: 5px;
                }}
            }}

            @media (max-width: 480px) {{
                header {{
                    padding: 20px;
                }}

                h1 {{
                    font-size: 1.5rem;
                }}

                .logo {{
                    font-size: 2rem;
                }}

                .card-value {{
                    font-size: 1.7rem;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <div class="header-content">
                    <div class="logo-title">
                        <div class="logo">
                            <i class="fas fa-chart-line"></i>
                        </div>
                        <div>
                            <h1>Monitoria UIE</h1>
                            <div class="subtitle">Relatório de Comparação CSV vs Radar</div>
                        </div>
                    </div>
                    <div class="atualizacao">
                        <i class="fas fa-sync-alt"></i> Última atualização: <strong>{ultima_atualizacao}</strong>
                    </div>
                </div>
            </header>

            <div class="dashboard">
                <div class="card">
                    <div class="card-icon">
                        <i class="far fa-calendar-alt"></i>
                    </div>
                    <div class="card-title">Período Analisado</div>
                    <div class="card-value">{total_dias} dias</div>
                </div>
                
                <div class="card card-warning">
                    <div class="card-icon">
                        <i class="fas fa-exclamation-triangle"></i>
                    </div>
                    <div class="card-title">Dias com Discrepâncias</div>
                    <div class="card-value">{dias_com_discrepancia}</div>
                </div>
                
                <div class="card card-danger">
                    <div class="card-icon">
                        <i class="fas fa-file-excel"></i>
                    </div>
                    <div class="card-title">Documentos Faltantes</div>
                    <div class="card-value">{total_documentos_faltantes}</div>
                </div>
                
                <div class="card card-success">
                    <div class="card-icon">
                        <i class="fas fa-check-circle"></i>
                    </div>
                    <div class="card-title">Taxa de Conformidade</div>
                    <div class="card-value">{round((1 - dias_com_discrepancia / total_dias) * 100, 1) if total_dias > 0 else 100}%</div>
                </div>
            </div>

            <h2><i class="fas fa-exchange-alt"></i> Comparação de Negócios - CSV vs Radar</h2>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Data</th>
                            <th>Publicações (CSV - Negócios)</th>
                            <th>Publicações (API)</th>
                            <th>Início da Importação (API)</th>
                            <th>Término da Importação (API)</th>
                            <th>Publicações (SQL Server)</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody>
    """
    
    for result in all_results:
        has_discrepancy = result['Publicações (CSV Negócios)'] != result['Publicações (SQL)']
        row_class = "discrepancia" if has_discrepancy else ""
        status_badge = "status-error" if has_discrepancy else "status-ok"
        status_text = "DIVERGÊNCIA" if has_discrepancy else "OK"
        
        # Garantir que todos os valores sejam strings 
        data = str(result.get('Data', ''))
        csv_negocios = str(result.get('Publicações (CSV Negócios)', ''))
        api = str(result.get('QuantidadeProcessos_API', ''))
        inicio_api = str(result.get('InícioImportação_API', ''))
        termino_api = str(result.get('TérminoImportação_API', ''))
        sql = str(result.get('Publicações (SQL)', ''))
        
        html_content += f"""
                        <tr class="{row_class}">
                            <td data-label="Data">{data}</td>
                            <td data-label="Publicações (CSV - Negócios)">{csv_negocios}</td>
                            <td data-label="Publicações (API)">{api}</td>
                            <td data-label="Início da Importação (API)">{inicio_api}</td>
                            <td data-label="Término da Importação (API)">{termino_api}</td>
                            <td data-label="Publicações (SQL Server)">{sql}</td>
                            <td data-label="Status"><span class="status-badge {status_badge}">{status_text}</span></td>
                        </tr>
        """

    html_content += """
                    </tbody>
                </table>
            </div>

            <h2><i class="fas fa-search-minus"></i> Documentos no CSV Não Encontrados na Base</h2>
            <div class="table-container">
    """
    
    if missing_documents:
        html_content += """
                <table>
                    <thead>
                        <tr>
                            <th>Data de Publicação</th>
                            <th>Documento</th>
                            <th>Link do Documento</th>
                        </tr>
                    </thead>
                    <tbody>
        """

        for item in missing_documents:
            # Garantir que os valores do item sejam strings
            data_publicacao = str(item.get('DataPublicacao', ''))
            documento = str(item.get('Documento', ''))
            link = str(item.get('Link', ''))
            
            html_content += f"""
                        <tr>
                            <td data-label="Data de Publicação">{data_publicacao}</td>
                            <td data-label="Documento">{documento}</td>
                            <td data-label="Link do Documento">
                                <a href="{link}" target="_blank" rel="noopener noreferrer">
                                    <i class="fas fa-external-link-alt"></i> Ver Documento
                                </a>
                            </td>
                        </tr>
            """
        
        html_content += """
                    </tbody>
                </table>
        """
    else:
        html_content += """
                <div class="empty-state">
                    <i class="far fa-check-circle"></i>
                    <h3>Nenhum documento faltante</h3>
                    <p>Todos os documentos do CSV foram encontrados na base de dados.</p>
                </div>
        """

    html_content += """
            </div>

            <h2><i class="fas fa-chart-bar"></i> Total de Publicações</h2>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Data de Publicação</th>
                            <th>Publicações (CSV - Total)</th>
                            <th>Publicações (Dados Abertos)</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody>
    """
    
    for result in all_results:
        has_discrepancy = result.get('Publicações (CSV Total)', 0) != result.get('Publicações (Dados Abertos)', 0)
        row_class = "discrepancia" if has_discrepancy else ""
        status_badge = "status-error" if has_discrepancy else "status-ok"
        status_text = "DIVERGÊNCIA" if has_discrepancy else "OK"
        
        # Garantir que todos os valores sejam strings
        data = str(result.get('Data', ''))
        csv_total = str(result.get('Publicações (CSV Total)', ''))
        dados_abertos = str(result.get('Publicações (Dados Abertos)', ''))
        
        html_content += f"""
                        <tr class="{row_class}">
                            <td data-label="Data de Publicação">{data}</td>
                            <td data-label="Publicações (CSV - Total)">{csv_total}</td>
                            <td data-label="Publicações (Dados Abertos)">{dados_abertos}</td>
                            <td data-label="Status"><span class="status-badge {status_badge}">{status_text}</span></td>
                        </tr>
        """

    html_content += f"""
                    </tbody>
                </table>
            </div>

            <footer>
                <p>Relatório gerado automaticamente pelo Sistema de Monitoria UIE</p>
                <p><i class="far fa-clock"></i> Atualizado em: {ultima_atualizacao}</p>
            </footer>
        </div>
    </body>
    </html>
    """

    output_path = os.path.join(config.RESULTS, 'CSV_vs_Radar.html')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    logging.info(f"Relatório HTML gerado: {output_path}")