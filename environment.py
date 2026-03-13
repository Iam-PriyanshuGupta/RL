import gymnasium as gym
from gymnasium import spaces
import numpy as np
from simglucose.simulation.env import T1DSimEnv
from simglucose.sensor.cgm import CGMSensor
from simglucose.actuator.pump import InsulinPump
from simglucose.patient.t1dpatient import T1DPatient
from simglucose.simulation.scenario_gen import RandomScenario
from simglucose.controller.base import Action
from datetime import datetime

from reward_functions import calculate_reward

class SafeDiabetesEnv(gym.Env):
    def __init__(self, patient_name='adolescent#001',reward_function=None):
        # Initialize SimGlucose environment
        self.patient = T1DPatient.withName(patient_name)
        self.sensor = CGMSensor.withName('Dexcom')
        self.pump = InsulinPump.withName('Insulet')
        self.scenario = RandomScenario(start_time=datetime.now(), seed=42)
        self.env = T1DSimEnv(self.patient, self.sensor, self.pump, self.scenario)
        
        # RL setup
        self.current_obs = None
        self.consecutive_lows = 0  # Track consecutive low glucose readings
        self.last_insulin = 0
        
        if reward_function is None:
            self.reward_function = calculate_reward
        else:
            self.reward_function = reward_function

    @property
    def action_space(self):
        return spaces.Box(low=0, high=5, shape=(1,))

    @property
    def observation_space(self):
        return spaces.Box(low=0, high=1000, shape=(1,))

    def reset(self, seed=None, options=None):
        obs, reward, done, info = self.env.reset() # simglucose reset
        self.current_obs = np.array([obs[0]], dtype=np.float32)
        self.consecutive_lows = 0
        self.last_insulin = 0
        return self.current_obs, {}

    def step(self, action):
        # Convert and clip action with safety override
        insulin_dose = float(np.clip(action[0], 0, 5))
        
        # Safety override: reduce dose if glucose is low or dropping
        if hasattr(self, 'last_glucose') and self.current_obs[0] < 80:
            insulin_dose *= 0.5  # Reduce dose by 50% when glucose is low
            if self.current_obs[0] < 70 and (self.current_obs[0] - self.last_glucose) < 0:
                insulin_dose = 0  # No insulin if glucose is low and dropping
        
        insulin_action = Action(basal=0, bolus=insulin_dose)
        
        # Step through SimGlucose
        obs, _, done, info = self.env.step(insulin_action)
        glucose = obs[0]
        self.current_obs = np.array([glucose], dtype=np.float32)
        
        # # Calculate custom reward
        reward = self.reward_function(glucose, insulin_dose,self.consecutive_lows, self.last_glucose if hasattr(self, 'last_glucose') else None)
        self.last_insulin = insulin_dose
        
        # # Terminate if dangerous conditions
        if glucose < 50 or self.consecutive_lows > 5:  # Too many consecutive lows
            done = True
            reward = -50  # Large penalty for dangerous episode
            
        return self.current_obs, reward, done, False, info

    def render(self):
        status = "NORMAL"
        if self.current_obs[0] < 70:
            status = "LOW"
        elif self.current_obs[0] > 180:
            status = "HIGH"
            
        print(f"Glucose: {self.current_obs[0]:.1f} mg/dL ({status}) | "
              f"Insulin: {self.last_insulin:.2f} Units | "
              f"Consecutive lows: {self.consecutive_lows}")
        
        self.env.render()
