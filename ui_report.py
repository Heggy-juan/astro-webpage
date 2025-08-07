import datetime

def render_loading_page():
    return """
    <!DOCTYPE html>
    <html lang="zh">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>生成中 · 天文观测日报</title>
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
        <meta http-equiv="refresh" content="2;url=/report_real">
        <style>
            :root {
                --primary: #4361ee;
                --secondary: #06d6a0;
                --light: #f8f9fa;
                --dark: #212529;
                --gray: #6c757d;
            }
            
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
                font-family: 'Segoe UI', 'SF Pro Display', -apple-system, sans-serif;
            }
            
            body {
                background: linear-gradient(135deg, #1a2980 0%, #26d0ce 100%);
                height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                color: white;
                text-align: center;
                overflow: hidden;
            }
            
            .container {
                max-width: 600px;
                padding: 30px;
                background: rgba(255, 255, 255, 0.1);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                border: 1px solid rgba(255, 255, 255, 0.2);
                box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
            }
            
            .loader-container {
                position: relative;
                width: 120px;
                height: 120px;
                margin: 0 auto 30px;
            }
            
            .loader {
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                border-radius: 50%;
                border: 8px solid rgba(255, 255, 255, 0.1);
                border-top: 8px solid var(--secondary);
                animation: spin 1.5s linear infinite;
                box-shadow: 0 0 20px rgba(6, 214, 160, 0.4);
            }
            
            .loader-inner {
                position: absolute;
                top: 20px;
                left: 20px;
                width: 80px;
                height: 80px;
                border-radius: 50%;
                border: 6px solid rgba(255, 255, 255, 0.1);
                border-top: 6px solid #4361ee;
                animation: spinReverse 1s linear infinite;
            }
            
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            
            @keyframes spinReverse {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(-360deg); }
            }
            
            .planet {
                position: absolute;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                width: 40px;
                height: 40px;
                background: linear-gradient(135deg, #ff9a9e 0%, #fad0c4 100%);
                border-radius: 50%;
                box-shadow: 0 0 20px rgba(255, 154, 158, 0.6);
            }
            
            h1 {
                font-size: 32px;
                margin-bottom: 15px;
                text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
            }
            
            p {
                font-size: 18px;
                margin-bottom: 8px;
                opacity: 0.9;
            }
            
            .stars {
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                pointer-events: none;
                z-index: -1;
            }
            
            .star {
                position: absolute;
                background: white;
                border-radius: 50%;
                animation: twinkle var(--duration) infinite ease-in-out;
                opacity: 0;
            }
            
            @keyframes twinkle {
                0%, 100% { opacity: 0; transform: scale(0.5); }
                50% { opacity: 1; transform: scale(1); }
            }
        </style>
    </head>
    <body>
        <div class="stars" id="stars"></div>
        
        <div class="container">
            <div class="loader-container">
                <div class="loader"></div>
                <div class="loader-inner"></div>
                <div class="planet"></div>
            </div>
            
            <h1><i class="fas fa-rocket"></i> 正在生成天文观测日报</h1>
            <p>我们正在整理最新观测数据并生成图表</p>
            <p>请稍候，即将为您呈现完整报告...</p>
        </div>
        
        <script>
            // 创建星空背景
            const starsContainer = document.getElementById('stars');
            for (let i = 0; i < 150; i++) {
                const star = document.createElement('div');
                star.classList.add('star');
                star.style.left = `${Math.random() * 100}%`;
                star.style.top = `${Math.random() * 100}%`;
                star.style.width = `${Math.random() * 3 + 1}px`;
                star.style.height = star.style.width;
                star.style.setProperty('--duration', `${Math.random() * 3 + 2}s`);
                star.style.animationDelay = `${Math.random() * 5}s`;
                starsContainer.appendChild(star);
            }
        </script>
    </body>
    </html>
    """
