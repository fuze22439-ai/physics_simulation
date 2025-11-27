import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import sys
import os

# Add src to sys.path to allow importing physics_sim modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from physics_sim.experiments import SimplePendulum, FreeFall, ProjectileMotion

def main():
    st.set_page_config(page_title="交互式物理实验模拟器", page_icon="🔬", layout="wide")
    
    st.title("🔬 交互式物理实验模拟器")
    st.markdown("### Interactive Physics Experiment Simulator")
    
    # Sidebar for experiment selection
    st.sidebar.header("实验设置")
    experiment_type = st.sidebar.selectbox(
        "选择实验",
        ["单摆 (Simple Pendulum)", "自由落体 (Free Fall)", "抛体运动 (Projectile Motion)"]
    )
    
    # Simulation parameters
    st.sidebar.subheader("参数调整")
    
    if experiment_type == "单摆 (Simple Pendulum)":
        length = st.sidebar.slider("绳长 (m)", 0.1, 10.0, 1.0, 0.1)
        mass = st.sidebar.slider("质量 (kg)", 0.1, 10.0, 1.0, 0.1)
        theta0_deg = st.sidebar.slider("初始角度 (deg)", 0.0, 90.0, 45.0, 1.0)
        g = st.sidebar.number_input("重力加速度 (m/s^2)", value=9.81)
        t_max = st.sidebar.slider("模拟时长 (s)", 1.0, 60.0, 10.0)
        
        import numpy as np
        experiment = SimplePendulum(length=length, mass=mass, theta0=np.radians(theta0_deg), g=g)
        df = experiment.simulate(t_max=t_max)
        
        # Visualization
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("运动轨迹")
            fig, ax = plt.subplots()
            ax.plot(df['x'], df['y'])
            ax.set_aspect('equal')
            ax.set_xlabel('x (m)')
            ax.set_ylabel('y (m)')
            ax.set_title('Pendulum Trajectory')
            ax.grid(True)
            # Draw the pivot and string for the last point
            ax.plot([0, df['x'].iloc[-1]], [0, df['y'].iloc[-1]], 'r-', alpha=0.5)
            ax.plot(0, 0, 'ko') # Pivot
            ax.plot(df['x'].iloc[-1], df['y'].iloc[-1], 'bo', markersize=10) # Bob
            st.pyplot(fig)
            
        with col2:
            st.subheader("物理量随时间变化")
            st.line_chart(df.set_index('time')[['theta', 'omega']])

    elif experiment_type == "自由落体 (Free Fall)":
        height = st.sidebar.slider("初始高度 (m)", 1.0, 500.0, 100.0, 1.0)
        mass = st.sidebar.slider("质量 (kg)", 0.1, 100.0, 1.0, 0.1)
        g = st.sidebar.number_input("重力加速度 (m/s^2)", value=9.81)
        
        experiment = FreeFall(height=height, mass=mass, g=g)
        df = experiment.simulate()
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("高度随时间变化")
            st.line_chart(df.set_index('time')['y'])
            
        with col2:
            st.subheader("能量守恒验证")
            st.line_chart(df.set_index('time')[['kinetic_energy', 'potential_energy']])
            
            total_energy = df['kinetic_energy'] + df['potential_energy']
            st.metric("总能量 (Initial)", f"{total_energy.iloc[0]:.2f} J")
            st.metric("总能量 (Final)", f"{total_energy.iloc[-1]:.2f} J")

    elif experiment_type == "抛体运动 (Projectile Motion)":
        v0 = st.sidebar.slider("初速度 (m/s)", 1.0, 200.0, 50.0, 1.0)
        angle = st.sidebar.slider("发射角度 (deg)", 0.0, 90.0, 45.0, 1.0)
        height = st.sidebar.slider("初始高度 (m)", 0.0, 100.0, 0.0, 1.0)
        mass = st.sidebar.slider("质量 (kg)", 0.1, 50.0, 1.0, 0.1)
        k = st.sidebar.slider("空气阻力系数 (kg/s)", 0.0, 1.0, 0.0, 0.01)
        g = st.sidebar.number_input("重力加速度 (m/s^2)", value=9.81)
        
        experiment = ProjectileMotion(v0=v0, angle=angle, height=height, mass=mass, g=g, k=k)
        df = experiment.simulate()
        
        st.subheader("抛体轨迹")
        fig, ax = plt.subplots()
        ax.plot(df['x'], df['y'])
        ax.set_aspect('equal')
        ax.set_xlabel('x (m)')
        ax.set_ylabel('y (m)')
        ax.set_title('Projectile Trajectory')
        ax.grid(True)
        if df['y'].min() < 0:
            ax.set_ylim(bottom=0)
        st.pyplot(fig)
        
        st.subheader("速度分量")
        st.line_chart(df.set_index('time')[['vx', 'vy']])

    # Data Export
    st.markdown("---")
    st.subheader("📊 数据导出")
    st.dataframe(df.head())
    
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        "下载 CSV 数据",
        csv,
        "simulation_data.csv",
        "text/csv",
        key='download-csv'
    )

if __name__ == "__main__":
    main()
