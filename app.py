"""
산업안전보건교육 수료 현황 대시보드
Streamlit 메인 앱
"""
import streamlit as st
import pandas as pd
import sys
from pathlib import Path

# 모듈 경로 추가
sys.path.append(str(Path(__file__).parent))

from utils.data_processor import (
    load_file, validate_columns, process_data, calculate_kpi,
    get_department_stats, get_team_stats, get_reason_stats,
    get_progress_distribution, get_job_type_stats
)
from components.kpi_cards import render_kpi_cards
from components.charts import (
    render_department_chart, render_reason_chart,
    render_progress_chart, render_job_type_chart, render_team_chart
)
from components.data_table import render_data_table

# 페이지 설정
st.set_page_config(
    page_title="산업안전보건교육 수료 현황",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# session_state 초기화 (차트 클릭 인터랙션용)
if 'selected_department' not in st.session_state:
    st.session_state.selected_department = None

# 커스텀 CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2rem;
        font-weight: 700;
        color: #1f2937;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #6b7280;
        margin-bottom: 2rem;
    }
    .stMetric {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 0.75rem;
        color: white;
    }
    .stMetric label {
        color: white !important;
    }
    .stMetric [data-testid="stMetricValue"] {
        color: white !important;
        font-size: 1.5rem !important;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.8rem;
        font-weight: 700;
    }
    .block-container {
        padding-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)


