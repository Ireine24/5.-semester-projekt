from bibli import *
from datetime import date

class DataProcessing():
    def __init__(self):
        pass

    def calculateAge(self,examinations):

        # Get the first examination age
        first_examination_age = examinations[0]["AgeAtFollowUp"]
        examination_year = int(examinations[0]["Date"][:4])  # Extract the year from the date string

        # Calculate the current age (estimation):
        age = first_examination_age + (date.today().year - examination_year) 
        return age
        