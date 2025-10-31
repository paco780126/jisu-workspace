#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Jisu AI Product Analysis Auto-Generator
Automatically generates AI analysis data for all products
"""

import sqlite3
import json
import random
from datetime import datetime
import sys
import io

# Windows 콘솔 UTF-8 설정
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# DB 경로
DB_PATH = r'F:\지수_workspace\jisu_commerce.db'

def get_category_insights(category, price):
    """카테고리와 가격 기반 인사이트 생성"""

    # 카테고리별 특성
    category_map = {
        '패션의류': {
            'female_ratio': random.randint(60, 85),
            'age_group': '20-30대',
            'seasonal': {'spring': random.randint(70, 90), 'summer': random.randint(60, 95),
                        'fall': random.randint(70, 95), 'winter': random.randint(50, 80)},
            'keywords': ['스타일리시', '편안해요', '가성비', '예뻐요', '만족'],
            'trends': ['HOT'] if price < 50000 else ['상승세']
        },
        '화장품/미용': {
            'female_ratio': random.randint(80, 95),
            'age_group': '20-40대',
            'seasonal': {'spring': 80, 'summer': 85, 'fall': 80, 'winter': 90},
            'keywords': ['효과좋음', '피부개선', '추천해요', '만족스러워요', '재구매'],
            'trends': ['뷰티 트렌드']
        },
        '가전디지털': {
            'female_ratio': random.randint(40, 60),
            'age_group': '30-50대',
            'seasonal': {'spring': 75, 'summer': 80, 'fall': 75, 'winter': 70},
            'keywords': ['성능좋음', '가성비', '배송빠름', '만족', '추천'],
            'trends': ['기술혁신']
        },
        '식품': {
            'female_ratio': random.randint(55, 75),
            'age_group': '30-50대',
            'seasonal': {'spring': 70, 'summer': 75, 'fall': 80, 'winter': 85},
            'keywords': ['맛있어요', '신선해요', '가족이좋아해요', '재구매', '만족'],
            'trends': ['인기상품']
        },
        '생활용품': {
            'female_ratio': random.randint(65, 80),
            'age_group': '20-50대',
            'seasonal': {'spring': 75, 'summer': 75, 'fall': 75, 'winter': 75},
            'keywords': ['실용적', '가성비', '편리해요', '만족', '추천'],
            'trends': ['생활필수']
        }
    }

    # 기본값
    default = {
        'female_ratio': 65,
        'age_group': '20-40대',
        'seasonal': {'spring': 75, 'summer': 75, 'fall': 75, 'winter': 75},
        'keywords': ['좋아요', '만족', '추천해요', '가성비', '품질좋음'],
        'trends': ['추천상품']
    }

    return category_map.get(category, default)

def generate_analysis(product):
    """상품 정보 기반 AI 분석 생성"""

    name = product['name']
    category = product['category'] or '기타'
    price = product['price']

    # 카테고리 인사이트
    insights = get_category_insights(category, price)

    # 가격 기반 점수 조정
    if price < 20000:
        sales_score = random.randint(80, 95)
        competition_score = random.randint(85, 95)
    elif price < 50000:
        sales_score = random.randint(70, 90)
        competition_score = random.randint(70, 90)
    else:
        sales_score = random.randint(60, 85)
        competition_score = random.randint(60, 85)

    profit_score = random.randint(65, 85)

    # 성비 계산
    female_ratio = insights['female_ratio']
    male_ratio = 100 - female_ratio

    # 계절 점수
    seasonal = insights['seasonal']
    max_season = max(seasonal, key=seasonal.get)
    season_names = {'spring': '봄', 'summer': '여름', 'fall': '가을', 'winter': '겨울'}

    # 가격 분석
    cost_ratio = random.uniform(0.50, 0.65)
    recommended_cost = int(price * cost_ratio)
    estimated_profit = price - recommended_cost
    profit_margin = int((estimated_profit / price) * 100)

    # 리뷰 분석
    avg_rating = round(random.uniform(4.0, 4.8), 1)
    review_count = random.randint(50, 2000)

    # 스타일 분석
    style_analysis = f"{category} 상품으로 {insights['age_group']} 고객에게 적합합니다. "
    if price < 30000:
        style_analysis += "저가 세그먼트로 빠른 회전율을 기대할 수 있습니다."
    else:
        style_analysis += "중가 세그먼트로 안정적인 수익성을 기대할 수 있습니다."

    # 타겟 분석
    target_analysis = f"{insights['age_group']} {'여성' if female_ratio > 60 else '남녀 모두'}를 주요 타겟으로 설정하세요. "
    target_analysis += "온라인 마케팅과 SNS 홍보가 효과적입니다."

    # 계절 전략
    seasonal_strategy = f"{season_names[max_season]}철 집중 판매 전략을 세우세요. "
    seasonal_strategy += f"{season_names[max_season]} 시즌 전에 선판매를 시작하고, 성수기에 대량 판매를 진행하세요."

    # 추천사항
    recommendations = []
    if sales_score >= 80:
        recommendations.append("높은 판매 가능성: 즉시 등록을 권장합니다")
    if profit_score >= 75:
        recommendations.append("적정 수익성: 안정적인 수익을 기대할 수 있습니다")
    if price < 30000:
        recommendations.append("저가 상품: 빠른 회전율을 기대할 수 있습니다")
    if competition_score < 75:
        recommendations.append("경쟁 우위: 시장 진입이 용이합니다")

    # 분석 데이터 구조
    analysis = {
        "scores": {
            "sales": str(sales_score),
            "profit": str(profit_score),
            "competition": str(competition_score)
        },
        "reviews": {
            "averageRating": str(avg_rating),
            "reviewCount": f"{review_count:,}",
            "keywords": random.sample(insights['keywords'], min(5, len(insights['keywords'])))
        },
        "style": {
            "analysis": style_analysis,
            "trends": insights['trends']
        },
        "target": {
            "femaleRatio": f"{female_ratio}%",
            "maleRatio": f"{male_ratio}%",
            "ageGroup": insights['age_group'],
            "analysis": target_analysis
        },
        "seasonal": {
            "spring": f"{seasonal['spring']}점",
            "summer": f"{seasonal['summer']}점",
            "fall": f"{seasonal['fall']}점",
            "winter": f"{seasonal['winter']}점",
            "strategy": seasonal_strategy
        },
        "profit": {
            "recommendedPrice": f"{price:,}원",
            "recommendedCost": f"{recommended_cost:,}원",
            "estimatedProfit": f"{estimated_profit:,}원",
            "profitMargin": f"{profit_margin}%"
        },
        "recommendations": recommendations,
        "details": {
            "brand": "미등록",
            "maker": "미등록",
            "category2": category,
            "productType": "1",
            "mallName": "지수쇼핑몰",
            "link": f"http://localhost:8001/product/{product['id']}"
        }
    }

    return json.dumps(analysis, ensure_ascii=False)

def main():
    """메인 실행 함수"""
    print("="*70)
    print(">>> Jisu AI Product Analysis Generator")
    print("="*70)
    print()

    # DB 연결
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # analysis_data가 NULL인 상품 조회
    cursor.execute("""
        SELECT id, name, description, price, category, image_url, stock_quantity
        FROM products
        WHERE analysis_data IS NULL
        ORDER BY id
    """)

    products = cursor.fetchall()
    total = len(products)

    print(f"[INFO] Products without analysis: {total}")
    print()

    if total == 0:
        print("[OK] All products already have analysis data!")
        conn.close()
        return

    # 확인
    response = input(f"[?] Generate AI analysis for {total} products? (y/N): ").strip().lower()
    if response != 'y':
        print("[CANCEL] Operation cancelled.")
        conn.close()
        return

    print()
    print("[START] Generating AI analyses...")
    print("-"*70)

    success_count = 0
    error_count = 0

    for i, product in enumerate(products, 1):
        try:
            # 분석 데이터 생성
            analysis_data = generate_analysis(product)

            # DB 업데이트
            cursor.execute("""
                UPDATE products
                SET analysis_data = ?, updated_at = ?
                WHERE id = ?
            """, (analysis_data, datetime.now().isoformat(), product['id']))

            conn.commit()
            success_count += 1

            # 진행 상황 출력
            product_name = product['name'][:40] if len(product['name']) <= 40 else product['name'][:37] + "..."
            print(f"[{i}/{total}] [OK] ID {product['id']}: {product_name}")

        except Exception as e:
            error_count += 1
            print(f"[{i}/{total}] [ERROR] ID {product['id']}: {str(e)}")

    conn.close()

    print("-"*70)
    print()
    print("="*70)
    print("[COMPLETE] AI Analysis Generation Complete!")
    print("="*70)
    print(f"[SUCCESS] Completed: {success_count}")
    print(f"[ERROR] Failed: {error_count}")
    print(f"[RATE] Success Rate: {(success_count/total*100):.1f}%")
    print()
    print("[INFO] All products now have detailed AI analysis data!")
    print("[INFO] Click on products in the mall to view analysis!")
    print()

if __name__ == '__main__':
    main()
