from flask import Flask, render_template, jsonify, request, g
import sqlite3, os, sys, threading, webbrowser
from pathlib import Path

APP_DIR = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))
DATA_DIR = Path.home() / '.ai_medical_learning_platform'
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / 'learning.db'
app = Flask(__name__, template_folder=str(APP_DIR/'templates'), static_folder=str(APP_DIR/'static'))
app.config['SECRET_KEY'] = 'local-education-app'

QUIZ = [
('Radiology','Beginner','Which structure forms the right heart border on a frontal chest radiograph?',['Right atrium','Left atrium','Aortic arch','Right ventricle'],0,'The right atrium normally forms most of the right cardiac silhouette.'),
('Radiology','Beginner','On a chest radiograph, the trachea is normally located:', ['Within the left lung','Near the midline','At the right costophrenic angle','Behind the diaphragm'],1,'The trachea is usually near midline; slight deviation can be normal depending on anatomy and positioning.'),
('Radiology','Beginner','Which imaging modality uses ionizing radiation?',['MRI','Ultrasound','CT','None of these'],2,'CT uses X-rays, which are ionizing radiation.'),
('Radiology','Beginner','The diaphragm is best identified on a chest X-ray as:', ['A pair of curved domes','A central vertical line','A branching airway','A dense ring around the heart'],0,'The right and left hemidiaphragms appear as smooth domes, with the right often slightly higher.'),
('Radiology','Beginner','Which sequence is commonly useful for detecting fluid-sensitive changes on MRI?',['T2-weighted','T1-weighted only','Scout only','None; MRI cannot show fluid'],0,'Fluid is often high signal on T2-weighted sequences, though interpretation depends on sequence and context.'),
('Radiology','Intermediate','The “silhouette sign” describes loss of a normal border when:', ['Adjacent structures have similar radiographic opacity','The image is magnified','The patient is supine','The exposure is low'],0,'When two adjacent structures have similar density, their interface may become indistinct.'),
('Radiology','Intermediate','Which finding is most consistent with a pneumothorax on an upright chest radiograph?',['Peripheral pleural line with absent lung markings beyond','Diffuse vascular markings to the edge','A widened gastric bubble','Bilateral hilar fullness'],0,'A visible visceral pleural line and absent peripheral lung markings are classic signs.'),
('Radiology','Intermediate','On axial CT, patient right is displayed on which side of the image conventionally?',['Image right','Image left','Top','Bottom'],1,'Axial CT is conventionally viewed as if looking up from the patient’s feet.'),
('Radiology','Intermediate','Which plane divides the body into anterior and posterior portions?',['Sagittal','Coronal','Transverse','Oblique only'],1,'The coronal plane separates front and back portions.'),
('Radiology','Advanced','A structure that is hyperattenuating on non-contrast CT appears:', ['Darker than surrounding tissue','Brighter than surrounding tissue','Invisible by definition','Only on MRI'],1,'Higher attenuation is conventionally displayed as brighter on CT.'),
('Pathology','Beginner','Which stain is routinely used to assess general tissue architecture?',['H&E','Gram stain only','Ziehl–Neelsen only','India ink'],0,'Hematoxylin and eosin (H&E) is the routine stain for general histologic architecture.'),
('Pathology','Beginner','In H&E, hematoxylin typically stains nuclei:', ['Pink','Blue-purple','Bright green','Colorless'],1,'Hematoxylin colors nuclei blue to purple; eosin colors many proteins pink.'),
('Pathology','Beginner','Which cell type produces antibodies?',['Neutrophil','Plasma cell','Erythrocyte','Fibroblast'],1,'Plasma cells are differentiated B lymphocytes specialized for antibody secretion.'),
('Pathology','Beginner','A granuloma is an organized collection primarily of:', ['Epithelioid macrophages','Mature adipocytes','Platelets','Osteocytes'],0,'Granulomas are organized aggregates of activated macrophages, often with lymphocytes.'),
('Pathology','Intermediate','Which feature is a classic indicator of malignancy?',['Uniform nuclei','Invasion through basement membrane','Well-organized maturation','No mitoses'],1,'Invasion through the basement membrane into surrounding tissue is a key criterion for carcinoma.'),
('Pathology','Intermediate','Metaplasia is best defined as:', ['Reversible replacement of one mature cell type by another','Uncontrolled distant spread','Cell death due to ischemia','An increase in cell size only'],0,'Metaplasia is an adaptive, often reversible change from one differentiated cell type to another.'),
('Pathology','Intermediate','Which pattern describes coagulative necrosis most typically?',['Preserved tissue outlines initially','Complete immediate liquefaction in all tissues','Only nuclear enlargement','Fat saponification'],0,'Coagulative necrosis often preserves basic tissue architecture for a period after cell death.'),
('Pathology','Intermediate','A benign tumor generally:', ['Metastasizes early','Invades destructively','Remains localized and lacks metastasis','Always has severe atypia'],2,'Benign neoplasms generally remain localized and do not metastasize.'),
('Pathology','Advanced','Which term describes variation in nuclear size and shape?',['Anisokaryosis','Hyperplasia','Dysplasia','Atrophy'],0,'Anisokaryosis refers specifically to variation in nuclear size; pleomorphism is broader variation in cell/nuclear size and shape.'),
('Pathology','Advanced','In chronic inflammation, which cell population is commonly prominent?',['Neutrophils only','Macrophages and lymphocytes','Only erythrocytes','Megakaryocytes only'],1,'Chronic inflammation commonly features macrophages, lymphocytes, and plasma cells.'),
]

