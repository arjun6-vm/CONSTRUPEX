import os
import sys
import time

# Add the backend directory to path so we can import modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from dataset_manager import dataset_manager
from training_service import TrainingService

def main():
    print("Initializing Training Service...")
    ts = TrainingService(dataset_manager)
    
    print("Executing _run_training_stub() in foreground...")
    # We call the stub directly instead of check_and_train() to keep the process alive
    ts._run_training_stub()

if __name__ == "__main__":
    main()
