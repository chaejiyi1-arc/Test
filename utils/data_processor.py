"""
데이터 전처리 모듈
산업안전보건교육 수료 현황 데이터 처리 유틸리티
"""
import pandas as pd
from typing import Tuple, Dict, List, Optional

# 필수 컬럼 정의
REQUIRED_COLUMNS = ['사번', '성명', '본부', '팀', '직급', '직무유형', '분기', '이수여부', '진도율', '미이수_사유']


def load_file(uploaded_file) -> Optional[pd.DataFrame]:
    """엑셀 또는 CSV 파일을 로드합니다."""
    try:
        if uploaded_file.name.endswith('.xlsx'):
            df = pd.read_excel(uploaded_file, engine='openpyxl')
        elif uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file, encoding='utf-8-sig')
        else:
            return None
        return df
    except Exception as e:
        print(f"파일 로드 오류: {e}")
        return None


def validate_columns(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """필수 컬럼 존재 여부를 검증합니다."""
    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    return len(missing_columns) == 0, missing_columns


def process_data(df: pd.DataFrame) -> pd.DataFrame:
    """데이터를 전처리합니다."""
    df = df.copy()
    
    # 이수여부 정규화 (대소문자 통일)
    df['이수여부'] = df['이수여부'].astype(str).str.upper().str.strip()
    
    # 진도율을 숫자형으로 변환
    df['진도율'] = pd.to_numeric(df['진도율'], errors='coerce').fillna(0).astype(int)
    
    # 미이수_사유 빈 값 처리
    df['미이수_사유'] = df['미이수_사유'].fillna('').astype(str).str.strip()
    
    # Risk Level 계산
    df['Risk_Level'] = df.apply(get_risk_level, axis=1)
    
    return df


def get_risk_level(row) -> str:
    """개인별 Risk Level을 산정합니다."""
    if row['이수여부'] == 'Y':
        return 'Complete'
    
    progress = row['진도율']
    reason = str(row['미이수_사유']).strip()
    
    # Red Zone: 진도율 0% & 사유 미입력
    if progress == 0 and reason == '':
        return 'Red'
    # Green Zone: 진도율 80% 이상
    elif progress >= 80:
        return 'Green'
    # Yellow Zone: 나머지
    else:
        return 'Yellow'


def calculate_kpi(df: pd.DataFrame) -> Dict:
    """KPI를 계산합니다."""
    total = len(df)
    completed = len(df[df['이수여부'] == 'Y'])
    incomplete = total - completed
    completion_rate = round((completed / total) * 100, 1) if total > 0 else 0
    
    # Risk 경보: 진도율 0% & 사유 미입력 (Red Zone)
    risk_high = len(df[(df['이수여부'] == 'N') & (df['진도율'] == 0) & (df['미이수_사유'] == '')])
    
    return {
        'total': total,
        'completed': completed,
        'incomplete': incomplete,
        'completion_rate': completion_rate,
        'risk_high': risk_high
    }


def get_department_stats(df: pd.DataFrame) -> pd.DataFrame:
    """본부별 통계를 계산합니다."""
    stats = df.groupby('본부').agg(
        전체=('사번', 'count'),
        수료=('이수여부', lambda x: (x == 'Y').sum())
    ).reset_index()
    stats['미이수'] = stats['전체'] - stats['수료']
    stats['수료율'] = round((stats['수료'] / stats['전체']) * 100, 1)
    return stats.sort_values('수료율', ascending=True)


def get_team_stats(df: pd.DataFrame, department: Optional[str] = None) -> pd.DataFrame:
    """팀별 통계를 계산합니다."""
    if department:
        df = df[df['본부'] == department]
    
    stats = df.groupby(['본부', '팀']).agg(
        전체=('사번', 'count'),
        수료=('이수여부', lambda x: (x == 'Y').sum())
    ).reset_index()
    stats['미이수'] = stats['전체'] - stats['수료']
    stats['수료율'] = round((stats['수료'] / stats['전체']) * 100, 1)
    return stats


def get_reason_stats(df: pd.DataFrame) -> pd.DataFrame:
    """미이수 사유별 통계를 계산합니다."""
    incomplete_df = df[df['이수여부'] == 'N'].copy()
    incomplete_df['미이수_사유'] = incomplete_df['미이수_사유'].replace('', '사유없음')
    
    stats = incomplete_df.groupby('미이수_사유').size().reset_index(name='인원수')
    return stats.sort_values('인원수', ascending=False)


def get_progress_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """미이수자 진도율 분포를 계산합니다."""
    incomplete_df = df[df['이수여부'] == 'N'].copy()
    
    def categorize_progress(p):
        if p == 0:
            return '0%'
        elif p < 50:
            return '1~49%'
        elif p < 80:
            return '50~79%'
        else:
            return '80~99%'
    
    incomplete_df['진도율_구간'] = incomplete_df['진도율'].apply(categorize_progress)
    stats = incomplete_df.groupby('진도율_구간').size().reset_index(name='인원수')
    
    # 정렬 순서 지정
    order = ['0%', '1~49%', '50~79%', '80~99%']
    stats['순서'] = stats['진도율_구간'].apply(lambda x: order.index(x) if x in order else 99)
    return stats.sort_values('순서').drop('순서', axis=1)


def get_job_type_stats(df: pd.DataFrame) -> pd.DataFrame:
    """직무유형별 통계를 계산합니다."""
    stats = df.groupby('직무유형').agg(
        전체=('사번', 'count'),
        수료=('이수여부', lambda x: (x == 'Y').sum())
    ).reset_index()
    stats['수료율'] = round((stats['수료'] / stats['전체']) * 100, 1)
    return stats
