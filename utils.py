import matplotlib.pyplot as plt

def plot_history(history):    
    plt.figure(figsize=(12, 8))

    plt.subplot(3, 1, 1)
    plt.plot(history['glucose'])
    plt.axhspan(0, 70, color='red', alpha=0.1, label='Danger Zone')
    plt.axhspan(70, 80, color='yellow', alpha=0.1, label='Warning Zone')
    plt.axhspan(80, 180, color='green', alpha=0.1, label='Target Zone')
    plt.title('Glucose Levels with Safety Zones')
    plt.ylabel('mg/dL')
    plt.legend()

    plt.subplot(3, 1, 2)
    plt.plot(history['insulin'])
    plt.title('Insulin Dosing with Safety Overrides')
    plt.ylabel('Units')

    plt.subplot(3, 1, 3)
    plt.plot(history['rewards'])
    plt.title('Rewards Showing Safety Penalties')
    plt.xlabel('Time steps')

    plt.tight_layout()
    plt.show()