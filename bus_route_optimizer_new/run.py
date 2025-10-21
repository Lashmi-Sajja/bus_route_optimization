#!/usr/bin/env python3
import sys
from src.bus_optimizer.main import main

if __name__ == "__main__":
    # Get student file from command line argument or use default
    student_file = sys.argv[1] if len(sys.argv) > 1 else "student_data.csv"
    main(student_file)
