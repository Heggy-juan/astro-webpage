import datetime

def render_settings_page(config, saved):
    checked1 = "checked" if config.get("enable_daily") else ""
    checked2 = "checked" if config.get("enable_onexit") else ""
    
    return f"""
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>自动发送设置 - 日报系统</title>
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
        <style>
            :root {{
                --primary: #4361ee;
                --primary-dark: #3a56d4;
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
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                color: var(--dark);
                line-height: 1.6;
            }}
            .container {{
                max-width: 600px;
                width: 100%;
                margin: 0 auto;
            }}
            header {{
                text-align: center;
                margin-bottom: 30px;
            }}
            .logo {{
                display: inline-flex;
                align-items: center;
                justify-content: center;
                width: 70px;
                height: 70px;
                background: linear-gradient(135deg, var(--primary) 0%, #4895ef 100%);
                border-radius: 50%;
                margin-bottom: 15px;
                box-shadow: 0 5px 15px rgba(67, 97, 238, 0.3);
            }}
            h1 {{
                font-size: 28px;
                font-weight: 700;
                margin-bottom: 8px;
                background: linear-gradient(to right, var(--primary), #4895ef);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            }}
            .subtitle {{
                color: var(--gray);
                font-size: 16px;
                max-width: 400px;
                margin: 0 auto;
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
            .form-group {{
                margin-bottom: 25px;
            }}
            .form-label {{
                display: flex;
                align-items: center;
                font-weight: 500;
                margin-bottom: 10px;
                color: var(--dark);
            }}
            .checkbox-container {{
                display: flex;
                align-items: center;
                margin-bottom: 15px;
            }}
            .checkbox-container input[type="checkbox"] {{
                position: absolute;
                opacity: 0;
                height: 0;
                width: 0;
            }}
            .checkmark {{
                display: inline-block;
                height: 24px;
                width: 24px;
                background-color: white;
                border: 2px solid var(--border);
                border-radius: 6px;
                margin-right: 12px;
                position: relative;
                transition: var(--transition);
            }}
            .checkbox-container:hover input ~ .checkmark {{
                border-color: var(--primary);
            }}
            .checkbox-container input:checked ~ .checkmark {{
                background-color: var(--primary);
                border-color: var(--primary);
            }}
            .checkmark:after {{
                content: "";
                position: absolute;
                display: none;
                left: 7px;
                top: 3px;
                width: 6px;
                height: 12px;
                border: solid white;
                border-width: 0 2px 2px 0;
                transform: rotate(45deg);
            }}
            .checkbox-container input:checked ~ .checkmark:after {{
                display: block;
            }}
            .form-control {{
                width: 100%;
                padding: 14px 16px;
                border: 2px solid var(--border);
                border-radius: 10px;
                font-size: 16px;
                transition: var(--transition);
                background: #f8fafc;
            }}
            .form-control:focus {{
                border-color: var(--primary);
                box-shadow: 0 0 0 3px rgba(67, 97, 238, 0.15);
                outline: none;
                background: white;
            }}
            .btn {{
                display: inline-flex;
                align-items: center;
                justify-content: center;
                padding: 14px 20px;
                font-size: 16px;
                font-weight: 600;
                border-radius: 10px;
                cursor: pointer;
                transition: var(--transition);
                border: none;
                text-decoration: none;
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
            .btn-block {{
                width: 100%;
            }}
            .saved-msg {{
                background: var(--success);
                color: white;
                padding: 16px 20px;
                border-radius: 10px;
                margin-bottom: 25px;
                display: flex;
                align-items: center;
                gap: 12px;
                font-weight: 500;
                animation: fadeIn 0.5s ease-out;
            }}
            @keyframes fadeIn {{
                from {{ opacity: 0; transform: translateY(-10px); }}
                to {{ opacity: 1; transform: translateY(0); }}
            }}
            .nav-buttons {{
                display: flex;
                gap: 15px;
                margin-top: 20px;
            }}
            .nav-buttons .btn {{
                flex: 1;
                background: white;
                border: 1px solid var(--border);
                color: var(--gray);
                font-weight: 500;
                padding: 12px 15px;
            }}
            .nav-buttons .btn:hover {{
                background: #f8f9fa;
                border-color: var(--primary);
                color: var(--primary);
                transform: translateY(-2px);
            }}
            .divider {{
                height: 1px;
                background: linear-gradient(to right, transparent, var(--border), transparent);
                margin: 25px 0;
            }}
            footer {{
                margin-top: 30px;
                text-align: center;
                color: var(--gray);
                font-size: 14px;
            }}
            @media (max-width: 576px) {{
                body {{ padding: 20px 15px; }}
                .card-body {{ padding: 20px; }}
                .nav-buttons {{ flex-direction: column; }}
                h1 {{ font-size: 24px; }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <div class="logo">
                    <i class="fas fa-cog fa-2x" style="color: white;"></i>
                </div>
                <h1>自动发送日报设置</h1>
                <p class="subtitle">配置日报自动发送的时间、收件人以及触发条件</p>
            </header>

            {f'<div class="saved-msg"><i class="fas fa-check-circle"></i> ✅ 设置已成功保存！</div>' if saved else ''}

            <div class="card">
                <div class="card-header">
                    <h2><i class="fas fa-sliders-h"></i> 发送配置</h2>
                </div>
                <div class="card-body">
                    <form method="POST">
                        <div class="form-group">
                            <label class="checkbox-container">
                                <input type="checkbox" id="enable_daily" name="enable_daily" {checked1}>
                                <span class="checkmark"></span>
                                <i class="fas fa-clock"></i> 启用每天定时发送
                            </label>
                        </div>
                        <div class="form-group">
                            <label class="form-label" for="daily_time">
                                <i class="fas fa-calendar-day"></i> 每天发送时间
                            </label>
                            <input type="time" class="form-control" id="daily_time" name="daily_time" 
                                   value="{config.get("daily_time", "")}" placeholder="例如: 21:30">
                            <small style="display:block; margin-top:8px; color:#6c757d">格式: HH:MM (24小时制)</small>
                        </div>

                        <div class="form-group">
                            <label class="form-label" for="daily_email">
                                <i class="fas fa-envelope"></i> 收件人邮箱
                            </label>
                            <input type="email" class="form-control" id="daily_email" name="daily_email" 
                                   value="{config.get("daily_email", "")}" placeholder="name@company.com" required>
                        </div>

                        <div class="divider"></div>
                            <div class="form-group">
                                <label class="checkbox-container">
                                    <input type="checkbox" id="enable_onexit" name="enable_onexit" {checked2}>
                                    <span class="checkmark"></span>
                                    <i class="fas fa-power-off"></i> 程序退出时自动发送
                                </label>
                            </div>
                        <button type="submit" class="btn btn-primary btn-block">
                            <i class="fas fa-save"></i> 保存设置
                        </button>
                    </form>
                </div>
            </div>

            <div class="nav-buttons">
                <a href="/" class="btn">
                    <i class="fas fa-arrow-left"></i> 返回首页
                </a>
                <a href="/report_real" class="btn">
                    <i class="fas fa-file-alt"></i> 返回日报
                </a>
            </div>
            
            <footer>
                <p>© {datetime.datetime.now().year} 兴隆天文观测中心 | 版本 1.0.0</p>
            </footer>
        </div>
    </body>
    </html>
    """