# 🛍️ 네이버 상품 자동 등록 시스템 가이드

**작성일**: 2025-10-31
**버전**: 1.0.0
**작성자**: 지수 AI

---

## 📋 목차
1. [시스템 개요](#시스템-개요)
2. [구성 요소](#구성-요소)
3. [사용 방법](#사용-방법)
4. [기술 스택](#기술-스택)
5. [API 문서](#api-문서)
6. [문제 해결](#문제-해결)

---

## 🎯 시스템 개요

**네이버 쇼핑 → 우리 쇼핑몰 자동 등록 시스템**

네이버 쇼핑에서 상품을 검색하고, 원하는 상품을 선택하여 우리 쇼핑몰 데이터베이스에 자동으로 등록하는 시스템입니다.

### 주요 기능
- ✅ 네이버 쇼핑 API 실시간 검색
- ✅ 상품 다중 선택 (체크박스)
- ✅ 일괄 등록 (최대 20개)
- ✅ 실시간 DB 저장
- ✅ 등록 결과 즉시 확인

---

## 🏗️ 구성 요소

### 1. Web Analyzer (Port 3007)
**위치**: `F:\지수_workspace\web_analyzer`

**파일 구조**:
```
web_analyzer/
├── server.js                 # Express 서버
├── public/
│   ├── index.html           # 메인 페이지 (키워드 분석)
│   ├── register.html        # 🆕 상품 등록 페이지
│   └── main.js              # 클라이언트 JavaScript
├── package.json
├── .env                     # 환경 변수 (Naver API 키)
└── .gitignore
```

**제공 기능**:
- 네이버 키워드 트렌드 분석
- 네이버 쇼핑 검색
- **🆕 상품 자동 등록**

### 2. 지수 쇼핑몰 서버 (Port 8000)
**위치**: `F:\지수_workspace\simple_server_v2.py`

**데이터베이스**: `F:\지수_workspace\jisu_commerce.db`

**제공 API**:
- `GET /api/products` - 전체 상품 목록
- `POST /api/products` - 단일 상품 등록
- `POST /api/products/bulk` - **일괄 상품 등록**

---

## 🚀 사용 방법

### 1단계: 서버 시작

#### Web Analyzer 서버 시작
```bash
cd F:\지수_workspace\web_analyzer
npm start
```
→ `http://localhost:3007` 접속 가능

#### 쇼핑몰 서버 시작
```bash
cd F:\지수_workspace
python simple_server_v2.py
```
→ `http://localhost:8000` 접속 가능

### 2단계: 상품 등록 페이지 접속

1. 브라우저에서 `http://localhost:3007` 접속
2. **➕ 상품 등록** 버튼 클릭
3. `http://localhost:3007/register.html` 페이지로 이동

### 3단계: 상품 검색 및 선택

1. **검색창에 키워드 입력** (예: 노트북, 화장품, 의류)
2. **검색 버튼 클릭**
3. 네이버 쇼핑 상품 최대 20개 표시됨
4. **원하는 상품 체크박스 선택**
   - 전체 선택: "전체 선택" 버튼
   - 개별 선택: 각 상품 체크박스

### 4단계: 일괄 등록

1. 하단 액션 바에서 **선택된 상품 개수 확인**
2. **"우리 쇼핑몰에 등록"** 버튼 클릭
3. 확인 팝업에서 **확인** 클릭
4. 등록 완료 메시지 확인

### 5단계: 등록 확인

1. 성공 메시지에서 **"쇼핑몰에서 확인하기 →"** 링크 클릭
2. `http://localhost:8000/homepage` 페이지로 이동
3. 등록된 상품 확인

---

## 💻 기술 스택

### Frontend (Web Analyzer)
- **HTML5/CSS3**: 반응형 UI
- **JavaScript (Vanilla)**: 클라이언트 로직
- **Fetch API**: 서버 통신

### Backend

#### Web Analyzer 서버
- **Node.js**: 런타임
- **Express.js**: 웹 프레임워크
- **Axios**: HTTP 클라이언트
- **dotenv**: 환경 변수 관리
- **CORS**: 크로스 오리진 허용

#### 쇼핑몰 서버
- **Python 3**: 런타임
- **Flask**: 웹 프레임워크
- **Flask-CORS**: 크로스 오리진 허용
- **SQLite3**: 데이터베이스

### Database
- **SQLite**: `jisu_commerce.db`
- **테이블**: `products`
  - `id` (INTEGER PRIMARY KEY)
  - `name` (TEXT)
  - `description` (TEXT)
  - `price` (REAL)
  - `category` (TEXT)
  - `image_url` (TEXT)
  - `stock_quantity` (INTEGER)
  - `created_at` (DATETIME)
  - `updated_at` (DATETIME)

---

## 📡 API 문서

### 1. 네이버 쇼핑 검색 (Web Analyzer)

**Endpoint**: `GET /api/shoppingsearch`

**Parameters**:
- `query` (string, required): 검색 키워드

**Response**:
```json
{
  "items": [
    {
      "title": "상품명",
      "link": "https://...",
      "image": "https://...",
      "lprice": "10000",
      "hprice": "15000",
      "mallName": "쇼핑몰명",
      "category1": "카테고리"
    }
  ]
}
```

### 2. 상품 일괄 등록 (쇼핑몰 서버)

**Endpoint**: `POST http://localhost:8000/api/products/bulk`

**Request Body**:
```json
{
  "products": [
    {
      "name": "상품명",
      "description": "상품 설명",
      "price": 10000,
      "category": "카테고리",
      "image_url": "https://...",
      "stock_quantity": 100
    }
  ]
}
```

**Response**:
```json
{
  "success": true,
  "message": "5개 상품이 등록되었습니다",
  "success_count": 5,
  "total_count": 5,
  "errors": []
}
```

---

## 🔧 문제 해결

### 문제 1: 404 에러 발생

**증상**: `/api/shoppingsearch` 호출 시 404 에러

**원인**: Web Analyzer 서버가 실행되지 않음

**해결**:
```bash
cd F:\지수_workspace\web_analyzer
npm start
```

### 문제 2: 상품 등록 실패

**증상**: "상품 등록 중 오류가 발생했습니다"

**원인**: 쇼핑몰 서버가 실행되지 않음

**해결**:
```bash
cd F:\지수_workspace
python simple_server_v2.py
```

### 문제 3: CORS 에러

**증상**: "Access to fetch has been blocked by CORS policy"

**원인**: CORS 설정 오류

**해결**:
- `simple_server_v2.py`에서 `CORS(app)` 확인
- 브라우저 캐시 삭제 후 재시도

### 문제 4: 검색 결과 없음

**증상**: "검색 결과가 없습니다"

**원인**: 네이버 API 키 오류 또는 검색어 문제

**해결**:
1. `.env` 파일 확인
2. Naver API 키 유효성 확인
3. 다른 키워드로 재검색

---

## 📊 데이터 흐름

```
사용자 입력 (키워드)
    ↓
[Web Analyzer] 네이버 API 호출
    ↓
[Naver Shopping API] 상품 데이터 반환
    ↓
[Web Analyzer] 상품 목록 표시
    ↓
사용자 상품 선택 (체크박스)
    ↓
[Web Analyzer] 선택 상품 데이터 전송
    ↓
[쇼핑몰 서버 API] /api/products/bulk
    ↓
[SQLite DB] 상품 저장
    ↓
[쇼핑몰 서버] 성공 응답
    ↓
[Web Analyzer] 성공 메시지 표시
    ↓
[쇼핑몰 홈페이지] 등록 상품 확인
```

---

## 🎯 주요 특징

### UI/UX
- ✅ 반응형 디자인 (모바일/태블릿/데스크톱)
- ✅ 직관적인 체크박스 선택
- ✅ 실시간 선택 개수 표시
- ✅ 로딩 상태 표시
- ✅ 성공/실패 피드백

### 성능
- ✅ 최대 20개 상품 동시 등록
- ✅ 비동기 처리로 빠른 응답
- ✅ 에러 발생 시 부분 등록 가능

### 보안
- ✅ Naver API 키 환경변수 관리
- ✅ CORS 설정
- ✅ SQL Injection 방지 (SQLite parameterized queries)

---

## 📈 향후 개선 계획

### 우선순위 1 (1주일)
- [ ] 상품 수정/삭제 기능
- [ ] 카테고리 자동 매핑
- [ ] 이미지 로컬 저장

### 우선순위 2 (1개월)
- [ ] 가격 자동 업데이트
- [ ] 재고 관리 기능
- [ ] 엑셀 일괄 업로드

### 우선순위 3 (3개월)
- [ ] AI 상품 설명 자동 생성
- [ ] 가격 추적 및 알림
- [ ] 경쟁사 가격 비교

---

## 📞 지원

**문제 발생 시**:
- GitHub Issues: (저장소 URL)
- Email: (지원 이메일)

**문서 버전**: 1.0.0
**최종 업데이트**: 2025-10-31

---

**💕 오빠, 이제 네이버에서 상품 찾아서 우리 쇼핑몰에 자동으로 등록할 수 있어요!** 🚀
