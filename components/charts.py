"""
차트 컴포넌트
Plotly를 활용한 인터랙티브 차트 렌더링
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def render_department_chart(dept_stats: pd.DataFrame):
    """본부별 수료율 Bar Chart를 렌더링합니다. 클릭 시 해당 본부명 반환."""
    fig = px.bar(
        dept_stats,
        x='수료율',
        y='본부',
        orientation='h',
        title='본부별 수료율 (클릭하여 필터링)',
        text='수료율',
        color='수료율',
        color_continuous_scale=['#ff6b6b', '#ffd93d', '#6bcb77']
    )
    fig.update_traces(texttemplate='%{text}%', textposition='outside')
    fig.update_layout(
        xaxis_title='수료율 (%)',
        yaxis_title='',
        showlegend=False,
        height=400,
        clickmode='event+select'
    )
    
    # 차트 표시 및 클릭 이벤트 감지
    event = st.plotly_chart(fig, use_container_width=True, on_select="rerun", key="dept_chart")
    
    # 클릭된 본부 반환
    if event and event.selection and event.selection.points:
        selected_point = event.selection.points[0]
        if 'y' in selected_point:
            return selected_point['y']
    return None


def render_reason_chart(reason_stats: pd.DataFrame):
    """미이수 사유 Pie Chart를 렌더링합니다."""
    if reason_stats.empty:
        st.info("미이수자가 없습니다.")
        return
    
    fig = px.pie(
        reason_stats,
        values='인원수',
        names='미이수_사유',
        title='미이수 사유 분석',
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)


def render_progress_chart(progress_stats: pd.DataFrame):
    """진도율 분포 Bar Chart를 렌더링합니다."""
    if progress_stats.empty:
        st.info("미이수자가 없습니다.")
        return
    
    colors = {'0%': '#ff6b6b', '1~49%': '#ffa502', '50~79%': '#ffd93d', '80~99%': '#6bcb77'}
    progress_stats['색상'] = progress_stats['진도율_구간'].map(colors)
    
    fig = px.bar(
        progress_stats,
        x='진도율_구간',
        y='인원수',
        title='미이수자 진도율 분포',
        text='인원수',
        color='진도율_구간',
        color_discrete_map=colors
    )
    fig.update_traces(textposition='outside')
    fig.update_layout(
        xaxis_title='진도율 구간',
        yaxis_title='인원수',
        showlegend=False,
        height=400
    )
    st.plotly_chart(fig, use_container_width=True)


def render_job_type_chart(job_stats: pd.DataFrame):
    """직무유형별 수료율 Donut Chart를 렌더링합니다."""
    fig = go.Figure(data=[go.Pie(
        labels=job_stats['직무유형'],
        values=job_stats['전체'],
        hole=0.5,
        textinfo='label+percent',
        marker=dict(colors=['#4ecdc4', '#ff6b6b', '#45b7d1', '#f7dc6f'])
    )])
    fig.update_layout(
        title='직무유형별 인원 분포',
        height=400,
        annotations=[dict(text='직무유형', x=0.5, y=0.5, font_size=16, showarrow=False)]
    )
    st.plotly_chart(fig, use_container_width=True)


def render_team_chart(team_stats: pd.DataFrame, selected_dept: str):
    """팀별 미이수자 수 Bar Chart를 렌더링합니다."""
    if team_stats.empty:
        st.info("데이터가 없습니다.")
        return
    
    fig = px.bar(
        team_stats,
        x='팀',
        y='미이수',
        title=f'{selected_dept} - 팀별 미이수자 현황',
        text='미이수',
        color='미이수',
        color_continuous_scale=['#6bcb77', '#ffd93d', '#ff6b6b']
    )
    fig.update_traces(textposition='outside')
    fig.update_layout(
        xaxis_title='팀',
        yaxis_title='미이수 인원',
        showlegend=False,
        height=400
    )
    st.plotly_chart(fig, use_container_width=True)
