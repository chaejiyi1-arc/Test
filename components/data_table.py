"""
데이터 테이블 컴포넌트
검색, 필터, 다운로드 기능 포함
"""
import streamlit as st
import pandas as pd
from io import BytesIO


def get_risk_style(risk_level: str) -> str:
    """Risk Level에 따른 배경색 반환"""
    colors = {
        'Complete': '🟢',
        'Green': '🟢',
        'Yellow': '🟡',
        'Red': '🔴'
    }
    return colors.get(risk_level, '⚪')


def render_data_table(df: pd.DataFrame, filters: dict = None):
    """데이터 테이블을 렌더링합니다."""
    filtered_df = df.copy()
    
    # 필터 적용
    if filters:
        if filters.get('department') and filters['department'] != '전체':
            filtered_df = filtered_df[filtered_df['본부'] == filters['department']]
        if filters.get('team') and filters['team'] != '전체':
            filtered_df = filtered_df[filtered_df['팀'] == filters['team']]
        if filters.get('status') and filters['status'] != '전체':
            if filters['status'] == '수료':
                filtered_df = filtered_df[filtered_df['이수여부'] == 'Y']
            else:
                filtered_df = filtered_df[filtered_df['이수여부'] == 'N']
        if filters.get('search'):
            filtered_df = filtered_df[
                filtered_df['성명'].str.contains(filters['search'], na=False)
            ]
    
    # Risk Level 이모지 추가
    display_df = filtered_df.copy()
    display_df['상태'] = display_df['Risk_Level'].apply(get_risk_style)
    
    # 표시할 컬럼 선택 및 순서 지정
    display_columns = ['상태', '사번', '성명', '본부', '팀', '직급', '직무유형', '이수여부', '진도율', '미이수_사유']
    display_df = display_df[display_columns]
    
    # 조건부 서식 함수 정의
    def style_row_by_risk(row):
        """Risk Level에 따라 행 배경색 적용"""
        status = row['상태']
        if status == '🟢':
            return ['background-color: rgba(107, 203, 119, 0.2)'] * len(row)
        elif status == '🟡':
            return ['background-color: rgba(255, 217, 61, 0.2)'] * len(row)
        elif status == '🔴':
            return ['background-color: rgba(255, 107, 107, 0.3)'] * len(row)
        else:
            return [''] * len(row)
    
    # 스타일 적용
    styled_df = display_df.style.apply(style_row_by_risk, axis=1)
    
    # 테이블 표시
    st.dataframe(
        styled_df,
        use_container_width=True,
        height=400,
        hide_index=True
    )
    
    # 통계 및 다운로드
    col1, col2 = st.columns([3, 1])
    with col1:
        st.caption(f"총 {len(filtered_df):,}명 조회됨")
    with col2:
        # 엑셀 다운로드 버튼
        excel_data = to_excel(filtered_df)
        st.download_button(
            label="📥 엑셀 다운로드",
            data=excel_data,
            file_name="미이수자_명단.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    
    return filtered_df


def to_excel(df: pd.DataFrame) -> bytes:
    """DataFrame을 엑셀 바이트로 변환합니다."""
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='명단')
    return output.getvalue()
