import base64
import os
import platform
from io import BytesIO
from PIL import Image, ImageFilter
import dash_bootstrap_components as dbc
from dash import Dash

from layouts import create_layout, set_background_image
from callbacks import register_callbacks


def load_background_image(blur_radius=5):
  
    try:
        if platform.system() == "Windows":
            desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        else:
            desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        image_path = os.path.join(desktop_path, "1(1)(1).png")
        if not os.path.exists(image_path):
            print(f"背景图片未找到: {image_path}")
            return None
        with Image.open(image_path) as img:
            blurred_img = img.filter(ImageFilter.GaussianBlur(radius=int(blur_radius)))
            img_byte_arr = BytesIO()
            blurred_img.save(img_byte_arr, format='PNG')
            img_byte_arr = img_byte_arr.getvalue()
        encoded_string = base64.b64encode(img_byte_arr).decode()
        return f"data:image/png;base64,{encoded_string}"
    except Exception as e:
        print(f"加载/模糊背景图片失败: {str(e)}")
        return None


app = Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])
app.title = "A股数据分析平台"


bg_img = load_background_image(blur_radius=5)
set_background_image(bg_img)


app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            /* 全局动画效果 */
            @keyframes float { 0%,100% { transform: translateY(0px); } 50% { transform: translateY(-10px); } }
            @keyframes glow { 0%,100% { box-shadow: 0 0 20px rgba(79, 172, 254, 0.3); } 50% { box-shadow: 0 0 30px rgba(79, 172, 254, 0.6), 0 0 40px rgba(0, 242, 254, 0.4); } }
            @keyframes slideInFromTop { 0% { transform: translateY(-50px); opacity: 0; } 100% { transform: translateY(0); opacity: 1; } }
            @keyframes fadeIn { 0% { opacity: 0; } 100% { opacity: 1; } }
            @keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.05); } }
            @keyframes shimmer { 0% { background-position: -200% 0; } 100% { background-position: 200% 0; } }
            @keyframes bounce { 0%,20%,50%,80%,100% { transform: translateY(0); } 40% { transform: translateY(-20px); } 60% { transform: translateY(-10px); } }
            .main-title { animation: slideInFromTop 1s ease-out, glow 3s ease-in-out infinite; background: linear-gradient(90deg, #4facfe, #00f2fe, #4facfe); background-size: 200% auto; -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; animation: shimmer 3s linear infinite; }
            .animated-card { animation: float 6s ease-in-out infinite; transition: all 0.3s ease; }
            .animated-card:hover { animation: float 3s ease-in-out infinite, glow 2s ease-in-out infinite; transform: translateY(-5px) scale(1.02); }
            .metric-card { animation: fadeIn 0.8s ease-out, pulse 4s ease-in-out infinite; position: relative; overflow: hidden; }
            .metric-card::before { content: ''; position: absolute; top: 0; left: -100%; width: 100%; height: 100%; background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent); animation: shimmer 3s infinite; }
            .animated-button { animation: fadeIn 1s ease-out; transition: all 0.3s ease; position: relative; overflow: hidden; }
            .animated-button::before { content: ''; position: absolute; top: 0; left: -100%; width: 100%; height: 100%; background: linear-gradient(90deg, transparent, rgba(255,255,255,0.4), transparent); transition: left 0.5s; }
            .animated-button:hover::before { left: 100%; }
            .animated-button:hover { transform: translateY(-2px) scale(1.05); animation: bounce 1s ease; }
            .chart-container { animation: fadeIn 1.2s ease-out; transition: all 0.3s ease; }
            .chart-container:hover { transform: perspective(1000px) rotateX(5deg) rotateY(5deg); }
            .sidebar-button { animation: slideInFromTop 0.8s ease-out; transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1); transform-style: preserve-3d; }
            .sidebar-button:hover { transform: translateX(10px) rotateY(15deg); animation: pulse 1s ease-in-out; }
            .data-table { animation: fadeIn 1.5s ease-out; }
            .data-table tr { animation: slideInFromTop 0.5s ease-out; animation-fill-mode: both; }
            .data-table tr:nth-child(1) { animation-delay: 0.1s; }
            .data-table tr:nth-child(2) { animation-delay: 0.2s; }
            .data-table tr:nth-child(3) { animation-delay: 0.3s; }
            .warning-signal { animation: bounce 1s ease, glow 2s ease-in-out infinite; transition: all 0.3s ease; }
            .warning-signal:hover { animation: pulse 0.5s ease-in-out infinite, glow 1s ease-in-out infinite; transform: scale(1.1); }
            .loading-animation { background: linear-gradient(90deg, #4facfe, #00f2fe, #4facfe); background-size: 200% auto; animation: shimmer 2s linear infinite; }
            .news-item { animation: fadeIn 0.8s ease-out; transition: all 0.5s ease; }
            .news-item:hover { transform: translateX(10px); background: rgba(255,255,255,0.1); }
            .candlestick-chart { animation: fadeIn 2s ease-out; }
            .candlestick-chart:hover { animation: glow 3s ease-in-out infinite; }
            @media (max-width: 768px) { .animated-card { animation: float 4s ease-in-out infinite; } .metric-card { animation: pulse 3s ease-in-out infinite; } }
            .counting-number { font-variant-numeric: tabular-nums; animation: countUp 2s ease-out; }
            @keyframes countUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
        </style>
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css">
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''


app.layout = create_layout()


register_callbacks(app)


if __name__ == '__main__':
    app.run(debug=True, port=8040)