---------------------------------- Rules for GitHub ----------------------------------  
We only MERGE branches in planum (100 push-ups or cake for the group if you do it alone)  
You write a comment that explains the change before you COMMIT it  
If you're unsure ask the group before you do anything  
We make branches for changes, we don't work in MAIN  
We overwrite main manually  

---------------------------------- Authors ----------------------------------  
Camilla Bliksted Rasmussen  
Isac Jensen Reinerstedt  
Joanna Lilly Juncher  
Karen Højmose Schnabel  
Mathias Hærvig Behrmann  
Mathilde Lundvig Dissing  

---------------------------------- READ ME ----------------------------------  
Opret først virtual envoirment lokalt på jeres PC. VIGTIGT!!!!!!!!!! brug venv, så at vi alle bruger det samme type enviorment (dette kan ikke overføres via github)  

For at installere pakker skriv i terminal: pip install -r requirements.txt  

__init__.py filerne:  
__init__.py fortæller Python, at mappen skal behandles som en pakke (et modul).  
Filen markerer mappen, så Python tillader, at man kan importere kode på tværs af mapperne – for eksempel med linjer som:  
from model.mri_model import MRIModel  

.gitignore:  
.gitignore er et filter, der fortæller Git, hvilke filer og mapper der aldrig må trackes eller uploades til GitHub.  
Den bruges til at udelukke:  
Tunge afhængigheder og miljøer (f.eks. .venv/), så projektet ikke fylder unødigt mange megabytes.  
Midlertidige computer-genererede filer (f.eks. cache som __pycache__/ og *.pyc).  
Lokale opsætninger eller følsomme data (f.eks. kodeeditor-indstillinger i .vscode/ eller adgangskoder/API-nøgler).  

main.py filen:  
    - Alt kode køres her igennem, altså instanser af mapperne fra mvc, og initialiseringen af pyqt6 altså selve appenb  

Mapperne:  
controller  
    - bindeled mellem model og wiev -> henter data og opdaterer data fra model og sender videre til view  
data  
    - skal indeholde csv fil (databasen)  
model  
    - skal indeholde databehandling (filtrering af dataa osv)  
view  
    - UI (vinduer, grafer osv)  