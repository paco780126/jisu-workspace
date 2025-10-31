#!/usr/bin/env python3
# coding: utf-8

from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
from datetime import datetime
import os
import json

app = Flask(__name__)
CORS(app)  # CORS 허용

# 데이터베이스 경로
DB_PATH = os.path.join(os.path.dirname(__file__), 'jisu_commerce.db')

def get_db_connection():
    """SQLite 데이터베이스 연결"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# 메인 페이지
@app.route('/')
def index():
    return '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>지수 AI 플랫폼</title>
    <style>
        body {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            text-align: center;
            padding: 50px;
            font-family: Arial;
        }
        h1 { font-size: 2.5em; }
        a {
            display: inline-block;
            margin: 20px;
            padding: 15px 30px;
            background: white;
            color: #667eea;
            text-decoration: none;
            border-radius: 5px;
            font-weight: bold;
            font-size: 1.1em;
        }
        a:hover { background: #f0f0f0; }
    </style>
</head>
<body>
    <h1>🤖💕 지수 AI 이커머스 플랫폼 💕🤖</h1>
    <p style="font-size: 1.2em;">웹 서버 정상 작동 중!</p>

    <h2 style="margin-top: 40px;">접속 가능한 페이지:</h2>
    <div>
        <a href="/homepage">🌐 홈페이지</a>
        <a href="/live">🎬 라이브 방송</a>
        <a href="/dashboard">📊 관리자 대시보드</a>
    </div>
</body>
</html>
    '''

# 상품 목록 API
@app.route('/api/products', methods=['GET'])
def get_products():
    """전체 상품 목록 조회"""
    try:
        conn = get_db_connection()
        products = conn.execute('SELECT * FROM products ORDER BY created_at DESC').fetchall()
        conn.close()

        products_list = []
        for product in products:
            products_list.append({
                'id': product['id'],
                'name': product['name'],
                'description': product['description'],
                'price': product['price'],
                'category': product['category'],
                'image_url': product['image_url'],
                'stock_quantity': product['stock_quantity'],
                'analysis_data': product['analysis_data']
            })

        return jsonify({'success': True, 'products': products_list})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# 상품 상세 조회 API
@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product_detail(product_id):
    """특정 상품 상세 조회"""
    try:
        conn = get_db_connection()
        product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
        conn.close()

        if not product:
            return jsonify({'success': False, 'error': '상품을 찾을 수 없습니다'}), 404

        return jsonify({
            'success': True,
            'product': {
                'id': product['id'],
                'name': product['name'],
                'description': product['description'],
                'price': product['price'],
                'category': product['category'],
                'image_url': product['image_url'],
                'stock_quantity': product['stock_quantity'],
                'analysis_data': product['analysis_data']
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# 상품 등록 API
@app.route('/api/products', methods=['POST'])
def create_product():
    """새로운 상품 등록"""
    try:
        data = request.json

        # 필수 필드 검증
        required_fields = ['name', 'price']
        for field in required_fields:
            if field not in data:
                return jsonify({'success': False, 'error': f'{field} is required'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO products (name, description, price, category, image_url, stock_quantity, analysis_data, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['name'],
            data.get('description', ''),
            data['price'],
            data.get('category', '기타'),
            data.get('image_url', ''),
            data.get('stock_quantity', 100),
            data.get('analysis_data'),  # 분석 데이터 추가
            datetime.now(),
            datetime.now()
        ))

        product_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'message': '상품이 등록되었습니다',
            'product_id': product_id
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# 상품 일괄 등록 API
@app.route('/api/products/bulk', methods=['POST'])
def create_bulk_products():
    """여러 상품 일괄 등록"""
    try:
        data = request.json
        products = data.get('products', [])

        if not products:
            return jsonify({'success': False, 'error': 'No products provided'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()

        success_count = 0
        errors = []

        for product in products:
            try:
                cursor.execute('''
                    INSERT INTO products (name, description, price, category, image_url, stock_quantity, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    product['name'],
                    product.get('description', ''),
                    product['price'],
                    product.get('category', '기타'),
                    product.get('image_url', ''),
                    product.get('stock_quantity', 100),
                    datetime.now(),
                    datetime.now()
                ))
                success_count += 1
            except Exception as e:
                errors.append({'product': product['name'], 'error': str(e)})

        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'message': f'{success_count}개 상품이 등록되었습니다',
            'success_count': success_count,
            'total_count': len(products),
            'errors': errors
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# 홈페이지 (DB 연동)
@app.route('/homepage')
def homepage():
    """홈페이지 - 실제 DB 상품 표시"""
    try:
        conn = get_db_connection()
        products = conn.execute('SELECT * FROM products ORDER BY created_at DESC LIMIT 20').fetchall()
        conn.close()

        # 상품 카드 HTML 생성
        product_cards_html = ''
        for product in products:
            image_url = product['image_url'] if product['image_url'] else 'https://via.placeholder.com/200'
            product_id = product['id']
            product_name = product['name']
            product_price = int(product['price'])

            product_cards_html += f'''
            <a href="/product/{product_id}" style="text-decoration: none; color: inherit;">
                <div class="product">
                    <img src="{image_url}" alt="{product_name}" style="width:100%; border-radius:5px; margin-bottom:10px;">
                    <h3>{product_name}</h3>
                    <p>{product_price:,}원</p>
                    <button class="btn" onclick="event.preventDefault(); event.stopPropagation(); alert('준비 중입니다');">구매하기</button>
                </div>
            </a>
            '''

        return f'''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>지수 라이브 쇼핑</title>
    <style>
        body {{ font-family: Arial; background: #f5f5f5; margin: 0; }}
        header {{
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        nav {{
            background: white;
            padding: 20px;
            text-align: center;
        }}
        nav a {{
            margin: 0 15px;
            padding: 10px 20px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 5px;
        }}
        nav a:hover {{ background: #764ba2; }}
        .container {{ max-width: 1200px; margin: 30px auto; padding: 20px; }}
        .product {{
            background: white;
            padding: 20px;
            margin: 10px;
            display: inline-block;
            border-radius: 10px;
            width: 200px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            vertical-align: top;
        }}
        .product:hover {{ transform: translateY(-5px); box-shadow: 0 5px 15px rgba(0,0,0,0.2); transition: 0.3s; }}
        .btn {{
            background: #667eea;
            color: white;
            padding: 10px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            width: 100%;
            margin-top: 10px;
        }}
        .btn:hover {{ background: #764ba2; }}
    </style>
</head>
<body>
    <header>
        <h1>🤖💕 지수 라이브 쇼핑</h1>
        <p>AI 호스트 지수와 함께하는 완벽한 쇼핑 경험</p>
    </header>

    <nav>
        <a href="/homepage">홈</a>
        <a href="/live">라이브 보기</a>
        <button onclick="alert('준비 중입니다')">회원가입</button>
        <button onclick="alert('준비 중입니다')">로그인</button>
    </nav>

    <div class="container">
        <h2>추천 상품 ({len(products)}개)</h2>
        <div>
            {product_cards_html}
        </div>
    </div>
</body>
</html>
        '''
    except Exception as e:
        return f'<h1>오류: {str(e)}</h1>'

# 라이브 방송 (기존 유지)
@app.route('/live')
def live():
    return '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>지수 라이브 방송</title>
    <style>
        body {
            font-family: Arial;
            background: #000;
            color: white;
            margin: 0;
        }
        header {
            background: linear-gradient(135deg, #667eea, #764ba2);
            padding: 15px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .live-badge {
            background: #ff4757;
            padding: 8px 15px;
            border-radius: 20px;
            font-weight: bold;
            animation: blink 1s infinite;
        }
        @keyframes blink {
            0%, 50% { opacity: 1; }
            51%, 100% { opacity: 0.7; }
        }
        .container {
            max-width: 1200px;
            margin: 20px auto;
            padding: 20px;
        }
        .video-player {
            background: linear-gradient(135deg, #667eea, #764ba2);
            padding: 150px;
            text-align: center;
            font-size: 5em;
            border-radius: 10px;
        }
    </style>
</head>
<body>
    <header>
        <h1>🤖💕 지수 라이브 쇼핑</h1>
        <span class="live-badge">🔴 LIVE</span>
    </header>

    <div class="container">
        <div class="video-player">🎬</div>
        <p style="text-align:center; margin-top:20px;">라이브 방송 준비 중...</p>
    </div>
</body>
</html>
    '''

# 상품 상세 페이지
@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """상품 상세 분석 페이지"""
    # 템플릿 파일 읽기
    template_path = os.path.join(os.path.dirname(__file__), 'product_detail.html')
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            return f.read().replace('{product_id}', str(product_id))
    except FileNotFoundError:
        return f'<h1>템플릿 파일을 찾을 수 없습니다: {template_path}</h1>', 404

# 대시보드 (기존 유지)
@app.route('/dashboard')
def dashboard():
    return '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>관리자 대시보드</title>
    <style>
        body {
            font-family: Arial;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            padding: 20px;
            margin: 0;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        header {
            text-align: center;
            margin-bottom: 30px;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🤖💕 지수 AI 이커머스 관리 대시보드 💕🤖</h1>
            <p>실시간 운영 통계</p>
        </header>
    </div>
</body>
</html>
    '''

if __name__ == '__main__':
    print("[OK] Starting Jisu Web Server v2.0 on port 8001...")
    print("[URL] http://localhost:8001")
    print("[URL] http://localhost:8001/homepage - 쇼핑몰 (DB 연동)")
    print("[URL] http://localhost:8001/live - 라이브 방송")
    print("[URL] http://localhost:8001/dashboard - 관리자 대시보드")
    print("[API] POST http://localhost:8001/api/products - 상품 등록")
    print("[API] POST http://localhost:8001/api/products/bulk - 상품 일괄 등록")
    app.run(host='0.0.0.0', port=8001, debug=False)
