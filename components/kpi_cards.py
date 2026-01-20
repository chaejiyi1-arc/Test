"""
KPI 카드 컴포넌트
주요 지표를 시각적으로 표시
"""
import streamlit as st


def render_kpi_cards(kpi: dict):
    """KPI 카드 5개를 렌더링합니다."""
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            label="📊 전체 대상",
            value=f"{kpi['total']:,}명"
        )
    
    with col2:
        st.metric(
            label="✅ 수료 인원",
            value=f"{kpi['completed']:,}명"
        )
    
    with col3:
        st.metric(
            label="❌ 미이수 인원",
            value=f"{kpi['incomplete']:,}명"
        )
    
    with col4:
        st.metric(
            label="📈 전사 수료율",
            value=f"{kpi['completion_rate']}%"
        )
    
    with col5:
        st.metric(
            label="🚨 Risk 경보(High)",
            value=f"{kpi['risk_high']:,}명",
            help="진도율 0% & 사유 미입력자"
        )
