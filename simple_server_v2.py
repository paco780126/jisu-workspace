#!/usr/bin/env python3
# coding: utf-8

from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
from datetime import datetime
import os
import json
import requests
from bs4 import BeautifulSoup
import re
import time

app = Flask(__name__)
CORS(app)  # CORS 허용

# 데이터베이스 경로
DB_PATH = os.path.join(os.path.dirname(__file__), 'jisu_commerce.db')

def get_db_connection():
    """SQLite 데이터베이스 연결"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def crawl_naver_shopping_detail(product_url):
    """네이버쇼핑 상품 상세정보 크롤링"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        response = requests.get(product_url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        detail_info = {
            'size': [],
            'material': '',
            'origin': '',
            'color': [],
            'manufacturer': '',
            'brand': '',
            'detailed_description': ''
        }

        # 상품 상세 정보 테이블 파싱
        spec_table = soup.find('table', class_='sp_table_attribute') or soup.find('div', class_='prodDetailInfo')

        if spec_table:
            rows = spec_table.find_all('tr') if spec_table.name == 'table' else spec_table.find_all('li')

            for row in rows:
                text = row.get_text(strip=True)

                # 사이즈 정보
                if '사이즈' in text or 'SIZE' in text.upper() or '규격' in text:
                    size_match = re.findall(r'[\d.]+\s*[x×]\s*[\d.]+|\d+[cm|mm|inch]', text)
                    if size_match:
                        detail_info['size'] = size_match

                # 소재 정보
                if '소재' in text or '재질' in text or 'MATERIAL' in text.upper():
                    material_text = text.split(':')[-1].split('소재')[-1].strip()
                    detail_info['material'] = material_text[:100]

                # 원산지
                if '원산지' in text or '제조국' in text or 'ORIGIN' in text.upper():
                    origin_text = text.split(':')[-1].split('원산지')[-1].strip()
                    detail_info['origin'] = origin_text[:50]

                # 색상
                if '색상' in text or 'COLOR' in text.upper():
                    colors = re.findall(r'[가-힣]+(?=색|컬러)', text)
                    if colors:
                        detail_info['color'] = colors

                # 제조사
                if '제조사' in text or '제조자' in text:
                    manufacturer_text = text.split(':')[-1].strip()
                    detail_info['manufacturer'] = manufacturer_text[:100]

                # 브랜드
                if '브랜드' in text or 'BRAND' in text.upper():
                    brand_text = text.split(':')[-1].strip()
                    detail_info['brand'] = brand_text[:100]

        # 상품 상세 설명 (이미지 및 텍스트)
        detail_section = soup.find('div', class_='detail_section') or soup.find('div', id='DETAIL')
        if detail_section:
            desc_text = detail_section.get_text(strip=True)[:500]  # 처음 500자만
            detail_info['detailed_description'] = desc_text

        return detail_info

    except Exception as e:
        print(f"[크롤링 오류] {product_url}: {str(e)}")
        return None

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
    """새로운 상품 등록 (자동 크롤링 포함)"""
    try:
        data = request.json

        # 필수 필드 검증
        required_fields = ['name', 'price']
        for field in required_fields:
            if field not in data:
                return jsonify({'success': False, 'error': f'{field} is required'}), 400

        # 상세정보 처리 (수동 입력 우선, 없으면 크롤링)
        detail_info = None

        # 1순위: 수동으로 입력된 detail_info가 있으면 사용
        if data.get('detail_info'):
            if isinstance(data['detail_info'], str):
                detail_info = data['detail_info']
            else:
                detail_info = json.dumps(data['detail_info'], ensure_ascii=False)
            print(f"[수동 입력] detail_info 사용: {len(detail_info)} bytes")

        # 2순위: 원본 URL이 있으면 상세정보 크롤링 시도
        else:
            original_url = data.get('original_url', '') or data.get('link', '')
            if original_url and ('naver.com' in original_url or 'shopping.naver.com' in original_url):
                print(f"[크롤링 시작] {original_url}")
                crawled_data = crawl_naver_shopping_detail(original_url)
                if crawled_data:
                    detail_info = json.dumps(crawled_data, ensure_ascii=False)
                    print(f"[크롤링 성공] {len(detail_info)} bytes")

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO products (name, description, price, category, image_url, stock_quantity, analysis_data, detail_info, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['name'],
            data.get('description', ''),
            data['price'],
            data.get('category', '기타'),
            data.get('image_url', ''),
            data.get('stock_quantity', 100),
            data.get('analysis_data'),  # AI 분석 데이터
            detail_info,  # 크롤링한 상세정보
            datetime.now(),
            datetime.now()
        ))

        product_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'message': '상품이 등록되었습니다' + (' (상세정보 크롤링 완료)' if detail_info else ''),
            'product_id': product_id,
            'detail_crawled': detail_info is not None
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