CASES = [
{'id':'cxr-normal','area':'Radiology','modality':'Chest X-ray','title':'Normal PA chest radiograph (schematic)','level':'Beginner','image':'cxr.svg','summary':'Orient yourself to the lungs, cardiac silhouette, mediastinum, and diaphragms.','notes':['Check patient orientation and image quality first.','Trace the trachea and mediastinal contours.','Compare both lungs and costophrenic angles.'],'structures':['Trachea','Right and left lungs','Cardiac silhouette','Hemidiaphragms'],'kind':'normal'},
{'id':'ct-axial','area':'Radiology','modality':'CT','title':'Axial chest CT anatomy (schematic)','level':'Beginner','image':'ct.svg','summary':'Explore orientation and major structures on an axial chest CT.','notes':['Axial images are conventionally viewed from the feet.','The patient’s right appears on image left.','Use attenuation and anatomic relationships together.'],'structures':['Vertebral body','Lungs','Heart','Aorta'],'kind':'normal'},
{'id':'mri-brain','area':'Radiology','modality':'MRI','title':'Axial brain MRI anatomy (schematic)','level':'Intermediate','image':'mri.svg','summary':'Recognize hemispheres, ventricles, and midline structures.','notes':['Confirm sequence and orientation before interpretation.','Compare symmetry and signal intensity.','This schematic is for anatomy learning, not clinical interpretation.'],'structures':['Cerebral hemispheres','Lateral ventricles','Midline','Cerebellum'],'kind':'normal'},
{'id':'histo-normal','area':'Pathology','modality':'Histology','title':'Normal epithelial tissue (schematic)','level':'Beginner','image':'histo-normal.svg','summary':'Review an orderly epithelial layer and underlying connective tissue.','notes':['Identify the epithelial surface and basement membrane.','Observe relatively uniform nuclei and orderly layering.','Compare cell arrangement with the abnormal schematic.'],'structures':['Epithelium','Nuclei','Basement membrane','Connective tissue'],'kind':'normal'},
{'id':'histo-abnormal','area':'Pathology','modality':'Histology','title':'Dysplastic epithelium (schematic)','level':'Intermediate','image':'histo-abnormal.svg','summary':'A teaching schematic highlighting disordered maturation and nuclear variation.','notes':['Look for loss of polarity and architectural disorder.','Nuclear size and shape may vary.','A schematic is not a substitute for a real slide or clinical diagnosis.'],'structures':['Disordered epithelium','Variable nuclei','Basement membrane','Underlying tissue'],'kind':'abnormal'},
]

def db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(_=None):
    conn=g.pop('db',None)
    if conn: conn.close()

def init_db():
    conn=sqlite3.connect(DB_PATH)
    conn.executescript('''CREATE TABLE IF NOT EXISTS quiz_results(id INTEGER PRIMARY KEY, category TEXT, difficulty TEXT, score INTEGER, total INTEGER, completed_at TEXT DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS progress(item_id TEXT PRIMARY KEY, completed INTEGER DEFAULT 0, bookmarked INTEGER DEFAULT 0);''')
    conn.commit(); conn.close()

@app.route('/')
def index(): return render_template('index.html')
@app.route('/api/cases')
def cases(): return jsonify(CASES)
@app.route('/api/questions')
def questions():
    return jsonify([{'id':i,'category':q[0],'difficulty':q[1],'question':q[2],'options':q[3],'answer':q[4],'explanation':q[5]} for i,q in enumerate(QUIZ)])
@app.route('/api/submit',methods=['POST'])
def submit():
    d=request.get_json(force=True); score=int(d.get('score',0)); total=int(d.get('total',0)); category=str(d.get('category','Mixed'))[:40]; difficulty=str(d.get('difficulty','Mixed'))[:30]
    conn=db(); cur=conn.execute('INSERT INTO quiz_results(category,difficulty,score,total) VALUES(?,?,?,?)',(category,difficulty,score,total)); conn.commit()
    return jsonify({'ok':True,'id':cur.lastrowid,'score':score,'total':total})
@app.route('/api/progress',methods=['GET','POST'])
def progress():
    conn=db()
    if request.method=='POST':
        d=request.get_json(force=True); item=str(d.get('item_id',''))[:80]; field=d.get('field'); value=1 if d.get('value') else 0
        if field not in ('completed','bookmarked') or not item: return jsonify({'ok':False}),400
        conn.execute('INSERT INTO progress(item_id,completed,bookmarked) VALUES(?,?,?) ON CONFLICT(item_id) DO UPDATE SET '+field+'=excluded.'+field,(item,value if field=='completed' else 0,value if field=='bookmarked' else 0)); conn.commit(); return jsonify({'ok':True})
    return jsonify({'results':[dict(r) for r in conn.execute('SELECT * FROM quiz_results ORDER BY id DESC LIMIT 20')], 'progress':[dict(r) for r in conn.execute('SELECT * FROM progress')]})
@app.route('/api/search')
def search():
    term=request.args.get('q','').lower().strip()
    return jsonify([c for c in CASES if term in ' '.join([c['title'],c['modality'],c['summary'],c['area']]).lower()])

def open_browser(): webbrowser.open('http://127.0.0.1:5000')
if __name__=='__main__':
    init_db()
    threading.Timer(1.2,open_browser).start()
    app.run(host='127.0.0.1',port=5000,debug=False)
