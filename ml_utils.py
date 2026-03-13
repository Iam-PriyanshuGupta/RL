from stable_baselines3 import PPO
from environment import SafeDiabetesEnv

def train_model(patient,total_timesteps=60_500, model=None):
    print(f"Training model for patient: {patient}")
    env = SafeDiabetesEnv(patient)

    if model is None:
        model = PPO("MlpPolicy", env, verbose=1)
    else:
        model.set_env(env)

    model.learn(total_timesteps=total_timesteps, log_interval=10_000, progress_bar=True)

    return model

def evaluate_model(model, patient):
    print(f"Evaluating model for patient: {patient}")    
    env = SafeDiabetesEnv(patient)
    obs, _ = env.reset()

    history = {'glucose': [], 'insulin': [], 'rewards': []}
    
    while True:
        action, _ = model.predict(obs)
        obs, reward, terminated, truncated, _ = env.step(action)
        
        history['glucose'].append(obs[0])
        history['insulin'].append(action[0])
        history['rewards'].append(reward)
        
        if truncated or terminated:
            break
    
    return history