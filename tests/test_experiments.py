import unittest
import numpy as np
from physics_sim.experiments import FreeFall, SimplePendulum, ProjectileMotion

class TestExperiments(unittest.TestCase):
    def test_free_fall_impact_time(self):
        """Test if free fall simulation stops at the correct impact time."""
        # h = 1/2 g t^2  => t = sqrt(2h/g)
        h = 19.62
        g = 9.81
        expected_t = 2.0
        
        sim = FreeFall(height=h, g=g)
        df = sim.simulate()
        
        last_t = df['time'].iloc[-1]
        self.assertAlmostEqual(last_t, expected_t, delta=0.02)

    def test_pendulum_period(self):
        """Test if small angle pendulum period matches theoretical value."""
        # T = 2 * pi * sqrt(L/g)
        length = 1.0
        g = 9.81
        expected_period = 2 * np.pi * np.sqrt(length / g)
        
        # Use small angle for linear approximation validity
        sim = SimplePendulum(length=length, g=g, theta0=np.radians(5))
        # Simulate for enough time to see a few peaks
        df = sim.simulate(t_max=5.0, dt=0.01)
        
        # Find peaks in theta to estimate period
        # Simple way: find indices where theta changes sign (zero crossing) or use peaks
        # Let's use zero crossings of velocity (omega) which correspond to peaks of theta
        # Or just find peaks in theta directly
        
        # Find indices where theta is locally maximal
        theta = df['theta'].values
        peaks = []
        for i in range(1, len(theta)-1):
            if theta[i-1] < theta[i] and theta[i] > theta[i+1]:
                peaks.append(df['time'].iloc[i])
        
        if len(peaks) >= 2:
            measured_period = peaks[1] - peaks[0]
            self.assertAlmostEqual(measured_period, expected_period, delta=0.1)

    def test_projectile_range(self):
        """Test if projectile range matches theoretical value (no air resistance)."""
        # R = v0^2 * sin(2*theta) / g
        v0 = 10.0
        angle_deg = 45.0
        g = 9.81
        expected_range = (v0**2 * np.sin(np.radians(2*angle_deg))) / g
        
        sim = ProjectileMotion(v0=v0, angle=angle_deg, g=g, k=0.0) # No air resistance
        df = sim.simulate()
        
        # The last x position should be the range (since y stops at 0)
        measured_range = df['x'].iloc[-1]
        
        # Allow some error due to discrete time steps
        self.assertAlmostEqual(measured_range, expected_range, delta=0.2)

if __name__ == '__main__':
    unittest.main()
