def redirect_with_message(message: str, success=True):
    icon = "✅" if success else "❌"
    title = "操作成功" if success else "操作失败"
    color = "#06d6a0" if success else "#e74c3c"
    gradient = "linear-gradient(135deg, #06d6a0 0%, #48bfe3 100%)" if success else "linear-gradient(135deg, #e74c3c 0%, #e67e22 100%)"
    
    return f"""
    <!DOCTYPE html>
    <html lang="zh">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{title}</title>
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
        <meta http-equiv="refresh" content="5;url=/report_real">
        <style>
            :root {{
                --primary: {color};
                --gradient: {gradient};
                --light: #f8f9fa;
                --dark: #212529;
                --gray: #6c757d;
            }}
            
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
                font-family: 'Segoe UI', 'SF Pro Display', -apple-system, sans-serif;
            }}
            
            body {{
                background: linear-gradient(135deg, #f5f7fa 0%, #e4edf5 100%);
                height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                color: var(--dark);
            }}
            
            .container {{
                max-width: 600px;
                width: 90%;
                text-align: center;
            }}
            
            .status-card {{
                background: white;
                border-radius: 20px;
                box-shadow: 0 15px 30px rgba(0, 0, 0, 0.1);
                padding: 40px 30px;
                position: relative;
                overflow: hidden;
                z-index: 1;
                animation: cardAppear 0.6s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            }}
            
            .status-card::before {{
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 8px;
                background: var(--gradient);
                z-index: -1;
            }}
            
            .status-icon {{
                width: 100px;
                height: 100px;
                border-radius: 50%;
                background: var(--gradient);
                display: flex;
                align-items: center;
                justify-content: center;
                margin: 0 auto 25px;
                font-size: 48px;
                color: white;
                box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
                animation: iconBounce 0.8s ease-in-out;
            }}
            
            h1 {{
                font-size: 32px;
                margin-bottom: 20px;
                color: var(--primary);
            }}
            
            .message {{
                font-size: 18px;
                line-height: 1.6;
                margin-bottom: 30px;
                padding: 0 20px;
            }}
            
            .progress-container {{
                width: 100%;
                height: 8px;
                background: #f0f0f0;
                border-radius: 4px;
                overflow: hidden;
                margin: 30px 0;
            }}
            
            .progress-bar {{
                height: 100%;
                width: 100%;
                background: var(--gradient);
                animation: progress 5s linear forwards;
                transform-origin: left;
            }}
            
            .countdown {{
                font-size: 16px;
                color: var(--gray);
                margin-bottom: 30px;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 8px;
            }}
            
            .btn {{
                display: inline-flex;
                align-items: center;
                justify-content: center;
                padding: 14px 28px;
                background: var(--gradient);
                color: white;
                font-size: 16px;
                font-weight: 600;
                border-radius: 10px;
                text-decoration: none;
                box-shadow: 0 6px 15px rgba(0, 0, 0, 0.15);
                transition: all 0.3s ease;
                border: none;
                cursor: pointer;
                margin-top: 10px;
            }}
            
            .btn:hover {{
                transform: translateY(-3px);
                box-shadow: 0 10px 20px rgba(0, 0, 0, 0.2);
            }}
            
            .btn i {{
                margin-right: 8px;
            }}
            
            @keyframes cardAppear {{
                0% {{ 
                    transform: translateY(50px) scale(0.9);
                    opacity: 0;
                }}
                100% {{ 
                    transform: translateY(0) scale(1);
                    opacity: 1;
                }}
            }}
            
            @keyframes iconBounce {{
                0%, 100% {{ transform: scale(1); }}
                50% {{ transform: scale(1.15); }}
            }}
            
            @keyframes progress {{
                0% {{ transform: scaleX(1); }}
                100% {{ transform: scaleX(0); }}
            }}
            
            @media (max-width: 576px) {{
                .status-card {{
                    padding: 30px 20px;
                }}
                
                .status-icon {{
                    width: 80px;
                    height: 80px;
                    font-size: 36px;
                }}
                
                h1 {{
                    font-size: 26px;
                }}
                
                .message {{
                    font-size: 16px;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="status-card">
                <div class="status-icon">
                    {icon}
                </div>
                <h1>{title}</h1>
                <div class="message">
                    {message}
                </div>
                
                <div class="progress-container">
                    <div class="progress-bar"></div>
                </div>
                
                <div class="countdown">
                    <i class="fas fa-clock"></i> <span id="countdown">5</span> 秒后将自动返回报告页面
                </div>
                
                <a href="/report_real" class="btn">
                    <i class="fas fa-arrow-right"></i> 立即返回
                </a>
            </div>
        </div>
        
        <script>
            // 倒计时更新
            let seconds = 5;
            const countdownElement = document.getElementById('countdown');
            
            const countdownInterval = setInterval(() => {{
                seconds--;
                countdownElement.textContent = seconds;
                
                if (seconds <= 0) {{
                    clearInterval(countdownInterval);
                }}
            }}, 1000);
        </script>
    </body>
    </html>
    """