import numpy as np
import pandas as pd
from abc import ABC, abstractmethod

class Experiment(ABC):
    """
    Abstract base class for physics experiments.
    """
    @abstractmethod
    def simulate(self, t_max, dt):
        """
        Run the simulation.
        
        Args:
            t_max (float): Maximum time for simulation.
            dt (float): Time step.
            
        Returns:
            pd.DataFrame: DataFrame containing time and state variables.
        """
        pass

    @property
    @abstractmethod
    def name(self):
        pass

    @property
    @abstractmethod
    def parameters(self):
        pass

class SimplePendulum(Experiment):
    """
    Simulation of a simple pendulum (small angle approximation not assumed, using numerical integration).
    """
    def __init__(self, length=1.0, mass=1.0, theta0=np.pi/4, g=9.81):
        self.length = length
        self.mass = mass
        self.theta0 = theta0
        self.g = g

    @property
    def name(self):
        return "单摆 (Simple Pendulum)"

    @property
    def parameters(self):
        return {
            "length": "绳长 (m)",
            "mass": "质量 (kg)",
            "theta0": "初始角度 (rad)",
            "g": "重力加速度 (m/s^2)"
        }

    def simulate(self, t_max=10.0, dt=0.01):
        t = np.arange(0, t_max, dt)
        theta = np.zeros_like(t)
        omega = np.zeros_like(t)
        
        theta[0] = self.theta0
        omega[0] = 0.0 # Assume start from rest
        
        # Euler-Cromer method for better energy conservation
        for i in range(1, len(t)):
            alpha = -(self.g / self.length) * np.sin(theta[i-1])
            omega[i] = omega[i-1] + alpha * dt
            theta[i] = theta[i-1] + omega[i] * dt
            
        x = self.length * np.sin(theta)
        y = -self.length * np.cos(theta)
        
        return pd.DataFrame({
            'time': t,
            'theta': theta,
            'omega': omega,
            'x': x,
            'y': y
        })

class FreeFall(Experiment):
    """
    Simulation of free fall motion.
    """
    def __init__(self, height=100.0, mass=1.0, g=9.81):
        self.height = height
        self.mass = mass
        self.g = g

    @property
    def name(self):
        return "自由落体 (Free Fall)"

    @property
    def parameters(self):
        return {
            "height": "初始高度 (m)",
            "mass": "质量 (kg)",
            "g": "重力加速度 (m/s^2)"
        }

    def simulate(self, t_max=None, dt=0.01):
        # If t_max is not provided, calculate time to hit ground
        if t_max is None:
            t_impact = np.sqrt(2 * self.height / self.g)
            t_max = t_impact * 1.1 # Add a little buffer
            
        t = np.arange(0, t_max, dt)
        
        # y = h - 0.5 * g * t^2
        y = self.height - 0.5 * self.g * t**2
        v = -self.g * t
        
        # Stop when hitting ground
        mask = y >= 0
        t = t[mask]
        y = y[mask]
        v = v[mask]
        
        return pd.DataFrame({
            'time': t,
            'y': y,
            'velocity': v,
            'kinetic_energy': 0.5 * self.mass * v**2,
            'potential_energy': self.mass * self.g * y
        })

class ProjectileMotion(Experiment):
    """
    Simulation of projectile motion with optional air resistance.
    """
    def __init__(self, v0=50.0, angle=45.0, height=0.0, mass=1.0, g=9.81, k=0.0):
        self.v0 = v0
        self.angle = np.radians(angle)
        self.height = height
        self.mass = mass
        self.g = g
        self.k = k # Air resistance coefficient (F_drag = -k * v)

    @property
    def name(self):
        return "抛体运动 (Projectile Motion)"

    @property
    def parameters(self):
        return {
            "v0": "初速度 (m/s)",
            "angle": "发射角度 (deg)",
            "height": "初始高度 (m)",
            "mass": "质量 (kg)",
            "g": "重力加速度 (m/s^2)",
            "k": "空气阻力系数 (kg/s)"
        }

    def simulate(self, t_max=20.0, dt=0.01):
        t = np.arange(0, t_max, dt)
        x = np.zeros_like(t)
        y = np.zeros_like(t)
        vx = np.zeros_like(t)
        vy = np.zeros_like(t)
        
        x[0] = 0
        y[0] = self.height
        vx[0] = self.v0 * np.cos(self.angle)
        vy[0] = self.v0 * np.sin(self.angle)
        
        for i in range(1, len(t)):
            v_prev = np.sqrt(vx[i-1]**2 + vy[i-1]**2)
            
            # Forces
            fx = -self.k * vx[i-1]
            fy = -self.mass * self.g - self.k * vy[i-1]
            
            # Acceleration
            ax = fx / self.mass
            ay = fy / self.mass
            
            # Update velocity
            vx[i] = vx[i-1] + ax * dt
            vy[i] = vy[i-1] + ay * dt
            
            # Update position
            x[i] = x[i-1] + vx[i] * dt
            y[i] = y[i-1] + vy[i] * dt
            
            # Stop if hits ground
            if y[i] < 0:
                # Truncate arrays
                t = t[:i+1]
                x = x[:i+1]
                y = y[:i+1]
                vx = vx[:i+1]
                vy = vy[:i+1]
                break
                
        return pd.DataFrame({
            'time': t,
            'x': x,
            'y': y,
            'vx': vx,
            'vy': vy
        })