# 고객용 쇼핑몰 메인 페이지
@app.route('/shop')
def shop_home():
    """고객용 쇼핑몰 메인 페이지 - 이쁜 디자인"""
    try:
        conn = get_db_connection()
        products = conn.execute('SELECT * FROM products WHERE stock_quantity > 0 ORDER BY created_at DESC LIMIT 20').fetchall()
        conn.close()

        # 상품 카드 HTML 생성
        product_cards_html = ''
        for product in products:
            image_url = product['image_url'] if product['image_url'] else 'https://via.placeholder.com/300'
            product_id = product['id']
            product_name = product['name']
            product_price = int(product['price'])
            product_category = product['category'] or '기타'

            product_cards_html += f'''
            <a href="/shop/product/{product_id}" class="product-card-link">
                <div class="product-card">
                    <div class="product-image-wrapper">
                        <img src="{image_url}" alt="{product_name}">
                    </div>
                    <div class="product-info-card">
                        <span class="category-tag">{product_category}</span>
                        <h3 class="product-name">{product_name}</h3>
                        <div class="product-price">{product_price:,}원</div>
                    </div>
                </div>
            </a>
            '''

        return f'''
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>지수 AI 쇼핑몰 - 메인</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
            background: #f8f9fa;
            min-height: 100vh;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px 20px;
            text-align: center;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }}
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        .header p {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        .container {{
            max-width: 1200px;
            margin: 40px auto;
            padding: 0 20px;
        }}
        .section-title {{
            font-size: 1.8em;
            color: #333;
            margin-bottom: 30px;
            text-align: center;
        }}
        .products-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 30px;
            margin-bottom: 60px;
        }}
        .product-card-link {{
            text-decoration: none;
            color: inherit;
        }}
        .product-card {{
            background: white;
            border-radius: 15px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            transition: all 0.3s ease;
        }}
        .product-card:hover {{
            transform: translateY(-8px);
            box-shadow: 0 8px 24px rgba(0,0,0,0.15);
        }}
        .product-image-wrapper {{
            width: 100%;
            height: 280px;
            overflow: hidden;
            background: #f5f5f5;
        }}
        .product-image-wrapper img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
        }}
        .product-info-card {{
            padding: 20px;
        }}
        .category-tag {{
            display: inline-block;
            background: #e8f0fe;
            color: #667eea;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 600;
            margin-bottom: 10px;
        }}
        .product-name {{
            font-size: 1.1em;
            font-weight: 600;
            color: #333;
            margin: 10px 0;
            line-height: 1.4;
            min-height: 50px;
        }}
        .product-price {{
            font-size: 1.5em;
            font-weight: bold;
            color: #667eea;
            margin-top: 10px;
        }}
        .footer {{
            background: #f8f9fa;
            border-top: 1px solid #e0e0e0;
            padding: 40px 20px;
            text-align: center;
            color: #666;
        }}
        @media (max-width: 768px) {{
            .header h1 {{ font-size: 1.8em; }}
            .products-grid {{
                grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
                gap: 15px;
            }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🤖💕 지수 AI 쇼핑몰</h1>
        <p>AI가 분석한 최고의 상품을 만나보세요</p>
    </div>

    <div class="container">
        <h2 class="section-title">✨ 추천 상품 ({len(products)}개)</h2>
        <div class="products-grid">
            {product_cards_html}
        </div>
    </div>

    <div class="footer">
        <p>이 상품은 지수 AI가 분석하여 추천하는 상품입니다</p>
        <p style="margin-top: 10px; color: #999; font-size: 0.9em;">© 2025 지수 AI 쇼핑몰. All rights reserved.</p>
    </div>
</body>
</html>
        '''
    except Exception as e:
        return f'<h1>오류: {str(e)}</h1>'