def main():
    # 사이드바
    with st.sidebar:
        st.image("https://img.icons8.com/fluency/96/safety-hat.png", width=80)
        st.title("📊 수료 현황 대시보드")
        st.markdown("---")
        
        # 파일 업로드
        st.subheader("📁 데이터 업로드")
        uploaded_file = st.file_uploader(
            "엑셀 또는 CSV 파일을 업로드하세요",
            type=['xlsx', 'csv'],
            help="필수 컬럼: 사번, 성명, 본부, 팀, 직급, 직무유형, 분기, 이수여부, 진도율, 미이수_사유"
        )
        
        st.markdown("---")
        
        # 필터 섹션 (데이터 로드 후 표시)
        filters = {
            'department': '전체',
            'team': '전체',
            'quarter': '전체',
            'status': '전체',
            'search': ''
        }
    
    # 메인 영역
    st.markdown('<p class="main-header">🏭 산업안전보건교육 수료 현황</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">법정 의무 교육 이수 현황을 실시간으로 모니터링하고 미이수자를 관리하세요.</p>', unsafe_allow_html=True)
    
    if uploaded_file is None:
        # 파일 미업로드 시 안내
        st.info("👈 좌측 사이드바에서 엑셀 또는 CSV 파일을 업로드해주세요.")
        
        # 샘플 데이터 형식 안내
        with st.expander("📋 필수 데이터 형식 안내"):
            st.markdown("""
            업로드 파일에는 다음 컬럼이 **반드시** 포함되어야 합니다:
            
            | 컬럼명 | 설명 | 예시 |
            |:---:|:---|:---|
            | 사번 | 직원 고유 번호 | 10001 |
            | 성명 | 직원 이름 | 홍길동 |
            | 본부 | 소속 본부 | 영업본부 |
            | 팀 | 소속 팀 | 영업1팀 |
            | 직급 | 직급 | 과장 |
            | 직무유형 | 사무직/비사무직 | 사무직 |
            | 분기 | 교육 분기 | 2026-1Q |
            | 이수여부 | Y 또는 N | Y |
            | 진도율 | 0~100 | 85 |
            | 미이수_사유 | 미이수 시 사유 | 업무과다 |
            """)
        return
    
    # 파일 로드 및 처리 (로딩 상태 표시)
    with st.spinner("📂 데이터를 로드하고 있습니다..."):
        df = load_file(uploaded_file)
        if df is None:
            st.error("❌ 파일을 읽을 수 없습니다. 올바른 형식인지 확인해주세요.")
            return
        
        # 컬럼 검증
        is_valid, missing = validate_columns(df)
        if not is_valid:
            st.error(f"❌ 필수 컬럼이 누락되었습니다: {', '.join(missing)}")
            return
        
        # 데이터 전처리
        df = process_data(df)
    
    # 사이드바 필터 업데이트
    with st.sidebar:
        st.subheader("🔍 필터")
        
        # 분기 선택
        quarters = ['전체'] + sorted(df['분기'].unique().tolist())
        filters['quarter'] = st.selectbox("분기 선택", quarters)
        
        # 본부 선택
        departments = ['전체'] + sorted(df['본부'].unique().tolist())
        filters['department'] = st.selectbox("본부 선택", departments)
        
        # 팀 선택 (본부에 따라 동적 변경)
        if filters['department'] != '전체':
            teams = ['전체'] + sorted(df[df['본부'] == filters['department']]['팀'].unique().tolist())
        else:
            teams = ['전체'] + sorted(df['팀'].unique().tolist())
        filters['team'] = st.selectbox("팀 선택", teams)
        
        # 이수 상태
        filters['status'] = st.selectbox("이수 상태", ['전체', '수료', '미이수'])
        
        # 성명 검색
        filters['search'] = st.text_input("🔎 성명 검색")
    
    # 필터 적용된 데이터
    filtered_df = df.copy()
    if filters['quarter'] != '전체':
        filtered_df = filtered_df[filtered_df['분기'] == filters['quarter']]
    if filters['department'] != '전체':
        filtered_df = filtered_df[filtered_df['본부'] == filters['department']]
    if filters['team'] != '전체':
        filtered_df = filtered_df[filtered_df['팀'] == filters['team']]
    
    # KPI 계산 및 표시
    kpi = calculate_kpi(filtered_df)
    render_kpi_cards(kpi)
    
    st.markdown("---")
    
    # 차트 영역 (2열 배치)
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 본부별 수료율")
        dept_stats = get_department_stats(filtered_df)
        selected_dept = render_department_chart(dept_stats)
        
        # 차트 클릭 시 테이블 필터에 반영
        if selected_dept and selected_dept != st.session_state.selected_department:
            st.session_state.selected_department = selected_dept
            st.rerun()
        
        st.subheader("📈 미이수자 진도율 분포")
        progress_stats = get_progress_distribution(filtered_df)
        render_progress_chart(progress_stats)
    
    with col2:
        st.subheader("📋 미이수 사유 분석")
        reason_stats = get_reason_stats(filtered_df)
        render_reason_chart(reason_stats)
        
        st.subheader("👔 직무유형별 현황")
        job_stats = get_job_type_stats(filtered_df)
        render_job_type_chart(job_stats)
    
    # 팀별 현황 (본부 선택 시)
    if filters['department'] != '전체':
        st.markdown("---")
        st.subheader(f"🏢 {filters['department']} 팀별 현황")
        team_stats = get_team_stats(df, filters['department'])
        render_team_chart(team_stats, filters['department'])
    
    st.markdown("---")
    
    # 상세 데이터 테이블
    st.subheader("📋 상세 데이터 조회")
    
    # 차트에서 선택된 본부가 있으면 표시 및 해제 버튼
    chart_selected_dept = st.session_state.get('selected_department')
    table_df = filtered_df.copy()
    
    if chart_selected_dept:
        col_info, col_btn = st.columns([4, 1])
        with col_info:
            st.info(f"📊 차트에서 선택됨: **{chart_selected_dept}** (하단 테이블에 자동 필터링 적용)")
        with col_btn:
            if st.button("✖ 선택 해제", key="clear_chart_selection"):
                st.session_state.selected_department = None
                st.rerun()
        # 차트 선택 필터 적용
        table_df = table_df[table_df['본부'] == chart_selected_dept]
    
    render_data_table(table_df, filters)


if __name__ == "__main__":
    main()
