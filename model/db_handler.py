# model/db_handler.py
import sqlite3
from pathlib import Path


class DBHandler:
    def __init__(self):
        self.db_path = Path("dataset.db")
        self.allData = None

    # METHOD: Retrieves all data (Patient Information, Examinations, Patient Notes and Radiomics Data) associated with given PatientID 
    def getAllData(self,PatientID):
    
        # Retrieve all data for the selected patient if it exists
        patient = self.getPatient(PatientID)
    
        if patient is None:
            return None
    
        examinations = self.getExaminations(PatientID)
        patientNotes = self.getPatientNote(PatientID)
        radiomics = self.getRadiomics(PatientID)
    
        # Collection of the retreived data in a dictionary
        allData = {
            "Patient": patient,
            "Examinations": examinations,
            "Patient Notes": patientNotes,
            "Radiomics": radiomics
        }
        # Acces data by writing: allData["Patient"] or specific: allData["Patient"]["Gender"]
    
        # Store the retrieved data in the instance variable
        self.allData = allData 
             
        return allData

    # METHOD: Retrieves Patient Information (PatientID & Gender)
    def getPatient(self,PatientID):
        
        # Establish connection
        conn = sqlite3.connect(self.db_path) 

        # Provides named column access (i.e. patient["PatientID"]) instead of having to write index position [0,1...]
        conn.row_factory = sqlite3.Row

        #SQL queries to retrieve patient information
        cursor = conn.cursor()
        cursor.execute("""SELECT PatientID, Gender FROM Patient WHERE PatientID = ?""",(PatientID,)) 
        patient = cursor.fetchone()
        conn.close()

        # Return the retrieved patient information (PatientID and Gender)
        return patient

    # METHOD: Retrieves Examinations (ExaminationID, PatientID, Date, AgeAtFollowUp, CambridgeScore)
    def getExaminations(self,PatientID):
        
        # Establish connection
        conn = sqlite3.connect(self.db_path) 
        
        # Provides named column access (i.e. examinations["ExaminationsID"]) instead of having to write index position [0,1...]
        conn.row_factory = sqlite3.Row
        
        #SQL queries to retrieve examinations
        cursor = conn.cursor()
        cursor.execute("""SELECT ExaminationID, PatientID, Date, AgeAtFollowUp, CambridgeScore FROM Examination WHERE PatientID = ?""",(PatientID,)) 
        examinations = cursor.fetchall()
        conn.close()
        
        # Return the retrieved examinations (ExaminationID, PatientID, Date, AgeAtFollowUp and Cambridge Score)
        return examinations
    
    # METHOD: Retrieves patient notes (NoteID, PatientID, Note, CreatedAt, Signature)
    def getPatientNote(self,PatientID):
        
        # Establish connection
        conn = sqlite3.connect(self.db_path) 
            
        # Provides named column access (i.e. patientNotes["NoteID"]) instead of having to write index position [0,1...]
        conn.row_factory = sqlite3.Row
            
        #SQL queries to retrieve patient notes
        cursor = conn.cursor()
        cursor.execute("""SELECT NoteID, PatientID, Note, CreatedAt, Signature FROM PatientNote WHERE PatientID = ?""",(PatientID,)) 
        patientNotes = cursor.fetchall()
        conn.close()
            
        # Return the retrieved patient notes (NoteID, PatientID, Note, CreatedAt and Signature)
        return patientNotes

    # METHOD: Retrieves radiomics data (ExaminationID, SequenceType, CategoryName, FeatureName and FeatureValue)
    def getRadiomics(self,PatientID):
        
        # Establish connection
        conn = sqlite3.connect(self.db_path) 
                
        # Provides named column access (i.e. radiomics["ExaminationID"]) instead of having to write index position [0,1...]
        conn.row_factory = sqlite3.Row
                
        # SQL queries to retrieve radiomics and categories into one table:
            # INNER JOIN is used to set the tables together till one in RadiomicsData, where SELECT selects the columns
        cursor = conn.cursor()
        cursor.execute("""
            SELECT RadiomicsData.FeatureName, 
               RadiomicsData.ExaminationID, 
               RadiomicsData.FeatureValue, 
               RadiomicsData.SequenceType, 
               RadiomicFeature.CategoryName 
            FROM RadiomicsData
            INNER JOIN Examination
                ON RadiomicsData.ExaminationID = Examination.ExaminationID
            INNER JOIN RadiomicFeature
                ON RadiomicsData.FeatureName = RadiomicFeature.FeatureName
            WHERE PatientID = ?""",(PatientID,)) 
        
        radiomics = cursor.fetchall()
        conn.close()
                
        # Return the retrieved radiomics data (ExaminationID, SequenceType, CategoryName, FeatureName and FeatureValue)
        return radiomics

    # METHOD: Retrieves all feature categories and their feature names
    def getFeatureGroups(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row

        cursor = conn.cursor()
        cursor.execute("""
            SELECT CategoryName, FeatureName
            FROM RadiomicFeature
            ORDER BY CategoryName, FeatureName
        """)
        rows = cursor.fetchall()
        conn.close()

        groups = {}
        for row in rows:
            groups.setdefault(row["CategoryName"], []).append(row["FeatureName"])
        return groups