# 관리자용 홈페이지 (DB 연동)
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

# 상품페이지 생성 및 쇼핑몰 등록 API
@app.route('/api/products/<int:product_id>/publish-to-shop', methods=['POST'])
def publish_to_shop(product_id):
    """상품의 전문 쇼핑몰 페이지를 생성하고 등록"""
    try:
        conn = get_db_connection()
        product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
        conn.close()

        if not product:
            return jsonify({'success': False, 'message': '상품을 찾을 수 없습니다'}), 404

        # 이미 shop_page_generated 플래그가 있다면 생성 완료 상태로 처리
        # (나중에 DB에 컬럼 추가 가능)

        shop_url = f"http://localhost:8001/shop/product/{product_id}"

        return jsonify({
            'success': True,
            'message': f'상품 "{product["name"]}"의 전문 쇼핑몰 페이지가 생성되었습니다!',
            'shop_url': shop_url,
            'product_id': product_id
        })

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# 고객용 전문 상품 상세페이지
@app.route('/shop/product/<int:product_id>')
def shop_product_detail(product_id):
    """AI 분석 기반 전문 상품 상세페이지 (고객용)"""
    try:
        conn = get_db_connection()
        product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
        conn.close()

        if not product:
            return '<h1>상품을 찾을 수 없습니다</h1>', 404

        # AI 분석 데이터 파싱
        analysis = {}
        if product['analysis_data']:
            try:
                analysis = json.loads(product['analysis_data'])
            except:
                analysis = {}

        # 상품 정보
        name = product['name']
        price = int(product['price'])
        description = product['description'] or '상품 설명이 없습니다'
        image_url = product['image_url'] or 'https://via.placeholder.com/500'
        category = product['category'] or '기타'
        stock = product['stock_quantity'] or 0

        # AI 추천사항
        recommendations_html = ''
        if analysis.get('recommendations'):
            recommendations_html = '<ul style="list-style: none; padding: 0;">'
            for rec in analysis['recommendations']:
                recommendations_html += f'<li style="padding: 10px; background: #f0f8ff; margin: 5px 0; border-radius: 5px;">✅ {rec}</li>'
            recommendations_html += '</ul>'

        # AI 점수
        scores_html = ''
        if analysis.get('scores'):
            scores = analysis['scores']
            scores_html = f'''
            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin: 20px 0;">
                <div style="background: linear-gradient(135deg, #667eea, #764ba2); color: white; padding: 20px; border-radius: 10px; text-align: center;">
                    <div style="font-size: 0.9em;">판매력</div>
                    <div style="font-size: 2.5em; font-weight: bold;">{scores.get("sales", "N/A")}</div>
                </div>
                <div style="background: linear-gradient(135deg, #56ab2f, #a8e063); color: white; padding: 20px; border-radius: 10px; text-align: center;">
                    <div style="font-size: 0.9em;">수익성</div>
                    <div style="font-size: 2.5em; font-weight: bold;">{scores.get("profit", "N/A")}</div>
                </div>
                <div style="background: linear-gradient(135deg, #f093fb, #f5576c); color: white; padding: 20px; border-radius: 10px; text-align: center;">
                    <div style="font-size: 0.9em;">경쟁도</div>
                    <div style="font-size: 2.5em; font-weight: bold;">{scores.get("competition", "N/A")}</div>
                </div>
            </div>
            '''

        # 타겟 고객
        target_html = ''
        if analysis.get('target'):
            target = analysis['target']
            target_html = f'''
            <div style="background: #f8f9fa; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <h3 style="color: #667eea;">👥 이런 분들께 추천해요!</h3>
                <p>{target.get("analysis", "")}</p>
                <p><strong>연령대:</strong> {target.get("ageGroup", "전 연령")}</p>
            </div>
            '''

        # 상세정보 (크롤링 데이터)
        detail_html = ''
        thumbnail_html = ''
        detail_images_html = ''

        if product['detail_info']:
            try:
                detail_data = json.loads(product['detail_info'])

                detail_items = []

                if detail_data.get('brand'):
                    detail_items.append(f'<p><strong>🏷️ 브랜드:</strong> {detail_data["brand"]}</p>')

                if detail_data.get('material'):
                    detail_items.append(f'<p><strong>✂️ 소재:</strong> {detail_data["material"]}</p>')

                if detail_data.get('origin'):
                    detail_items.append(f'<p><strong>🌍 원산지:</strong> {detail_data["origin"]}</p>')

                if detail_data.get('size') and detail_data['size']:
                    sizes = ', '.join(detail_data['size'])
                    detail_items.append(f'<p><strong>📏 사이즈:</strong> {sizes}</p>')

                if detail_data.get('color') and detail_data['color']:
                    colors = ', '.join(detail_data['color'])
                    detail_items.append(f'<p><strong>🎨 색상:</strong> {colors}</p>')

                if detail_data.get('manufacturer'):
                    detail_items.append(f'<p><strong>🏭 제조사:</strong> {detail_data["manufacturer"]}</p>')

                if detail_items:
                    detail_html = f'''
                    <div style="background: #fff3cd; padding: 20px; border-radius: 10px; margin: 20px 0; border-left: 5px solid #ffc107;">
                        <h3 style="color: #856404; margin-bottom: 15px;">📋 상품 상세정보</h3>
                        {"".join(detail_items)}
                    </div>
                    '''

                # 상세 설명
                if detail_data.get('detailed_description'):
                    detail_html += f'''
                    <div style="background: #e7f3ff; padding: 20px; border-radius: 10px; margin: 20px 0;">
                        <h3 style="color: #004085;">📝 상세 설명</h3>
                        <p style="line-height: 1.8; margin-top: 10px;">{detail_data["detailed_description"]}</p>
                    </div>
                    '''

                # 썸네일 이미지 갤러리
                if detail_data.get('thumbnail_images') and detail_data['thumbnail_images']:
                    thumbnail_images = detail_data['thumbnail_images']
                    thumb_items = []
                    for thumb_url in thumbnail_images:
                        thumb_items.append(f'<img src="{thumb_url}" alt="썸네일" class="thumbnail" onclick="document.getElementById(\'mainImage\').src=\'{thumb_url}\'">')
                    thumbnail_html = '<div class="thumbnail-gallery">' + ''.join(thumb_items) + '</div>'

                # 상세 설명 이미지들
                if detail_data.get('detail_images') and detail_data['detail_images']:
                    detail_imgs = detail_data['detail_images']
                    images_html = ''.join([f'<img src="{img}" style="width: 100%; margin: 10px 0; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);" alt="상세 이미지">' for img in detail_imgs])
                    detail_images_html = f'''
                    <div style="margin: 40px 0;">
                        <h3 style="color: #667eea; margin-bottom: 20px;">📸 상품 상세 이미지</h3>
                        {images_html}
                    </div>
                    '''

            except Exception as e:
                print(f"[상세정보 파싱 오류] {e}")
                detail_html = ''
                thumbnail_html = ''
                detail_images_html = ''

        # 전문 상품페이지 HTML
        return f'''
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{name} - 지수 AI 쇼핑몰</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{
            font-size: 2em;
            margin-bottom: 10px;
        }}
        .product-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 40px;
            padding: 40px;
        }}
        .product-image {{
            display: flex;
            flex-direction: column;
            gap: 15px;
        }}
        .product-image .main-image {{
            width: 100%;
            border-radius: 15px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            cursor: pointer;
            transition: transform 0.3s ease;
        }}
        .product-image .main-image:hover {{
            transform: scale(1.02);
        }}
        .thumbnail-gallery {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 10px;
        }}
        .thumbnail {{
            width: 100%;
            aspect-ratio: 1;
            object-fit: cover;
            border-radius: 8px;
            cursor: pointer;
            border: 2px solid transparent;
            transition: all 0.3s ease;
        }}
        .thumbnail:hover {{
            border-color: #667eea;
            transform: scale(1.05);
        }}
        .modal {{
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0,0,0,0.5);
        }}
        .modal-content {{
            background-color: white;
            margin: 10% auto;
            padding: 30px;
            border-radius: 15px;
            width: 90%;
            max-width: 500px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
        }}
        .modal-header {{
            font-size: 1.5em;
            font-weight: bold;
            color: #667eea;
            margin-bottom: 20px;
        }}
        .form-group {{
            margin-bottom: 15px;
        }}
        .form-label {{
            display: block;
            font-size: 0.9em;
            color: #555;
            margin-bottom: 5px;
        }}
        .form-input {{
            width: 100%;
            padding: 12px;
            border: 2px solid #e8e8e8;
            border-radius: 8px;
            font-size: 1em;
        }}
        .form-input:focus {{
            outline: none;
            border-color: #667eea;
        }}
        .modal-buttons {{
            display: flex;
            gap: 10px;
            margin-top: 20px;
        }}
        .btn-submit {{
            flex: 1;
            padding: 15px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 1.1em;
            font-weight: bold;
            cursor: pointer;
        }}
        .btn-cancel {{
            flex: 1;
            padding: 15px;
            background: #6c757d;
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 1.1em;
            cursor: pointer;
        }}
        .product-info {{
            display: flex;
            flex-direction: column;
        }}
        .price {{
            font-size: 2.5em;
            color: #667eea;
            font-weight: bold;
            margin: 20px 0;
        }}
        .category-badge {{
            display: inline-block;
            background: #e8f0fe;
            color: #667eea;
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 0.9em;
            margin-bottom: 15px;
        }}
        .buy-button {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border: none;
            border-radius: 50px;
            font-size: 1.2em;
            font-weight: bold;
            cursor: pointer;
            margin-top: auto;
            transition: all 0.3s ease;
        }}
        .buy-button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
        }}
        .description {{
            padding: 40px;
            border-top: 1px solid #e8e8e8;
        }}
        .stock-info {{
            background: #f0f8ff;
            padding: 15px;
            border-radius: 10px;
            margin: 15px 0;
            text-align: center;
        }}
        @media (max-width: 768px) {{
            .product-grid {{
                grid-template-columns: 1fr;
                gap: 20px;
                padding: 20px;
            }}
            .header h1 {{ font-size: 1.5em; }}
            .price {{ font-size: 2em; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖💕 지수 AI 쇼핑몰</h1>
            <p>AI가 분석한 최고의 상품</p>
        </div>

        <div class="product-grid">
            <div class="product-image">
                <img src="{image_url}" alt="{name}" class="main-image" id="mainImage">
                {thumbnail_html}
            </div>
            <div class="product-info">
                <span class="category-badge">📂 {category}</span>
                <h2>{name}</h2>
                <div class="price">{price:,}원</div>
                <div class="stock-info">
                    <strong>재고:</strong> {stock}개 남음
                </div>
                {target_html}
                <button class="buy-button" onclick="showOrderModal()">
                    🛒 지금 구매하기
                </button>
            </div>
        </div>

        <div class="description">
            <h2 style="color: #667eea; margin-bottom: 20px;">📝 상품 설명</h2>
            <p style="line-height: 1.8; color: #555;">{description}</p>

            {scores_html}

            {recommendations_html if recommendations_html else ''}

            {detail_html}

            {detail_images_html}

            <div style="margin-top: 40px; padding: 20px; background: #f8f9fa; border-radius: 10px; text-align: center;">
                <p style="color: #888; font-size: 0.9em;">
                    💡 이 상품은 지수 AI가 분석하여 추천하는 상품입니다<br>
                    <a href="/shop" style="color: #667eea;">← 쇼핑몰로 돌아가기</a>
                </p>
            </div>
        </div>
    </div>

    <!-- 주문 모달 -->
    <div id="orderModal" class="modal">
        <div class="modal-content">
            <div class="modal-header">🛒 주문하기</div>
            <form id="orderForm">
                <div class="form-group">
                    <label class="form-label">이름 *</label>
                    <input type="text" id="customerName" class="form-input" required placeholder="성함을 입력하세요">
                </div>
                <div class="form-group">
                    <label class="form-label">연락처 *</label>
                    <input type="tel" id="customerPhone" class="form-input" required placeholder="010-1234-5678">
                </div>
                <div class="form-group">
                    <label class="form-label">배송지 주소 *</label>
                    <input type="text" id="customerAddress" class="form-input" required placeholder="배송받으실 주소를 입력하세요">
                </div>
                <div class="form-group">
                    <label class="form-label">수량</label>
                    <input type="number" id="quantity" class="form-input" value="1" min="1" max="{stock}">
                </div>
                <div class="modal-buttons">
                    <button type="button" class="btn-cancel" onclick="closeOrderModal()">취소</button>
                    <button type="submit" class="btn-submit">주문하기</button>
                </div>
            </form>
        </div>
    </div>

    <script>
        const productId = {product_id};
        const productPrice = {price};

        function showOrderModal() {{
            document.getElementById('orderModal').style.display = 'block';
        }}

        function closeOrderModal() {{
            document.getElementById('orderModal').style.display = 'none';
        }}

        document.getElementById('orderForm').addEventListener('submit', async (e) => {{
            e.preventDefault();

            const customerName = document.getElementById('customerName').value;
            const customerPhone = document.getElementById('customerPhone').value;
            const customerAddress = document.getElementById('customerAddress').value;
            const quantity = parseInt(document.getElementById('quantity').value);

            try {{
                const response = await fetch('http://localhost:8001/api/orders', {{
                    method: 'POST',
                    headers: {{
                        'Content-Type': 'application/json'
                    }},
                    body: JSON.stringify({{
                        product_id: productId,
                        quantity: quantity,
                        customer_name: customerName,
                        customer_phone: customerPhone,
                        customer_address: customerAddress
                    }})
                }});

                const result = await response.json();

                if (result.success) {{
                    alert(`주문이 완료되었습니다!\\n주문번호: ${{result.order_id}}\\n총 금액: ${{result.total_price.toLocaleString()}}원`);
                    closeOrderModal();
                    // 폼 초기화
                    document.getElementById('orderForm').reset();
                }} else {{
                    alert(`주문 실패: ${{result.error}}`);
                }}
            }} catch (error) {{
                alert('주문 처리 중 오류가 발생했습니다.');
                console.error('Order error:', error);
            }}
        }});

        // 모달 외부 클릭 시 닫기
        window.onclick = function(event) {{
            const modal = document.getElementById('orderModal');
            if (event.target == modal) {{
                closeOrderModal();
            }}
        }}
    </script>
</body>
</html>
        '''

    except Exception as e:
        return f'<h1>오류 발생</h1><p>{str(e)}</p>', 500

