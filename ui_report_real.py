import datetime
def render_report_page(report):
    return f"""
    <!DOCTYPE html>
    <html lang="zh">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>天文观测日报</title>
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
        <style>
            :root {{
                --primary: #4361ee;
                --primary-dark: #3a56d4;
                --secondary: #06d6a0;
                --light: #f8f9fa;
                --dark: #212529;
                --gray: #6c757d;
                --border: #dee2e6;
                --success: #06d6a0;
                --card-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
                --transition: all 0.3s ease;
            }}

            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
                font-family: 'Segoe UI', 'SF Pro Display', -apple-system, sans-serif;
            }}

            body {{
                background: linear-gradient(135deg, #f5f7fa 0%, #e4edf5 100%);
                padding: 30px 20px;
                color: var(--dark);
                line-height: 1.6;
            }}

            .container {{
                max-width: 900px;
                margin: 0 auto;
            }}

            header {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 30px;
                flex-wrap: wrap;
                gap: 20px;
            }}

            .header-content {{
                flex: 1;
            }}

            .header-buttons {{
                display: flex;
                gap: 15px;
            }}

            h1 {{
                font-size: 32px;
                font-weight: 700;
                background: linear-gradient(to right, var(--primary), #4895ef);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin-bottom: 10px;
            }}

            .date {{
                color: var(--gray);
                font-size: 16px;
                display: flex;
                align-items: center;
                gap: 8px;
            }}

            .btn {{
                display: inline-flex;
                align-items: center;
                justify-content: center;
                padding: 12px 20px;
                font-size: 16px;
                font-weight: 600;
                border-radius: 10px;
                cursor: pointer;
                transition: var(--transition);
                border: none;
                text-decoration: none;
                gap: 8px;
            }}

            .btn-primary {{
                background: linear-gradient(to right, var(--primary), #4895ef);
                color: white;
                box-shadow: 0 4px 12px rgba(67, 97, 238, 0.25);
            }}

            .btn-primary:hover {{
                background: linear-gradient(to right, var(--primary-dark), #3d7dd8);
                box-shadow: 0 6px 15px rgba(67, 97, 238, 0.35);
                transform: translateY(-2px);
            }}

            .btn-word {{
                background: linear-gradient(to right, #2c3e50, #3498db);
                color: white;
                font-weight: 600;
                border: none;
                padding: 12px 18px;
                border-radius: 8px;
                cursor: pointer;
                transition: all 0.3s ease;
            }}

            .btn-word:hover {{
                background: linear-gradient(to right, #1c2e40, #2980b9);
                transform: translateY(-2px);
            }}

            .card {{
                background: white;
                border-radius: 16px;
                box-shadow: var(--card-shadow);
                overflow: hidden;
                margin-bottom: 30px;
                transition: var(--transition);
            }}

            .card:hover {{
                transform: translateY(-5px);
                box-shadow: 0 15px 30px -10px rgba(0, 0, 0, 0.15);
            }}

            .card-header {{
                padding: 20px 25px;
                background: linear-gradient(to right, #f8f9fa, #ffffff);
                border-bottom: 1px solid var(--border);
            }}

            .card-header h2 {{
                font-size: 20px;
                font-weight: 600;
                display: flex;
                align-items: center;
                gap: 10px;
                color: var(--dark);
            }}

            .card-body {{
                padding: 25px;
            }}

            .report-content {{
                white-space: pre-wrap;
                font-family: 'Courier New', monospace;
                padding: 20px;
                background: #fdfdfd;
                border-radius: 10px;
                border: 1px solid var(--border);
                line-height: 1.8;
                max-height: 500px;
                overflow-y: auto;
                box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.05);
            }}

            .image-container {{
                text-align: center;
                margin: 30px 0;
                padding: 20px;
                background: white;
                border-radius: 16px;
                box-shadow: var(--card-shadow);
            }}

            .image-container h3 {{
                font-size: 22px;
                margin-bottom: 20px;
                color: var(--dark);
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 10px;
            }}

            .image-container img {{
                max-width: 100%;
                border-radius: 12px;
                box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
                border: 1px solid var(--border);
            }}

            .actions-section {{
                background: white;
                border-radius: 16px;
                box-shadow: var(--card-shadow);
                padding: 30px;
                margin-top: 30px;
            }}

            .actions-section h3 {{
                text-align: center;
                margin-bottom: 25px;
                font-size: 24px;
                color: var(--dark);
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 10px;
            }}

            .form-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 25px;
            }}

            .form-card {{
                background: #f8fafc;
                border-radius: 12px;
                padding: 20px;
                border: 1px solid var(--border);
                transition: var(--transition);
            }}

            .form-card:hover {{
                transform: translateY(-5px);
                box-shadow: 0 10px 20px rgba(0, 0, 0, 0.08);
                border-color: var(--primary);
            }}

            .form-title {{
                display: flex;
                align-items: center;
                gap: 10px;
                font-size: 18px;
                font-weight: 600;
                margin-bottom: 15px;
                color: var(--dark);
            }}

            .email-form {{
                display: flex;
                flex-direction: column;
                gap: 15px;
            }}

            .form-control {{
                width: 100%;
                padding: 14px 16px;
                border: 2px solid var(--border);
                border-radius: 10px;
                font-size: 16px;
                transition: var(--transition);
            }}

            .form-control:focus {{
                border-color: var(--primary);
                box-shadow: 0 0 0 3px rgba(67, 97, 238, 0.15);
                outline: none;
            }}

            .btn-txt {{
                background: linear-gradient(to right, #2980b9, #3498db);
                color: white;
            }}

            .btn-csv {{
                background: linear-gradient(to right, #e67e22, #f39c12);
                color: white;
            }}

            .btn-pdf {{
                background: linear-gradient(to right, #9b59b6, #8e44ad);
                color: white;
            }}

            .btn-download {{
                background: linear-gradient(to right, #27ae60, #2ecc71);
                color: white;
                width: 100%;
                margin-top: 10px;
            }}

            .btn:hover {{
                transform: translateY(-2px);
                box-shadow: 0 6px 15px rgba(0, 0, 0, 0.2);
            }}

            footer {{
                text-align: center;
                margin-top: 40px;
                color: var(--gray);
                font-size: 14px;
                padding: 20px;
            }}

            @media (max-width: 768px) {{
                .header-buttons {{
                    width: 100%;
                    justify-content: center;
                }}

                .form-grid {{
                    grid-template-columns: 1fr;
                }}
            }}
        </style>
        <script>
        function validateAndSubmit(form, button) {{
            const email = form.email.value.trim();
            const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

            if (!regex.test(email)) {{
                alert("❌ 请输入有效的邮箱地址！");
                return false;
            }}

            button.disabled = true;
            button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 正在发送...';
            return true;
        }}
        </script>
    </head>

    <body>
        <div class="container">
            <header>
                <div class="header-content">
                    <h1><i class="fas fa-stars"></i> 天文观测日报</h1>
                    <div class="date">
                        <i class="far fa-calendar"></i> {datetime.datetime.now().strftime('%Y年%m月%d日')}
                    </div>
                </div>
                <div class="header-buttons">
                    <a href="/settings" class="btn btn-primary">
                        <i class="fas fa-cog"></i> 自动发送设置
                    </a>
                    <a href="/" class="btn" style="background-color: #e74c3c; color: white;">
                        <i class="fas fa-arrow-left"></i> 返回主界面
                    </a>
                </div>
            </header>
            
            <div class="card">
                <div class="card-header">
                    <h2><i class="fas fa-file-alt"></i> 观测报告详情</h2>
                </div>
                <div class="card-body">
                    <div class="report-content">{report}</div>
                </div>
            </div>
            
            <div class="image-container">
                <h3><i class="fas fa-cloud-sun"></i> 天气观测数据图表</h3>
                <img src="/image/weather_table.png" alt="天气观测数据">
            </div>
            
            <div class="actions-section">
                <h3><i class="fas fa-paper-plane"></i> 报告发送与导出</h3>
                
                <div class="form-grid">
                    <div class="form-card">
                        <div class="form-title">
                            <i class="fas fa-file-lines"></i> 文本格式
                        </div>
                        <form action="/send_report_txt" method="post" class="email-form">
                            <input type="email" name="email" class="form-control" placeholder="收件人邮箱" required>
                            <button type="submit" class="btn btn-txt">
                                <i class="fas fa-paper-plane"></i> 发送 TXT 附件
                            </button>
                        </form>
                    </div>
                    
                    <div class="form-card">
                        <div class="form-title">
                            <i class="fas fa-table"></i> 表格格式
                        </div>
                        <form action="/send_report_csv" method="post" class="email-form">
                            <input type="email" name="email" class="form-control" placeholder="收件人邮箱" required>
                            <button type="submit" class="btn btn-csv">
                                <i class="fas fa-paper-plane"></i> 发送 CSV 附件
                            </button>
                        </form>
                    </div>
                    
                    <div class="form-card">
                        <div class="form-title">
                            <i class="fas fa-file-pdf"></i> PDF格式
                        </div>
                        <form action="/send_report_pdf" method="post" class="email-form">
                            <input type="email" name="email" class="form-control" placeholder="收件人邮箱" required>
                            <button type="submit" class="btn btn-pdf">
                                <i class="fas fa-paper-plane"></i> 发送 PDF 附件
                            </button>
                        </form>
                    </div>

                    <div class="form-card">
                        <div class="form-title">
                            <i class="fas fa-file-word"></i> Word格式
                        </div>
                        <form action="/send_report_docx" method="post" class="email-form">
                            <input type="email" name="email" class="form-control" placeholder="收件人邮箱" required>
                            <button type="submit" class="btn btn-word">
                                <i class="fas fa-paper-plane"></i> 发送 Word 附件
                            </button>
                        </form>
                    </div>
                </div>
                
                <div style="margin-top: 30px; text-align: center;">
                    <a href="/download_report" class="btn btn-download">
                        <i class="fas fa-download"></i> 下载 PDF 报告
                    </a>
                </div>
            </div>
            
            <footer>
                <p>© {datetime.datetime.now().year} 兴隆天文观测中心 | 数据更新于 {datetime.datetime.now().strftime('%H:%M')}</p>
            </footer>
        </div>
    </body>
    </html>
    """