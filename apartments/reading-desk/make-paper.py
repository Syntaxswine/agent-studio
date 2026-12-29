"""Original vector paper fields for Reading Desk. No image inputs."""
from pathlib import Path
import random,json
R=Path(__file__).resolve().parent
rng=random.Random(29)
edge=[[9,9],[48,6],[105,8],[164,5],[223,8],[286,6],[347,9],[411,5],[469,8],[532,6],[591,9],[651,5],[714,8],[787,7],[793,23],[790,72],[794,128],[791,184],[795,240],[791,297],[794,355],[790,410],[793,463],[787,504],[722,507],[663,503],[599,507],[541,504],[479,508],[419,504],[359,507],[296,503],[236,507],[175,504],[116,508],[55,504],[9,506],[6,481],[9,421],[5,359],[8,301],[4,240],[9,181],[5,123],[8,65]]
fields=[
 {'fill':'#b0b5a0','opacity':.12,'points':[[9,10],[301,6],[364,49],[279,86],[170,73],[111,134],[12,121]]},
 {'fill':'#b8c3bc','opacity':.15,'points':[[305,31],[509,18],[688,51],[738,100],[607,127],[498,109],[390,132],[317,83]]},
 {'fill':'#c49b70','opacity':.13,'points':[[663,17],[791,8],[793,307],[732,339],[711,266],[754,209],[706,130]]},
 {'fill':'#afa3af','opacity':.14,'points':[[7,307],[131,340],[188,407],[342,420],[383,506],[9,506]]},
 {'fill':'#b7a77f','opacity':.1,'points':[[292,433],[443,408],[570,444],[696,428],[786,481],[786,505],[362,505]]},
 {'fill':'#a5afb0','opacity':.1,'points':[[173,246],[302,238],[421,251],[515,240],[650,252],[717,268],[573,276],[435,267],[281,275],[180,262]]}
]
fibres=[]
for i in range(150):
 x=rng.uniform(19,779);y=rng.uniform(18,496);length=rng.uniform(1.5,9)
 fibres.append([[round(x,2),round(y,2)],[round(x+length,2),round(y+rng.uniform(-1,1),2)]])
folds=[
 {'points':[[7,256],[137,254],[268,257],[414,254],[557,258],[687,255],[791,257]],'stroke':'#a39b88','width':1.2,'opacity':.23},
 {'points':[[20,258],[161,256],[303,259],[449,256],[597,260],[732,257]],'stroke':'#fffbed','width':1.1,'opacity':.55},
 {'points':[[223,152],[221,217],[224,279],[222,342],[225,407]],'stroke':'#aaa68e','width':.8,'opacity':.17},
 {'points':[[225,154],[223,217],[226,281],[224,341],[227,401]],'stroke':'#faf7e8','width':.8,'opacity':.38}
]
d={'width':800,'height':512,'paper':'#e9e1cc','ink':'#343e39','edge':edge,'fields':fields,'fibres':fibres,'folds':folds,'note':'Original digital vector paper; broad split-complementary neutral fields and fixed irregular fibres. No photograph or physical-stock measurement.'}
(R/'paper.json').write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8',newline='\n')
print('Original paper fields generated')