# 주문 생성 API
@app.route('/api/orders', methods=['POST'])
def create_order():
    """주문 생성 API"""
    try:
        data = request.get_json()
        product_id = data.get('product_id')
        quantity = data.get('quantity', 1)
        customer_name = data.get('customer_name', '게스트')
        customer_phone = data.get('customer_phone', '')
        customer_address = data.get('customer_address', '')

        if not product_id:
            return jsonify({'success': False, 'error': '상품 ID가 필요합니다'}), 400

        # 상품 정보 조회
        conn = get_db_connection()
        product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()

        if not product:
            conn.close()
            return jsonify({'success': False, 'error': '상품을 찾을 수 없습니다'}), 404

        # 재고 확인
        if product['stock_quantity'] < quantity:
            conn.close()
            return jsonify({'success': False, 'error': '재고가 부족합니다'}), 400

        # 주문 생성
        unit_price = product['price']
        total_price = unit_price * quantity

        cursor = conn.execute('''
            INSERT INTO orders (product_id, product_name, quantity, unit_price, total_price,
                              customer_name, customer_phone, customer_address, order_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending')
        ''', (product_id, product['name'], quantity, unit_price, total_price,
              customer_name, customer_phone, customer_address))

        order_id = cursor.lastrowid

        # 재고 감소
        conn.execute('UPDATE products SET stock_quantity = stock_quantity - ? WHERE id = ?',
                    (quantity, product_id))

        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'order_id': order_id,
            'message': '주문이 성공적으로 완료되었습니다!',
            'total_price': total_price
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# 주문 조회 API
@app.route('/api/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """주문 조회 API"""
    try:
        conn = get_db_connection()
        order = conn.execute('SELECT * FROM orders WHERE id = ?', (order_id,)).fetchone()
        conn.close()

        if not order:
            return jsonify({'success': False, 'error': '주문을 찾을 수 없습니다'}), 404

        return jsonify({
            'success': True,
            'order': dict(order)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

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
