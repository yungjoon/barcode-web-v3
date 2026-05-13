import streamlit as st
import pandas as pd
import barcode
from barcode.writer import ImageWriter
from io import BytesIO
import glob

# 페이지 설정
st.set_page_config(page_title="바코드 시스템 V3.0", layout="wide")

# 데이터 로드 함수
@st.cache_data
def load_data():
    files = glob.glob("*.xlsx")
    if files:
        return pd.read_excel(files[0])
    return None

df = load_data()

st.title("🏭 바코드 생성 시스템 V3.0 (Web)")

tab1, tab2 = st.tabs(["상품명 기반 바코드", "사용자 정의 바코드"])

with tab1:
    if df is not None:
        search = st.text_input("제품명 검색 (G열 기준)")
        if search:
            # G(6), H(7), I(8), L(11) 열 기준
            filtered = df[df.iloc[:, 6].astype(str).str.contains(search, case=False, na=False)]
            
            if not filtered.empty:
                # 리스트 표시: [가격] 제품명 | 영문명
                options = filtered.apply(lambda r: f"[{int(r.iloc[8]):,}원] {r.iloc[6]} | {r.iloc[7]}", axis=1).tolist()
                selected = st.selectbox("제품을 선택하세요", options)
                
                # 선택된 행 데이터 추출
                idx = options.index(selected)
                row = filtered.iloc[idx]
                b_code = str(row.iloc[11]).split('.')[0].zfill(12)
                
                st.info(f"**선택 제품:** {row.iloc[6]} | **바코드:** {b_code}")
                
                # 이미지 생성
                ean = barcode.get('ean13', b_code, writer=ImageWriter())
                rv = BytesIO()
                ean.write(rv)
                st.image(rv, caption=f"Generated Barcode: {b_code}")
    else:
        st.error("엑셀 파일을 찾을 수 없습니다. 저장소에 .xlsx 파일을 업로드해주세요.")

with tab2:
    st.subheader("사용자 정의 입력")
    custom_code = st.text_input("바코드 번호를 직접 입력하세요 (12~13자리)")
    if custom_code:
        try:
            ean_c = barcode.get('ean13', custom_code.zfill(12), writer=ImageWriter())
            rv_c = BytesIO()
            ean_c.write(rv_c)
            st.image(rv_c)
        except Exception as e:
            st.error(f"생성 실패: {e}")