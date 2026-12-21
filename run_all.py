"""Run from any directory: python run_all.py"""
from analysis import descriptive, national, rice, figures, validate

if __name__=="__main__":
    descriptive.main()
    national.main()
    rice.main()
    figures.main()
    validate.main()
